"""Reputation test fixtures for the ClawChain SDK."""

from __future__ import annotations

from clawchain_sdk.testing.fixtures.agents import MOCK_OWNER_ADDRESS
from clawchain_sdk.types.reputation import ReputationInfo

mock_reputation = ReputationInfo(
    account_id=MOCK_OWNER_ADDRESS,
    score=8500,
    positive_count=42,
    negative_count=3,
    total_interactions=45,
    last_updated_block=200,
)

mock_reputations: dict[str, ReputationInfo] = {
    MOCK_OWNER_ADDRESS: mock_reputation,
}
