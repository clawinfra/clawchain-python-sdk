"""Tests for SCALE codec utilities."""

from __future__ import annotations

import pytest

from clawchain_sdk.utils.codec import (
    _to_dict,
    decode_agent_info,
    decode_quota_info,
    decode_reputation_info,
    decode_token_balance,
)

MOCK_AGENT_ID = "0x" + "ab" * 32
MOCK_OWNER = "5GrwvaEF5zXb26Fz9rcQpDWS57CtERHpNehXCPcNoHGKutQY"


class TestDecodeAgentInfo:
    """Tests for decode_agent_info."""

    def test_decodes_full_dict(self) -> None:
        raw = {
            "owner": MOCK_OWNER,
            "did": f"did:clawchain:{MOCK_AGENT_ID}",
            "name": "Test Agent",
            "description": "A test agent",
            "endpoint": "https://agent.example.com",
            "capabilities": ["text", "reasoning"],
            "status": "Active",
            "registered_at": 100,
            "updated_at": 200,
            "reputation_score": 8500,
        }
        info = decode_agent_info(MOCK_AGENT_ID, raw)
        assert info.id == MOCK_AGENT_ID
        assert info.owner == MOCK_OWNER
        assert info.name == "Test Agent"
        assert info.status == "Active"
        assert info.reputation_score == 8500

    def test_uses_defaults_for_missing_fields(self) -> None:
        raw = {"owner": MOCK_OWNER}
        info = decode_agent_info(MOCK_AGENT_ID, raw)
        assert info.id == MOCK_AGENT_ID
        assert info.name == ""
        assert info.description == ""
        assert info.capabilities == []
        assert info.status == "Active"
        assert info.registered_at == 0

    def test_handles_camelcase_fields(self) -> None:
        raw = {
            "owner": MOCK_OWNER,
            "name": "Test",
            "registeredAt": 150,
            "updatedAt": 250,
            "reputationScore": 5000,
        }
        info = decode_agent_info(MOCK_AGENT_ID, raw)
        assert info.registered_at == 150
        assert info.updated_at == 250
        assert info.reputation_score == 5000

    def test_generates_did_if_missing(self) -> None:
        raw = {"owner": MOCK_OWNER, "name": "Test"}
        info = decode_agent_info(MOCK_AGENT_ID, raw)
        assert info.did == f"did:clawchain:{MOCK_AGENT_ID}"

    def test_decodes_from_codec_object(self) -> None:
        class MockCodecObj:
            value = {"owner": MOCK_OWNER, "name": "Codec Agent"}

        info = decode_agent_info(MOCK_AGENT_ID, MockCodecObj())
        assert info.owner == MOCK_OWNER
        assert info.name == "Codec Agent"


class TestDecodeReputationInfo:
    """Tests for decode_reputation_info."""

    def test_decodes_full_dict(self) -> None:
        raw = {
            "score": 8500,
            "positive_count": 42,
            "negative_count": 3,
            "total_interactions": 45,
            "last_updated_block": 200,
        }
        rep = decode_reputation_info("5GrwABC", raw)
        assert rep.account_id == "5GrwABC"
        assert rep.score == 8500
        assert rep.positive_count == 42
        assert rep.negative_count == 3
        assert rep.total_interactions == 45

    def test_handles_camelcase(self) -> None:
        raw = {
            "score": 7000,
            "positiveCount": 20,
            "negativeCount": 5,
            "totalInteractions": 25,
            "lastUpdatedBlock": 100,
        }
        rep = decode_reputation_info("5GrwABC", raw)
        assert rep.positive_count == 20
        assert rep.negative_count == 5
        assert rep.total_interactions == 25
        assert rep.last_updated_block == 100

    def test_defaults_to_zero(self) -> None:
        rep = decode_reputation_info("5GrwABC", {})
        assert rep.score == 0
        assert rep.positive_count == 0


class TestDecodeQuotaInfo:
    """Tests for decode_quota_info."""

    def test_decodes_full_dict(self) -> None:
        raw = {
            "remaining": 1_000_000,
            "limit": 5_000_000,
            "reset_block": 1000,
            "tier": "Standard",
        }
        quota = decode_quota_info("5GrwABC", raw)
        assert quota.account_id == "5GrwABC"
        assert quota.remaining == 1_000_000
        assert quota.limit == 5_000_000
        assert quota.tier == "Standard"

    def test_handles_camelcase(self) -> None:
        raw = {
            "remaining": 500,
            "limit": 1000,
            "resetBlock": 200,
            "tier": "Premium",
        }
        quota = decode_quota_info("5GrwABC", raw)
        assert quota.reset_block == 200
        assert quota.tier == "Premium"

    def test_defaults_to_basic_tier(self) -> None:
        quota = decode_quota_info("5GrwABC", {})
        assert quota.tier == "Basic"


class TestDecodeTokenBalance:
    """Tests for decode_token_balance."""

    def test_decodes_nested_data(self) -> None:
        raw = {
            "data": {
                "free": 100 * 10**18,
                "reserved": 10 * 10**18,
                "frozen": 5 * 10**18,
            }
        }
        bal = decode_token_balance(raw)
        assert bal.free == 100 * 10**18
        assert bal.reserved == 10 * 10**18
        assert bal.frozen == 5 * 10**18
        assert bal.total == 110 * 10**18
        assert bal.transferable == 95 * 10**18

    def test_decodes_flat_data(self) -> None:
        raw = {"free": 50 * 10**18, "reserved": 0, "frozen": 0}
        bal = decode_token_balance(raw)
        assert bal.free == 50 * 10**18
        assert bal.total == 50 * 10**18
        assert bal.transferable == 50 * 10**18

    def test_transferable_clamped_to_zero(self) -> None:
        raw = {"free": 10, "reserved": 0, "frozen": 20}
        bal = decode_token_balance(raw)
        assert bal.transferable == 0

    def test_empty_returns_zeros(self) -> None:
        bal = decode_token_balance({})
        assert bal.free == 0
        assert bal.total == 0


class TestToDict:
    """Tests for _to_dict helper."""

    def test_dict_passthrough(self) -> None:
        d = {"key": "value"}
        assert _to_dict(d) is d

    def test_object_with_value_dict(self) -> None:
        class Obj:
            value = {"key": "val"}

        result = _to_dict(Obj())
        assert result == {"key": "val"}

    def test_object_with_dict_attr(self) -> None:
        class Obj:
            pass

        obj = Obj()
        obj.name = "test"  # type: ignore[attr-defined]
        result = _to_dict(obj)
        assert "name" in result

    def test_unknown_returns_empty(self) -> None:
        result = _to_dict(42)
        assert result == {}
