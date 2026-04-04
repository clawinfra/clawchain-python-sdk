"""External signer: wraps a user-provided signing callback. Phase 2 stub."""

from __future__ import annotations

from collections.abc import Awaitable, Callable


class ExternalSigner:
    """External signer: wraps a user-provided signing callback. Phase 2 stub."""

    def __init__(
        self,
        address: str,
        sign_fn: Callable[[bytes], Awaitable[bytes]],
    ) -> None:
        """
        Initialize ExternalSigner.

        Args:
            address: SS58 address of the signer.
            sign_fn: Async callable that signs a payload.
        """
        self._address = address
        self._sign_fn = sign_fn

    @property
    def address(self) -> str:
        """SS58 address of the signer."""
        return self._address

    @property
    def signer_type(self) -> str:
        """Signer type identifier."""
        return "external"

    async def sign(self, payload: bytes) -> bytes:
        """Sign payload via callback. Phase 2 — raises NotImplementedError."""
        raise NotImplementedError("ExternalSigner available in Phase 2")
