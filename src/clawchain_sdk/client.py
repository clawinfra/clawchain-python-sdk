"""ClawChain SDK main client."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any, Optional

from clawchain_sdk.errors import ConnectionError as ClawConnectionError
from clawchain_sdk.errors import TimeoutError as ClawTimeoutError
from clawchain_sdk.modules.agent import AgentModule
from clawchain_sdk.modules.quota import QuotaModule
from clawchain_sdk.modules.reputation import ReputationModule
from clawchain_sdk.modules.token import TokenModule
from clawchain_sdk.types.common import HealthStatus
from clawchain_sdk.utils.logger import Logger, noop_logger


@dataclass(frozen=True)
class ConnectOptions:
    """Options for establishing a ClawChain connection."""

    endpoint: str  # e.g. "wss://testnet.clawchain.win:9944"
    timeout_ms: int = 30_000
    reconnect: bool = True
    max_reconnect_attempts: int = 5
    logger: Logger = field(default_factory=lambda: noop_logger)


class ClawChainClient:
    """
    Main ClawChain SDK client.

    Instantiate via ``await ClawChainClient.connect(opts)``.
    """

    def __init__(self, substrate: Any, opts: ConnectOptions) -> None:
        """Private constructor — use ClawChainClient.connect()."""
        self._substrate = substrate
        self._logger = opts.logger
        self._timeout_ms = opts.timeout_ms
        self._opts = opts
        self.agent = AgentModule(substrate, self._logger)
        self.reputation = ReputationModule(substrate, self._logger)
        self.quota = QuotaModule(substrate, self._logger)
        self.token = TokenModule(substrate, self._logger)

    @classmethod
    async def connect(cls, opts: ConnectOptions) -> "ClawChainClient":  # pragma: no cover
        """
        Connect to a ClawChain node.

        Raises:
            ConnectionError: if connection cannot be established.
        """
        try:
            from substrateinterface import SubstrateInterface  # type: ignore[import]

            substrate = await asyncio.to_thread(
                SubstrateInterface,
                url=opts.endpoint,
            )
            opts.logger.info("Connected to ClawChain node", {"endpoint": opts.endpoint})
            return cls(substrate, opts)
        except ImportError as e:
            raise ClawConnectionError(
                "substrate-interface is not installed. "
                "Install it with: pip install substrate-interface",
                cause=e,
            ) from e
        except Exception as e:
            raise ClawConnectionError(
                f"Failed to connect to {opts.endpoint}: {e}",
                cause=e,
            ) from e

    async def disconnect(self) -> None:  # pragma: no cover
        """Disconnect from the node and clean up."""
        try:
            if hasattr(self._substrate, "close"):
                await asyncio.to_thread(self._substrate.close)
            self._logger.info("Disconnected from ClawChain node")
        except Exception as e:
            self._logger.warn("Error during disconnect", {"error": str(e)})

    async def health(self) -> HealthStatus:  # pragma: no cover
        """
        Check node health and sync status.

        Raises:
            TimeoutError: if health check times out.
            ConnectionError: if health check fails.
        """
        try:
            block_hash: str = ""
            block_number = 0
            peers_count = 0
            is_syncing = False
            node_version = ""
            chain_name = ""

            async def _do_health() -> HealthStatus:
                nonlocal block_hash, block_number, peers_count, is_syncing
                nonlocal node_version, chain_name

                health_data = await asyncio.to_thread(
                    self._substrate.rpc_request,
                    "system_health",
                    [],
                )
                result = health_data.get("result", health_data)
                peers_count = int(result.get("peers", 0))
                is_syncing = bool(result.get("isSyncing", False))

                try:
                    bn = await asyncio.to_thread(self._substrate.get_block_number)
                    block_number = int(bn) if bn is not None else 0
                except Exception:
                    block_number = 0

                try:
                    chain_name = await asyncio.to_thread(self._substrate.get_chain)
                    chain_name = str(chain_name) if chain_name is not None else ""
                except Exception:
                    chain_name = ""

                try:
                    node_version = await asyncio.to_thread(self._substrate.get_node_version)
                    node_version = str(node_version) if node_version is not None else ""
                except Exception:
                    node_version = ""

                block_hash = "0x" + "00" * 32  # placeholder

                return HealthStatus(
                    connected=True,
                    block_number=block_number,
                    block_hash=block_hash,
                    peers_count=peers_count,
                    is_syncing=is_syncing,
                    node_version=node_version,
                    chain_name=chain_name,
                )

            timeout_secs = self._timeout_ms / 1000
            return await asyncio.wait_for(_do_health(), timeout=timeout_secs)

        except asyncio.TimeoutError as e:
            raise ClawTimeoutError("health", self._timeout_ms) from e
        except (ClawTimeoutError, ClawConnectionError):
            raise
        except Exception as e:
            raise ClawConnectionError(f"Health check failed: {e}", cause=e) from e

    def is_connected(self) -> bool:  # pragma: no cover
        """Returns True if WebSocket connection is open."""
        if hasattr(self._substrate, "websocket") and self._substrate.websocket:
            return bool(getattr(self._substrate.websocket, "connected", False))
        # Fallback: substrate-interface doesn't always expose this cleanly
        return hasattr(self._substrate, "url")

    def get_substrate(self) -> Any:
        """Escape hatch: access raw substrate-interface instance."""
        return self._substrate

    async def __aenter__(self) -> "ClawChainClient":
        """Support async context manager."""
        return self

    async def __aexit__(self, *args: Any) -> None:
        """Auto-disconnect on context exit."""
        await self.disconnect()
