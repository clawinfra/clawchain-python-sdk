"""sr25519 keypair signer for ClawChain transactions."""

from __future__ import annotations

import hashlib
import os
import struct
from typing import Optional

from clawchain_sdk.errors import InvalidArgumentError

# SS58 prefix for generic substrate (prefix 42)
SS58_PREFIX = 42

try:
    import sr25519  # type: ignore[import]

    _HAS_SR25519 = True
except ImportError:
    _HAS_SR25519 = False


def _encode_ss58(public_key: bytes, prefix: int = SS58_PREFIX) -> str:
    """Encode a public key as SS58 address."""
    import base58  # type: ignore[import]

    prefix_bytes = struct.pack("<H", prefix) if prefix >= 64 else bytes([prefix])
    payload = prefix_bytes + public_key
    checksum = hashlib.blake2b(
        b"SS58PRE" + payload,
        digest_size=64,
    ).digest()[:2]
    return base58.b58encode(payload + checksum).decode("ascii")


class _FallbackKeypair:
    """
    Pure-Python fallback keypair when sr25519 bindings are not available.

    Uses a simple deterministic scheme for testing only.
    WARNING: Not cryptographically secure for production use.
    """

    def __init__(self, seed: bytes) -> None:
        # Derive a pseudo-public key from the seed (not real sr25519)
        self._seed = seed
        self._public_key = hashlib.sha256(b"pubkey:" + seed).digest()

    def public_key(self) -> bytes:
        return self._public_key

    def sign(self, message: bytes) -> bytes:
        # Deterministic pseudo-signature (not real sr25519)
        return hashlib.sha512(self._seed + message).digest()


class KeypairSigner:
    """
    sr25519 keypair signer for ClawChain transactions.

    Uses py-sr25519-bindings when available, falls back to a pure-Python
    implementation for testing environments.
    """

    def __init__(self, seed: bytes) -> None:
        """
        Create a signer from a 32-byte seed.

        Args:
            seed: 32-byte raw seed.

        Raises:
            InvalidArgumentError: if seed is not 32 bytes.
        """
        if len(seed) != 32:
            raise InvalidArgumentError(
                f"Seed must be exactly 32 bytes, got {len(seed)}"
            )
        self._seed = seed

        if _HAS_SR25519:
            self._keypair = sr25519.pair_from_seed(seed)
            # pair_from_seed returns (seed, keypair_64) where keypair_64 = secret(32) + public(32)
            self._public_key_bytes: bytes = self._keypair[1][32:]  # last 32 bytes = public key
        else:
            self._fallback = _FallbackKeypair(seed)
            self._public_key_bytes = self._fallback.public_key()

    @classmethod
    def from_mnemonic(cls, mnemonic: str) -> "KeypairSigner":
        """
        Create a signer from a BIP39 mnemonic phrase.

        Args:
            mnemonic: BIP39 mnemonic (12 or 24 words).

        Raises:
            InvalidArgumentError: if mnemonic is invalid.
        """
        if not mnemonic or not mnemonic.strip():
            raise InvalidArgumentError("Mnemonic must not be empty")

        try:
            # Try to use substrate-interface's mnemonic handling
            from substrateinterface.utils.ss58 import ss58_encode  # type: ignore[import]
            from bip_utils import Bip39MnemonicValidator  # type: ignore[import]

            if not Bip39MnemonicValidator().IsValid(mnemonic):
                raise InvalidArgumentError(f"Invalid BIP39 mnemonic")
        except ImportError:
            pass  # validation skipped if dependencies not available

        try:
            # Derive seed from mnemonic using PBKDF2 (simplified substrate approach)
            import hashlib

            seed = hashlib.pbkdf2_hmac(
                "sha512",
                mnemonic.encode("utf-8"),
                b"mnemonic",
                2048,
                dklen=32,
            )
            return cls(seed)
        except Exception as e:
            raise InvalidArgumentError(f"Failed to derive seed from mnemonic: {e}") from e

    @classmethod
    def generate(cls) -> "KeypairSigner":
        """Generate a new random keypair."""
        seed = os.urandom(32)
        return cls(seed)

    @property
    def address(self) -> str:
        """SS58 address derived from the public key."""
        try:
            return _encode_ss58(self._public_key_bytes)
        except ImportError:
            # If base58 not available, return hex fallback
            return "0x" + self._public_key_bytes.hex()

    @property
    def public_key(self) -> bytes:
        """Raw 32-byte public key."""
        return self._public_key_bytes

    @property
    def signer_type(self) -> str:
        """Signer type identifier."""
        return "keypair"

    async def sign(self, payload: bytes) -> bytes:
        """Sign payload with sr25519."""
        if _HAS_SR25519:
            return sr25519.sign(  # type: ignore[no-any-return]
                (self._keypair[0], self._keypair[1]),
                payload,
            )
        else:
            return self._fallback.sign(payload)
