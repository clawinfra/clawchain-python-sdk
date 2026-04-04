"""Fake substrate interface for testing without network connections."""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock

from clawchain_sdk.types.agent import AgentId, AgentInfo
from clawchain_sdk.types.quota import QuotaInfo
from clawchain_sdk.types.reputation import ReputationInfo
from clawchain_sdk.types.token import TokenBalance


class MockSubstrateInterface:
    """
    Mock substrate interface that returns pre-configured data.

    Mimics the subset of SubstrateInterface API used by SDK modules.
    """

    def __init__(
        self,
        agents: list[AgentInfo] | None = None,
        reputations: dict[str, ReputationInfo] | None = None,
        quotas: dict[str, QuotaInfo] | None = None,
        balances: dict[str, TokenBalance] | None = None,
        block_number: int = 42,
        chain_name: str = "ClawChain Testnet",
        node_version: str = "0.1.0",
    ) -> None:
        self._agents: dict[AgentId, AgentInfo] = {}
        self._agent_id_by_did: dict[str, AgentId] = {}
        self._owner_agents: dict[str, list[AgentId]] = {}
        self._reputations: dict[str, ReputationInfo] = reputations or {}
        self._quotas: dict[str, QuotaInfo] = quotas or {}
        self._balances: dict[str, TokenBalance] = balances or {}
        self._block_number = block_number
        self._chain_name = chain_name
        self._node_version = node_version

        # Index agents
        for agent in agents or []:
            self._agents[agent.id] = agent
            self._agent_id_by_did[agent.did] = agent.id
            if agent.owner not in self._owner_agents:
                self._owner_agents[agent.owner] = []
            self._owner_agents[agent.owner].append(agent.id)

    def query(
        self,
        module: str,
        storage_function: str,
        params: list[Any] | None = None,
    ) -> Any:
        """Mock storage query."""
        params = params or []
        key = (module.lower(), storage_function.lower())

        if key == ("agentregistry", "agentregistry"):
            agent_id = params[0] if params else None
            agent = self._agents.get(agent_id)  # type: ignore[arg-type]
            if agent is None:
                return _NoneResult()
            return _DictResult(agent.model_dump())

        if key == ("agentregistry", "owneragents"):
            owner = params[0] if params else None
            ids = self._owner_agents.get(owner, [])  # type: ignore[arg-type]
            return _ListResult(ids)

        if key == ("agentdid", "didregistry"):
            did = params[0] if params else None
            agent_id = self._agent_id_by_did.get(did)  # type: ignore[arg-type]
            if agent_id is None:
                return _NoneResult()
            agent = self._agents.get(agent_id)
            if agent is None:
                return _NoneResult()
            return _DictResult(agent.model_dump())

        if key == ("reputation", "reputations"):
            account_id = params[0] if params else None
            rep = self._reputations.get(account_id)  # type: ignore[arg-type]
            if rep is None:
                return _NoneResult()
            return _DictResult(rep.model_dump())

        if key == ("gasquota", "agentquotas"):
            account_id = params[0] if params else None
            quota = self._quotas.get(account_id)  # type: ignore[arg-type]
            if quota is None:
                return _NoneResult()
            return _DictResult(quota.model_dump())

        if key == ("system", "account"):
            address = params[0] if params else None
            balance = self._balances.get(address)  # type: ignore[arg-type]
            if balance is None:
                return _DictResult({"data": {"free": 0, "reserved": 0, "frozen": 0}})
            return _DictResult({"data": balance.model_dump()})

        if key == ("balances", "totalissuance"):
            total = sum(b.total for b in self._balances.values())
            return _IntResult(total)

        return _NoneResult()

    def query_map(
        self,
        module: str,
        storage_function: str,
        params: list[Any] | None = None,
    ) -> list[Any]:
        """Mock storage query_map (iterates all entries)."""
        params = params or []
        key = (module.lower(), storage_function.lower())

        if key == ("agentregistry", "agentregistry"):
            return [
                _KeyValueResult(agent_id, agent.model_dump())
                for agent_id, agent in self._agents.items()
            ]

        if key == ("reputation", "reputations"):
            return [
                _KeyValueResult(account_id, rep.model_dump())
                for account_id, rep in self._reputations.items()
            ]

        return []

    def get_block_number(self) -> int:
        """Return the mock block number."""
        return self._block_number

    def get_chain(self) -> str:
        """Return the mock chain name."""
        return self._chain_name

    def get_node_version(self) -> str:
        """Return the mock node version."""
        return self._node_version

    def rpc_request(self, method: str, params: list[Any] | None = None) -> Any:
        """Mock RPC request."""
        params = params or []
        if method == "system_health":
            return {
                "peers": 4,
                "isSyncing": False,
                "shouldHavePeers": True,
            }
        if method == "chain_getBlock":
            return {
                "block": {
                    "header": {
                        "number": hex(self._block_number),
                        "hash": "0x" + "aa" * 32,
                        "parentHash": "0x" + "bb" * 32,
                        "stateRoot": "0x" + "cc" * 32,
                        "extrinsicsRoot": "0x" + "dd" * 32,
                    },
                    "extrinsics": [],
                }
            }
        return {}


class _NoneResult:
    """Represents a None/empty storage result."""

    value = None

    def __bool__(self) -> bool:
        return False


class _DictResult:
    """Represents a dict storage result."""

    def __init__(self, data: dict) -> None:  # type: ignore[type-arg]
        self.value = data

    def __bool__(self) -> bool:
        return True


class _ListResult:
    """Represents a list storage result."""

    def __init__(self, data: list) -> None:  # type: ignore[type-arg]
        self.value = data

    def __iter__(self):  # type: ignore[override]
        return iter(self.value)

    def __bool__(self) -> bool:
        return bool(self.value)


class _IntResult:
    """Represents an integer storage result."""

    def __init__(self, data: int) -> None:
        self.value = data

    def __int__(self) -> int:
        return self.value

    def __bool__(self) -> bool:
        return True


class _KeyValueResult:
    """Represents a key-value pair from query_map."""

    def __init__(self, key: Any, value: dict) -> None:  # type: ignore[type-arg]
        self.key = key
        self.value = value

    def __iter__(self):  # type: ignore[override]
        return iter((self.key, _DictResult(self.value)))


def create_mock_substrate(
    agents: list[AgentInfo] | None = None,
    reputations: dict[str, ReputationInfo] | None = None,
    quotas: dict[str, QuotaInfo] | None = None,
    balances: dict[str, TokenBalance] | None = None,
    block_number: int = 42,
    chain_name: str = "ClawChain Testnet",
) -> MockSubstrateInterface:
    """Create a configured mock substrate interface."""
    return MockSubstrateInterface(
        agents=agents,
        reputations=reputations,
        quotas=quotas,
        balances=balances,
        block_number=block_number,
        chain_name=chain_name,
    )
