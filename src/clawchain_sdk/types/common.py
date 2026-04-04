"""Shared data models for the ClawChain SDK."""

from __future__ import annotations

from typing import Generic, Optional, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class PaginationOpts(BaseModel):
    """Pagination options for list queries."""

    model_config = ConfigDict(frozen=True)

    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
    cursor: Optional[str] = None


class PagedResult(BaseModel, Generic[T]):
    """Paginated result wrapper."""

    model_config = ConfigDict(frozen=True)

    items: list[T]
    total: int
    has_more: bool
    next_cursor: Optional[str] = None


class ChainEvent(BaseModel):
    """Generic on-chain event."""

    model_config = ConfigDict(frozen=True)

    block_number: int
    block_hash: str
    extrinsic_index: Optional[int] = None
    pallet: str
    method: str
    data: dict[str, object]
    raw: object = None


class TxResult(BaseModel, Generic[T]):
    """Result of an on-chain transaction."""

    model_config = ConfigDict(frozen=True)

    tx_hash: str
    block_hash: str
    block_number: int
    extrinsic_index: int
    success: bool
    data: Optional[T] = None
    events: list[ChainEvent]
    fee: int  # Python int is arbitrary precision


class HealthStatus(BaseModel):
    """Node health and sync status."""

    model_config = ConfigDict(frozen=True)

    connected: bool
    block_number: int
    block_hash: str
    peers_count: int
    is_syncing: bool
    node_version: str
    chain_name: str
