"""Tests for TokenModule."""

from __future__ import annotations

import pytest

from clawchain_sdk.errors import InvalidArgumentError
from clawchain_sdk.testing import MOCK_OWNER_ADDRESS, create_mock_client
from clawchain_sdk.testing.mock_client import MockClawChainClient
from clawchain_sdk.types.token import TokenBalance, TokenMetadata, TransferOpts

UNKNOWN_ADDRESS = "5FHneW46xGXgs5mUiveU4sbTyGBzmstUspZC92UhjJM694ty"
ADDR_2 = "5DAAnrj7VHTznn2AWBemMuyBwZWs6FNFjdyVXUeYum3PTXFy"


class TestGetBalance:
    """Tests for TokenModule.get_balance."""

    async def test_returns_token_balance(self, mock_client: MockClawChainClient) -> None:
        bal = await mock_client.token.get_balance(MOCK_OWNER_ADDRESS)
        assert isinstance(bal, TokenBalance)
        assert bal.free == 100 * 10**18
        assert bal.reserved == 10 * 10**18
        assert bal.frozen == 5 * 10**18
        assert bal.total == 110 * 10**18
        assert bal.transferable == 95 * 10**18

    async def test_unknown_address_returns_zero_balance(
        self, mock_client: MockClawChainClient
    ) -> None:
        bal = await mock_client.token.get_balance(UNKNOWN_ADDRESS)
        assert bal.free == 0
        assert bal.total == 0

    async def test_empty_address_raises(self, mock_client: MockClawChainClient) -> None:
        with pytest.raises(InvalidArgumentError):
            await mock_client.token.get_balance("")

    def test_transferable_is_free_minus_frozen(self) -> None:
        bal = TokenBalance(
            free=100,
            reserved=20,
            frozen=30,
            total=120,
            transferable=70,
        )
        assert bal.transferable == 70

    def test_total_is_free_plus_reserved(self) -> None:
        bal = TokenBalance(
            free=50,
            reserved=25,
            frozen=10,
            total=75,
            transferable=40,
        )
        assert bal.total == 75


class TestGetBalances:
    """Tests for TokenModule.get_balances."""

    async def test_returns_dict_of_balances(
        self, mock_client: MockClawChainClient
    ) -> None:
        addresses = [MOCK_OWNER_ADDRESS, UNKNOWN_ADDRESS]
        result = await mock_client.token.get_balances(addresses)
        assert MOCK_OWNER_ADDRESS in result
        assert UNKNOWN_ADDRESS in result
        assert result[MOCK_OWNER_ADDRESS].free == 100 * 10**18
        assert result[UNKNOWN_ADDRESS].free == 0

    async def test_empty_list_returns_empty_dict(
        self, mock_client: MockClawChainClient
    ) -> None:
        result = await mock_client.token.get_balances([])
        assert result == {}

    async def test_batch_with_multiple_addresses(self) -> None:
        client = create_mock_client(
            balances={
                MOCK_OWNER_ADDRESS: TokenBalance(
                    free=100 * 10**18,
                    reserved=0,
                    frozen=0,
                    total=100 * 10**18,
                    transferable=100 * 10**18,
                ),
                ADDR_2: TokenBalance(
                    free=50 * 10**18,
                    reserved=0,
                    frozen=0,
                    total=50 * 10**18,
                    transferable=50 * 10**18,
                ),
            }
        )
        result = await client.token.get_balances([MOCK_OWNER_ADDRESS, ADDR_2])
        assert len(result) == 2
        assert result[MOCK_OWNER_ADDRESS].free == 100 * 10**18
        assert result[ADDR_2].free == 50 * 10**18


class TestGetTotalSupply:
    """Tests for TokenModule.get_total_supply."""

    async def test_returns_total_supply(self, mock_client: MockClawChainClient) -> None:
        total = await mock_client.token.get_total_supply()
        assert isinstance(total, int)
        # Should be sum of all balances
        expected = 100 * 10**18 + 10 * 10**18  # free + reserved
        assert total == expected

    async def test_empty_returns_zero(self) -> None:
        client = create_mock_client()
        total = await client.token.get_total_supply()
        assert total == 0


class TestGetMetadata:
    """Tests for TokenModule.get_metadata."""

    def test_returns_clw_metadata(self, mock_client: MockClawChainClient) -> None:
        meta = mock_client.token.get_metadata()
        assert isinstance(meta, TokenMetadata)
        assert meta.name == "ClawChain Token"
        assert meta.symbol == "CLW"
        assert meta.decimals == 18

    def test_is_static(self, mock_client: MockClawChainClient) -> None:
        meta1 = mock_client.token.get_metadata()
        meta2 = mock_client.token.get_metadata()
        assert meta1 == meta2


class TestPhase2Stubs:
    """Tests that Phase 2 methods raise NotImplementedError."""

    async def test_transfer_raises(self, mock_client: MockClawChainClient) -> None:
        with pytest.raises(NotImplementedError):
            await mock_client.token.transfer(UNKNOWN_ADDRESS, 100, object())

    async def test_transfer_with_note_raises(
        self, mock_client: MockClawChainClient
    ) -> None:
        with pytest.raises(NotImplementedError):
            await mock_client.token.transfer_with_note(
                UNKNOWN_ADDRESS, 100, "memo", object()
            )
