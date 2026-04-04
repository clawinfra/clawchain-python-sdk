"""Mock ClawChain client for testing without network connections."""

from __future__ import annotations

from clawchain_sdk.modules.agent import AgentModule
from clawchain_sdk.modules.quota import QuotaModule
from clawchain_sdk.modules.reputation import ReputationModule
from clawchain_sdk.modules.token import TokenModule
from clawchain_sdk.testing.mock_api import MockSubstrateInterface, create_mock_substrate
from clawchain_sdk.types.agent import AgentInfo
from clawchain_sdk.types.common import HealthStatus
from clawchain_sdk.types.quota import QuotaInfo
from clawchain_sdk.types.reputation import ReputationInfo
from clawchain_sdk.types.token import TokenBalance
from clawchain_sdk.utils.logger import Logger, noop_logger


class MockClawChainClient:
    """
    Mock client for testing — same interface as ClawChainClient.

    No WebSocket connection needed.
    """

    def __init__(
        self,
        substrate: MockSubstrateInterface,
        block_number: int = 42,
        chain_name: str = "ClawChain Testnet",
        logger: Logger | None = None,
    ) -> None:
        """Initialize mock client with a pre-configured mock substrate."""
        self._substrate = substrate
        self._block_number = block_number
        self._chain_name = chain_name
        self._logger = logger or noop_logger
        self._connected = True

        self.agent = AgentModule(substrate, self._logger)  # type: ignore[arg-type]
        self.reputation = ReputationModule(substrate, self._logger)  # type: ignore[arg-type]
        self.quota = QuotaModule(substrate, self._logger)  # type: ignore[arg-type]
        self.token = TokenModule(substrate, self._logger)  # type: ignore[arg-type]

    async def health(self) -> HealthStatus:
        """Return mock health status."""
        return HealthStatus(
            connected=True,
            block_number=self._block_number,
            block_hash="0x" + "aa" * 32,
            peers_count=4,
            is_syncing=False,
            node_version="0.1.0",
            chain_name=self._chain_name,
        )

    def is_connected(self) -> bool:
        """Returns True (mock is always connected)."""
        return self._connected

    async def disconnect(self) -> None:
        """Mark as disconnected."""
        self._connected = False


def create_mock_client(
    agents: list[AgentInfo] | None = None,
    reputations: dict[str, ReputationInfo | dict] | None = None,  # type: ignore[type-arg]
    quotas: dict[str, QuotaInfo | dict] | None = None,  # type: ignore[type-arg]
    balances: dict[str, TokenBalance | dict] | None = None,  # type: ignore[type-arg]
    block_number: int = 42,
    chain_name: str = "ClawChain Testnet",
    logger: Logger | None = None,
) -> MockClawChainClient:
    """
    Create a mock ClawChain client for use in tests.

    No WebSocket connection needed. Pre-configure with fixtures.

    Args:
        agents: List of AgentInfo fixtures.
        reputations: Map of account_id → ReputationInfo (or dict).
        quotas: Map of account_id → QuotaInfo (or dict).
        balances: Map of address → TokenBalance (or dict).
        block_number: Mock block number.
        chain_name: Mock chain name.
        logger: Optional logger (defaults to noop).

    Returns:
        A configured MockClawChainClient.
    """
    # Normalize reputation dicts → ReputationInfo
    typed_reputations: dict[str, ReputationInfo] = {}
    for k, v in (reputations or {}).items():
        if isinstance(v, dict):
            typed_reputations[k] = ReputationInfo(**v)
        else:
            typed_reputations[k] = v

    # Normalize quota dicts → QuotaInfo
    typed_quotas: dict[str, QuotaInfo] = {}
    for k, v in (quotas or {}).items():
        if isinstance(v, dict):
            typed_quotas[k] = QuotaInfo(**v)
        else:
            typed_quotas[k] = v

    # Normalize balance dicts → TokenBalance
    typed_balances: dict[str, TokenBalance] = {}
    for k, v in (balances or {}).items():
        if isinstance(v, dict):
            typed_balances[k] = TokenBalance(**v)
        else:
            typed_balances[k] = v

    substrate = create_mock_substrate(
        agents=agents,
        reputations=typed_reputations,
        quotas=typed_quotas,
        balances=typed_balances,
        block_number=block_number,
        chain_name=chain_name,
    )

    return MockClawChainClient(
        substrate=substrate,
        block_number=block_number,
        chain_name=chain_name,
        logger=logger,
    )
