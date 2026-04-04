"""Signer protocol definition."""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class Signer(Protocol):
    """Protocol for transaction signing. Any object matching this shape works."""

    @property
    def address(self) -> str:
        """SS58 address of the signer."""
        ...

    async def sign(self, payload: bytes) -> bytes:
        """Sign a raw payload and return the signature bytes."""
        ...

    @property
    def signer_type(self) -> str:
        """Signer type identifier: 'keypair', 'delegate', 'external'."""
        ...
