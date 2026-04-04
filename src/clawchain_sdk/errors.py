"""ClawChain SDK error hierarchy."""

from __future__ import annotations


class ClawChainError(Exception):
    """Base error class for all ClawChain SDK errors."""

    def __init__(self, message: str, code: str, cause: Exception | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.cause = cause
        if cause is not None:
            self.__cause__ = cause


class ConnectionError(ClawChainError):
    """WebSocket connection failure or timeout."""

    def __init__(self, message: str, cause: Exception | None = None) -> None:
        super().__init__(message, "CONNECTION_ERROR", cause)


class ChainMismatchError(ClawChainError):
    """Connected to wrong network (genesis hash mismatch)."""

    def __init__(self, expected_genesis: str, actual_genesis: str) -> None:
        super().__init__(
            f"Chain genesis mismatch: expected {expected_genesis}, got {actual_genesis}",
            "CHAIN_MISMATCH",
        )
        self.expected_genesis = expected_genesis
        self.actual_genesis = actual_genesis


class AgentNotFoundError(ClawChainError):
    """Requested agent does not exist on-chain."""

    def __init__(self, agent_id: str) -> None:
        super().__init__(f"Agent not found: {agent_id}", "AGENT_NOT_FOUND")
        self.agent_id = agent_id


class InsufficientQuotaError(ClawChainError):
    """Account has insufficient gas quota."""

    def __init__(self, account_id: str, required: int, available: int) -> None:
        super().__init__(
            f"Insufficient gas quota for {account_id}: required {required}, available {available}",
            "INSUFFICIENT_QUOTA",
        )
        self.account_id = account_id
        self.required = required
        self.available = available


class InsufficientBalanceError(ClawChainError):
    """Account has insufficient CLW token balance."""

    def __init__(self, address: str, required: int, available: int) -> None:
        super().__init__(
            f"Insufficient balance for {address}: required {required}, available {available}",
            "INSUFFICIENT_BALANCE",
        )
        self.address = address
        self.required = required
        self.available = available


class MarketError(ClawChainError):
    """Task market operation failed."""

    def __init__(self, message: str, cause: Exception | None = None) -> None:
        super().__init__(message, "MARKET_ERROR", cause)


class TransactionError(ClawChainError):
    """On-chain transaction was rejected."""

    def __init__(
        self,
        message: str,
        dispatch_error: object = None,
        cause: Exception | None = None,
    ) -> None:
        super().__init__(message, "TRANSACTION_ERROR", cause)
        self.dispatch_error = dispatch_error


class TimeoutError(ClawChainError):
    """RPC call or subscription timed out."""

    def __init__(self, operation: str, timeout_ms: int) -> None:
        super().__init__(
            f"Operation '{operation}' timed out after {timeout_ms}ms",
            "TIMEOUT_ERROR",
        )
        self.timeout_ms = timeout_ms


class NotFoundError(ClawChainError):
    """Requested resource was not found (generic)."""

    def __init__(self, resource: str, id: str) -> None:
        super().__init__(f"{resource} not found: {id}", "NOT_FOUND")


class InvalidArgumentError(ClawChainError):
    """Invalid argument provided to an SDK method."""

    def __init__(self, message: str) -> None:
        super().__init__(message, "INVALID_ARGUMENT")
