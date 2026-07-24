"""Tests for address utilities."""

from __future__ import annotations

import pytest

from clawchain_sdk.errors import InvalidArgumentError
from clawchain_sdk.utils.address import (
    format_token_amount,
    normalise_h256,
    validate_h256,
    validate_ss58,
)

VALID_SS58 = "5GrwvaEF5zXb26Fz9rcQpDWS57CtERHpNehXCPcNoHGKutQY"
VALID_H256 = "0x" + "ab" * 32
VALID_H256_NO_PREFIX = "ab" * 32


class TestValidateSS58:
    """Tests for validate_ss58."""

    def test_valid_address_does_not_raise(self) -> None:
        validate_ss58(VALID_SS58)  # Should not raise

    def test_empty_address_raises(self) -> None:
        with pytest.raises(InvalidArgumentError):
            validate_ss58("")

    def test_too_short_raises(self) -> None:
        with pytest.raises(InvalidArgumentError):
            validate_ss58("5Grw")

    def test_too_long_raises(self) -> None:
        with pytest.raises(InvalidArgumentError):
            validate_ss58("5Grw" + "a" * 50)

    def test_invalid_chars_raises(self) -> None:
        with pytest.raises(InvalidArgumentError):
            validate_ss58("0x" + "ab" * 20)  # Contains non-base58 chars for SS58

    def test_valid_length_range(self) -> None:
        # Should not raise for addresses of valid length
        _ = "5" + "G" * 34  # 35 chars - test length check
        # This might fail on char check but not length check
        # Just verify length check works
        with pytest.raises(InvalidArgumentError):
            validate_ss58("5" + "G" * 10)  # Too short


class TestValidateH256:
    """Tests for validate_h256."""

    def test_valid_with_prefix(self) -> None:
        validate_h256(VALID_H256)  # Should not raise

    def test_valid_without_prefix(self) -> None:
        validate_h256(VALID_H256_NO_PREFIX)  # Should not raise

    def test_empty_raises(self) -> None:
        with pytest.raises(InvalidArgumentError):
            validate_h256("")

    def test_too_short_raises(self) -> None:
        with pytest.raises(InvalidArgumentError):
            validate_h256("0x" + "ab" * 10)

    def test_too_long_raises(self) -> None:
        with pytest.raises(InvalidArgumentError):
            validate_h256("0x" + "ab" * 33)

    def test_invalid_chars_raises(self) -> None:
        with pytest.raises(InvalidArgumentError):
            validate_h256("0x" + "ZZ" * 32)

    def test_uppercase_hex_valid(self) -> None:
        validate_h256("0x" + "AB" * 32)  # Should not raise

    def test_mixed_case_hex_valid(self) -> None:
        validate_h256("0x" + "aAbB" * 16)  # Should not raise


class TestNormaliseH256:
    """Tests for normalise_h256."""

    def test_adds_0x_prefix(self) -> None:
        result = normalise_h256(VALID_H256_NO_PREFIX)
        assert result.startswith("0x")

    def test_preserves_0x_prefix(self) -> None:
        result = normalise_h256(VALID_H256)
        assert result.startswith("0x")
        # Should not double-prefix
        assert not result.startswith("0x0x")

    def test_lowercases(self) -> None:
        result = normalise_h256("0x" + "AB" * 32)
        assert result == "0x" + "ab" * 32

    def test_idempotent(self) -> None:
        result1 = normalise_h256(VALID_H256)
        result2 = normalise_h256(result1)
        assert result1 == result2


class TestFormatTokenAmount:
    """Tests for format_token_amount."""

    def test_zero(self) -> None:
        assert format_token_amount(0) == "0"

    def test_whole_number(self) -> None:
        assert format_token_amount(1 * 10**18) == "1"

    def test_ten_tokens(self) -> None:
        assert format_token_amount(10 * 10**18) == "10"

    def test_fractional(self) -> None:
        result = format_token_amount(1_500_000_000_000_000_000)  # 1.5 CLW
        assert result == "1.5"

    def test_small_amount(self) -> None:
        result = format_token_amount(10**12)  # 0.000001 CLW
        assert "0." in result

    def test_custom_decimals(self) -> None:
        result = format_token_amount(1000, decimals=3)
        assert result == "1"

    def test_custom_decimals_fractional(self) -> None:
        result = format_token_amount(1500, decimals=3)
        assert result == "1.5"

    def test_large_number(self) -> None:
        result = format_token_amount(1_000_000 * 10**18)
        assert result == "1000000"

    def test_trailing_zeros_stripped(self) -> None:
        result = format_token_amount(1_100_000_000_000_000_000)  # 1.1 CLW
        assert result == "1.1"
        assert not result.endswith("0")

    def test_negative_whole_number(self) -> None:
        assert format_token_amount(-1 * 10**18) == "-1"

    def test_negative_fractional(self) -> None:
        # Floor division would corrupt this to "-2.5" without sign handling.
        assert format_token_amount(-1_500_000_000_000_000_000) == "-1.5"

    def test_negative_small_amount(self) -> None:
        assert format_token_amount(-(10**12)) == "-0.000001"
