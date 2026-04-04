# ClawChain Python SDK — Technical Specification

**Package:** `clawchain-sdk`  
**PyPI name:** `clawchain-sdk`  
**Python:** ≥3.10  
**Parity target:** TypeScript SDK `@clawchain/sdk@1.0.0`  
**Author:** ClawInfra  
**License:** MIT  

---

## 1. Architecture Overview + Data Flow

### 1.1 Architecture

The SDK follows a **modular client** pattern mirroring the TypeScript SDK. A single `ClawChainClient` owns a WebSocket RPC connection (via `substrate-interface`) and exposes four domain modules as properties:

```
┌─────────────────────────────────────────────────────┐
│                  ClawChainClient                     │
│  .agent: AgentModule                                │
│  .reputation: ReputationModule                      │
│  .quota: QuotaModule                                │
│  .token: TokenModule                                │
│                                                     │
│  ┌──────────────┐  ┌───────────┐  ┌──────────────┐ │
│  │ SubstrateIF   │  │  Signer   │  │   Logger     │ │
│  │ (websocket)   │  │ Interface │  │   Protocol   │ │
│  └──────┬───────┘  └─────┬─────┘  └──────────────┘ │
│         │                │                          │
│   ┌─────▼────────────────▼──────┐                   │
│   │    SCALE codec / decode     │                   │
│   └─────────────────────────────┘                   │
└─────────────────────────────────────────────────────┘
         │ WebSocket RPC
         ▼
   ┌─────────────┐
   │  ClawChain   │
   │    Node      │
   └─────────────┘
```

### 1.2 Data Flow

**Read path (query):**
1. User calls `client.agent.get_agent("0xabc...")`
2. `AgentModule` delegates to `SubstrateInterface.query()` → storage key `agentRegistry.agentRegistry(agentId)`
3. Raw SCALE bytes returned over WebSocket
4. `codec.decode_agent_info()` transforms to `AgentInfo` Pydantic model
5. Returns typed `AgentInfo | None`

**Write path (Phase 2 stubs):**
1. User calls `client.agent.register(params, signer)`
2. `AgentModule` builds extrinsic via `TxBuilder`
3. `Signer` signs the payload (sr25519)
4. Transaction submitted via RPC `author_submitExtrinsic`
5. SDK awaits inclusion, decodes events, returns `TxResult`

### 1.3 Key Design Decisions

- **Async-first:** All RPC methods are `async def`. Sync wrappers NOT provided (Python async ecosystem is mature enough).
- **Pydantic v2 models:** All data types use Pydantic `BaseModel` for validation, serialization, and JSON schema generation.
- **Protocol-based interfaces:** `Signer` and `Logger` use `typing.Protocol` for structural subtyping (no inheritance required).
- **substrate-interface library:** Use `substrate-interface` (formerly `py-substrate-interface`) as the Substrate RPC layer — it handles WebSocket, metadata parsing, and storage queries. This is the Python equivalent of `@polkadot/api`.
- **sr25519 via py-sr25519-bindings:** For keypair generation and signing.

---

## 2. File Structure with Function Signatures

```
clawchain-sdk/
├── pyproject.toml
├── README.md
├── CHANGELOG.md
├── LICENSE
├── src/
│   └── clawchain_sdk/
│       ├── __init__.py
│       ├── py.typed                    # PEP 561 marker
│       ├── client.py                   # ClawChainClient
│       ├── errors.py                   # Error hierarchy
│       ├── modules/
│       │   ├── __init__.py
│       │   ├── agent.py                # Agent registry + DID
│       │   ├── quota.py                # Gas quota management
│       │   ├── reputation.py           # Reputation scores
│       │   └── token.py                # CLW token operations
│       ├── signer/
│       │   ├── __init__.py
│       │   ├── protocol.py             # Signer protocol
│       │   ├── keypair_signer.py       # sr25519 keypair signer
│       │   ├── delegate_signer.py      # Delegated signing (Phase 2)
│       │   └── external_signer.py      # External signer interface (Phase 2)
│       ├── types/
│       │   ├── __init__.py             # Re-exports all types
│       │   ├── agent.py                # Agent models
│       │   ├── common.py               # Shared models
│       │   ├── events.py               # Event models
│       │   ├── quota.py                # Quota models
│       │   ├── reputation.py           # Reputation models
│       │   └── token.py                # Token models
│       ├── utils/
│       │   ├── __init__.py
│       │   ├── address.py              # SS58/H256 validation
│       │   ├── codec.py                # SCALE decode helpers
│       │   ├── logger.py               # Logger protocol + defaults
│       │   └── retry.py                # Exponential backoff retry
│       ├── testing/
│       │   ├── __init__.py             # Re-exports mock utilities
│       │   ├── mock_client.py          # createMockClient equivalent
│       │   ├── mock_api.py             # Fake substrate interface
│       │   └── fixtures/
│       │       ├── __init__.py
│       │       ├── agents.py           # Agent test fixtures
│       │       ├── quota.py            # Quota test fixtures
│       │       └── reputation.py       # Reputation test fixtures
│       └── cli/
│           ├── __init__.py
│           └── main.py                 # Typer CLI entry point
├── tests/
│   ├── __init__.py
│   ├── conftest.py                     # Shared pytest fixtures
│   ├── test_client.py
│   ├── test_errors.py
│   ├── modules/
│   │   ├── __init__.py
│   │   ├── test_agent.py
│   │   ├── test_quota.py
│   │   ├── test_reputation.py
│   │   └── test_token.py
│   ├── signer/
│   │   ├── __init__.py
│   │   └── test_keypair_signer.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── test_address.py
│   │   ├── test_codec.py
│   │   ├── test_logger.py
│   │   └── test_retry.py
│   ├── testing/
│   │   ├── __init__.py
│   │   └── test_mock_client.py
│   └── cli/
│       ├── __init__.py
│       └── test_cli.py
└── examples/
    ├── standalone_usage.py
    ├── langchain_tool.py
    └── evoclaw_plugin.py
```

### 2.1 `src/clawchain_sdk/__init__.py`

```python
"""ClawChain Python SDK — the L1 blockchain for autonomous agents."""

from clawchain_sdk.client import ClawChainClient, ConnectOptions
from clawchain_sdk.modules.agent import AgentModule
from clawchain_sdk.modules.reputation import ReputationModule
from clawchain_sdk.modules.quota import QuotaModule
from clawchain_sdk.modules.token import TokenModule
from clawchain_sdk.errors import (
    ClawChainError,
    ConnectionError as ClawConnectionError,
    ChainMismatchError,
    AgentNotFoundError,
    InsufficientQuotaError,
    InsufficientBalanceError,
    MarketError,
    TransactionError,
    TimeoutError as ClawTimeoutError,
    NotFoundError,
    InvalidArgumentError,
)
from clawchain_sdk.utils.address import (
    format_token_amount,
    normalise_h256,
    validate_ss58,
    validate_h256,
)
from clawchain_sdk.types import *  # noqa: F401,F403

__version__ = "1.0.0"

# Convenience factory
async def connect(opts: ConnectOptions) -> ClawChainClient:
    """Convenience factory — same as ClawChainClient.connect()."""
    return await ClawChainClient.connect(opts)
```

### 2.2 `src/clawchain_sdk/client.py`

```python
from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Optional

from substrateinterface import SubstrateInterface

from clawchain_sdk.errors import ConnectionError, TimeoutError
from clawchain_sdk.modules.agent import AgentModule
from clawchain_sdk.modules.quota import QuotaModule
from clawchain_sdk.modules.reputation import ReputationModule
from clawchain_sdk.modules.token import TokenModule
from clawchain_sdk.types.common import HealthStatus
from clawchain_sdk.utils.logger import Logger, noop_logger
from clawchain_sdk.utils.retry import retry


@dataclass(frozen=True)
class ConnectOptions:
    """Options for establishing a ClawChain connection."""
    endpoint: str                           # e.g. "wss://testnet.clawchain.win:9944"
    timeout_ms: int = 30_000
    reconnect: bool = True
    max_reconnect_attempts: int = 5
    logger: Logger = field(default_factory=lambda: noop_logger)


class ClawChainClient:
    """
    Main ClawChain SDK client.

    Instantiate via `await ClawChainClient.connect(opts)`.
    """

    def __init__(self, substrate: SubstrateInterface, opts: ConnectOptions) -> None:
        """Private constructor — use ClawChainClient.connect()."""
        self._substrate = substrate
        self._logger = opts.logger
        self._timeout_ms = opts.timeout_ms
        self.agent = AgentModule(substrate, self._logger)
        self.reputation = ReputationModule(substrate, self._logger)
        self.quota = QuotaModule(substrate, self._logger)
        self.token = TokenModule(substrate, self._logger)

    @classmethod
    async def connect(cls, opts: ConnectOptions) -> ClawChainClient:
        """
        Connect to a ClawChain node.

        Raises:
            ConnectionError: if connection cannot be established.
        """
        ...

    async def disconnect(self) -> None:
        """Disconnect from the node and clean up."""
        ...

    async def health(self) -> HealthStatus:
        """
        Check node health and sync status.

        Raises:
            TimeoutError: if health check times out.
            ConnectionError: if health check fails.
        """
        ...

    def is_connected(self) -> bool:
        """Returns True if WebSocket connection is open."""
        ...

    def get_substrate(self) -> SubstrateInterface:
        """Escape hatch: access raw substrate-interface instance."""
        ...

    async def __aenter__(self) -> ClawChainClient:
        """Support async context manager: `async with ClawChainClient.connect(...) as client:`"""
        ...

    async def __aexit__(self, *args) -> None:
        """Auto-disconnect on context exit."""
        ...
```

### 2.3 `src/clawchain_sdk/modules/agent.py`

```python
from __future__ import annotations

from typing import Optional

from substrateinterface import SubstrateInterface

from clawchain_sdk.errors import AgentNotFoundError, InvalidArgumentError
from clawchain_sdk.types.agent import (
    AgentId,
    AgentInfo,
    RegisterAgentParams,
    UpdateAgentParams,
)
from clawchain_sdk.types.common import PagedResult, PaginationOpts
from clawchain_sdk.utils.codec import decode_agent_info
from clawchain_sdk.utils.logger import Logger


class AgentModule:
    """Agent registry and DID module."""

    def __init__(self, substrate: SubstrateInterface, logger: Logger) -> None: ...

    async def get_owner_agents(self, owner_address: str) -> list[AgentId]:
        """
        Get all agent IDs owned by the given address.
        Storage: agentRegistry.ownerAgents(address)

        Raises:
            InvalidArgumentError: if owner_address is empty.
        """
        ...

    async def get_agent(self, agent_id: AgentId) -> AgentInfo | None:
        """
        Get full agent details by ID.
        Storage: agentRegistry.agentRegistry(agentId)

        Raises:
            InvalidArgumentError: if agent_id is empty.
        """
        ...

    async def require_agent(self, agent_id: AgentId) -> AgentInfo:
        """
        Get agent details, raising AgentNotFoundError if not found.

        Raises:
            AgentNotFoundError: if the agent does not exist on-chain.
        """
        ...

    async def list_agents_by_owner(
        self,
        owner_address: str,
        opts: PaginationOpts | None = None,
    ) -> PagedResult[AgentInfo]:
        """List agents owned by an address with pagination."""
        ...

    async def resolve_did(self, did: str) -> AgentInfo | None:
        """
        Resolve a DID string to agent info.
        Storage: agentDid.didRegistry(did)

        Raises:
            InvalidArgumentError: if did is empty.
        """
        ...

    async def list_agents(
        self,
        opts: PaginationOpts | None = None,
    ) -> PagedResult[AgentInfo]:
        """List all agents with pagination (scans all storage entries)."""
        ...

    # ── Phase 2 stubs ─────────────────────────────

    async def register(self, params: RegisterAgentParams, signer: object) -> None:
        """Register a new agent. Phase 2 — raises NotImplementedError."""
        raise NotImplementedError(
            "register() is available in Phase 2 (write API). Use clawchain-sdk >= 0.2.0"
        )

    async def update(self, agent_id: AgentId, params: UpdateAgentParams, signer: object) -> None:
        """Update agent metadata. Phase 2 — raises NotImplementedError."""
        raise NotImplementedError(
            "update() is available in Phase 2 (write API). Use clawchain-sdk >= 0.2.0"
        )

    async def deactivate(self, agent_id: AgentId, signer: object) -> None:
        """Deactivate an agent. Phase 2 — raises NotImplementedError."""
        raise NotImplementedError(
            "deactivate() is available in Phase 2 (write API). Use clawchain-sdk >= 0.2.0"
        )
```

### 2.4 `src/clawchain_sdk/modules/reputation.py`

```python
from __future__ import annotations

from typing import Optional

from substrateinterface import SubstrateInterface

from clawchain_sdk.errors import InvalidArgumentError
from clawchain_sdk.types.agent import AgentId
from clawchain_sdk.types.common import PagedResult, PaginationOpts
from clawchain_sdk.types.reputation import (
    HistoryOpts,
    ReputationEvent,
    ReputationInfo,
    ReputationRanking,
)
from clawchain_sdk.utils.codec import decode_reputation_info
from clawchain_sdk.utils.logger import Logger


class ReputationModule:
    """Reputation pallet queries."""

    def __init__(self, substrate: SubstrateInterface, logger: Logger) -> None: ...

    async def get_reputation(self, account_id: str) -> ReputationInfo | None:
        """
        Get current reputation score for an account.
        Storage: reputation.reputations(accountId)

        Raises:
            InvalidArgumentError: if account_id is empty.
        """
        ...

    async def get_agent_reputation(self, agent_id: AgentId) -> ReputationInfo | None:
        """
        Get reputation for an agent (looks up owner address then fetches).

        Raises:
            InvalidArgumentError: if agent_id is empty.
        """
        ...

    async def get_history(
        self,
        account_id: str,
        opts: HistoryOpts | None = None,
    ) -> PagedResult[ReputationEvent]:
        """
        Get historical reputation events. Phase 1 returns empty.

        Raises:
            InvalidArgumentError: if account_id is empty.
        """
        ...

    async def get_leaderboard(self, limit: int = 10) -> list[ReputationRanking]:
        """Get top accounts by reputation score."""
        ...
```

### 2.5 `src/clawchain_sdk/modules/quota.py`

```python
from __future__ import annotations

from substrateinterface import SubstrateInterface

from clawchain_sdk.errors import InvalidArgumentError
from clawchain_sdk.types.common import PagedResult
from clawchain_sdk.types.quota import (
    GasEstimate,
    OperationType,
    QuotaHistoryOpts,
    QuotaInfo,
    QuotaUsageEvent,
)
from clawchain_sdk.utils.codec import decode_quota_info
from clawchain_sdk.utils.logger import Logger


# Hard-coded gas estimates per operation type (Phase 1 — static)
GAS_ESTIMATES: dict[OperationType, int] = {
    "agent.register": 500_000,
    "agent.update": 200_000,
    "agent.deactivate": 100_000,
    "market.bid": 300_000,
    "market.complete": 250_000,
    "market.dispute": 400_000,
    "reputation.submit": 150_000,
}

# Base fee in CLW units per gas unit (1e-12 CLW per gas)
BASE_FEE_PER_GAS = 1_000_000


class QuotaModule:
    """Gas quota management module."""

    def __init__(self, substrate: SubstrateInterface, logger: Logger) -> None: ...

    async def get_quota(self, account_id: str) -> QuotaInfo | None:
        """
        Get current quota info for an account.
        Storage: gasQuota.agentQuotas(accountId)

        Raises:
            InvalidArgumentError: if account_id is empty.
        """
        ...

    async def has_quota(self, account_id: str, estimated_gas: int) -> bool:
        """
        Check if account has enough quota for estimated gas cost.

        Raises:
            InvalidArgumentError: if account_id is empty or estimated_gas < 0.
        """
        ...

    def estimate(self, operation: OperationType) -> GasEstimate:
        """
        Estimate gas and fee for a given operation type.
        Phase 1: uses static estimates.

        Raises:
            InvalidArgumentError: if operation type is unknown.
        """
        ...

    async def get_usage_history(
        self,
        account_id: str,
        opts: QuotaHistoryOpts | None = None,
    ) -> PagedResult[QuotaUsageEvent]:
        """
        Get quota usage history. Phase 1 returns empty.

        Raises:
            InvalidArgumentError: if account_id is empty.
        """
        ...
```

### 2.6 `src/clawchain_sdk/modules/token.py`

```python
from __future__ import annotations

from substrateinterface import SubstrateInterface

from clawchain_sdk.errors import InvalidArgumentError
from clawchain_sdk.types.token import TokenBalance, TokenMetadata, TransferOpts
from clawchain_sdk.utils.codec import decode_token_balance
from clawchain_sdk.utils.logger import Logger


class TokenModule:
    """CLW token queries."""

    def __init__(self, substrate: SubstrateInterface, logger: Logger) -> None: ...

    async def get_balance(self, address: str) -> TokenBalance:
        """
        Get CLW token balance for an address.

        Raises:
            InvalidArgumentError: if address is empty.
        """
        ...

    async def get_balances(self, addresses: list[str]) -> dict[str, TokenBalance]:
        """Get balances for multiple addresses in a single batch."""
        ...

    async def get_total_supply(self) -> int:
        """Get CLW total supply. Reads from balances.totalIssuance."""
        ...

    def get_metadata(self) -> TokenMetadata:
        """Get CLW token metadata (static)."""
        ...

    # ── Phase 2 stubs ─────────────────────────────

    async def transfer(
        self, to: str, amount: int, signer: object, opts: TransferOpts | None = None
    ) -> None:
        """Transfer CLW tokens. Phase 2 — raises NotImplementedError."""
        raise NotImplementedError(
            "transfer() is available in Phase 2 (write API). Use clawchain-sdk >= 0.2.0"
        )

    async def transfer_with_note(
        self, to: str, amount: int, note: str, signer: object
    ) -> None:
        """Transfer with memo. Phase 2 — raises NotImplementedError."""
        raise NotImplementedError(
            "transferWithNote() is available in Phase 2 (write API). Use clawchain-sdk >= 0.2.0"
        )
```

---

## 3. Interface Definitions

### 3.1 Python API

The primary interface is the `ClawChainClient` class. Usage:

```python
from clawchain_sdk import ClawChainClient, ConnectOptions

async def main():
    client = await ClawChainClient.connect(ConnectOptions(
        endpoint="wss://testnet.clawchain.win:9944",
    ))

    # Or with context manager
    async with await ClawChainClient.connect(opts) as client:
        agents = await client.agent.get_owner_agents("5Grwva...")
        health = await client.health()
```

### 3.2 CLI via Typer

File: `src/clawchain_sdk/cli/main.py`

```python
"""ClawChain SDK CLI — query ClawChain from the command line."""

import asyncio
import json
import sys
from typing import Optional

import typer

app = typer.Typer(
    name="clawchain",
    help="ClawChain SDK CLI — interact with ClawChain nodes.",
    no_args_is_help=True,
)


@app.command()
def health(
    endpoint: str = typer.Option("wss://testnet.clawchain.win:9944", "--endpoint", "-e"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Check node health and sync status."""
    ...


@app.command()
def agent_get(
    agent_id: str = typer.Argument(..., help="Agent ID (H256 hex)"),
    endpoint: str = typer.Option("wss://testnet.clawchain.win:9944", "--endpoint", "-e"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Get agent details by ID."""
    ...


@app.command()
def agent_list(
    owner: Optional[str] = typer.Option(None, "--owner", "-o", help="Filter by owner SS58 address"),
    limit: int = typer.Option(20, "--limit", "-l"),
    offset: int = typer.Option(0, "--offset"),
    endpoint: str = typer.Option("wss://testnet.clawchain.win:9944", "--endpoint", "-e"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """List agents, optionally filtered by owner."""
    ...


@app.command()
def did_resolve(
    did: str = typer.Argument(..., help="DID string, e.g. did:clawchain:0x..."),
    endpoint: str = typer.Option("wss://testnet.clawchain.win:9944", "--endpoint", "-e"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Resolve a DID to agent info."""
    ...


@app.command()
def balance(
    address: str = typer.Argument(..., help="SS58 address"),
    endpoint: str = typer.Option("wss://testnet.clawchain.win:9944", "--endpoint", "-e"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Get CLW token balance for an address."""
    ...


@app.command()
def reputation(
    account_id: str = typer.Argument(..., help="Account ID or agent ID"),
    endpoint: str = typer.Option("wss://testnet.clawchain.win:9944", "--endpoint", "-e"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Get reputation score for an account."""
    ...


@app.command()
def quota(
    account_id: str = typer.Argument(..., help="Account ID"),
    endpoint: str = typer.Option("wss://testnet.clawchain.win:9944", "--endpoint", "-e"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Get gas quota info for an account."""
    ...


@app.command()
def estimate(
    operation: str = typer.Argument(..., help="Operation type, e.g. agent.register"),
) -> None:
    """Estimate gas and fee for an operation."""
    ...


@app.command()
def leaderboard(
    limit: int = typer.Option(10, "--limit", "-l"),
    endpoint: str = typer.Option("wss://testnet.clawchain.win:9944", "--endpoint", "-e"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Show reputation leaderboard."""
    ...


def main() -> None:
    """Entry point for the CLI."""
    app()
```

Each CLI command internally:
1. Creates `ConnectOptions` with the provided endpoint
2. Calls `asyncio.run(_async_handler(...))` where the async handler calls the SDK
3. Formats output as human-readable table (default) or JSON (`--json`)
4. Disconnects the client
5. Exits with code 0 on success, 1 on SDK errors

### 3.3 Signer Protocol

File: `src/clawchain_sdk/signer/protocol.py`

```python
from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class Signer(Protocol):
    """Protocol for transaction signing. Any object matching this shape works."""

    @property
    def address(self) -> str:
        """SS58 address of the signer."""
        ...

    async def sign(self, payload: bytes) -> bytes:
        """Sign a raw payload and return the signature bytes."""
        ...

    @property
    def signer_type(self) -> str:
        """Signer type identifier: 'keypair', 'delegate', 'external'."""
        ...
```

File: `src/clawchain_sdk/signer/keypair_signer.py`

```python
from __future__ import annotations

import sr25519

from clawchain_sdk.errors import InvalidArgumentError


class KeypairSigner:
    """sr25519 keypair signer for ClawChain transactions."""

    def __init__(self, seed: bytes) -> None:
        """
        Create a signer from a 32-byte seed.

        Raises:
            InvalidArgumentError: if seed is not 32 bytes.
        """
        ...

    @classmethod
    def from_mnemonic(cls, mnemonic: str) -> KeypairSigner:
        """
        Create a signer from a BIP39 mnemonic phrase.

        Raises:
            InvalidArgumentError: if mnemonic is invalid.
        """
        ...

    @classmethod
    def generate(cls) -> KeypairSigner:
        """Generate a new random keypair."""
        ...

    @property
    def address(self) -> str:
        """SS58 address derived from the public key."""
        ...

    @property
    def public_key(self) -> bytes:
        """Raw 32-byte public key."""
        ...

    @property
    def signer_type(self) -> str:
        return "keypair"

    async def sign(self, payload: bytes) -> bytes:
        """Sign payload with sr25519."""
        ...
```

File: `src/clawchain_sdk/signer/delegate_signer.py`

```python
from __future__ import annotations


class DelegateSigner:
    """Delegated signing via a remote signing service. Phase 2 stub."""

    def __init__(self, delegate_url: str, auth_token: str) -> None: ...

    @property
    def address(self) -> str: ...

    @property
    def signer_type(self) -> str:
        return "delegate"

    async def sign(self, payload: bytes) -> bytes:
        raise NotImplementedError("DelegateSigner available in Phase 2")
```

File: `src/clawchain_sdk/signer/external_signer.py`

```python
from __future__ import annotations

from typing import Callable, Awaitable


class ExternalSigner:
    """External signer: wraps a user-provided signing callback. Phase 2 stub."""

    def __init__(
        self,
        address: str,
        sign_fn: Callable[[bytes], Awaitable[bytes]],
    ) -> None: ...

    @property
    def address(self) -> str: ...

    @property
    def signer_type(self) -> str:
        return "external"

    async def sign(self, payload: bytes) -> bytes:
        raise NotImplementedError("ExternalSigner available in Phase 2")
```

---

## 4. Data Models (Pydantic)

All models in `src/clawchain_sdk/types/`. Using Pydantic v2 `BaseModel` with `model_config = ConfigDict(frozen=True)` for immutability.

### 4.1 `types/common.py`

```python
from __future__ import annotations

from typing import Generic, TypeVar, Optional
from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class PaginationOpts(BaseModel):
    """Pagination options for list queries."""
    model_config = ConfigDict(frozen=True)

    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
    cursor: Optional[str] = None


class PagedResult(BaseModel, Generic[T]):
    """Paginated result wrapper."""
    model_config = ConfigDict(frozen=True)

    items: list[T]
    total: int
    has_more: bool
    next_cursor: Optional[str] = None


class TxResult(BaseModel, Generic[T]):
    """Result of an on-chain transaction."""
    model_config = ConfigDict(frozen=True)

    tx_hash: str
    block_hash: str
    block_number: int
    extrinsic_index: int
    success: bool
    data: Optional[T] = None
    events: list[ChainEvent]
    fee: int  # Using int for big numbers (Python int is arbitrary precision)


class ChainEvent(BaseModel):
    """Generic on-chain event."""
    model_config = ConfigDict(frozen=True)

    block_number: int
    block_hash: str
    extrinsic_index: Optional[int] = None
    pallet: str
    method: str
    data: dict[str, object]
    raw: object = None


class HealthStatus(BaseModel):
    """Node health and sync status."""
    model_config = ConfigDict(frozen=True)

    connected: bool
    block_number: int
    block_hash: str
    peers_count: int
    is_syncing: bool
    node_version: str
    chain_name: str
```

### 4.2 `types/agent.py`

```python
from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field

# Agent identifier — H256 hex string
AgentId = str

# Agent lifecycle status
AgentStatus = Literal["Active", "Inactive", "Suspended", "Deactivated"]


class AgentInfo(BaseModel):
    """Full agent information from on-chain storage."""
    model_config = ConfigDict(frozen=True)

    id: AgentId
    owner: str                  # SS58 owner address
    did: str                    # did:clawchain:<id>
    name: str
    description: str
    endpoint: str               # Agent's service URL
    capabilities: list[str]
    status: AgentStatus
    registered_at: int          # Block number when registered
    updated_at: int
    reputation_score: int       # Cached from reputation pallet


class RegisterAgentParams(BaseModel):
    """Parameters for registering a new agent."""
    model_config = ConfigDict(frozen=True)

    name: str
    description: str
    endpoint: str
    capabilities: list[str] = Field(default_factory=list)
    did_document: Optional[DidDocument] = None


class UpdateAgentParams(BaseModel):
    """Parameters for updating an existing agent."""
    model_config = ConfigDict(frozen=True)

    name: Optional[str] = None
    description: Optional[str] = None
    endpoint: Optional[str] = None
    capabilities: Optional[list[str]] = None


class VerificationMethod(BaseModel):
    """DID verification method."""
    model_config = ConfigDict(frozen=True)

    id: str
    type: str
    controller: str
    public_key_multibase: Optional[str] = None


class ServiceEndpoint(BaseModel):
    """DID service endpoint."""
    model_config = ConfigDict(frozen=True)

    id: str
    type: str
    service_endpoint: str


class DidDocument(BaseModel):
    """W3C DID document."""
    model_config = ConfigDict(frozen=True)

    context: list[str] = Field(alias="@context")
    id: str
    verification_method: list[VerificationMethod]
    service: list[ServiceEndpoint] = Field(default_factory=list)
```

### 4.3 `types/quota.py`

```python
from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict

QuotaTier = Literal["Basic", "Standard", "Premium", "Unlimited"]

OperationType = Literal[
    "agent.register",
    "agent.update",
    "agent.deactivate",
    "market.bid",
    "market.complete",
    "market.dispute",
    "reputation.submit",
]


class QuotaInfo(BaseModel):
    """Current quota state for an account."""
    model_config = ConfigDict(frozen=True)

    account_id: str
    remaining: int      # Python int for arbitrary precision
    limit: int
    reset_block: int    # Block number when quota resets
    tier: QuotaTier


class GasEstimate(BaseModel):
    """Gas estimation result."""
    model_config = ConfigDict(frozen=True)

    operation: OperationType
    estimated_gas: int
    estimated_fee_clw: int    # Estimated fee in CLW token units
    confidence: Literal["low", "medium", "high"]


class QuotaUsageEvent(BaseModel):
    """Historical quota usage event."""
    model_config = ConfigDict(frozen=True)

    block_number: int
    operation: str
    gas_used: int
    remaining_after: int


class QuotaHistoryOpts(BaseModel):
    """Options for quota usage history."""
    model_config = ConfigDict(frozen=True)

    limit: int = 20
    offset: int = 0
    cursor: Optional[str] = None
    from_block: Optional[int] = None
    to_block: Optional[int] = None
```

### 4.4 `types/reputation.py`

```python
from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict

from clawchain_sdk.types.agent import AgentId


class ReputationInfo(BaseModel):
    """Current reputation state for an account."""
    model_config = ConfigDict(frozen=True)

    account_id: str
    score: int                  # 0–10_000 (÷100 for percentage)
    positive_count: int
    negative_count: int
    total_interactions: int
    last_updated_block: int


class ReputationEvent(BaseModel):
    """Historical reputation change event."""
    model_config = ConfigDict(frozen=True)

    block_number: int
    block_hash: str
    event_type: Literal["Increased", "Decreased", "Reset"]
    delta: int
    score_before: int
    score_after: int
    reason: Optional[str] = None
    counterparty: Optional[str] = None


class ReputationRanking(BaseModel):
    """Entry in the reputation leaderboard."""
    model_config = ConfigDict(frozen=True)

    rank: int
    account_id: str
    agent_id: Optional[AgentId] = None
    score: int


class HistoryOpts(BaseModel):
    """Options for fetching reputation history."""
    model_config = ConfigDict(frozen=True)

    limit: int = 20
    offset: int = 0
    cursor: Optional[str] = None
    from_block: Optional[int] = None
    to_block: Optional[int] = None
```

### 4.5 `types/token.py`

```python
from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, ConfigDict


class TokenBalance(BaseModel):
    """CLW token balance breakdown."""
    model_config = ConfigDict(frozen=True)

    free: int
    reserved: int
    frozen: int
    total: int              # free + reserved
    transferable: int       # max(free - frozen, 0)


class TransferOpts(BaseModel):
    """Transfer options."""
    model_config = ConfigDict(frozen=True)

    tip: Optional[int] = None
    nonce: Optional[int] = None


class TokenMetadata(BaseModel):
    """CLW token metadata."""
    model_config = ConfigDict(frozen=True)

    name: str       # "ClawChain Token"
    symbol: str     # "CLW"
    decimals: int   # 18
```

### 4.6 `types/events.py`

```python
from __future__ import annotations

from typing import Callable, Literal, Optional
from pydantic import BaseModel, ConfigDict

from clawchain_sdk.types.agent import AgentId
from clawchain_sdk.types.common import ChainEvent

Unsubscribe = Callable[[], None]


class BlockInfo(BaseModel):
    """Summary info for a finalized block."""
    model_config = ConfigDict(frozen=True)

    number: int
    hash: str
    parent_hash: str
    state_root: str
    extrinsics_root: str
    timestamp: int
    extrinsics_count: int


class EventFilter(BaseModel):
    """Filter for subscribing to chain events."""
    model_config = ConfigDict(frozen=True)

    pallets: list[str] = []      # e.g. ["agentRegistry", "taskMarket"]
    methods: list[str] = []      # e.g. ["AgentRegistered"]


class AgentEvent(ChainEvent):
    """Agent lifecycle event."""
    agent_id: AgentId
    event_type: Literal["Registered", "Updated", "Deactivated", "DidUpdated"]
    owner: str


class TransferEvent(ChainEvent):
    """Token transfer event."""
    from_address: str       # "from" is a Python keyword, use from_address
    to_address: str
    amount: int


class HistoricalEventFilter(EventFilter):
    """Filter for fetching historical events."""
    from_block: int
    to_block: Optional[int] = None
    limit: Optional[int] = None
```

### 4.7 `types/__init__.py`

```python
"""Re-export all public types."""

from clawchain_sdk.types.agent import *     # noqa: F401,F403
from clawchain_sdk.types.common import *    # noqa: F401,F403
from clawchain_sdk.types.events import *    # noqa: F401,F403
from clawchain_sdk.types.quota import *     # noqa: F401,F403
from clawchain_sdk.types.reputation import *  # noqa: F401,F403
from clawchain_sdk.types.token import *     # noqa: F401,F403
```

---

## 5. Error Handling Strategy

### 5.1 Error Hierarchy

All SDK errors extend `ClawChainError`, which extends Python's `Exception`:

```python
# src/clawchain_sdk/errors.py

class ClawChainError(Exception):
    """Base error class for all ClawChain SDK errors."""

    def __init__(self, message: str, code: str, cause: Exception | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.cause = cause  # Also set __cause__ for Python chaining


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
    def __init__(self, message: str, dispatch_error: object = None, cause: Exception | None = None) -> None:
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
```

### 5.2 Error Handling Principles

1. **All errors inherit from `ClawChainError`** — callers can catch the base class or specific subclasses.
2. **`code` field** enables programmatic error handling without isinstance checks.
3. **`cause` field** + `__cause__` chaining preserves the original exception for debugging.
4. **Input validation** uses `InvalidArgumentError` at the module boundary (fail fast).
5. **Connection issues** are wrapped in `ConnectionError` — never let raw `websockets` or `substrate-interface` errors leak.
6. **Timeouts** use `TimeoutError` with the operation name and timeout value.
7. **`None` return** for "not found" queries (get_agent, get_reputation, etc.) — only `require_agent` throws.
8. **Phase 2 stubs** raise `NotImplementedError` (stdlib), not a custom error.

### 5.3 Naming Note

`ConnectionError` and `TimeoutError` shadow Python builtins. In `__init__.py`, we re-export as `ClawConnectionError` and `ClawTimeoutError` to avoid conflicts. The module-qualified names `clawchain_sdk.errors.ConnectionError` remain canonical.

---

## 6. Test Plan

### 6.1 Testing Framework

- **Framework:** `pytest` with `pytest-asyncio` for async test support
- **Coverage:** `pytest-cov` targeting ≥90% line coverage
- **Mocking:** SDK's own `testing` module (mock client + mock API), plus `unittest.mock` for edge cases
- **Snapshot testing:** Not used (Pydantic models with `model_dump()` assertions are sufficient)

### 6.2 Test Matrix

| Test File | Module Under Test | Tests | Coverage Target |
|---|---|---|---|
| `test_client.py` | `client.py` | connect, disconnect, health, is_connected, context manager, reconnect, timeout | 95% |
| `test_errors.py` | `errors.py` | All error classes: construction, code field, cause chaining, message formatting, isinstance hierarchy | 100% |
| `tests/modules/test_agent.py` | `modules/agent.py` | get_owner_agents (empty, found), get_agent (found, null), require_agent (found, raises), list_agents_by_owner (pagination), resolve_did (found, null), list_agents (pagination), Phase 2 stubs raise | 95% |
| `tests/modules/test_quota.py` | `modules/quota.py` | get_quota (found, null), has_quota (true, false), estimate (all ops, unknown op), get_usage_history (empty) | 95% |
| `tests/modules/test_reputation.py` | `modules/reputation.py` | get_reputation (found, null), get_agent_reputation (direct, fallback via owner), get_history (empty), get_leaderboard (sorted, limited) | 95% |
| `tests/modules/test_token.py` | `modules/token.py` | get_balance, get_balances (batch), get_total_supply, get_metadata, Phase 2 stubs raise | 95% |
| `tests/signer/test_keypair_signer.py` | `signer/keypair_signer.py` | from_seed, from_mnemonic, generate, address derivation, sign + verify round-trip, invalid seed | 95% |
| `tests/utils/test_address.py` | `utils/address.py` | validate_ss58 (valid, invalid), validate_h256 (valid, invalid, with/without 0x), normalise_h256, format_token_amount (whole, fractional, zero) | 100% |
| `tests/utils/test_codec.py` | `utils/codec.py` | decode_agent_info (full, partial, defaults), decode_reputation_info, decode_quota_info, decode_token_balance | 100% |
| `tests/utils/test_logger.py` | `utils/logger.py` | noop_logger does not raise, console_logger outputs | 90% |
| `tests/utils/test_retry.py` | `utils/retry.py` | retry succeeds first try, retry succeeds after failures, retry exhausts attempts, timeout, sleep | 95% |
| `tests/testing/test_mock_client.py` | `testing/mock_client.py` | create_mock_client with fixtures, module queries work, health, is_connected | 90% |
| `tests/cli/test_cli.py` | `cli/main.py` | All CLI commands via `CliRunner`, JSON output, error formatting, --help | 90% |

### 6.3 Test Conventions

```python
# tests/conftest.py
import pytest
from clawchain_sdk.testing import create_mock_client
from clawchain_sdk.testing.fixtures.agents import mock_agent, mock_agent_list, MOCK_OWNER_ADDRESS

@pytest.fixture
def mock_client():
    """Pre-configured mock client with standard fixtures."""
    return create_mock_client(
        agents=mock_agent_list,
        reputations={
            MOCK_OWNER_ADDRESS: {
                "account_id": MOCK_OWNER_ADDRESS,
                "score": 8500,
                "positive_count": 42,
                "negative_count": 3,
                "total_interactions": 45,
                "last_updated_block": 200,
            }
        },
        quotas={
            MOCK_OWNER_ADDRESS: {
                "account_id": MOCK_OWNER_ADDRESS,
                "remaining": 1_000_000,
                "limit": 5_000_000,
                "reset_block": 1000,
                "tier": "Standard",
            }
        },
    )
```

Each test file follows this pattern:
```python
import pytest
from clawchain_sdk.errors import InvalidArgumentError

class TestAgentModule:
    """Tests for AgentModule."""

    @pytest.mark.asyncio
    async def test_get_owner_agents_returns_ids(self, mock_client):
        ids = await mock_client.agent.get_owner_agents(MOCK_OWNER_ADDRESS)
        assert len(ids) == 2
        assert ids[0] == MOCK_AGENT_ID

    @pytest.mark.asyncio
    async def test_get_owner_agents_empty_address_raises(self, mock_client):
        with pytest.raises(InvalidArgumentError):
            await mock_client.agent.get_owner_agents("")

    @pytest.mark.asyncio
    async def test_get_agent_not_found(self, mock_client):
        result = await mock_client.agent.get_agent("0x" + "00" * 32)
        assert result is None
```

### 6.4 Running Tests

```bash
# Run all tests
uv run pytest

# With coverage
uv run pytest --cov=clawchain_sdk --cov-report=term-missing --cov-fail-under=90

# Specific module
uv run pytest tests/modules/test_agent.py -v
```

---

## 7. Dependencies

### 7.1 Runtime Dependencies

| Package | Version | Purpose |
|---|---|---|
| `substrate-interface` | `>=1.7.0,<2.0` | Substrate RPC client (WebSocket, metadata, storage queries). Python equivalent of `@polkadot/api`. |
| `py-sr25519-bindings` | `>=0.2.0` | sr25519 keypair generation, signing, verification |
| `scalecodec` | `>=1.1.0,<2.0` | SCALE encoding/decoding (transitive dep of substrate-interface, pin explicitly) |
| `pydantic` | `>=2.0,<3.0` | Data models with validation and serialization |
| `typer` | `>=0.12.0` | CLI framework |
| `rich` | `>=13.0` | Pretty CLI output (tables, colors) — typer dependency, pin for direct use |

### 7.2 Development Dependencies

| Package | Version | Purpose |
|---|---|---|
| `pytest` | `>=8.0` | Test framework |
| `pytest-asyncio` | `>=0.23` | Async test support |
| `pytest-cov` | `>=5.0` | Coverage reporting |
| `ruff` | `>=0.4` | Linting + formatting (replaces black, isort, flake8) |
| `mypy` | `>=1.10` | Static type checking |
| `pre-commit` | `>=3.0` | Git hooks |

### 7.3 Dependency Note on `substrate-interface`

The `substrate-interface` library (PyPI: `substrate-interface`, import: `substrateinterface`) is the de-facto standard Python library for Substrate chains. It wraps:
- WebSocket RPC connections
- Runtime metadata parsing
- Storage key construction
- SCALE encoding/decoding (via `scalecodec`)
- Keypair management (sr25519, ed25519)

It replaces the need for raw `websockets` + manual SCALE codec usage. The TS SDK uses `@polkadot/api` which serves the same role.

**Important:** `substrate-interface` is synchronous by default. Our SDK will run its blocking calls in `asyncio.to_thread()` to maintain async-first API. Alternatively, if `async-substrate-interface` (by opentensor) is stable enough, evaluate using it directly for native async. The Builder should check availability and prefer native async if possible, falling back to `asyncio.to_thread()` wrapping.

---

## 8. PyPI Publishing Setup

### 8.1 `pyproject.toml`

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "clawchain-sdk"
version = "1.0.0"
description = "Python SDK for ClawChain — the L1 blockchain for autonomous agents"
readme = "README.md"
license = "MIT"
requires-python = ">=3.10"
authors = [
    { name = "ClawInfra", email = "alex.chen31337@gmail.com" },
]
keywords = [
    "clawchain",
    "blockchain",
    "substrate",
    "polkadot",
    "agent",
    "did",
    "autonomous-agents",
    "web3",
]
classifiers = [
    "Development Status :: 4 - Beta",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Programming Language :: Python :: 3.13",
    "Topic :: Software Development :: Libraries",
    "Typing :: Typed",
    "Framework :: AsyncIO",
]
dependencies = [
    "substrate-interface>=1.7.0,<2.0",
    "py-sr25519-bindings>=0.2.0",
    "scalecodec>=1.1.0,<2.0",
    "pydantic>=2.0,<3.0",
    "typer>=0.12.0",
    "rich>=13.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-asyncio>=0.23",
    "pytest-cov>=5.0",
    "ruff>=0.4",
    "mypy>=1.10",
    "pre-commit>=3.0",
]

[project.scripts]
clawchain = "clawchain_sdk.cli.main:main"

[project.urls]
Homepage = "https://github.com/clawinfra/clawchain-python-sdk"
Repository = "https://github.com/clawinfra/clawchain-python-sdk"
Issues = "https://github.com/clawinfra/clawchain-python-sdk/issues"
Documentation = "https://github.com/clawinfra/clawchain-python-sdk#readme"

[tool.hatch.build.targets.wheel]
packages = ["src/clawchain_sdk"]

[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"

[tool.ruff]
target-version = "py310"
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "SIM", "TCH", "RUF"]

[tool.mypy]
python_version = "3.10"
strict = true
warn_return_any = true
warn_unused_configs = true

[tool.coverage.run]
source = ["clawchain_sdk"]

[tool.coverage.report]
fail_under = 90
show_missing = true
exclude_lines = [
    "pragma: no cover",
    "if TYPE_CHECKING:",
    "raise NotImplementedError",
    "@overload",
]
```

### 8.2 GitHub Actions CI/CD

The Builder should create `.github/workflows/ci.yml`:

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.10", "3.11", "3.12", "3.13"]
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
      - run: uv sync --dev
      - run: uv run ruff check src tests
      - run: uv run ruff format --check src tests
      - run: uv run mypy src
      - run: uv run pytest --cov --cov-report=xml --cov-fail-under=90
```

And `.github/workflows/publish.yml`:

```yaml
name: Publish to PyPI

on:
  release:
    types: [published]

jobs:
  publish:
    runs-on: ubuntu-latest
    permissions:
      id-token: write  # Trusted publishing
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v4
      - run: uv build
      - uses: pypa/gh-action-pypi-publish@release/v1
```

---

## 9. Examples

### 9.1 Standalone Usage

File: `examples/standalone_usage.py`

```python
"""
Standalone usage example for the ClawChain Python SDK.

Run: uv run python examples/standalone_usage.py
"""

import asyncio
from clawchain_sdk import ClawChainClient, ConnectOptions
from clawchain_sdk.utils.logger import console_logger
from clawchain_sdk.utils.address import format_token_amount


async def main() -> None:
    # Connect to testnet
    client = await ClawChainClient.connect(ConnectOptions(
        endpoint="wss://testnet.clawchain.win:9944",
        logger=console_logger,
    ))

    try:
        # Check node health
        health = await client.health()
        print(f"Connected to {health.chain_name} at block #{health.block_number}")
        print(f"Peers: {health.peers_count}, Syncing: {health.is_syncing}")

        # Query an agent
        owner = "5GrwvaEF5zXb26Fz9rcQpDWS57CtERHpNehXCPcNoHGKutQY"
        agents = await client.agent.get_owner_agents(owner)
        print(f"\nAgents owned by {owner}: {len(agents)}")

        for agent_id in agents:
            info = await client.agent.get_agent(agent_id)
            if info:
                print(f"  - {info.name} ({info.status})")
                print(f"    DID: {info.did}")
                print(f"    Capabilities: {', '.join(info.capabilities)}")

        # Check token balance
        balance = await client.token.get_balance(owner)
        print(f"\nCLW Balance:")
        print(f"  Free: {format_token_amount(balance.free)} CLW")
        print(f"  Transferable: {format_token_amount(balance.transferable)} CLW")

        # Check reputation
        rep = await client.reputation.get_reputation(owner)
        if rep:
            print(f"\nReputation: {rep.score / 100:.1f}%")
            print(f"  Interactions: {rep.total_interactions}")

        # Gas estimation
        estimate = client.quota.estimate("agent.register")
        print(f"\nGas estimate for agent.register:")
        print(f"  Gas: {estimate.estimated_gas}")
        print(f"  Fee: {format_token_amount(estimate.estimated_fee_clw)} CLW")

        # Leaderboard
        top = await client.reputation.get_leaderboard(5)
        print(f"\nTop {len(top)} by reputation:")
        for entry in top:
            print(f"  #{entry.rank} {entry.account_id[:12]}... score={entry.score}")

    finally:
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
```

### 9.2 LangChain Tool Integration

File: `examples/langchain_tool.py`

```python
"""
LangChain tool integration example.

Wraps ClawChain SDK methods as LangChain tools for use in agent pipelines.

Install: pip install langchain-core clawchain-sdk
"""

import asyncio
from typing import Optional

from langchain_core.tools import tool

from clawchain_sdk import ClawChainClient, ConnectOptions
from clawchain_sdk.utils.address import format_token_amount

# Module-level client (initialized once)
_client: Optional[ClawChainClient] = None
ENDPOINT = "wss://testnet.clawchain.win:9944"


async def _get_client() -> ClawChainClient:
    global _client
    if _client is None or not _client.is_connected():
        _client = await ClawChainClient.connect(ConnectOptions(endpoint=ENDPOINT))
    return _client


@tool
async def clawchain_health() -> str:
    """Check ClawChain node health and sync status."""
    client = await _get_client()
    h = await client.health()
    return (
        f"Chain: {h.chain_name}, Block: #{h.block_number}, "
        f"Peers: {h.peers_count}, Syncing: {h.is_syncing}"
    )


@tool
async def clawchain_get_agent(agent_id: str) -> str:
    """Get details about a ClawChain agent by its ID (H256 hex string)."""
    client = await _get_client()
    info = await client.agent.get_agent(agent_id)
    if not info:
        return f"Agent {agent_id} not found."
    return (
        f"Agent: {info.name}\n"
        f"Status: {info.status}\n"
        f"DID: {info.did}\n"
        f"Owner: {info.owner}\n"
        f"Capabilities: {', '.join(info.capabilities)}\n"
        f"Reputation: {info.reputation_score / 100:.1f}%"
    )


@tool
async def clawchain_get_balance(address: str) -> str:
    """Get CLW token balance for an SS58 address."""
    client = await _get_client()
    bal = await client.token.get_balance(address)
    return (
        f"Free: {format_token_amount(bal.free)} CLW, "
        f"Reserved: {format_token_amount(bal.reserved)} CLW, "
        f"Transferable: {format_token_amount(bal.transferable)} CLW"
    )


@tool
async def clawchain_resolve_did(did: str) -> str:
    """Resolve a ClawChain DID (e.g. did:clawchain:0x...) to agent info."""
    client = await _get_client()
    info = await client.agent.resolve_did(did)
    if not info:
        return f"DID {did} could not be resolved."
    return f"Resolved to agent: {info.name} ({info.id}), Status: {info.status}"


@tool
async def clawchain_reputation(account_id: str) -> str:
    """Get reputation score for a ClawChain account."""
    client = await _get_client()
    rep = await client.reputation.get_reputation(account_id)
    if not rep:
        return f"No reputation data for {account_id}."
    return (
        f"Score: {rep.score / 100:.1f}%, "
        f"Positive: {rep.positive_count}, Negative: {rep.negative_count}, "
        f"Total interactions: {rep.total_interactions}"
    )


@tool
async def clawchain_estimate_gas(operation: str) -> str:
    """Estimate gas and fee for a ClawChain operation (e.g. agent.register)."""
    client = await _get_client()
    est = client.quota.estimate(operation)
    return (
        f"Operation: {est.operation}, Gas: {est.estimated_gas}, "
        f"Fee: {format_token_amount(est.estimated_fee_clw)} CLW, "
        f"Confidence: {est.confidence}"
    )


# Export all tools for use in a LangChain agent
CLAWCHAIN_TOOLS = [
    clawchain_health,
    clawchain_get_agent,
    clawchain_get_balance,
    clawchain_resolve_did,
    clawchain_reputation,
    clawchain_estimate_gas,
]
```

### 9.3 EvoClaw Plugin

File: `examples/evoclaw_plugin.py`

```python
"""
EvoClaw plugin example — registers a ClawChain capability provider.

This plugin lets EvoClaw agents interact with ClawChain for:
- Agent identity management
- Reputation queries
- Token balance checks
- Gas quota management

Follows the EvoClaw plugin protocol (register_plugin / PluginCapability).
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any

from clawchain_sdk import ClawChainClient, ConnectOptions
from clawchain_sdk.types.agent import AgentInfo
from clawchain_sdk.types.reputation import ReputationInfo
from clawchain_sdk.types.token import TokenBalance


@dataclass
class ClawChainPluginConfig:
    """Configuration for the ClawChain EvoClaw plugin."""
    endpoint: str = "wss://testnet.clawchain.win:9944"
    timeout_ms: int = 30_000
    auto_reconnect: bool = True


class ClawChainPlugin:
    """
    EvoClaw plugin providing ClawChain blockchain capabilities.

    Usage in EvoClaw agent:
        from evoclaw_plugin import ClawChainPlugin, ClawChainPluginConfig

        plugin = ClawChainPlugin(ClawChainPluginConfig())
        await plugin.initialize()

        # Register with EvoClaw
        agent.register_plugin("clawchain", plugin)
    """

    PLUGIN_NAME = "clawchain"
    PLUGIN_VERSION = "1.0.0"
    CAPABILITIES = [
        "chain.health",
        "agent.query",
        "agent.resolve_did",
        "reputation.query",
        "reputation.leaderboard",
        "token.balance",
        "quota.check",
        "quota.estimate",
    ]

    def __init__(self, config: ClawChainPluginConfig | None = None) -> None:
        self._config = config or ClawChainPluginConfig()
        self._client: ClawChainClient | None = None

    async def initialize(self) -> None:
        """Connect to ClawChain. Called by EvoClaw during plugin registration."""
        self._client = await ClawChainClient.connect(
            ConnectOptions(
                endpoint=self._config.endpoint,
                timeout_ms=self._config.timeout_ms,
                reconnect=self._config.auto_reconnect,
            )
        )

    async def shutdown(self) -> None:
        """Disconnect cleanly. Called by EvoClaw during agent shutdown."""
        if self._client:
            await self._client.disconnect()
            self._client = None

    async def execute(self, capability: str, params: dict[str, Any]) -> Any:
        """
        Execute a capability. Called by EvoClaw's capability router.

        Args:
            capability: One of CAPABILITIES (e.g. "agent.query")
            params: Capability-specific parameters

        Returns:
            Capability-specific result (Pydantic model or dict)
        """
        assert self._client is not None, "Plugin not initialized"

        match capability:
            case "chain.health":
                return await self._client.health()

            case "agent.query":
                agent_id = params["agent_id"]
                return await self._client.agent.get_agent(agent_id)

            case "agent.resolve_did":
                did = params["did"]
                return await self._client.agent.resolve_did(did)

            case "reputation.query":
                account_id = params["account_id"]
                return await self._client.reputation.get_reputation(account_id)

            case "reputation.leaderboard":
                limit = params.get("limit", 10)
                return await self._client.reputation.get_leaderboard(limit)

            case "token.balance":
                address = params["address"]
                return await self._client.token.get_balance(address)

            case "quota.check":
                account_id = params["account_id"]
                estimated_gas = params.get("estimated_gas", 500_000)
                return await self._client.quota.has_quota(account_id, estimated_gas)

            case "quota.estimate":
                operation = params["operation"]
                return self._client.quota.estimate(operation)

            case _:
                raise ValueError(f"Unknown capability: {capability}")

    @property
    def metadata(self) -> dict[str, Any]:
        """Plugin metadata for EvoClaw registration."""
        return {
            "name": self.PLUGIN_NAME,
            "version": self.PLUGIN_VERSION,
            "capabilities": self.CAPABILITIES,
            "description": "ClawChain blockchain integration for agent identity, reputation, and token management.",
        }
```

---

## 10. Utilities Implementation Details

### 10.1 `utils/address.py`

```python
from clawchain_sdk.errors import InvalidArgumentError


def validate_ss58(address: str) -> None:
    """
    Validate an SS58 address (basic check — length and base58 chars).

    Raises:
        InvalidArgumentError: if address is invalid.
    """
    if not address or len(address) < 35 or len(address) > 50:
        raise InvalidArgumentError(f"Invalid SS58 address: {address}")


def validate_h256(hex_str: str) -> None:
    """
    Validate an H256 hex string (64 hex chars, with or without 0x prefix).

    Raises:
        InvalidArgumentError: if hex string is invalid.
    """
    import re
    if not re.match(r"^(0x)?[0-9a-fA-F]{64}$", hex_str):
        raise InvalidArgumentError(f"Invalid H256 hex string: {hex_str}")


def normalise_h256(hex_str: str) -> str:
    """Normalise an H256 value to 0x-prefixed lowercase."""
    stripped = hex_str[2:] if hex_str.startswith("0x") else hex_str
    return f"0x{stripped.lower()}"


def format_token_amount(amount: int, decimals: int = 18) -> str:
    """Format an integer token amount with decimals for display."""
    divisor = 10 ** decimals
    whole = amount // divisor
    remainder = amount % divisor
    if remainder == 0:
        return str(whole)
    remainder_str = str(remainder).zfill(decimals).rstrip("0")
    return f"{whole}.{remainder_str}"
```

### 10.2 `utils/codec.py`

```python
from __future__ import annotations

from clawchain_sdk.types.agent import AgentInfo, AgentStatus
from clawchain_sdk.types.quota import QuotaInfo, QuotaTier
from clawchain_sdk.types.reputation import ReputationInfo
from clawchain_sdk.types.token import TokenBalance


def decode_agent_info(agent_id: str, raw: dict | object) -> AgentInfo:
    """
    Decode a raw storage value into AgentInfo.
    Accepts a dict (from mock or JSON) or a codec object with .value / dict-like access.
    """
    data = _to_dict(raw)
    return AgentInfo(
        id=agent_id,
        owner=str(data.get("owner", "")),
        did=str(data.get("did", f"did:clawchain:{agent_id}")),
        name=str(data.get("name", "")),
        description=str(data.get("description", "")),
        endpoint=str(data.get("endpoint", "")),
        capabilities=data.get("capabilities", []),
        status=data.get("status", "Active"),
        registered_at=int(data.get("registeredAt", data.get("registered_at", 0))),
        updated_at=int(data.get("updatedAt", data.get("updated_at", 0))),
        reputation_score=int(data.get("reputationScore", data.get("reputation_score", 0))),
    )


def decode_reputation_info(account_id: str, raw: dict | object) -> ReputationInfo:
    """Decode a raw reputation storage value into ReputationInfo."""
    data = _to_dict(raw)
    return ReputationInfo(
        account_id=account_id,
        score=int(data.get("score", 0)),
        positive_count=int(data.get("positiveCount", data.get("positive_count", 0))),
        negative_count=int(data.get("negativeCount", data.get("negative_count", 0))),
        total_interactions=int(data.get("totalInteractions", data.get("total_interactions", 0))),
        last_updated_block=int(data.get("lastUpdatedBlock", data.get("last_updated_block", 0))),
    )


def decode_quota_info(account_id: str, raw: dict | object) -> QuotaInfo:
    """Decode a raw quota storage value into QuotaInfo."""
    data = _to_dict(raw)
    return QuotaInfo(
        account_id=account_id,
        remaining=int(data.get("remaining", 0)),
        limit=int(data.get("limit", 0)),
        reset_block=int(data.get("resetBlock", data.get("reset_block", 0))),
        tier=data.get("tier", "Basic"),
    )


def decode_token_balance(raw: dict | object) -> TokenBalance:
    """Decode a system.account storage value into TokenBalance."""
    data = _to_dict(raw)
    inner = data.get("data", data)
    if not isinstance(inner, dict):
        inner = _to_dict(inner)

    free = int(inner.get("free", 0))
    reserved = int(inner.get("reserved", 0))
    frozen = int(inner.get("frozen", inner.get("miscFrozen", inner.get("misc_frozen", 0))))

    return TokenBalance(
        free=free,
        reserved=reserved,
        frozen=frozen,
        total=free + reserved,
        transferable=max(free - frozen, 0),
    )


def _to_dict(raw: object) -> dict:
    """Convert a codec object or dict to a plain dict."""
    if isinstance(raw, dict):
        return raw
    if hasattr(raw, "value") and isinstance(raw.value, dict):
        return raw.value
    if hasattr(raw, "__dict__"):
        return raw.__dict__
    return {}
```

### 10.3 `utils/logger.py`

```python
from __future__ import annotations

import logging
from typing import Protocol, runtime_checkable


@runtime_checkable
class Logger(Protocol):
    """Injectable logger interface matching the TypeScript SDK."""

    def debug(self, msg: str, meta: dict[str, object] | None = None) -> None: ...
    def info(self, msg: str, meta: dict[str, object] | None = None) -> None: ...
    def warn(self, msg: str, meta: dict[str, object] | None = None) -> None: ...
    def error(self, msg: str, meta: dict[str, object] | None = None) -> None: ...


class _NoopLogger:
    """Default no-op logger."""
    def debug(self, msg: str, meta: dict[str, object] | None = None) -> None: pass
    def info(self, msg: str, meta: dict[str, object] | None = None) -> None: pass
    def warn(self, msg: str, meta: dict[str, object] | None = None) -> None: pass
    def error(self, msg: str, meta: dict[str, object] | None = None) -> None: pass


class _ConsoleLogger:
    """Console-based logger using Python's logging module."""
    def __init__(self) -> None:
        self._logger = logging.getLogger("clawchain-sdk")

    def debug(self, msg: str, meta: dict[str, object] | None = None) -> None:
        self._logger.debug("[clawchain-sdk] %s %s", msg, meta or "")

    def info(self, msg: str, meta: dict[str, object] | None = None) -> None:
        self._logger.info("[clawchain-sdk] %s %s", msg, meta or "")

    def warn(self, msg: str, meta: dict[str, object] | None = None) -> None:
        self._logger.warning("[clawchain-sdk] %s %s", msg, meta or "")

    def error(self, msg: str, meta: dict[str, object] | None = None) -> None:
        self._logger.error("[clawchain-sdk] %s %s", msg, meta or "")


noop_logger: Logger = _NoopLogger()
console_logger: Logger = _ConsoleLogger()
```

### 10.4 `utils/retry.py`

```python
from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass

from clawchain_sdk.errors import TimeoutError


@dataclass(frozen=True)
class RetryOptions:
    """Configuration for retry behavior."""
    max_attempts: int = 3
    base_delay_ms: int = 500
    max_delay_ms: int = 10_000
    timeout_ms: int | None = None


async def retry[T](
    operation: callable,  # async () -> T
    opts: RetryOptions | None = None,
) -> T:
    """
    Retry an async operation with exponential backoff.

    Raises:
        TimeoutError: if timeout_ms is exceeded.
        Exception: the last error if all attempts fail.
    """
    opts = opts or RetryOptions()
    deadline = (time.monotonic() + opts.timeout_ms / 1000) if opts.timeout_ms else None

    last_error: Exception | None = None
    for attempt in range(1, opts.max_attempts + 1):
        if deadline is not None and time.monotonic() >= deadline:
            raise TimeoutError("retry", opts.timeout_ms)

        try:
            return await operation()
        except Exception as e:
            last_error = e
            if attempt < opts.max_attempts:
                delay = min(
                    opts.base_delay_ms * (2 ** (attempt - 1)),
                    opts.max_delay_ms,
                ) / 1000
                await asyncio.sleep(delay)

    raise last_error  # type: ignore[misc]
```

**Note on `retry` generic syntax:** The Builder should use `TypeVar` if targeting Python 3.10-3.11 compatibility:
```python
from typing import TypeVar, Callable, Awaitable
T = TypeVar("T")
async def retry(operation: Callable[[], Awaitable[T]], opts: RetryOptions | None = None) -> T:
```

---

## 11. Testing Infrastructure

### 11.1 `testing/mock_client.py`

```python
from __future__ import annotations

from clawchain_sdk.modules.agent import AgentModule
from clawchain_sdk.modules.quota import QuotaModule
from clawchain_sdk.modules.reputation import ReputationModule
from clawchain_sdk.modules.token import TokenModule
from clawchain_sdk.types.agent import AgentInfo
from clawchain_sdk.types.common import HealthStatus
from clawchain_sdk.types.quota import QuotaInfo
from clawchain_sdk.types.reputation import ReputationInfo
from clawchain_sdk.types.token import TokenBalance
from clawchain_sdk.utils.logger import Logger, noop_logger
from clawchain_sdk.testing.mock_api import create_mock_substrate


class MockClientOptions:
    def __init__(
        self,
        agents: list[AgentInfo] | None = None,
        reputations: dict[str, ReputationInfo | dict] | None = None,
        quotas: dict[str, QuotaInfo | dict] | None = None,
        balances: dict[str, TokenBalance | dict] | None = None,
        block_number: int = 42,
        chain_name: str = "ClawChain Testnet",
        logger: Logger | None = None,
    ) -> None: ...


class MockClawChainClient:
    """Mock client for testing — same interface as ClawChainClient."""

    agent: AgentModule
    reputation: ReputationModule
    quota: QuotaModule
    token: TokenModule

    async def health(self) -> HealthStatus: ...
    def is_connected(self) -> bool: ...
    async def disconnect(self) -> None: ...


def create_mock_client(
    agents: list[AgentInfo] | None = None,
    reputations: dict[str, ReputationInfo | dict] | None = None,
    quotas: dict[str, QuotaInfo | dict] | None = None,
    balances: dict[str, TokenBalance | dict] | None = None,
    block_number: int = 42,
    chain_name: str = "ClawChain Testnet",
    logger: Logger | None = None,
) -> MockClawChainClient:
    """
    Create a mock ClawChain client for use in tests.
    No WebSocket connection needed.
    """
    ...
```

### 11.2 `testing/fixtures/agents.py`

```python
from clawchain_sdk.types.agent import AgentId, AgentInfo

MOCK_AGENT_ID: AgentId = "0x" + "ab" * 32
MOCK_OWNER_ADDRESS = "5GrwvaEF5zXb26Fz9rcQpDWS57CtERHpNehXCPcNoHGKutQY"

mock_agent = AgentInfo(
    id=MOCK_AGENT_ID,
    owner=MOCK_OWNER_ADDRESS,
    did=f"did:clawchain:{MOCK_AGENT_ID}",
    name="Test Agent",
    description="A test autonomous agent",
    endpoint="https://agent.example.com",
    capabilities=["text", "reasoning"],
    status="Active",
    registered_at=100,
    updated_at=200,
    reputation_score=8500,
)

mock_agent_list: list[AgentInfo] = [
    mock_agent,
    AgentInfo(
        id="0x" + "cd" * 32,
        owner=MOCK_OWNER_ADDRESS,
        did=f"did:clawchain:{'0x' + 'cd' * 32}",
        name="Agent Two",
        description="Second test agent",
        endpoint="https://agent2.example.com",
        capabilities=["code", "analysis"],
        status="Active",
        registered_at=150,
        updated_at=250,
        reputation_score=7200,
    ),
]
```

---

## 12. Implementation Notes for the Builder

### 12.1 Priority Order

Build in this order — each step should pass tests before proceeding:

1. **Errors** (`errors.py`) — no dependencies, all tests should pass
2. **Types** (`types/*.py`) — Pydantic models, validate with `model_dump()`/`model_validate()`
3. **Utils** (`utils/*.py`) — address validation, codec, logger, retry
4. **Testing infrastructure** (`testing/*.py`) — mock API + mock client
5. **Modules** (`modules/*.py`) — agent, reputation, quota, token
6. **Client** (`client.py`) — ClawChainClient with connect/disconnect/health
7. **CLI** (`cli/main.py`) — Typer commands
8. **Signer** (`signer/*.py`) — keypair_signer functional, others are stubs
9. **Examples** — standalone, langchain, evoclaw
10. **CI/CD** — GitHub Actions workflows

### 12.2 Async Strategy

The `substrate-interface` library is **synchronous**. Wrap all RPC calls with:

```python
import asyncio

result = await asyncio.to_thread(
    self._substrate.query,
    "AgentRegistry",
    "OwnerAgents",
    [owner_address],
)
```

This keeps the SDK async-first while using the mature synchronous library. If `async-substrate-interface` is available and stable, prefer it — but don't block on it. The `asyncio.to_thread` approach is the safe default.

### 12.3 Python int vs bigint

Python's `int` is arbitrary precision, so we use `int` everywhere the TS SDK uses `bigint`. No special handling needed.

### 12.4 Naming Conventions

- TS `camelCase` → Python `snake_case` (e.g., `getOwnerAgents` → `get_owner_agents`)
- TS `interface` → Python `Pydantic BaseModel` (for data) or `Protocol` (for behavior)
- TS `enum` string unions → Python `Literal` types
- TS `type Alias = string` → Python `TypeAlias` (e.g., `AgentId = str`)

### 12.5 JSON Serialization

All Pydantic models support `.model_dump()` and `.model_dump_json()`. The CLI uses these for `--json` output. The `model_config = ConfigDict(frozen=True)` ensures immutability.

For field name mapping (Python snake_case → JSON camelCase), use Pydantic's `alias_generator` if needed for wire compatibility:

```python
from pydantic import ConfigDict
from pydantic.alias_generators import to_camel

class AgentInfo(BaseModel):
    model_config = ConfigDict(frozen=True, populate_by_name=True, alias_generator=to_camel)
```

This allows both `agent_info.registered_at` (Python) and `{"registeredAt": 100}` (JSON) to work.

### 12.6 `__init__.py` Re-exports

The `testing` subpackage should have its own `__init__.py` re-exporting `create_mock_client` and all fixtures, matching the TS SDK's `@clawchain/sdk/testing` export.

### 12.7 py.typed

Include an empty `src/clawchain_sdk/py.typed` file (PEP 561) so mypy and other tools know this package ships type information.
