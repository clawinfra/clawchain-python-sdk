"""Tests for error hierarchy."""

from __future__ import annotations

import pytest

from clawchain_sdk.errors import (
    AgentNotFoundError,
    ChainMismatchError,
    ClawChainError,
    InsufficientBalanceError,
    InsufficientQuotaError,
    InvalidArgumentError,
    MarketError,
    NotFoundError,
    TransactionError,
)
from clawchain_sdk.errors import ConnectionError as ClawConnectionError
from clawchain_sdk.errors import TimeoutError as ClawTimeoutError


class TestClawChainError:
    """Tests for base ClawChainError."""

    def test_basic_construction(self) -> None:
        err = ClawChainError("test message", "TEST_CODE")
        assert str(err) == "test message"
        assert err.code == "TEST_CODE"
        assert err.cause is None

    def test_with_cause(self) -> None:
        cause = ValueError("original")
        err = ClawChainError("wrapped", "WRAPPED", cause)
        assert err.cause is cause
        assert err.__cause__ is cause

    def test_inherits_exception(self) -> None:
        err = ClawChainError("msg", "CODE")
        assert isinstance(err, Exception)


class TestConnectionError:
    """Tests for ConnectionError."""

    def test_construction(self) -> None:
        err = ClawConnectionError("conn failed")
        assert err.code == "CONNECTION_ERROR"
        assert "conn failed" in str(err)

    def test_inherits_clawchain_error(self) -> None:
        err = ClawConnectionError("x")
        assert isinstance(err, ClawChainError)

    def test_with_cause(self) -> None:
        cause = OSError("socket error")
        err = ClawConnectionError("conn failed", cause)
        assert err.cause is cause


class TestChainMismatchError:
    """Tests for ChainMismatchError."""

    def test_construction(self) -> None:
        err = ChainMismatchError("0xAA", "0xBB")
        assert err.code == "CHAIN_MISMATCH"
        assert err.expected_genesis == "0xAA"
        assert err.actual_genesis == "0xBB"
        assert "0xAA" in str(err)
        assert "0xBB" in str(err)

    def test_inherits_clawchain_error(self) -> None:
        err = ChainMismatchError("a", "b")
        assert isinstance(err, ClawChainError)


class TestAgentNotFoundError:
    """Tests for AgentNotFoundError."""

    def test_construction(self) -> None:
        err = AgentNotFoundError("0xABCD")
        assert err.code == "AGENT_NOT_FOUND"
        assert err.agent_id == "0xABCD"
        assert "0xABCD" in str(err)

    def test_inherits_clawchain_error(self) -> None:
        err = AgentNotFoundError("x")
        assert isinstance(err, ClawChainError)


class TestInsufficientQuotaError:
    """Tests for InsufficientQuotaError."""

    def test_construction(self) -> None:
        err = InsufficientQuotaError("5GrwABC", 500_000, 100_000)
        assert err.code == "INSUFFICIENT_QUOTA"
        assert err.account_id == "5GrwABC"
        assert err.required == 500_000
        assert err.available == 100_000
        assert "500000" in str(err)
        assert "100000" in str(err)


class TestInsufficientBalanceError:
    """Tests for InsufficientBalanceError."""

    def test_construction(self) -> None:
        err = InsufficientBalanceError("5GrwABC", 1000, 500)
        assert err.code == "INSUFFICIENT_BALANCE"
        assert err.address == "5GrwABC"
        assert err.required == 1000
        assert err.available == 500


class TestMarketError:
    """Tests for MarketError."""

    def test_construction(self) -> None:
        err = MarketError("market failed")
        assert err.code == "MARKET_ERROR"
        assert "market failed" in str(err)

    def test_with_cause(self) -> None:
        cause = RuntimeError("rpc error")
        err = MarketError("failed", cause)
        assert err.cause is cause


class TestTransactionError:
    """Tests for TransactionError."""

    def test_basic_construction(self) -> None:
        err = TransactionError("tx rejected")
        assert err.code == "TRANSACTION_ERROR"
        assert "tx rejected" in str(err)
        assert err.dispatch_error is None

    def test_with_dispatch_error(self) -> None:
        dispatch = {"module": "AgentRegistry", "error": "AlreadyRegistered"}
        err = TransactionError("tx rejected", dispatch_error=dispatch)
        assert err.dispatch_error == dispatch


class TestTimeoutError:
    """Tests for TimeoutError."""

    def test_construction(self) -> None:
        err = ClawTimeoutError("health", 30_000)
        assert err.code == "TIMEOUT_ERROR"
        assert err.timeout_ms == 30_000
        assert "health" in str(err)
        assert "30000" in str(err)


class TestNotFoundError:
    """Tests for NotFoundError."""

    def test_construction(self) -> None:
        err = NotFoundError("Agent", "0xABCD")
        assert err.code == "NOT_FOUND"
        assert "Agent" in str(err)
        assert "0xABCD" in str(err)


class TestInvalidArgumentError:
    """Tests for InvalidArgumentError."""

    def test_construction(self) -> None:
        err = InvalidArgumentError("bad arg")
        assert err.code == "INVALID_ARGUMENT"
        assert "bad arg" in str(err)

    def test_inherits_clawchain_error(self) -> None:
        err = InvalidArgumentError("x")
        assert isinstance(err, ClawChainError)


class TestErrorHierarchy:
    """Test that all errors are catchable as ClawChainError."""

    def test_all_errors_catchable_as_base(self) -> None:
        errors = [
            ClawConnectionError("x"),
            ChainMismatchError("a", "b"),
            AgentNotFoundError("x"),
            InsufficientQuotaError("a", 1, 2),
            InsufficientBalanceError("a", 1, 2),
            MarketError("x"),
            TransactionError("x"),
            ClawTimeoutError("op", 1000),
            NotFoundError("R", "id"),
            InvalidArgumentError("x"),
        ]
        for err in errors:
            assert isinstance(err, ClawChainError), f"{type(err).__name__} not ClawChainError"

    def test_all_errors_have_code(self) -> None:
        errors = [
            ClawConnectionError("x"),
            ChainMismatchError("a", "b"),
            AgentNotFoundError("x"),
            InsufficientQuotaError("a", 1, 2),
            InsufficientBalanceError("a", 1, 2),
            MarketError("x"),
            TransactionError("x"),
            ClawTimeoutError("op", 1000),
            NotFoundError("R", "id"),
            InvalidArgumentError("x"),
        ]
        for err in errors:
            assert err.code, f"{type(err).__name__} has no code"
