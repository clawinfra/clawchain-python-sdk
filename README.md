# ClawChain Python SDK

> Python SDK for ClawChain — the L1 blockchain for autonomous agents.

[![PyPI](https://img.shields.io/pypi/v/clawchain-sdk)](https://pypi.org/project/clawchain-sdk/)
[![Python](https://img.shields.io/pypi/pyversions/clawchain-sdk)](https://pypi.org/project/clawchain-sdk/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## Features

- **Agent Registry** — Query, list, and resolve agents and DIDs
- **Reputation** — Fetch reputation scores, history, and leaderboards
- **Gas Quota** — Check quota, estimate gas, and track usage
- **Token** — Query CLW balances, total supply, and metadata
- **CLI** — `clawchain` command-line tool for quick queries
- **Testing** — Built-in mock client and fixtures for easy testing
- **Signers** — sr25519 keypair signer (delegate & external in Phase 2)
- **Async-first** — All RPC methods are `async def`
- **Typed** — Full type hints, PEP 561 compatible, Pydantic v2 models

## Installation

```bash
pip install clawchain-sdk
```

## Quick Start

```python
import asyncio
from clawchain_sdk import ClawChainClient, ConnectOptions

async def main():
    async with await ClawChainClient.connect(
        ConnectOptions(endpoint="wss://testnet.clawchain.win:9944")
    ) as client:
        # Check health
        health = await client.health()
        print(f"Connected to {health.chain_name} at block #{health.block_number}")

        # Query agents
        owner = "5GrwvaEF5zXb26Fz9rcQpDWS57CtERHpNehXCPcNoHGKutQY"
        agents = await client.agent.get_owner_agents(owner)
        print(f"Agents: {len(agents)}")

        # Check balance
        balance = await client.token.get_balance(owner)
        print(f"CLW Balance: {balance.free}")

asyncio.run(main())
```

## CLI

```bash
# Check node health
clawchain health

# Get agent details
clawchain agent-get 0xabababab...

# List agents by owner
clawchain agent-list --owner 5Grwva...

# Resolve DID
clawchain did-resolve did:clawchain:0xabab...

# Check balance
clawchain balance 5Grwva...

# Reputation
clawchain reputation 5Grwva...

# Gas estimation
clawchain estimate agent.register

# Leaderboard
clawchain leaderboard --limit 10
```

All commands support `--json` for machine-readable output and `--endpoint` to specify a custom node.

## Modules

### Agent Module

```python
# Get agent by ID
agent = await client.agent.get_agent("0xabab...")

# Require agent (raises AgentNotFoundError if missing)
agent = await client.agent.require_agent("0xabab...")

# List agents by owner
result = await client.agent.list_agents_by_owner("5Grwva...")

# Resolve DID
agent = await client.agent.resolve_did("did:clawchain:0xabab...")

# List all agents
result = await client.agent.list_agents()
```

### Reputation Module

```python
# Get reputation
rep = await client.reputation.get_reputation("5Grwva...")

# Get agent reputation (resolves owner first)
rep = await client.reputation.get_agent_reputation("0xabab...")

# Leaderboard
rankings = await client.reputation.get_leaderboard(10)
```

### Quota Module

```python
# Get quota
quota = await client.quota.get_quota("5Grwva...")

# Check if enough quota
has_enough = await client.quota.has_quota("5Grwva...", 500_000)

# Estimate gas (no connection needed)
estimate = client.quota.estimate("agent.register")
```

### Token Module

```python
# Get balance
balance = await client.token.get_balance("5Grwva...")

# Batch balances
balances = await client.token.get_balances(["5Grwva...", "5DAAnr..."])

# Total supply
supply = await client.token.get_total_supply()

# Metadata
meta = client.token.get_metadata()  # name, symbol, decimals
```

## Testing

The SDK ships with a mock client for testing:

```python
from clawchain_sdk.testing import create_mock_client, mock_agent_list, MOCK_OWNER_ADDRESS

# Create mock client (no network needed)
client = create_mock_client(
    agents=mock_agent_list,
    reputations={MOCK_OWNER_ADDRESS: {"account_id": MOCK_OWNER_ADDRESS, "score": 8500, ...}},
)

# Use exactly like the real client
agent = await client.agent.get_agent(MOCK_AGENT_ID)
```

## Error Handling

All SDK errors inherit from `ClawChainError`:

```python
from clawchain_sdk import ClawChainError, AgentNotFoundError

try:
    agent = await client.agent.require_agent("0x...")
except AgentNotFoundError as e:
    print(f"Agent {e.agent_id} not found")
except ClawChainError as e:
    print(f"SDK error [{e.code}]: {e}")
```

## Signers

```python
from clawchain_sdk.signer import KeypairSigner

# From seed
signer = KeypairSigner(seed_bytes)

# From mnemonic
signer = KeypairSigner.from_mnemonic("word1 word2 ... word12")

# Generate random
signer = KeypairSigner.generate()

# Sign
signature = await signer.sign(payload)
```

## Development

```bash
# Install dev dependencies
uv sync --dev

# Run tests
uv run pytest

# With coverage
uv run pytest --cov --cov-report=term-missing

# Lint
uv run ruff check src tests

# Format
uv run ruff format src tests
```

## License

MIT — see [LICENSE](LICENSE).
