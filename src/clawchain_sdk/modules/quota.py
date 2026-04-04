"""Gas quota management module."""

from __future__ import annotations

import asyncio
from typing import Any

from clawchain_sdk.errors import InvalidArgumentError
from clawchain_sdk.types.common import PagedResult
from clawchain_sdk.types.quota import (
    GasEstimate,
    OperationType,
    QuotaHistoryOpts,
    QuotaInfo,
    QuotaUsageEvent,
)
from clawchain_sdk.utils.codec import decode_quota_info
from clawchain_sdk.utils.logger import Logger

# Hard-coded gas estimates per operation type (Phase 1 — static)
GAS_ESTIMATES: dict[str, int] = {
    "agent.register": 500_000,
    "agent.update": 200_000,
    "agent.deactivate": 100_000,
    "market.bid": 300_000,
    "market.complete": 250_000,
    "market.dispute": 400_000,
    "reputation.submit": 150_000,
}

# Base fee in CLW units per gas unit (1e-12 CLW per gas)
BASE_FEE_PER_GAS = 1_000_000


class QuotaModule:
    """Gas quota management module."""

    def __init__(self, substrate: Any, logger: Logger) -> None:
        """Initialize the QuotaModule with a substrate interface and logger."""
        self._substrate = substrate
        self._logger = logger

    async def get_quota(self, account_id: str) -> QuotaInfo | None:
        """
        Get current quota info for an account.

        Storage: gasQuota.agentQuotas(accountId)

        Raises:
            InvalidArgumentError: if account_id is empty.
        """
        if not account_id:
            raise InvalidArgumentError("account_id must not be empty")

        self._logger.debug("get_quota", {"account_id": account_id})
        result = await asyncio.to_thread(
            self._substrate.query,
            "GasQuota",
            "AgentQuotas",
            [account_id],
        )

        if result is None or not result:
            return None

        value = result.value if hasattr(result, "value") else result
        if value is None:
            return None

        return decode_quota_info(account_id, value)

    async def has_quota(self, account_id: str, estimated_gas: int) -> bool:
        """
        Check if account has enough quota for estimated gas cost.

        Raises:
            InvalidArgumentError: if account_id is empty or estimated_gas < 0.
        """
        if not account_id:
            raise InvalidArgumentError("account_id must not be empty")
        if estimated_gas < 0:
            raise InvalidArgumentError("estimated_gas must not be negative")

        quota = await self.get_quota(account_id)
        if quota is None:
            return False

        return quota.remaining >= estimated_gas

    def estimate(self, operation: OperationType) -> GasEstimate:
        """
        Estimate gas and fee for a given operation type.

        Phase 1: uses static estimates.

        Raises:
            InvalidArgumentError: if operation type is unknown.
        """
        gas = GAS_ESTIMATES.get(operation)
        if gas is None:
            valid = ", ".join(GAS_ESTIMATES.keys())
            raise InvalidArgumentError(
                f"Unknown operation type: {operation!r}. Valid operations: {valid}"
            )

        fee_clw = gas * BASE_FEE_PER_GAS

        return GasEstimate(
            operation=operation,
            estimated_gas=gas,
            estimated_fee_clw=fee_clw,
            confidence="high",
        )

    async def get_usage_history(
        self,
        account_id: str,
        opts: QuotaHistoryOpts | None = None,
    ) -> PagedResult[QuotaUsageEvent]:
        """
        Get quota usage history. Phase 1 returns empty.

        Raises:
            InvalidArgumentError: if account_id is empty.
        """
        if not account_id:
            raise InvalidArgumentError("account_id must not be empty")

        # Phase 1: no history available
        return PagedResult(items=[], total=0, has_more=False, next_cursor=None)
