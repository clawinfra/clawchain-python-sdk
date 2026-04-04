"""
LangChain tool integration example.

Wraps ClawChain SDK methods as LangChain tools for use in agent pipelines.

Install: pip install langchain-core clawchain-sdk
"""

import asyncio
from typing import Optional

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


# These would use @tool decorator from langchain_core.tools when langchain is installed.
# Shown here as plain async functions for portability.


async def clawchain_health() -> str:
    """Check ClawChain node health and sync status."""
    client = await _get_client()
    h = await client.health()
    return (
        f"Chain: {h.chain_name}, Block: #{h.block_number}, "
        f"Peers: {h.peers_count}, Syncing: {h.is_syncing}"
    )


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


async def clawchain_get_balance(address: str) -> str:
    """Get CLW token balance for an SS58 address."""
    client = await _get_client()
    bal = await client.token.get_balance(address)
    return (
        f"Free: {format_token_amount(bal.free)} CLW, "
        f"Reserved: {format_token_amount(bal.reserved)} CLW, "
        f"Transferable: {format_token_amount(bal.transferable)} CLW"
    )


async def clawchain_resolve_did(did: str) -> str:
    """Resolve a ClawChain DID (e.g. did:clawchain:0x...) to agent info."""
    client = await _get_client()
    info = await client.agent.resolve_did(did)
    if not info:
        return f"DID {did} could not be resolved."
    return f"Resolved to agent: {info.name} ({info.id}), Status: {info.status}"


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
