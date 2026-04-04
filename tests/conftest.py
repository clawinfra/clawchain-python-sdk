"""Shared pytest fixtures for ClawChain SDK tests."""

from __future__ import annotations

import pytest

from clawchain_sdk.testing import (
    MOCK_OWNER_ADDRESS,
    create_mock_client,
    mock_agent_list,
)
from clawchain_sdk.testing.mock_client import MockClawChainClient
from clawchain_sdk.types.token import TokenBalance


@pytest.fixture
def mock_client() -> MockClawChainClient:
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
