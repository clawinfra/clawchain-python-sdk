"""Tests for mock client infrastructure."""

from __future__ import annotations

import pytest

from clawchain_sdk.testing import (
    MOCK_AGENT_ID,
    MOCK_OWNER_ADDRESS,
    create_mock_client,
    mock_agent_list,
    mock_quotas,
    mock_reputations,
)
from clawchain_sdk.testing.mock_client import MockClawChainClient
from clawchain_sdk.types.common import HealthStatus
from clawchain_sdk.types.token import TokenBalance


class TestCreateMockClient:
    """Tests for create_mock_client factory."""

    def test_returns_mock_client(self) -> None:
        client = create_mock_client()
        assert isinstance(client, MockClawChainClient)

    def test_is_connected(self) -> None:
        client = create_mock_client()
        assert client.is_connected() is True

    def test_with_agents(self) -> None:
        client = create_mock_client(agents=mock_agent_list)
        assert client is not None

    def test_with_reputation_dicts(self) -> None:
        client = create_mock_client(
            reputations={
                MOCK_OWNER_ADDRESS: {
                    "account_id": MOCK_OWNER_ADDRESS,
                    "score": 5000,
                    "positive_count": 10,
                    "negative_count": 2,
                    "total_interactions": 12,
                    "last_updated_block": 50,
                }
            }
        )
        assert client is not None

    def test_with_typed_reputations(self) -> None:
        client = create_mock_client(reputations=mock_reputations)
        assert client is not None

    def test_with_typed_quotas(self) -> None:
        client = create_mock_client(quotas=mock_quotas)
        assert client is not None

    def test_with_balances(self) -> None:
        client = create_mock_client(
            balances={
                MOCK_OWNER_ADDRESS: TokenBalance(
                    free=100 * 10**18,
                    reserved=0,
                    frozen=0,
                    total=100 * 10**18,
                    transferable=100 * 10**18,
                )
            }
        )
        assert client is not None

    def test_custom_block_number(self) -> None:
        client = create_mock_client(block_number=999)
        assert client is not None

    def test_custom_chain_name(self) -> None:
        client = create_mock_client(chain_name="MyTestChain")
        assert client is not None


class TestMockClientHealth:
    """Tests for mock client health status."""

    async def test_health_returns_health_status(self) -> None:
        client = create_mock_client(block_number=42, chain_name="TestNet")
        status = await client.health()
        assert isinstance(status, HealthStatus)
        assert status.connected is True
        assert status.block_number == 42
        assert status.chain_name == "TestNet"
        assert status.peers_count == 4
        assert status.is_syncing is False

    async def test_health_block_hash_is_hex(self) -> None:
        client = create_mock_client()
        status = await client.health()
        assert status.block_hash.startswith("0x")


class TestMockClientModuleQueries:
    """Tests that mock client module queries work end-to-end."""

    async def test_agent_query_works(self) -> None:
        client = create_mock_client(agents=mock_agent_list)
        info = await client.agent.get_agent(MOCK_AGENT_ID)
        assert info is not None
        assert info.id == MOCK_AGENT_ID

    async def test_reputation_query_works(self) -> None:
        client = create_mock_client(reputations=mock_reputations)
        rep = await client.reputation.get_reputation(MOCK_OWNER_ADDRESS)
        assert rep is not None
        assert rep.score == 8500

    async def test_quota_query_works(self) -> None:
        client = create_mock_client(quotas=mock_quotas)
        quota = await client.quota.get_quota(MOCK_OWNER_ADDRESS)
        assert quota is not None
        assert quota.tier == "Standard"

    async def test_token_query_works(self) -> None:
        client = create_mock_client(
            balances={
                MOCK_OWNER_ADDRESS: TokenBalance(
                    free=50 * 10**18,
                    reserved=0,
                    frozen=0,
                    total=50 * 10**18,
                    transferable=50 * 10**18,
                )
            }
        )
        bal = await client.token.get_balance(MOCK_OWNER_ADDRESS)
        assert bal.free == 50 * 10**18


class TestMockClientDisconnect:
    """Tests for mock client disconnect behavior."""

    async def test_disconnect_marks_not_connected(self) -> None:
        client = create_mock_client()
        assert client.is_connected() is True
        await client.disconnect()
        assert client.is_connected() is False
