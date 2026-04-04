"""
Standalone usage example for the ClawChain Python SDK.

Run: uv run python examples/standalone_usage.py
"""

import asyncio

from clawchain_sdk import ClawChainClient, ConnectOptions
from clawchain_sdk.utils.address import format_token_amount
from clawchain_sdk.utils.logger import console_logger


async def main() -> None:
    # Connect to testnet
    client = await ClawChainClient.connect(
        ConnectOptions(
            endpoint="wss://testnet.clawchain.win:9944",
            logger=console_logger,
        )
    )

    try:
        # Check node health
        health = await client.health()
        print(f"Connected to {health.chain_name} at block #{health.block_number}")
        print(f"Peers: {health.peers_count}, Syncing: {health.is_syncing}")

        # Query an agent
        owner = "5GrwvaEF5zXb26Fz9rcQpDWS57CtERHpNehXCPcNoHGKutQY"
        agents = await client.agent.get_owner_agents(owner)
        print(f"\nAgents owned by {owner}: {len(agents)}")

        for agent_id in agents:
            info = await client.agent.get_agent(agent_id)
            if info:
                print(f"  - {info.name} ({info.status})")
                print(f"    DID: {info.did}")
                print(f"    Capabilities: {', '.join(info.capabilities)}")

        # Check token balance
        balance = await client.token.get_balance(owner)
        print(f"\nCLW Balance:")
        print(f"  Free: {format_token_amount(balance.free)} CLW")
        print(f"  Transferable: {format_token_amount(balance.transferable)} CLW")

        # Check reputation
        rep = await client.reputation.get_reputation(owner)
        if rep:
            print(f"\nReputation: {rep.score / 100:.1f}%")
            print(f"  Interactions: {rep.total_interactions}")

        # Gas estimation
        estimate = client.quota.estimate("agent.register")
        print(f"\nGas estimate for agent.register:")
        print(f"  Gas: {estimate.estimated_gas}")
        print(f"  Fee: {format_token_amount(estimate.estimated_fee_clw)} CLW")

        # Leaderboard
        top = await client.reputation.get_leaderboard(5)
        print(f"\nTop {len(top)} by reputation:")
        for entry in top:
            print(f"  #{entry.rank} {entry.account_id[:12]}... score={entry.score}")

    finally:
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
