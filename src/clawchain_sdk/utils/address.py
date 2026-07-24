"""Address validation and formatting utilities."""

from __future__ import annotations

import re

from clawchain_sdk.errors import InvalidArgumentError


def validate_ss58(address: str) -> None:
    """
    Validate an SS58 address (basic check — length and base58 chars).

    Raises:
        InvalidArgumentError: if address is invalid.
    """
    if not address or len(address) < 35 or len(address) > 50:
        raise InvalidArgumentError(f"Invalid SS58 address: {address!r}")
    # Basic base58 character set check
    base58_chars = set("123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz")
    if not all(c in base58_chars for c in address):
        raise InvalidArgumentError(f"Invalid SS58 address (non-base58 chars): {address!r}")


def validate_h256(hex_str: str) -> None:
    """
    Validate an H256 hex string (64 hex chars, with or without 0x prefix).

    Raises:
        InvalidArgumentError: if hex string is invalid.
    """
    if not re.match(r"^(0x)?[0-9a-fA-F]{64}$", hex_str):
        raise InvalidArgumentError(f"Invalid H256 hex string: {hex_str!r}")


def normalise_h256(hex_str: str) -> str:
    """Normalise an H256 value to 0x-prefixed lowercase."""
    stripped = hex_str[2:] if hex_str.startswith("0x") else hex_str
    return f"0x{stripped.lower()}"


def format_token_amount(amount: int, decimals: int = 18) -> str:
    """
    Format an integer token amount with decimals for display.

    Args:
        amount: Token amount in smallest units (may be negative).
        decimals: Number of decimal places (default 18 for CLW).

    Returns:
        Human-readable string representation.
    """
    # Handle the sign separately: Python floor division rounds toward negative
    # infinity, which would corrupt the whole/remainder split for negatives
    # (e.g. -1.5 CLW would render as "-2.5" rather than "-1.5").
    sign = "-" if amount < 0 else ""
    magnitude = abs(amount)
    divisor = 10**decimals
    whole = magnitude // divisor
    remainder = magnitude % divisor
    if remainder == 0:
        return f"{sign}{whole}"
    remainder_str = str(remainder).zfill(decimals).rstrip("0")
    return f"{sign}{whole}.{remainder_str}"
