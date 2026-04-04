"""Logger protocol and default implementations."""

from __future__ import annotations

import logging
from typing import Protocol, runtime_checkable


@runtime_checkable
class Logger(Protocol):
    """Injectable logger interface matching the TypeScript SDK."""

    def debug(self, msg: str, meta: dict[str, object] | None = None) -> None:
        """Log a debug message."""
        ...

    def info(self, msg: str, meta: dict[str, object] | None = None) -> None:
        """Log an info message."""
        ...

    def warn(self, msg: str, meta: dict[str, object] | None = None) -> None:
        """Log a warning message."""
        ...

    def error(self, msg: str, meta: dict[str, object] | None = None) -> None:
        """Log an error message."""
        ...


class _NoopLogger:
    """Default no-op logger — silently discards all messages."""

    def debug(self, msg: str, meta: dict[str, object] | None = None) -> None:
        """No-op debug."""

    def info(self, msg: str, meta: dict[str, object] | None = None) -> None:
        """No-op info."""

    def warn(self, msg: str, meta: dict[str, object] | None = None) -> None:
        """No-op warn."""

    def error(self, msg: str, meta: dict[str, object] | None = None) -> None:
        """No-op error."""


class _ConsoleLogger:
    """Console-based logger using Python's logging module."""

    def __init__(self) -> None:
        self._logger = logging.getLogger("clawchain-sdk")

    def debug(self, msg: str, meta: dict[str, object] | None = None) -> None:
        """Log a debug message to console."""
        self._logger.debug("[clawchain-sdk] %s %s", msg, meta or "")

    def info(self, msg: str, meta: dict[str, object] | None = None) -> None:
        """Log an info message to console."""
        self._logger.info("[clawchain-sdk] %s %s", msg, meta or "")

    def warn(self, msg: str, meta: dict[str, object] | None = None) -> None:
        """Log a warning message to console."""
        self._logger.warning("[clawchain-sdk] %s %s", msg, meta or "")

    def error(self, msg: str, meta: dict[str, object] | None = None) -> None:
        """Log an error message to console."""
        self._logger.error("[clawchain-sdk] %s %s", msg, meta or "")


#: Singleton no-op logger (default)
noop_logger: Logger = _NoopLogger()

#: Singleton console logger
console_logger: Logger = _ConsoleLogger()
