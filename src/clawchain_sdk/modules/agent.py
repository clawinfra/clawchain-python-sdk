"""Agent registry and DID module."""

from __future__ import annotations

import asyncio
from typing import Any, Optional

from clawchain_sdk.errors import AgentNotFoundError, InvalidArgumentError
from clawchain_sdk.types.agent import (
    AgentId,
    AgentInfo,
    RegisterAgentParams,
    UpdateAgentParams,
)
from clawchain_sdk.types.common import PagedResult, PaginationOpts
from clawchain_sdk.utils.codec import decode_agent_info
from clawchain_sdk.utils.logger import Logger


class AgentModule:
    """Agent registry and DID module."""

    def __init__(self, substrate: Any, logger: Logger) -> None:
        """Initialize the AgentModule with a substrate interface and logger."""
        self._substrate = substrate
        self._logger = logger

    async def get_owner_agents(self, owner_address: str) -> list[AgentId]:
        """
        Get all agent IDs owned by the given address.

        Storage: agentRegistry.ownerAgents(address)

        Raises:
            InvalidArgumentError: if owner_address is empty.
        """
        if not owner_address:
            raise InvalidArgumentError("owner_address must not be empty")

        self._logger.debug("get_owner_agents", {"owner": owner_address})
        result = await asyncio.to_thread(
            self._substrate.query,
            "AgentRegistry",
            "OwnerAgents",
            [owner_address],
        )

        if result is None or (hasattr(result, "value") and result.value is None):
            return []

        # result may be a list-like or have .value as list
        value = result.value if hasattr(result, "value") else result
        if value is None:
            return []
        return list(value)

    async def get_agent(self, agent_id: AgentId) -> AgentInfo | None:
        """
        Get full agent details by ID.

        Storage: agentRegistry.agentRegistry(agentId)

        Raises:
            InvalidArgumentError: if agent_id is empty.
        """
        if not agent_id:
            raise InvalidArgumentError("agent_id must not be empty")

        self._logger.debug("get_agent", {"agent_id": agent_id})
        result = await asyncio.to_thread(
            self._substrate.query,
            "AgentRegistry",
            "AgentRegistry",
            [agent_id],
        )

        if result is None or not result:
            return None

        value = result.value if hasattr(result, "value") else result
        if value is None:
            return None

        return decode_agent_info(agent_id, value)

    async def require_agent(self, agent_id: AgentId) -> AgentInfo:
        """
        Get agent details, raising AgentNotFoundError if not found.

        Raises:
            AgentNotFoundError: if the agent does not exist on-chain.
        """
        agent = await self.get_agent(agent_id)
        if agent is None:
            raise AgentNotFoundError(agent_id)
        return agent

    async def list_agents_by_owner(
        self,
        owner_address: str,
        opts: PaginationOpts | None = None,
    ) -> PagedResult[AgentInfo]:
        """List agents owned by an address with pagination."""
        if not owner_address:
            raise InvalidArgumentError("owner_address must not be empty")

        opts = opts or PaginationOpts()
        agent_ids = await self.get_owner_agents(owner_address)

        # Apply pagination
        total = len(agent_ids)
        page_ids = agent_ids[opts.offset : opts.offset + opts.limit]

        items: list[AgentInfo] = []
        for aid in page_ids:
            info = await self.get_agent(aid)
            if info is not None:
                items.append(info)

        has_more = (opts.offset + opts.limit) < total
        return PagedResult(
            items=items,
            total=total,
            has_more=has_more,
            next_cursor=str(opts.offset + opts.limit) if has_more else None,
        )

    async def resolve_did(self, did: str) -> AgentInfo | None:
        """
        Resolve a DID string to agent info.

        Storage: agentDid.didRegistry(did)

        Raises:
            InvalidArgumentError: if did is empty.
        """
        if not did:
            raise InvalidArgumentError("did must not be empty")

        self._logger.debug("resolve_did", {"did": did})
        result = await asyncio.to_thread(
            self._substrate.query,
            "AgentDid",
            "DidRegistry",
            [did],
        )

        if result is None or not result:
            return None

        value = result.value if hasattr(result, "value") else result
        if value is None:
            return None

        # The did registry returns the agent info directly (indexed by DID)
        # Extract agent_id from the did string or from the value
        agent_id = value.get("id", did.replace("did:clawchain:", ""))
        return decode_agent_info(agent_id, value)

    async def list_agents(
        self,
        opts: PaginationOpts | None = None,
    ) -> PagedResult[AgentInfo]:
        """List all agents with pagination (scans all storage entries)."""
        opts = opts or PaginationOpts()

        results = await asyncio.to_thread(
            self._substrate.query_map,
            "AgentRegistry",
            "AgentRegistry",
        )

        all_agents: list[AgentInfo] = []
        for entry in results:
            try:
                key, value = entry
                agent_id = str(key)
                agent_info = decode_agent_info(
                    agent_id, value.value if hasattr(value, "value") else value
                )
                all_agents.append(agent_info)
            except Exception as e:
                self._logger.warn("Failed to decode agent entry", {"error": str(e)})

        total = len(all_agents)
        page = all_agents[opts.offset : opts.offset + opts.limit]
        has_more = (opts.offset + opts.limit) < total

        return PagedResult(
            items=page,
            total=total,
            has_more=has_more,
            next_cursor=str(opts.offset + opts.limit) if has_more else None,
        )

    # ── Phase 2 stubs ─────────────────────────────

    async def register(self, params: RegisterAgentParams, signer: object) -> None:
        """Register a new agent. Phase 2 — raises NotImplementedError."""
        raise NotImplementedError(
            "register() is available in Phase 2 (write API). Use clawchain-sdk >= 0.2.0"
        )

    async def update(
        self, agent_id: AgentId, params: UpdateAgentParams, signer: object
    ) -> None:
        """Update agent metadata. Phase 2 — raises NotImplementedError."""
        raise NotImplementedError(
            "update() is available in Phase 2 (write API). Use clawchain-sdk >= 0.2.0"
        )

    async def deactivate(self, agent_id: AgentId, signer: object) -> None:
        """Deactivate an agent. Phase 2 — raises NotImplementedError."""
        raise NotImplementedError(
            "deactivate() is available in Phase 2 (write API). Use clawchain-sdk >= 0.2.0"
        )
