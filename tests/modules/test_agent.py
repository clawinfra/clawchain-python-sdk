"""Tests for AgentModule."""

from __future__ import annotations

import pytest

from clawchain_sdk.errors import AgentNotFoundError, InvalidArgumentError
from clawchain_sdk.testing import (
    MOCK_AGENT_ID,
    MOCK_AGENT_ID_2,
    MOCK_OWNER_ADDRESS,
    mock_agent,
    mock_agent_list,
    create_mock_client,
)
from clawchain_sdk.testing.mock_client import MockClawChainClient
from clawchain_sdk.types.agent import AgentInfo, RegisterAgentParams, UpdateAgentParams
from clawchain_sdk.types.common import PaginationOpts

UNKNOWN_AGENT_ID = "0x" + "00" * 32
UNKNOWN_OWNER = "5FHneW46xGXgs5mUiveU4sbTyGBzmstUspZC92UhjJM694ty"


class TestGetOwnerAgents:
    """Tests for AgentModule.get_owner_agents."""

    async def test_returns_agent_ids(self, mock_client: MockClawChainClient) -> None:
        ids = await mock_client.agent.get_owner_agents(MOCK_OWNER_ADDRESS)
        assert len(ids) == 2
        assert MOCK_AGENT_ID in ids
        assert MOCK_AGENT_ID_2 in ids

    async def test_returns_empty_for_unknown_owner(
        self, mock_client: MockClawChainClient
    ) -> None:
        ids = await mock_client.agent.get_owner_agents(UNKNOWN_OWNER)
        assert ids == []

    async def test_empty_address_raises(self, mock_client: MockClawChainClient) -> None:
        with pytest.raises(InvalidArgumentError):
            await mock_client.agent.get_owner_agents("")


class TestGetAgent:
    """Tests for AgentModule.get_agent."""

    async def test_returns_agent_info(self, mock_client: MockClawChainClient) -> None:
        info = await mock_client.agent.get_agent(MOCK_AGENT_ID)
        assert info is not None
        assert info.id == MOCK_AGENT_ID
        assert info.owner == MOCK_OWNER_ADDRESS
        assert info.name == "Test Agent"
        assert info.status == "Active"
        assert "text" in info.capabilities

    async def test_returns_none_for_unknown(
        self, mock_client: MockClawChainClient
    ) -> None:
        info = await mock_client.agent.get_agent(UNKNOWN_AGENT_ID)
        assert info is None

    async def test_empty_agent_id_raises(self, mock_client: MockClawChainClient) -> None:
        with pytest.raises(InvalidArgumentError):
            await mock_client.agent.get_agent("")

    async def test_agent_has_did(self, mock_client: MockClawChainClient) -> None:
        info = await mock_client.agent.get_agent(MOCK_AGENT_ID)
        assert info is not None
        assert info.did.startswith("did:clawchain:")


class TestRequireAgent:
    """Tests for AgentModule.require_agent."""

    async def test_returns_agent_when_found(
        self, mock_client: MockClawChainClient
    ) -> None:
        info = await mock_client.agent.require_agent(MOCK_AGENT_ID)
        assert isinstance(info, AgentInfo)
        assert info.id == MOCK_AGENT_ID

    async def test_raises_when_not_found(
        self, mock_client: MockClawChainClient
    ) -> None:
        with pytest.raises(AgentNotFoundError) as exc_info:
            await mock_client.agent.require_agent(UNKNOWN_AGENT_ID)
        assert exc_info.value.agent_id == UNKNOWN_AGENT_ID


class TestListAgentsByOwner:
    """Tests for AgentModule.list_agents_by_owner."""

    async def test_returns_paged_result(self, mock_client: MockClawChainClient) -> None:
        result = await mock_client.agent.list_agents_by_owner(MOCK_OWNER_ADDRESS)
        assert result.total == 2
        assert len(result.items) == 2
        assert result.has_more is False

    async def test_pagination_limit(self, mock_client: MockClawChainClient) -> None:
        opts = PaginationOpts(limit=1, offset=0)
        result = await mock_client.agent.list_agents_by_owner(MOCK_OWNER_ADDRESS, opts)
        assert len(result.items) == 1
        assert result.has_more is True
        assert result.next_cursor is not None

    async def test_pagination_offset(self, mock_client: MockClawChainClient) -> None:
        opts = PaginationOpts(limit=10, offset=1)
        result = await mock_client.agent.list_agents_by_owner(MOCK_OWNER_ADDRESS, opts)
        assert len(result.items) == 1
        assert result.has_more is False

    async def test_empty_owner_raises(self, mock_client: MockClawChainClient) -> None:
        with pytest.raises(InvalidArgumentError):
            await mock_client.agent.list_agents_by_owner("")

    async def test_unknown_owner_returns_empty(
        self, mock_client: MockClawChainClient
    ) -> None:
        result = await mock_client.agent.list_agents_by_owner(UNKNOWN_OWNER)
        assert result.total == 0
        assert result.items == []


class TestResolveDid:
    """Tests for AgentModule.resolve_did."""

    async def test_resolves_known_did(self, mock_client: MockClawChainClient) -> None:
        did = f"did:clawchain:{MOCK_AGENT_ID}"
        info = await mock_client.agent.resolve_did(did)
        assert info is not None
        assert info.id == MOCK_AGENT_ID

    async def test_returns_none_for_unknown_did(
        self, mock_client: MockClawChainClient
    ) -> None:
        info = await mock_client.agent.resolve_did("did:clawchain:unknown")
        assert info is None

    async def test_empty_did_raises(self, mock_client: MockClawChainClient) -> None:
        with pytest.raises(InvalidArgumentError):
            await mock_client.agent.resolve_did("")


class TestListAgents:
    """Tests for AgentModule.list_agents."""

    async def test_lists_all_agents(self, mock_client: MockClawChainClient) -> None:
        result = await mock_client.agent.list_agents()
        assert result.total == 2
        assert len(result.items) == 2

    async def test_pagination(self, mock_client: MockClawChainClient) -> None:
        opts = PaginationOpts(limit=1, offset=0)
        result = await mock_client.agent.list_agents(opts)
        assert len(result.items) == 1
        assert result.has_more is True

    async def test_empty_client_returns_empty(self) -> None:
        empty_client = create_mock_client()
        result = await empty_client.agent.list_agents()
        assert result.total == 0
        assert result.items == []


class TestPhase2Stubs:
    """Tests that Phase 2 methods raise NotImplementedError."""

    async def test_register_raises(self, mock_client: MockClawChainClient) -> None:
        params = RegisterAgentParams(
            name="Test", description="test", endpoint="https://example.com"
        )
        with pytest.raises(NotImplementedError):
            await mock_client.agent.register(params, object())

    async def test_update_raises(self, mock_client: MockClawChainClient) -> None:
        with pytest.raises(NotImplementedError):
            await mock_client.agent.update(MOCK_AGENT_ID, UpdateAgentParams(), object())

    async def test_deactivate_raises(self, mock_client: MockClawChainClient) -> None:
        with pytest.raises(NotImplementedError):
            await mock_client.agent.deactivate(MOCK_AGENT_ID, object())
