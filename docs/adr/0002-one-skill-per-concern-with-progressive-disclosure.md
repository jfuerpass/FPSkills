# ADR-0002: One skill per concern, details in `references/`

- Status: Proposed
- Date: 2026-12-07
- Deciders: Maintainer
- Related: ADR-0001

## Context and problem
Agents load skill descriptions in every session and a skill body when it matches. A single large "architecture" skill would load design, review, ADR, docs and diagram knowledge at once, although a task usually needs one of them.

## Decision drivers
- S1: precise triggering by description
- S3: small context footprint
- Independent evolution of each concern

## Considered options
1. One architecture skill with sections
2. One skill per concern (design, review, adr, docs, diagrams), large detail in `references/`

## Decision
Option 2. `SKILL.md` stays within about 100 lines and 6 KB: purpose, rules, workflow. Long lists (trade-offs, quality attributes) live in `references/` and are linked from the body. Skills reference each other by name, never by path.

## Consequences
- Good: only the relevant instructions are loaded; skills can be improved or retired independently.
- Bad: five descriptions are loaded every session; cross-references must be kept consistent; users must know which skill fits (mitigated by the skill map in `docs/architecture/figures/2-skill-map.png`).

## Pros and cons of the options
### 1. One skill
- + one place - large context, vague trigger, hard to maintain
### 2. Per concern
- + focused, small - more descriptions, overlap risk (see review finding F2)

## Confirmation
Validation script checks `SKILL.md` length and description size. Revisit when two skills are always used together.

## Open points
- Measure trigger precision (S1).
