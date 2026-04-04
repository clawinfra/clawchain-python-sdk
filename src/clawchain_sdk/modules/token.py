"""CLW token query module."""

from __future__ import annotations

import asyncio
from typing import Any

from clawchain_sdk.errors import InvalidArgumentError
from clawchain_sdk.types.token import TokenBalance, TokenMetadata, TransferOpts
from clawchain_sdk.utils.codec import decode_token_balance
from clawchain_sdk.utils.logger import Logger

_CLW_METADATA = TokenMetadata(
    name="ClawChain Token",
    symbol="CLW",
    decimals=18,
)


class TokenModule:
    """CLW token queries."""

    def __init__(self, substrate: Any, logger: Logger) -> None:
        """Initialize the TokenModule with a substrate interface and logger."""
        self._substrate = substrate
        self._logger = logger

    async def get_balance(self, address: str) -> TokenBalance:
        """
        Get CLW token balance for an address.

        Raises:
            InvalidArgumentError: if address is empty.
        """
        if not address:
            raise InvalidArgumentError("address must not be empty")

        self._logger.debug("get_balance", {"address": address})
        result = await asyncio.to_thread(
            self._substrate.query,
            "System",
            "Account",
            [address],
        )

        if result is None or not result:
            return TokenBalance(free=0, reserved=0, frozen=0, total=0, transferable=0)

        value = result.value if hasattr(result, "value") else result
        return decode_token_balance(value)

    async def get_balances(self, addresses: list[str]) -> dict[str, TokenBalance]:
        """Get balances for multiple addresses in a single batch."""
        result: dict[str, TokenBalance] = {}
        for address in addresses:
            result[address] = await self.get_balance(address)
        return result

    async def get_total_supply(self) -> int:
        """Get CLW total supply. Reads from balances.totalIssuance."""
        result = await asyncio.to_thread(
            self._substrate.query,
            "Balances",
            "TotalIssuance",
        )

        if result is None:
            return 0

        value = result.value if hasattr(result, "value") else result
        if value is None:
            return 0
        return int(value)

    def get_metadata(self) -> TokenMetadata:
        """Get CLW token metadata (static)."""
        return _CLW_METADATA

    # ── Phase 2 stubs ─────────────────────────────

    async def transfer(
        self,
        to: str,
        amount: int,
        signer: object,
        opts: TransferOpts | None = None,
    ) -> None:
        """Transfer CLW tokens. Phase 2 — raises NotImplementedError."""
        raise NotImplementedError(
            "transfer() is available in Phase 2 (write API). Use clawchain-sdk >= 0.2.0"
        )

    async def transfer_with_note(
        self,
        to: str,
        amount: int,
        note: str,
        signer: object,
    ) -> None:
        """Transfer with memo. Phase 2 — raises NotImplementedError."""
        raise NotImplementedError(
            "transferWithNote() is available in Phase 2 (write API). Use clawchain-sdk >= 0.2.0"
        )
