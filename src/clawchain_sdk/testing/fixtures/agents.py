"""Agent test fixtures for the ClawChain SDK."""

from __future__ import annotations

from clawchain_sdk.types.agent import AgentId, AgentInfo

MOCK_AGENT_ID: AgentId = "0x" + "ab" * 32
MOCK_AGENT_ID_2: AgentId = "0x" + "cd" * 32
MOCK_OWNER_ADDRESS = "5GrwvaEF5zXb26Fz9rcQpDWS57CtERHpNehXCPcNoHGKutQY"

mock_agent = AgentInfo(
    id=MOCK_AGENT_ID,
    owner=MOCK_OWNER_ADDRESS,
    did=f"did:clawchain:{MOCK_AGENT_ID}",
    name="Test Agent",
    description="A test autonomous agent",
    endpoint="https://agent.example.com",
    capabilities=["text", "reasoning"],
    status="Active",
    registered_at=100,
    updated_at=200,
    reputation_score=8500,
)

mock_agent_list: list[AgentInfo] = [
    mock_agent,
    AgentInfo(
        id=MOCK_AGENT_ID_2,
        owner=MOCK_OWNER_ADDRESS,
        did=f"did:clawchain:{MOCK_AGENT_ID_2}",
        name="Agent Two",
        description="Second test agent",
        endpoint="https://agent2.example.com",
        capabilities=["code", "analysis"],
        status="Active",
        registered_at=150,
        updated_at=250,
        reputation_score=7200,
    ),
]
