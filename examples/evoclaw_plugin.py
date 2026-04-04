"""
EvoClaw plugin example — registers a ClawChain capability provider.

This plugin lets EvoClaw agents interact with ClawChain for:
- Agent identity management
- Reputation queries
- Token balance checks
- Gas quota management

Follows the EvoClaw plugin protocol (register_plugin / PluginCapability).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from clawchain_sdk import ClawChainClient, ConnectOptions


@dataclass
class ClawChainPluginConfig:
    """Configuration for the ClawChain EvoClaw plugin."""

    endpoint: str = "wss://testnet.clawchain.win:9944"
    timeout_ms: int = 30_000
    auto_reconnect: bool = True


class ClawChainPlugin:
    """
    EvoClaw plugin providing ClawChain blockchain capabilities.

    Usage in EvoClaw agent:
        from evoclaw_plugin import ClawChainPlugin, ClawChainPluginConfig

        plugin = ClawChainPlugin(ClawChainPluginConfig())
        await plugin.initialize()

        # Register with EvoClaw
        agent.register_plugin("clawchain", plugin)
    """

    PLUGIN_NAME = "clawchain"
    PLUGIN_VERSION = "1.0.0"
    CAPABILITIES = [
        "chain.health",
        "agent.query",
        "agent.resolve_did",
        "reputation.query",
        "reputation.leaderboard",
        "token.balance",
        "quota.check",
        "quota.estimate",
    ]

    def __init__(self, config: ClawChainPluginConfig | None = None) -> None:
        self._config = config or ClawChainPluginConfig()
        self._client: ClawChainClient | None = None

    async def initialize(self) -> None:
        """Connect to ClawChain. Called by EvoClaw during plugin registration."""
        self._client = await ClawChainClient.connect(
            ConnectOptions(
                endpoint=self._config.endpoint,
                timeout_ms=self._config.timeout_ms,
                reconnect=self._config.auto_reconnect,
            )
        )

    async def shutdown(self) -> None:
        """Disconnect cleanly. Called by EvoClaw during agent shutdown."""
        if self._client:
            await self._client.disconnect()
            self._client = None

    async def execute(self, capability: str, params: dict[str, Any]) -> Any:
        """
        Execute a capability. Called by EvoClaw's capability router.

        Args:
            capability: One of CAPABILITIES (e.g. "agent.query")
            params: Capability-specific parameters

        Returns:
            Capability-specific result (Pydantic model or dict)
        """
        assert self._client is not None, "Plugin not initialized"

        match capability:
            case "chain.health":
                return await self._client.health()

            case "agent.query":
                agent_id = params["agent_id"]
                return await self._client.agent.get_agent(agent_id)

            case "agent.resolve_did":
                did = params["did"]
                return await self._client.agent.resolve_did(did)

            case "reputation.query":
                account_id = params["account_id"]
                return await self._client.reputation.get_reputation(account_id)

            case "reputation.leaderboard":
                limit = params.get("limit", 10)
                return await self._client.reputation.get_leaderboard(limit)

            case "token.balance":
                address = params["address"]
                return await self._client.token.get_balance(address)

            case "quota.check":
                account_id = params["account_id"]
                estimated_gas = params.get("estimated_gas", 500_000)
                return await self._client.quota.has_quota(account_id, estimated_gas)

            case "quota.estimate":
                operation = params["operation"]
                return self._client.quota.estimate(operation)

            case _:
                raise ValueError(f"Unknown capability: {capability}")

    @property
    def metadata(self) -> dict[str, Any]:
        """Plugin metadata for EvoClaw registration."""
        return {
            "name": self.PLUGIN_NAME,
            "version": self.PLUGIN_VERSION,
            "capabilities": self.CAPABILITIES,
            "description": (
                "ClawChain blockchain integration for agent identity, "
                "reputation, and token management."
            ),
        }
