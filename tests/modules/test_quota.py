"""Tests for QuotaModule."""

from __future__ import annotations

import pytest

from clawchain_sdk.errors import InvalidArgumentError
from clawchain_sdk.testing import MOCK_OWNER_ADDRESS, create_mock_client
from clawchain_sdk.testing.mock_client import MockClawChainClient
from clawchain_sdk.types.quota import GasEstimate, QuotaInfo

UNKNOWN_ACCOUNT = "5FHneW46xGXgs5mUiveU4sbTyGBzmstUspZC92UhjJM694ty"


class TestGetQuota:
    """Tests for QuotaModule.get_quota."""

    async def test_returns_quota_info(self, mock_client: MockClawChainClient) -> None:
        quota = await mock_client.quota.get_quota(MOCK_OWNER_ADDRESS)
        assert quota is not None
        assert isinstance(quota, QuotaInfo)
        assert quota.account_id == MOCK_OWNER_ADDRESS
        assert quota.remaining == 1_000_000
        assert quota.limit == 5_000_000
        assert quota.tier == "Standard"

    async def test_returns_none_for_unknown(
        self, mock_client: MockClawChainClient
    ) -> None:
        quota = await mock_client.quota.get_quota(UNKNOWN_ACCOUNT)
        assert quota is None

    async def test_empty_account_id_raises(
        self, mock_client: MockClawChainClient
    ) -> None:
        with pytest.raises(InvalidArgumentError):
            await mock_client.quota.get_quota("")


class TestHasQuota:
    """Tests for QuotaModule.has_quota."""

    async def test_returns_true_when_sufficient(
        self, mock_client: MockClawChainClient
    ) -> None:
        result = await mock_client.quota.has_quota(MOCK_OWNER_ADDRESS, 500_000)
        assert result is True

    async def test_returns_false_when_insufficient(
        self, mock_client: MockClawChainClient
    ) -> None:
        result = await mock_client.quota.has_quota(MOCK_OWNER_ADDRESS, 2_000_000)
        assert result is False

    async def test_returns_false_for_unknown_account(
        self, mock_client: MockClawChainClient
    ) -> None:
        result = await mock_client.quota.has_quota(UNKNOWN_ACCOUNT, 1000)
        assert result is False

    async def test_empty_account_raises(self, mock_client: MockClawChainClient) -> None:
        with pytest.raises(InvalidArgumentError):
            await mock_client.quota.has_quota("", 1000)

    async def test_negative_gas_raises(self, mock_client: MockClawChainClient) -> None:
        with pytest.raises(InvalidArgumentError):
            await mock_client.quota.has_quota(MOCK_OWNER_ADDRESS, -1)

    async def test_exact_remaining_returns_true(
        self, mock_client: MockClawChainClient
    ) -> None:
        result = await mock_client.quota.has_quota(MOCK_OWNER_ADDRESS, 1_000_000)
        assert result is True


class TestEstimate:
    """Tests for QuotaModule.estimate."""

    def test_estimate_agent_register(self, mock_client: MockClawChainClient) -> None:
        est = mock_client.quota.estimate("agent.register")
        assert isinstance(est, GasEstimate)
        assert est.operation == "agent.register"
        assert est.estimated_gas == 500_000
        assert est.estimated_fee_clw == 500_000 * 1_000_000
        assert est.confidence == "high"

    def test_estimate_all_operations(self, mock_client: MockClawChainClient) -> None:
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
            est = mock_client.quota.estimate(op)  # type: ignore[arg-type]
            assert est.estimated_gas > 0
            assert est.estimated_fee_clw > 0

    def test_unknown_operation_raises(self, mock_client: MockClawChainClient) -> None:
        with pytest.raises(InvalidArgumentError):
            mock_client.quota.estimate("unknown.op")  # type: ignore[arg-type]


class TestGetUsageHistory:
    """Tests for QuotaModule.get_usage_history."""

    async def test_returns_empty_phase1(self, mock_client: MockClawChainClient) -> None:
        result = await mock_client.quota.get_usage_history(MOCK_OWNER_ADDRESS)
        assert result.items == []
        assert result.total == 0
        assert result.has_more is False

    async def test_empty_account_raises(self, mock_client: MockClawChainClient) -> None:
        with pytest.raises(InvalidArgumentError):
            await mock_client.quota.get_usage_history("")
