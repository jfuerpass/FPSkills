# Context

Last verified: 2026-12-07 · Evidence: `README.md`, `skills/`, `~/.copilot/skills` listing.

**Purpose:** a personal, global collection of agent skills, starting with architecture. The repository is the single source of truth (ADR-0001, proposed).

![System context](figures/1-context.png)

| Element | Role | Status |
|---|---|---|
| Author | edits and reviews skills | in place |
| `skills/` | six skills | in place |
| `docs/` | ADRs, views, review of the repo itself | in place |
| `~/.copilot/skills` | runtime location read by Copilot CLI | junctions to `skills/*` (2026-12-07) |
| Git remote | backup and sharing | `github.com/jfuerpass/FPSkills`, pushed (2026-12-07) |
| Target repositories | where skills are applied | vary |
