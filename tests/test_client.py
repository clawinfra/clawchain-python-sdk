"""Tests for ClawChainClient using mock infrastructure."""

from __future__ import annotations

import pytest

from clawchain_sdk.testing import MOCK_OWNER_ADDRESS, create_mock_client, mock_agent_list
from clawchain_sdk.testing.mock_client import MockClawChainClient
from clawchain_sdk.types.common import HealthStatus


class TestMockClientHealth:
    """Tests for mock client health functionality."""

    async def test_health_returns_status(self, mock_client: MockClawChainClient) -> None:
        status = await mock_client.health()
        assert isinstance(status, HealthStatus)
        assert status.connected is True
        assert status.block_number == 42
        assert status.chain_name == "ClawChain Testnet"
        assert status.peers_count == 4
        assert status.is_syncing is False

    async def test_is_connected_true(self, mock_client: MockClawChainClient) -> None:
        assert mock_client.is_connected() is True

    async def test_disconnect_marks_disconnected(
        self, mock_client: MockClawChainClient
    ) -> None:
        await mock_client.disconnect()
        assert mock_client.is_connected() is False


class TestMockClientModules:
    """Tests that mock client exposes all modules."""

    def test_has_agent_module(self, mock_client: MockClawChainClient) -> None:
        assert mock_client.agent is not None

    def test_has_reputation_module(self, mock_client: MockClawChainClient) -> None:
        assert mock_client.reputation is not None

    def test_has_quota_module(self, mock_client: MockClawChainClient) -> None:
        assert mock_client.quota is not None

    def test_has_token_module(self, mock_client: MockClawChainClient) -> None:
        assert mock_client.token is not None


class TestCreateMockClient:
    """Tests for create_mock_client factory."""

    def test_create_with_defaults(self) -> None:
        client = create_mock_client()
        assert client is not None
        assert client.is_connected() is True

    def test_create_with_agents(self) -> None:
        client = create_mock_client(agents=mock_agent_list)
        assert client is not None

    def test_create_with_dict_reputations(self) -> None:
        client = create_mock_client(
            reputations={
                "5GrwABC": {
                    "account_id": "5GrwABC",
                    "score": 5000,
                    "positive_count": 10,
                    "negative_count": 2,
                    "total_interactions": 12,
                    "last_updated_block": 100,
                }
            }
        )
        assert client is not None

    def test_create_with_custom_block_number(self) -> None:
        client = create_mock_client(block_number=999)
        assert client is not None

    async def test_health_uses_custom_block_number(self) -> None:
        client = create_mock_client(block_number=777, chain_name="Test Chain")
        status = await client.health()
        assert status.block_number == 777
        assert status.chain_name == "Test Chain"
