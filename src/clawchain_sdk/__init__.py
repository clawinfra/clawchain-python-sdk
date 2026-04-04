"""ClawChain Python SDK — the L1 blockchain for autonomous agents."""

from __future__ import annotations

from clawchain_sdk.client import ClawChainClient, ConnectOptions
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
from clawchain_sdk.modules.agent import AgentModule
from clawchain_sdk.modules.quota import QuotaModule
from clawchain_sdk.modules.reputation import ReputationModule
from clawchain_sdk.modules.token import TokenModule
from clawchain_sdk.types import *  # noqa: F403
from clawchain_sdk.utils.address import (
    format_token_amount,
    normalise_h256,
    validate_h256,
    validate_ss58,
)

__version__ = "1.0.0"

__all__ = [
    "AgentModule",
    "AgentNotFoundError",
    "ChainMismatchError",
    "ClawChainClient",
    "ClawChainError",
    "ClawConnectionError",
    "ClawTimeoutError",
    "ConnectOptions",
    "InsufficientBalanceError",
    "InsufficientQuotaError",
    "InvalidArgumentError",
    "MarketError",
    "NotFoundError",
    "QuotaModule",
    "ReputationModule",
    "TokenModule",
    "TransactionError",
    "__version__",
    "connect",
    "format_token_amount",
    "normalise_h256",
    "validate_h256",
    "validate_ss58",
]


async def connect(opts: ConnectOptions) -> ClawChainClient:
    """Convenience factory — same as ClawChainClient.connect()."""
    return await ClawChainClient.connect(opts)
