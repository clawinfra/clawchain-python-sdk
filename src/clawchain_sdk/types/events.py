"""Event data models for the ClawChain SDK."""

from __future__ import annotations

from collections.abc import Callable
from typing import Literal

from pydantic import BaseModel, ConfigDict

from clawchain_sdk.types.agent import AgentId
from clawchain_sdk.types.common import ChainEvent

Unsubscribe = Callable[[], None]


class BlockInfo(BaseModel):
    """Summary info for a finalized block."""

    model_config = ConfigDict(frozen=True)

    number: int
    hash: str
    parent_hash: str
    state_root: str
    extrinsics_root: str
    timestamp: int
    extrinsics_count: int


class EventFilter(BaseModel):
    """Filter for subscribing to chain events."""

    model_config = ConfigDict(frozen=True)

    pallets: list[str] = []  # e.g. ["agentRegistry", "taskMarket"]
    methods: list[str] = []  # e.g. ["AgentRegistered"]


class AgentEvent(ChainEvent):
    """Agent lifecycle event."""

    agent_id: AgentId
    event_type: Literal["Registered", "Updated", "Deactivated", "DidUpdated"]
    owner: str


class TransferEvent(ChainEvent):
    """Token transfer event."""

    from_address: str  # "from" is a Python keyword, use from_address
    to_address: str
    amount: int


class HistoricalEventFilter(EventFilter):
    """Filter for fetching historical events."""

    from_block: int
    to_block: int | None = None
    limit: int | None = None
