"""Tests for CLI commands."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from typer.testing import CliRunner

from clawchain_sdk.cli.main import app
from clawchain_sdk.testing import (
    MOCK_AGENT_ID,
    MOCK_OWNER_ADDRESS,
    mock_agent,
    mock_agent_list,
)
from clawchain_sdk.testing.mock_client import MockClawChainClient, create_mock_client
from clawchain_sdk.types.common import HealthStatus
from clawchain_sdk.types.quota import QuotaInfo
from clawchain_sdk.types.reputation import ReputationInfo
from clawchain_sdk.types.token import TokenBalance

runner = CliRunner()


def make_mock_client() -> MockClawChainClient:
    """Create a mock client with standard fixtures."""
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
        balances={
            MOCK_OWNER_ADDRESS: TokenBalance(
                free=100 * 10**18,
                reserved=10 * 10**18,
                frozen=5 * 10**18,
                total=110 * 10**18,
                transferable=95 * 10**18,
            )
        },
    )


@pytest.fixture
def mock_connect():
    """Patch ClawChainClient.connect to return mock client."""
    client = make_mock_client()

    async def fake_connect(opts):
        return client

    with patch("clawchain_sdk.cli.main.ClawChainClient.connect", side_effect=fake_connect):
        yield client


class TestHelpOutput:
    """Tests for --help outputs."""

    def test_app_help(self) -> None:
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "ClawChain" in result.output

    def test_estimate_help(self) -> None:
        result = runner.invoke(app, ["estimate", "--help"])
        assert result.exit_code == 0


class TestEstimateCommand:
    """Tests for estimate command (no connection needed)."""

    def test_estimate_agent_register(self) -> None:
        result = runner.invoke(app, ["estimate", "agent.register"])
        assert result.exit_code == 0
        assert "agent.register" in result.output

    def test_estimate_all_operations(self) -> None:
        ops = [
            "agent.register",
            "agent.update",
            "agent.deactivate",
            "market.bid",
            "market.complete",
            "market.dispute",
            "reputation.submit",
        ]
        for op in ops:
            result = runner.invoke(app, ["estimate", op])
            assert result.exit_code == 0, f"Failed for op: {op}"

    def test_estimate_unknown_operation(self) -> None:
        result = runner.invoke(app, ["estimate", "unknown.op"])
        assert result.exit_code != 0


class TestHealthCommand:
    """Tests for health command."""

    def test_health_success(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["health"])
        assert result.exit_code == 0

    def test_health_json_output(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["health", "--json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "block_number" in data
        assert "connected" in data


class TestAgentGetCommand:
    """Tests for agent-get command."""

    def test_get_known_agent(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["agent-get", MOCK_AGENT_ID])
        assert result.exit_code == 0

    def test_get_unknown_agent(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["agent-get", "0x" + "00" * 32])
        assert result.exit_code != 0

    def test_get_json_output(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["agent-get", MOCK_AGENT_ID, "--json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "id" in data
        assert "name" in data


class TestAgentListCommand:
    """Tests for agent-list command."""

    def test_list_all_agents(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["agent-list"])
        assert result.exit_code == 0

    def test_list_by_owner(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["agent-list", "--owner", MOCK_OWNER_ADDRESS])
        assert result.exit_code == 0

    def test_list_json_output(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["agent-list", "--json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "items" in data
        assert "total" in data


class TestDidResolveCommand:
    """Tests for did-resolve command."""

    def test_resolve_known_did(self, mock_connect: MockClawChainClient) -> None:
        did = f"did:clawchain:{MOCK_AGENT_ID}"
        result = runner.invoke(app, ["did-resolve", did])
        assert result.exit_code == 0

    def test_resolve_unknown_did(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["did-resolve", "did:clawchain:unknown"])
        assert result.exit_code != 0

    def test_resolve_json_output(self, mock_connect: MockClawChainClient) -> None:
        did = f"did:clawchain:{MOCK_AGENT_ID}"
        result = runner.invoke(app, ["did-resolve", did, "--json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "id" in data


class TestBalanceCommand:
    """Tests for balance command."""

    def test_get_balance(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["balance", MOCK_OWNER_ADDRESS])
        assert result.exit_code == 0

    def test_balance_json_output(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["balance", MOCK_OWNER_ADDRESS, "--json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "free" in data
        assert "total" in data


class TestReputationCommand:
    """Tests for reputation command."""

    def test_get_reputation(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["reputation", MOCK_OWNER_ADDRESS])
        assert result.exit_code == 0

    def test_reputation_not_found(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["reputation", "5FHneW46xGXgs5mUiveU4sbTy"])
        assert result.exit_code != 0

    def test_reputation_json_output(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["reputation", MOCK_OWNER_ADDRESS, "--json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "score" in data


class TestQuotaCommand:
    """Tests for quota command."""

    def test_get_quota(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["quota", MOCK_OWNER_ADDRESS])
        assert result.exit_code == 0

    def test_quota_not_found(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["quota", "5FHneW46xGXgs5mUiveU4sbTy"])
        assert result.exit_code != 0

    def test_quota_json_output(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["quota", MOCK_OWNER_ADDRESS, "--json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert "remaining" in data
        assert "tier" in data


class TestLeaderboardCommand:
    """Tests for leaderboard command."""

    def test_get_leaderboard(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["leaderboard"])
        assert result.exit_code == 0

    def test_leaderboard_with_limit(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["leaderboard", "--limit", "5"])
        assert result.exit_code == 0

    def test_leaderboard_json_output(self, mock_connect: MockClawChainClient) -> None:
        result = runner.invoke(app, ["leaderboard", "--json"])
        assert result.exit_code == 0
        data = json.loads(result.output)
        assert isinstance(data, list)
