"""Tests for retry utility."""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest

from clawchain_sdk.errors import TimeoutError as ClawTimeoutError
from clawchain_sdk.utils.retry import RetryOptions, retry


class TestRetryOptions:
    """Tests for RetryOptions dataclass."""

    def test_defaults(self) -> None:
        opts = RetryOptions()
        assert opts.max_attempts == 3
        assert opts.base_delay_ms == 500
        assert opts.max_delay_ms == 10_000
        assert opts.timeout_ms is None

    def test_custom_values(self) -> None:
        opts = RetryOptions(max_attempts=5, base_delay_ms=100, max_delay_ms=5_000)
        assert opts.max_attempts == 5
        assert opts.base_delay_ms == 100


class TestRetry:
    """Tests for retry function."""

    async def test_succeeds_first_try(self) -> None:
        call_count = 0

        async def operation() -> str:
            nonlocal call_count
            call_count += 1
            return "success"

        result = await retry(operation, RetryOptions(max_attempts=3))
        assert result == "success"
        assert call_count == 1

    async def test_succeeds_after_failures(self) -> None:
        call_count = 0

        async def operation() -> str:
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise ValueError("transient error")
            return "success"

        with patch("asyncio.sleep", new_callable=AsyncMock):
            result = await retry(operation, RetryOptions(max_attempts=3, base_delay_ms=10))
        assert result == "success"
        assert call_count == 3

    async def test_exhausts_all_attempts(self) -> None:
        call_count = 0

        async def operation() -> str:
            nonlocal call_count
            call_count += 1
            raise ValueError(f"error attempt {call_count}")

        with (
            patch("asyncio.sleep", new_callable=AsyncMock),
            pytest.raises(ValueError, match="error attempt 3"),
        ):
            await retry(operation, RetryOptions(max_attempts=3, base_delay_ms=10))

        assert call_count == 3

    async def test_uses_exponential_backoff(self) -> None:
        sleep_calls = []

        async def fake_sleep(seconds: float) -> None:
            sleep_calls.append(seconds)

        call_count = 0

        async def operation() -> str:
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise ValueError("error")
            return "ok"

        with patch("asyncio.sleep", side_effect=fake_sleep):
            await retry(operation, RetryOptions(max_attempts=3, base_delay_ms=100))

        assert len(sleep_calls) == 2
        assert sleep_calls[0] == pytest.approx(0.1)  # 100ms
        assert sleep_calls[1] == pytest.approx(0.2)  # 200ms

    async def test_respects_max_delay(self) -> None:
        sleep_calls = []

        async def fake_sleep(seconds: float) -> None:
            sleep_calls.append(seconds)

        async def operation() -> str:
            raise ValueError("error")

        with patch("asyncio.sleep", side_effect=fake_sleep), pytest.raises(ValueError):
            await retry(
                operation,
                RetryOptions(
                    max_attempts=5,
                    base_delay_ms=10_000,
                    max_delay_ms=5_000,
                ),
            )

        # All delays should be capped at max_delay_ms / 1000 = 5.0s
        for delay in sleep_calls:
            assert delay <= 5.0

    async def test_backoff_cannot_exceed_remaining_timeout(self) -> None:
        async def operation() -> None:
            clock.monotonic.return_value = 0.75
            raise ValueError("transient")

        async def advance(seconds: float) -> None:
            clock.monotonic.return_value += seconds

        with (
            patch("clawchain_sdk.utils.retry.time") as clock,
            patch("asyncio.sleep", new_callable=AsyncMock) as sleep,
            pytest.raises(ClawTimeoutError),
        ):
            clock.monotonic.return_value = 0.0
            sleep.side_effect = advance
            await retry(operation, RetryOptions(timeout_ms=1000, base_delay_ms=500))

        sleep.assert_awaited_once_with(0.25)

    async def test_timeout_raises_clawchain_timeout(self) -> None:
        calls = 0

        async def slow_operation() -> str:
            nonlocal calls
            calls += 1
            # Simulate time passing by mocking
            raise ValueError("error")

        # Patch time.monotonic to simulate timeout
        start_time = 0.0

        def fake_monotonic() -> float:
            nonlocal start_time
            val = start_time
            start_time += 100  # Each call advances by 100s
            return val

        import importlib

        retry_mod = importlib.import_module("clawchain_sdk.utils.retry")

        with (
            patch.object(
                retry_mod.time,
                "monotonic",
                side_effect=fake_monotonic,
            ),
            patch("asyncio.sleep", new_callable=AsyncMock),
            pytest.raises(ClawTimeoutError),
        ):
            await retry(
                slow_operation,
                RetryOptions(max_attempts=5, timeout_ms=1_000),
            )

    async def test_uses_default_options_when_none(self) -> None:
        call_count = 0

        async def operation() -> int:
            nonlocal call_count
            call_count += 1
            return call_count

        result = await retry(operation)
        assert result == 1
