"""Agent data models for the ClawChain SDK."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

# Agent identifier — H256 hex string
AgentId = str

# Agent lifecycle status
AgentStatus = Literal["Active", "Inactive", "Suspended", "Deactivated"]


class AgentInfo(BaseModel):
    """Full agent information from on-chain storage."""

    model_config = ConfigDict(frozen=True)

    id: AgentId
    owner: str  # SS58 owner address
    did: str  # did:clawchain:<id>
    name: str
    description: str
    endpoint: str  # Agent's service URL
    capabilities: list[str]
    status: AgentStatus
    registered_at: int  # Block number when registered
    updated_at: int
    reputation_score: int  # Cached from reputation pallet


class RegisterAgentParams(BaseModel):
    """Parameters for registering a new agent."""

    model_config = ConfigDict(frozen=True)

    name: str
    description: str
    endpoint: str
    capabilities: list[str] = Field(default_factory=list)
    did_document: Optional["DidDocument"] = None


class UpdateAgentParams(BaseModel):
    """Parameters for updating an existing agent."""

    model_config = ConfigDict(frozen=True)

    name: Optional[str] = None
    description: Optional[str] = None
    endpoint: Optional[str] = None
    capabilities: Optional[list[str]] = None


class VerificationMethod(BaseModel):
    """DID verification method."""

    model_config = ConfigDict(frozen=True)

    id: str
    type: str
    controller: str
    public_key_multibase: Optional[str] = None


class ServiceEndpoint(BaseModel):
    """DID service endpoint."""

    model_config = ConfigDict(frozen=True)

    id: str
    type: str
    service_endpoint: str


class DidDocument(BaseModel):
    """W3C DID document."""

    model_config = ConfigDict(frozen=True, populate_by_name=True)

    context: list[str] = Field(alias="@context", default_factory=list)
    id: str
    verification_method: list[VerificationMethod] = Field(default_factory=list)
    service: list[ServiceEndpoint] = Field(default_factory=list)
