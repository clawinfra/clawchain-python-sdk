"""Tests for logger utilities."""

from __future__ import annotations

from clawchain_sdk.utils.logger import (
    Logger,
    _ConsoleLogger,
    console_logger,
    noop_logger,
)


class TestNoopLogger:
    """Tests for _NoopLogger."""

    def test_debug_does_not_raise(self) -> None:
        noop_logger.debug("test message")

    def test_info_does_not_raise(self) -> None:
        noop_logger.info("test message")

    def test_warn_does_not_raise(self) -> None:
        noop_logger.warn("test message")

    def test_error_does_not_raise(self) -> None:
        noop_logger.error("test message")

    def test_with_meta_does_not_raise(self) -> None:
        noop_logger.debug("msg", {"key": "value"})

    def test_is_logger_protocol(self) -> None:
        assert isinstance(noop_logger, Logger)


class TestConsoleLogger:
    """Tests for _ConsoleLogger."""

    def test_is_logger_protocol(self) -> None:
        assert isinstance(console_logger, Logger)

    def test_debug_does_not_raise(self) -> None:
        console_logger.debug("test debug")

    def test_info_does_not_raise(self) -> None:
        console_logger.info("test info")

    def test_warn_does_not_raise(self) -> None:
        console_logger.warn("test warn")

    def test_error_does_not_raise(self) -> None:
        console_logger.error("test error")

    def test_with_meta_does_not_raise(self) -> None:
        console_logger.info("msg", {"key": "value", "number": 42})

    def test_uses_logging_module(self) -> None:
        logger = _ConsoleLogger()
        assert logger._logger.name == "clawchain-sdk"


class TestLoggerProtocol:
    """Tests for Logger protocol conformance."""

    def test_custom_class_matches_protocol(self) -> None:
        class MyLogger:
            def debug(self, msg: str, meta=None) -> None:
                pass

            def info(self, msg: str, meta=None) -> None:
                pass

            def warn(self, msg: str, meta=None) -> None:
                pass

            def error(self, msg: str, meta=None) -> None:
                pass

        assert isinstance(MyLogger(), Logger)

    def test_incomplete_class_does_not_match_protocol(self) -> None:
        class IncompleteLogger:
            def debug(self, msg: str) -> None:
                pass

            # Missing info, warn, error

        # Protocol check is structural — incomplete is still ok at runtime
        # as long as it has all methods (Python runtime_checkable only checks methods exist)
        # This is expected behavior for runtime_checkable protocols
        logger = IncompleteLogger()
        assert not isinstance(logger, Logger)
