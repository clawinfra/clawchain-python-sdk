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
from clawchain_sdk.utils.address import (
    format_token_amount,
    normalise_h256,
    validate_h256,
    validate_ss58,
)
from clawchain_sdk.types import *  # noqa: F401,F403

__version__ = "1.0.0"

__all__ = [
    "ClawChainClient",
    "ConnectOptions",
    "AgentModule",
    "ReputationModule",
    "QuotaModule",
    "TokenModule",
    "ClawChainError",
    "ClawConnectionError",
    "ChainMismatchError",
    "AgentNotFoundError",
    "InsufficientQuotaError",
    "InsufficientBalanceError",
    "MarketError",
    "TransactionError",
    "ClawTimeoutError",
    "NotFoundError",
    "InvalidArgumentError",
    "format_token_amount",
    "normalise_h256",
    "validate_ss58",
    "validate_h256",
    "connect",
    "__version__",
]


async def connect(opts: ConnectOptions) -> ClawChainClient:
    """Convenience factory — same as ClawChainClient.connect()."""
    return await ClawChainClient.connect(opts)
