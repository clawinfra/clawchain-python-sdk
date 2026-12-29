"""Exponential backoff retry utility."""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import TypeVar

from clawchain_sdk.errors import TimeoutError

T = TypeVar("T")


@dataclass(frozen=True)
class RetryOptions:
    """Configuration for retry behavior."""

    max_attempts: int = 3
    base_delay_ms: int = 500
    max_delay_ms: int = 10_000
    timeout_ms: int | None = None


async def retry(
    operation: Callable[[], Awaitable[T]],
    opts: RetryOptions | None = None,
) -> T:
    """
    Retry an async operation with exponential backoff.

    Args:
        operation: Async callable to retry.
        opts: Retry configuration (uses defaults if None).

    Raises:
        TimeoutError: if timeout_ms is exceeded.
        Exception: the last error if all attempts fail.
    """
    opts = opts or RetryOptions()
    deadline = (time.monotonic() + opts.timeout_ms / 1000) if opts.timeout_ms else None

    last_error: Exception | None = None
    for attempt in range(1, opts.max_attempts + 1):
        if deadline is not None and time.monotonic() >= deadline:
            raise TimeoutError("retry", opts.timeout_ms or 0)

        try:
            return await operation()
        except Exception as e:
            last_error = e
            if attempt < opts.max_attempts:
                delay = (
                    min(
                        opts.base_delay_ms * (2 ** (attempt - 1)),
                        opts.max_delay_ms,
                    )
                    / 1000
                )
                if deadline is not None:
                    delay = min(delay, max(0.0, deadline - time.monotonic()))
                await asyncio.sleep(delay)

    raise last_error  # type: ignore[misc]
