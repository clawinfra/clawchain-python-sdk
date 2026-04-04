"""Token data models for the ClawChain SDK."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict


class TokenBalance(BaseModel):
    """CLW token balance breakdown."""

    model_config = ConfigDict(frozen=True)

    free: int
    reserved: int
    frozen: int
    total: int  # free + reserved
    transferable: int  # max(free - frozen, 0)


class TransferOpts(BaseModel):
    """Transfer options."""

    model_config = ConfigDict(frozen=True)

    tip: Optional[int] = None
    nonce: Optional[int] = None


class TokenMetadata(BaseModel):
    """CLW token metadata."""

    model_config = ConfigDict(frozen=True)

    name: str  # "ClawChain Token"
    symbol: str  # "CLW"
    decimals: int  # 18
