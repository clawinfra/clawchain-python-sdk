"""Tests for KeypairSigner."""

from __future__ import annotations

import pytest

from clawchain_sdk.errors import InvalidArgumentError
from clawchain_sdk.signer.keypair_signer import KeypairSigner


class TestKeypairSignerFromSeed:
    """Tests for KeypairSigner seed construction."""

    def test_valid_32_byte_seed(self) -> None:
        seed = b"\x00" * 32
        signer = KeypairSigner(seed)
        assert signer is not None

    def test_invalid_seed_too_short(self) -> None:
        with pytest.raises(InvalidArgumentError):
            KeypairSigner(b"\x00" * 16)

    def test_invalid_seed_too_long(self) -> None:
        with pytest.raises(InvalidArgumentError):
            KeypairSigner(b"\x00" * 64)

    def test_invalid_seed_empty(self) -> None:
        with pytest.raises(InvalidArgumentError):
            KeypairSigner(b"")

    def test_signer_type(self) -> None:
        signer = KeypairSigner(b"\x01" * 32)
        assert signer.signer_type == "keypair"

    def test_public_key_is_32_bytes(self) -> None:
        signer = KeypairSigner(b"\x42" * 32)
        assert len(signer.public_key) == 32

    def test_different_seeds_different_public_keys(self) -> None:
        signer1 = KeypairSigner(b"\x01" * 32)
        signer2 = KeypairSigner(b"\x02" * 32)
        assert signer1.public_key != signer2.public_key

    def test_same_seed_same_public_key(self) -> None:
        seed = b"\x42" * 32
        signer1 = KeypairSigner(seed)
        signer2 = KeypairSigner(seed)
        assert signer1.public_key == signer2.public_key


class TestKeypairSignerAddress:
    """Tests for address derivation."""

    def test_address_is_string(self) -> None:
        signer = KeypairSigner(b"\x01" * 32)
        assert isinstance(signer.address, str)

    def test_address_not_empty(self) -> None:
        signer = KeypairSigner(b"\x01" * 32)
        assert len(signer.address) > 0

    def test_consistent_address(self) -> None:
        seed = b"\xab" * 32
        signer1 = KeypairSigner(seed)
        signer2 = KeypairSigner(seed)
        assert signer1.address == signer2.address


class TestKeypairSignerSign:
    """Tests for signing functionality."""

    async def test_sign_returns_bytes(self) -> None:
        signer = KeypairSigner(b"\x01" * 32)
        sig = await signer.sign(b"hello world")
        assert isinstance(sig, bytes)
        assert len(sig) > 0

    async def test_sign_produces_valid_length_signature(self) -> None:
        signer = KeypairSigner(b"\x01" * 32)
        payload = b"test payload"
        sig1 = await signer.sign(payload)
        sig2 = await signer.sign(payload)
        # sr25519 signatures are randomized (Schnorr-like), so sig1 != sig2
        # but both should be 64 bytes
        assert len(sig1) == 64
        assert len(sig2) == 64

    async def test_sign_different_payloads_different_sigs(self) -> None:
        signer = KeypairSigner(b"\x01" * 32)
        sig1 = await signer.sign(b"payload1")
        sig2 = await signer.sign(b"payload2")
        assert sig1 != sig2

    async def test_different_keys_different_sigs(self) -> None:
        signer1 = KeypairSigner(b"\x01" * 32)
        signer2 = KeypairSigner(b"\x02" * 32)
        payload = b"same payload"
        sig1 = await signer1.sign(payload)
        sig2 = await signer2.sign(payload)
        assert sig1 != sig2


class TestKeypairSignerGenerate:
    """Tests for generate() class method."""

    def test_generates_valid_signer(self) -> None:
        signer = KeypairSigner.generate()
        assert signer is not None
        assert signer.signer_type == "keypair"

    def test_different_generate_calls_different_keys(self) -> None:
        signer1 = KeypairSigner.generate()
        signer2 = KeypairSigner.generate()
        assert signer1.public_key != signer2.public_key

    def test_generate_returns_32_byte_public_key(self) -> None:
        signer = KeypairSigner.generate()
        assert len(signer.public_key) == 32


class TestKeypairSignerFromMnemonic:
    """Tests for from_mnemonic() class method."""

    def test_valid_mnemonic(self) -> None:
        mnemonic = (
            "abandon abandon abandon abandon abandon abandon"
            " abandon abandon abandon abandon abandon about"
        )
        signer = KeypairSigner.from_mnemonic(mnemonic)
        assert signer is not None
        assert signer.signer_type == "keypair"

    def test_empty_mnemonic_raises(self) -> None:
        with pytest.raises(InvalidArgumentError):
            KeypairSigner.from_mnemonic("")

    def test_whitespace_only_raises(self) -> None:
        with pytest.raises(InvalidArgumentError):
            KeypairSigner.from_mnemonic("   ")

    def test_same_mnemonic_same_key(self) -> None:
        mnemonic = "test test test test test test test test test test test junk"
        signer1 = KeypairSigner.from_mnemonic(mnemonic)
        signer2 = KeypairSigner.from_mnemonic(mnemonic)
        assert signer1.public_key == signer2.public_key
