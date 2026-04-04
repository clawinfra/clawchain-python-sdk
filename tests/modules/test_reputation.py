"""Tests for ReputationModule."""

from __future__ import annotations

import pytest

from clawchain_sdk.errors import InvalidArgumentError
from clawchain_sdk.testing import (
    MOCK_AGENT_ID,
    MOCK_OWNER_ADDRESS,
    create_mock_client,
    mock_agent_list,
)
from clawchain_sdk.testing.mock_client import MockClawChainClient
from clawchain_sdk.types.reputation import ReputationInfo, ReputationRanking

UNKNOWN_ACCOUNT = "5FHneW46xGXgs5mUiveU4sbTyGBzmstUspZC92UhjJM694ty"


class TestGetReputation:
    """Tests for ReputationModule.get_reputation."""

    async def test_returns_reputation_info(
        self, mock_client: MockClawChainClient
    ) -> None:
        rep = await mock_client.reputation.get_reputation(MOCK_OWNER_ADDRESS)
        assert rep is not None
        assert isinstance(rep, ReputationInfo)
        assert rep.account_id == MOCK_OWNER_ADDRESS
        assert rep.score == 8500
        assert rep.positive_count == 42
        assert rep.negative_count == 3
        assert rep.total_interactions == 45

    async def test_returns_none_for_unknown(
        self, mock_client: MockClawChainClient
    ) -> None:
        rep = await mock_client.reputation.get_reputation(UNKNOWN_ACCOUNT)
        assert rep is None

    async def test_empty_account_id_raises(
        self, mock_client: MockClawChainClient
    ) -> None:
        with pytest.raises(InvalidArgumentError):
            await mock_client.reputation.get_reputation("")


class TestGetAgentReputation:
    """Tests for ReputationModule.get_agent_reputation."""

    async def test_returns_reputation_via_owner(
        self, mock_client: MockClawChainClient
    ) -> None:
        # Agent's owner has reputation, should return it
        rep = await mock_client.reputation.get_agent_reputation(MOCK_AGENT_ID)
        assert rep is not None
        assert rep.score == 8500

    async def test_empty_agent_id_raises(
        self, mock_client: MockClawChainClient
    ) -> None:
        with pytest.raises(InvalidArgumentError):
            await mock_client.reputation.get_agent_reputation("")

    async def test_unknown_agent_returns_none(
        self, mock_client: MockClawChainClient
    ) -> None:
        rep = await mock_client.reputation.get_agent_reputation("0x" + "00" * 32)
        assert rep is None


class TestGetHistory:
    """Tests for ReputationModule.get_history."""

    async def test_returns_empty_phase1(self, mock_client: MockClawChainClient) -> None:
        result = await mock_client.reputation.get_history(MOCK_OWNER_ADDRESS)
        assert result.items == []
        assert result.total == 0
        assert result.has_more is False

    async def test_empty_account_raises(self, mock_client: MockClawChainClient) -> None:
        with pytest.raises(InvalidArgumentError):
            await mock_client.reputation.get_history("")


class TestGetLeaderboard:
    """Tests for ReputationModule.get_leaderboard."""

    async def test_returns_rankings(self, mock_client: MockClawChainClient) -> None:
        rankings = await mock_client.reputation.get_leaderboard(10)
        assert len(rankings) == 1  # Only one reputation in mock
        assert isinstance(rankings[0], ReputationRanking)
        assert rankings[0].rank == 1
        assert rankings[0].score == 8500

    async def test_rankings_are_sorted_by_score(self) -> None:
        client = create_mock_client(
            agents=mock_agent_list,
            reputations={
                "5GrwABC": {
                    "account_id": "5GrwABC",
                    "score": 7000,
                    "positive_count": 20,
                    "negative_count": 5,
                    "total_interactions": 25,
                    "last_updated_block": 100,
                },
                "5GrwDEF": {
                    "account_id": "5GrwDEF",
                    "score": 9000,
                    "positive_count": 50,
                    "negative_count": 2,
                    "total_interactions": 52,
                    "last_updated_block": 200,
                },
                "5GrwGHI": {
                    "account_id": "5GrwGHI",
                    "score": 5000,
                    "positive_count": 10,
                    "negative_count": 8,
                    "total_interactions": 18,
                    "last_updated_block": 150,
                },
            },
        )
        rankings = await client.reputation.get_leaderboard(10)
        assert len(rankings) == 3
        # Should be sorted descending
        assert rankings[0].score >= rankings[1].score >= rankings[2].score
        assert rankings[0].rank == 1
        assert rankings[1].rank == 2
        assert rankings[2].rank == 3

    async def test_limit_is_respected(self) -> None:
        client = create_mock_client(
            reputations={
                f"5Grw{i:03d}": {
                    "account_id": f"5Grw{i:03d}",
                    "score": i * 100,
                    "positive_count": i,
                    "negative_count": 0,
                    "total_interactions": i,
                    "last_updated_block": i,
                }
                for i in range(1, 11)
            },
        )
        rankings = await client.reputation.get_leaderboard(5)
        assert len(rankings) == 5

    async def test_empty_returns_empty_list(self) -> None:
        empty_client = create_mock_client()
        rankings = await empty_client.reputation.get_leaderboard(10)
        assert rankings == []
