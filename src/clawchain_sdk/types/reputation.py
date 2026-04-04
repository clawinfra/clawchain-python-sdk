"""Reputation data models for the ClawChain SDK."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict

from clawchain_sdk.types.agent import AgentId


class ReputationInfo(BaseModel):
    """Current reputation state for an account."""

    model_config = ConfigDict(frozen=True)

    account_id: str
    score: int  # 0–10_000 (÷100 for percentage)
    positive_count: int
    negative_count: int
    total_interactions: int
    last_updated_block: int


class ReputationEvent(BaseModel):
    """Historical reputation change event."""

    model_config = ConfigDict(frozen=True)

    block_number: int
    block_hash: str
    event_type: Literal["Increased", "Decreased", "Reset"]
    delta: int
    score_before: int
    score_after: int
    reason: Optional[str] = None
    counterparty: Optional[str] = None


class ReputationRanking(BaseModel):
    """Entry in the reputation leaderboard."""

    model_config = ConfigDict(frozen=True)

    rank: int
    account_id: str
    agent_id: Optional[AgentId] = None
    score: int


class HistoryOpts(BaseModel):
    """Options for fetching reputation history."""

    model_config = ConfigDict(frozen=True)

    limit: int = 20
    offset: int = 0
    cursor: Optional[str] = None
    from_block: Optional[int] = None
    to_block: Optional[int] = None
