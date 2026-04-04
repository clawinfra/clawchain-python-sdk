"""Reputation pallet query module."""

from __future__ import annotations

import asyncio
from typing import Any

from clawchain_sdk.errors import InvalidArgumentError
from clawchain_sdk.types.agent import AgentId
from clawchain_sdk.types.common import PagedResult, PaginationOpts
from clawchain_sdk.types.reputation import (
    HistoryOpts,
    ReputationEvent,
    ReputationInfo,
    ReputationRanking,
)
from clawchain_sdk.utils.codec import decode_reputation_info
from clawchain_sdk.utils.logger import Logger


class ReputationModule:
    """Reputation pallet queries."""

    def __init__(self, substrate: Any, logger: Logger) -> None:
        """Initialize the ReputationModule with a substrate interface and logger."""
        self._substrate = substrate
        self._logger = logger

    async def get_reputation(self, account_id: str) -> ReputationInfo | None:
        """
        Get current reputation score for an account.

        Storage: reputation.reputations(accountId)

        Raises:
            InvalidArgumentError: if account_id is empty.
        """
        if not account_id:
            raise InvalidArgumentError("account_id must not be empty")

        self._logger.debug("get_reputation", {"account_id": account_id})
        result = await asyncio.to_thread(
            self._substrate.query,
            "Reputation",
            "Reputations",
            [account_id],
        )

        if result is None or not result:
            return None

        value = result.value if hasattr(result, "value") else result
        if value is None:
            return None

        return decode_reputation_info(account_id, value)

    async def get_agent_reputation(self, agent_id: AgentId) -> ReputationInfo | None:
        """
        Get reputation for an agent (looks up owner address then fetches).

        Raises:
            InvalidArgumentError: if agent_id is empty.
        """
        if not agent_id:
            raise InvalidArgumentError("agent_id must not be empty")

        # First get the agent to find the owner
        agent_result = await asyncio.to_thread(
            self._substrate.query,
            "AgentRegistry",
            "AgentRegistry",
            [agent_id],
        )

        if agent_result is not None and agent_result:
            value = agent_result.value if hasattr(agent_result, "value") else agent_result
            if value and isinstance(value, dict):
                owner = value.get("owner", "")
                if owner:
                    return await self.get_reputation(owner)

        # Fall back to using agent_id directly as account_id
        return await self.get_reputation(agent_id)

    async def get_history(
        self,
        account_id: str,
        opts: HistoryOpts | None = None,
    ) -> PagedResult[ReputationEvent]:
        """
        Get historical reputation events. Phase 1 returns empty.

        Raises:
            InvalidArgumentError: if account_id is empty.
        """
        if not account_id:
            raise InvalidArgumentError("account_id must not be empty")

        # Phase 1: no history available
        return PagedResult(items=[], total=0, has_more=False, next_cursor=None)

    async def get_leaderboard(self, limit: int = 10) -> list[ReputationRanking]:
        """Get top accounts by reputation score."""
        results = await asyncio.to_thread(
            self._substrate.query_map,
            "Reputation",
            "Reputations",
        )

        all_entries: list[tuple[str, int]] = []
        for entry in results:
            try:
                key, value = entry
                account_id = str(key)
                data = value.value if hasattr(value, "value") else value
                score = int(data.get("score", 0)) if isinstance(data, dict) else 0
                all_entries.append((account_id, score))
            except Exception as e:
                self._logger.warn("Failed to decode reputation entry", {"error": str(e)})

        # Sort by score descending and take top N
        all_entries.sort(key=lambda x: x[1], reverse=True)
        top = all_entries[:limit]

        return [
            ReputationRanking(
                rank=i + 1,
                account_id=account_id,
                score=score,
            )
            for i, (account_id, score) in enumerate(top)
        ]
