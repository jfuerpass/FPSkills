# ADR-0003: Skills are technology- and organisation-agnostic

- Status: Accepted
- Date: 2026-12-07
- Deciders: Hannes
- Related: ADR-0002

## Context and problem
A first draft of the architecture guidelines embedded rules of one project (stack versions, hosting, process gates). Hannes decided that the skills must be **global**: usable in any repository, with a high design standard, without organisation-specific guidelines.

## Decision drivers
- S5: portability across repositories and employers
- Longevity: principles outlive tool choices

## Considered options
1. Embed the organisation's reference architecture in the skills
2. Keep skills agnostic; organisation and project rules live in each repo's `AGENTS.md`/ADRs and win on conflict

## Decision
Option 2. Skills encode method and universal principles (drivers, quality scenarios, trade-offs, ADRs, C4/arc42, evidence-based review, fitness functions). Technology examples are illustrative only.

## Consequences
- Good: reusable everywhere; no stale org rules inside skills.
- Bad: organisation-specific checks need a separate layer (e.g. a future org-specific skill or the repo's AGENTS.md).

## Confirmation
Validation: grep for organisation and project names in `skills/` finds nothing. Revisit if a second, org-specific skill set is wanted — then add it as separate skills, not by editing these.

## Open points
- None.
