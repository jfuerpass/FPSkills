# Context

Last verified: 2026-12-07 · Evidence: `README.md`, `skills/`.

**Purpose:** a public collection of agent skills that help architects create better architecture documentation. The repository is the single source of truth (ADR-0001).

![System context](figures/1-context.png)

| Element | Role | Status |
|---|---|---|
| Author | edits and reviews skills | in place |
| `skills/` | six skills | in place |
| `docs/` | ADRs, views, review of the repo itself | in place |
| `~/.copilot/skills` | runtime location read by Copilot CLI (Claude Code: `~/.claude/skills`) | linked per machine |
| Git remote | distribution and contributions | public repository |
| Target repositories | where skills are applied | vary |
