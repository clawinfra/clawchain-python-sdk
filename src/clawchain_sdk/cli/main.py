"""ClawChain SDK CLI — query ClawChain from the command line."""

from __future__ import annotations

import asyncio
import json
import sys
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from clawchain_sdk.client import ClawChainClient, ConnectOptions
from clawchain_sdk.errors import ClawChainError, InvalidArgumentError
from clawchain_sdk.modules.quota import GAS_ESTIMATES
from clawchain_sdk.utils.address import format_token_amount

app = typer.Typer(
    name="clawchain",
    help="ClawChain SDK CLI — interact with ClawChain nodes.",
    no_args_is_help=True,
)

console = Console()
err_console = Console(stderr=True)

DEFAULT_ENDPOINT = "wss://testnet.clawchain.win:9944"


def _run(coro):  # type: ignore[no-untyped-def]
    """Run an async coroutine synchronously."""
    return asyncio.run(coro)


def _error(msg: str) -> None:
    """Print an error message and exit."""
    err_console.print(f"[red]Error:[/red] {msg}")
    raise typer.Exit(code=1)


@app.command()
def health(
    endpoint: str = typer.Option(DEFAULT_ENDPOINT, "--endpoint", "-e"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Check node health and sync status."""

    async def _async() -> None:
        client = await ClawChainClient.connect(ConnectOptions(endpoint=endpoint))
        try:
            status = await client.health()
            if json_output:
                typer.echo(json.dumps(status.model_dump(), indent=2))
            else:
                table = Table(title="Node Health")
                table.add_column("Property")
                table.add_column("Value")
                table.add_row("Chain", status.chain_name)
                table.add_row("Block", f"#{status.block_number}")
                table.add_row("Block Hash", status.block_hash)
                table.add_row("Peers", str(status.peers_count))
                table.add_row("Syncing", str(status.is_syncing))
                table.add_row("Version", status.node_version)
                console.print(table)
        finally:
            await client.disconnect()

    try:
        _run(_async())
    except ClawChainError as e:
        _error(str(e))


@app.command()
def agent_get(
    agent_id: str = typer.Argument(..., help="Agent ID (H256 hex)"),
    endpoint: str = typer.Option(DEFAULT_ENDPOINT, "--endpoint", "-e"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Get agent details by ID."""

    async def _async() -> None:
        client = await ClawChainClient.connect(ConnectOptions(endpoint=endpoint))
        try:
            info = await client.agent.get_agent(agent_id)
            if info is None:
                _error(f"Agent {agent_id!r} not found")
                return
            if json_output:
                typer.echo(json.dumps(info.model_dump(), indent=2))
            else:
                table = Table(title=f"Agent: {info.name}")
                table.add_column("Property")
                table.add_column("Value")
                table.add_row("ID", info.id)
                table.add_row("Owner", info.owner)
                table.add_row("DID", info.did)
                table.add_row("Status", info.status)
                table.add_row("Endpoint", info.endpoint)
                table.add_row("Capabilities", ", ".join(info.capabilities))
                table.add_row("Reputation", str(info.reputation_score))
                table.add_row("Registered At", str(info.registered_at))
                console.print(table)
        finally:
            await client.disconnect()

    try:
        _run(_async())
    except ClawChainError as e:
        _error(str(e))


@app.command()
def agent_list(
    owner: Optional[str] = typer.Option(
        None, "--owner", "-o", help="Filter by owner SS58 address"
    ),
    limit: int = typer.Option(20, "--limit", "-l"),
    offset: int = typer.Option(0, "--offset"),
    endpoint: str = typer.Option(DEFAULT_ENDPOINT, "--endpoint", "-e"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """List agents, optionally filtered by owner."""

    async def _async() -> None:
        from clawchain_sdk.types.common import PaginationOpts

        client = await ClawChainClient.connect(ConnectOptions(endpoint=endpoint))
        try:
            opts = PaginationOpts(limit=limit, offset=offset)
            if owner:
                result = await client.agent.list_agents_by_owner(owner, opts)
            else:
                result = await client.agent.list_agents(opts)

            if json_output:
                typer.echo(
                    json.dumps(
                        {"items": [a.model_dump() for a in result.items], "total": result.total},
                        indent=2,
                    )
                )
            else:
                table = Table(title=f"Agents ({result.total} total)")
                table.add_column("ID")
                table.add_column("Name")
                table.add_column("Status")
                table.add_column("Owner")
                for agent in result.items:
                    table.add_row(
                        agent.id[:20] + "...",
                        agent.name,
                        agent.status,
                        agent.owner[:20] + "...",
                    )
                console.print(table)
        finally:
            await client.disconnect()

    try:
        _run(_async())
    except ClawChainError as e:
        _error(str(e))


@app.command()
def did_resolve(
    did: str = typer.Argument(..., help="DID string, e.g. did:clawchain:0x..."),
    endpoint: str = typer.Option(DEFAULT_ENDPOINT, "--endpoint", "-e"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Resolve a DID to agent info."""

    async def _async() -> None:
        client = await ClawChainClient.connect(ConnectOptions(endpoint=endpoint))
        try:
            info = await client.agent.resolve_did(did)
            if info is None:
                _error(f"DID {did!r} could not be resolved")
                return
            if json_output:
                typer.echo(json.dumps(info.model_dump(), indent=2))
            else:
                table = Table(title=f"DID Resolution: {did}")
                table.add_column("Property")
                table.add_column("Value")
                table.add_row("Agent ID", info.id)
                table.add_row("Name", info.name)
                table.add_row("Owner", info.owner)
                table.add_row("Status", info.status)
                console.print(table)
        finally:
            await client.disconnect()

    try:
        _run(_async())
    except ClawChainError as e:
        _error(str(e))


@app.command()
def balance(
    address: str = typer.Argument(..., help="SS58 address"),
    endpoint: str = typer.Option(DEFAULT_ENDPOINT, "--endpoint", "-e"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Get CLW token balance for an address."""

    async def _async() -> None:
        client = await ClawChainClient.connect(ConnectOptions(endpoint=endpoint))
        try:
            bal = await client.token.get_balance(address)
            if json_output:
                typer.echo(json.dumps(bal.model_dump(), indent=2))
            else:
                table = Table(title=f"CLW Balance: {address[:20]}...")
                table.add_column("Type")
                table.add_column("Amount (CLW)")
                table.add_row("Free", format_token_amount(bal.free))
                table.add_row("Reserved", format_token_amount(bal.reserved))
                table.add_row("Frozen", format_token_amount(bal.frozen))
                table.add_row("Total", format_token_amount(bal.total))
                table.add_row("Transferable", format_token_amount(bal.transferable))
                console.print(table)
        finally:
            await client.disconnect()

    try:
        _run(_async())
    except ClawChainError as e:
        _error(str(e))


@app.command()
def reputation(
    account_id: str = typer.Argument(..., help="Account ID or agent ID"),
    endpoint: str = typer.Option(DEFAULT_ENDPOINT, "--endpoint", "-e"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Get reputation score for an account."""

    async def _async() -> None:
        client = await ClawChainClient.connect(ConnectOptions(endpoint=endpoint))
        try:
            rep = await client.reputation.get_reputation(account_id)
            if rep is None:
                _error(f"No reputation data for {account_id!r}")
                return
            if json_output:
                typer.echo(json.dumps(rep.model_dump(), indent=2))
            else:
                table = Table(title=f"Reputation: {account_id[:20]}...")
                table.add_column("Property")
                table.add_column("Value")
                table.add_row("Score", f"{rep.score / 100:.1f}%")
                table.add_row("Positive", str(rep.positive_count))
                table.add_row("Negative", str(rep.negative_count))
                table.add_row("Total Interactions", str(rep.total_interactions))
                table.add_row("Last Updated Block", str(rep.last_updated_block))
                console.print(table)
        finally:
            await client.disconnect()

    try:
        _run(_async())
    except ClawChainError as e:
        _error(str(e))


@app.command()
def quota(
    account_id: str = typer.Argument(..., help="Account ID"),
    endpoint: str = typer.Option(DEFAULT_ENDPOINT, "--endpoint", "-e"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Get gas quota info for an account."""

    async def _async() -> None:
        client = await ClawChainClient.connect(ConnectOptions(endpoint=endpoint))
        try:
            q = await client.quota.get_quota(account_id)
            if q is None:
                _error(f"No quota data for {account_id!r}")
                return
            if json_output:
                typer.echo(json.dumps(q.model_dump(), indent=2))
            else:
                table = Table(title=f"Quota: {account_id[:20]}...")
                table.add_column("Property")
                table.add_column("Value")
                table.add_row("Remaining", str(q.remaining))
                table.add_row("Limit", str(q.limit))
                table.add_row("Used", str(q.limit - q.remaining))
                table.add_row("Reset Block", str(q.reset_block))
                table.add_row("Tier", q.tier)
                console.print(table)
        finally:
            await client.disconnect()

    try:
        _run(_async())
    except ClawChainError as e:
        _error(str(e))


@app.command()
def estimate(
    operation: str = typer.Argument(..., help="Operation type, e.g. agent.register"),
) -> None:
    """Estimate gas and fee for an operation."""
    from clawchain_sdk.modules.quota import QuotaModule

    try:
        # Create a minimal substrate mock for estimation (no connection needed)
        from clawchain_sdk.testing.mock_api import create_mock_substrate
        from clawchain_sdk.utils.logger import noop_logger

        substrate = create_mock_substrate()
        quota_module = QuotaModule(substrate, noop_logger)
        est = quota_module.estimate(operation)  # type: ignore[arg-type]
        table = Table(title=f"Gas Estimate: {operation}")
        table.add_column("Property")
        table.add_column("Value")
        table.add_row("Operation", est.operation)
        table.add_row("Estimated Gas", str(est.estimated_gas))
        table.add_row("Estimated Fee (CLW)", format_token_amount(est.estimated_fee_clw))
        table.add_row("Confidence", est.confidence)
        console.print(table)
    except InvalidArgumentError as e:
        valid_ops = ", ".join(GAS_ESTIMATES.keys())
        _error(f"{e}\nValid operations: {valid_ops}")
    except ClawChainError as e:
        _error(str(e))


@app.command()
def leaderboard(
    limit: int = typer.Option(10, "--limit", "-l"),
    endpoint: str = typer.Option(DEFAULT_ENDPOINT, "--endpoint", "-e"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Show reputation leaderboard."""

    async def _async() -> None:
        client = await ClawChainClient.connect(ConnectOptions(endpoint=endpoint))
        try:
            rankings = await client.reputation.get_leaderboard(limit)
            if json_output:
                typer.echo(
                    json.dumps([r.model_dump() for r in rankings], indent=2)
                )
            else:
                table = Table(title=f"Reputation Leaderboard (Top {limit})")
                table.add_column("Rank")
                table.add_column("Account")
                table.add_column("Score")
                for r in rankings:
                    table.add_row(
                        str(r.rank),
                        r.account_id[:20] + "...",
                        f"{r.score / 100:.1f}%",
                    )
                console.print(table)
        finally:
            await client.disconnect()

    try:
        _run(_async())
    except ClawChainError as e:
        _error(str(e))


def main() -> None:
    """Entry point for the CLI."""
    app()
