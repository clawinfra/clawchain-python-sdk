"""Testing utilities for ClawChain SDK — mock client and fixtures."""

from clawchain_sdk.testing.fixtures import (
    MOCK_AGENT_ID,
    MOCK_AGENT_ID_2,
    MOCK_OWNER_ADDRESS,
    mock_agent,
    mock_agent_list,
    mock_quota,
    mock_quotas,
    mock_reputation,
    mock_reputations,
)
from clawchain_sdk.testing.mock_client import MockClawChainClient, create_mock_client

__all__ = [
    "MOCK_AGENT_ID",
    "MOCK_AGENT_ID_2",
    "MOCK_OWNER_ADDRESS",
    "MockClawChainClient",
    "create_mock_client",
    "mock_agent",
    "mock_agent_list",
    "mock_quota",
    "mock_quotas",
    "mock_reputation",
    "mock_reputations",
]
