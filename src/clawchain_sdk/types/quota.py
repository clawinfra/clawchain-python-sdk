"""Quota data models for the ClawChain SDK."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict

QuotaTier = Literal["Basic", "Standard", "Premium", "Unlimited"]

OperationType = Literal[
    "agent.register",
    "agent.update",
    "agent.deactivate",
    "market.bid",
    "market.complete",
    "market.dispute",
    "reputation.submit",
]


class QuotaInfo(BaseModel):
    """Current quota state for an account."""

    model_config = ConfigDict(frozen=True)

    account_id: str
    remaining: int  # Python int for arbitrary precision
    limit: int
    reset_block: int  # Block number when quota resets
    tier: QuotaTier


class GasEstimate(BaseModel):
    """Gas estimation result."""

    model_config = ConfigDict(frozen=True)

    operation: OperationType
    estimated_gas: int
    estimated_fee_clw: int  # Estimated fee in CLW token units
    confidence: Literal["low", "medium", "high"]


class QuotaUsageEvent(BaseModel):
    """Historical quota usage event."""

    model_config = ConfigDict(frozen=True)

    block_number: int
    operation: str
    gas_used: int
    remaining_after: int


class QuotaHistoryOpts(BaseModel):
    """Options for quota usage history."""

    model_config = ConfigDict(frozen=True)

    limit: int = 20
    offset: int = 0
    cursor: Optional[str] = None
    from_block: Optional[int] = None
    to_block: Optional[int] = None
