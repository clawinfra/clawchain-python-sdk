"""Quota test fixtures for the ClawChain SDK."""

from __future__ import annotations

from clawchain_sdk.testing.fixtures.agents import MOCK_OWNER_ADDRESS
from clawchain_sdk.types.quota import QuotaInfo

mock_quota = QuotaInfo(
    account_id=MOCK_OWNER_ADDRESS,
    remaining=1_000_000,
    limit=5_000_000,
    reset_block=1000,
    tier="Standard",
)

mock_quotas: dict[str, QuotaInfo] = {
    MOCK_OWNER_ADDRESS: mock_quota,
}
