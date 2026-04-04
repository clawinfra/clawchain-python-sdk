"""SCALE decode helpers for ClawChain storage values."""

from __future__ import annotations

from clawchain_sdk.types.agent import AgentInfo
from clawchain_sdk.types.quota import QuotaInfo
from clawchain_sdk.types.reputation import ReputationInfo
from clawchain_sdk.types.token import TokenBalance


def decode_agent_info(agent_id: str, raw: dict | object) -> AgentInfo:
    """
    Decode a raw storage value into AgentInfo.

    Accepts a dict (from mock or JSON) or a codec object with .value / dict-like access.
    """
    data = _to_dict(raw)
    return AgentInfo(
        id=agent_id,
        owner=str(data.get("owner", "")),
        did=str(data.get("did", f"did:clawchain:{agent_id}")),
        name=str(data.get("name", "")),
        description=str(data.get("description", "")),
        endpoint=str(data.get("endpoint", "")),
        capabilities=list(data.get("capabilities", [])),
        status=data.get("status", "Active"),
        registered_at=int(data.get("registeredAt", data.get("registered_at", 0))),
        updated_at=int(data.get("updatedAt", data.get("updated_at", 0))),
        reputation_score=int(
            data.get("reputationScore", data.get("reputation_score", 0))
        ),
    )


def decode_reputation_info(account_id: str, raw: dict | object) -> ReputationInfo:
    """Decode a raw reputation storage value into ReputationInfo."""
    data = _to_dict(raw)
    return ReputationInfo(
        account_id=account_id,
        score=int(data.get("score", 0)),
        positive_count=int(
            data.get("positiveCount", data.get("positive_count", 0))
        ),
        negative_count=int(
            data.get("negativeCount", data.get("negative_count", 0))
        ),
        total_interactions=int(
            data.get("totalInteractions", data.get("total_interactions", 0))
        ),
        last_updated_block=int(
            data.get("lastUpdatedBlock", data.get("last_updated_block", 0))
        ),
    )


def decode_quota_info(account_id: str, raw: dict | object) -> QuotaInfo:
    """Decode a raw quota storage value into QuotaInfo."""
    data = _to_dict(raw)
    return QuotaInfo(
        account_id=account_id,
        remaining=int(data.get("remaining", 0)),
        limit=int(data.get("limit", 0)),
        reset_block=int(data.get("resetBlock", data.get("reset_block", 0))),
        tier=data.get("tier", "Basic"),
    )


def decode_token_balance(raw: dict | object) -> TokenBalance:
    """Decode a system.account storage value into TokenBalance."""
    data = _to_dict(raw)
    inner: dict = data.get("data", data)  # type: ignore[assignment]
    if not isinstance(inner, dict):
        inner = _to_dict(inner)

    free = int(inner.get("free", 0))
    reserved = int(inner.get("reserved", 0))
    frozen = int(
        inner.get("frozen", inner.get("miscFrozen", inner.get("misc_frozen", 0)))
    )

    return TokenBalance(
        free=free,
        reserved=reserved,
        frozen=frozen,
        total=free + reserved,
        transferable=max(free - frozen, 0),
    )


def _to_dict(raw: object) -> dict:  # type: ignore[type-arg]
    """Convert a codec object or dict to a plain dict."""
    if isinstance(raw, dict):
        return raw
    if hasattr(raw, "value") and isinstance(raw.value, dict):
        return raw.value  # type: ignore[return-value]
    if hasattr(raw, "__dict__"):
        return raw.__dict__
    return {}
