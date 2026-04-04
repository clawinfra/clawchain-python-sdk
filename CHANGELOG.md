# Changelog

## [1.0.0] — 2026-04-04

### Added

- **Agent Module** — `get_agent`, `require_agent`, `get_owner_agents`, `list_agents`, `list_agents_by_owner`, `resolve_did`
- **Reputation Module** — `get_reputation`, `get_agent_reputation`, `get_history`, `get_leaderboard`
- **Quota Module** — `get_quota`, `has_quota`, `estimate`, `get_usage_history`
- **Token Module** — `get_balance`, `get_balances`, `get_total_supply`, `get_metadata`
- **CLI** — 10 commands: `health`, `agent-get`, `agent-list`, `did-resolve`, `balance`, `reputation`, `quota`, `estimate`, `leaderboard`
- **Signers** — `KeypairSigner` (sr25519), `DelegateSigner` (Phase 2 stub), `ExternalSigner` (Phase 2 stub)
- **Testing** — `create_mock_client`, mock fixtures for agents, reputation, quota
- **Error Hierarchy** — `ClawChainError` base with 10 specific error types
- **Utilities** — SS58/H256 validation, SCALE codec helpers, logger protocol, exponential backoff retry
- **Examples** — Standalone usage, LangChain tool integration, EvoClaw plugin
- Full type hints, PEP 561 `py.typed` marker
- Pydantic v2 models for all data types
- Async-first API design
