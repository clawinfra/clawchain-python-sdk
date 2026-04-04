"""Delegated signing via a remote signing service. Phase 2 stub."""

from __future__ import annotations


class DelegateSigner:
    """Delegated signing via a remote signing service. Phase 2 stub."""

    def __init__(self, delegate_url: str, auth_token: str) -> None:
        """
        Initialize DelegateSigner.

        Args:
            delegate_url: URL of the remote signing service.
            auth_token: Authentication token for the signing service.
        """
        self._delegate_url = delegate_url
        self._auth_token = auth_token
        self._address = ""

    @property
    def address(self) -> str:
        """SS58 address of the signer."""
        return self._address

    @property
    def signer_type(self) -> str:
        """Signer type identifier."""
        return "delegate"

    async def sign(self, payload: bytes) -> bytes:
        """Sign payload via remote service. Phase 2 — raises NotImplementedError."""
        raise NotImplementedError("DelegateSigner available in Phase 2")
