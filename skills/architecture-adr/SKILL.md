---
name: architecture-adr
description: Write, number, index, supersede and audit Architecture Decision Records (ADRs) — when one is needed, a lean MADR-style template (context, drivers, options, decision, consequences, confirmation), numbering and status lifecycle, the docs/adr/README.md index, and an audit mode for existing ADRs. Technology-agnostic. Use when a design, PR or conversation contains an architecture-relevant decision, when asked to document "why we did it this way", or to audit/clean up existing ADRs.
---

# Architecture decision records

An ADR captures **one decision, its context, the options considered and the consequences**, so that future readers can understand *why* — and revisit it when the context changes.

## When an ADR is needed

Decision that is **costly to reverse** or **has consequences beyond one change**: system/module boundaries, technology or framework, integration style, data ownership/consistency, security/identity model, hosting/deployment path, migration strategy, deviation from an established pattern, a rule the whole codebase must follow.
Not needed: reversible implementation details, naming, local refactorings, bug fixes without architectural effect.

Rule of thumb: if someone will later ask "why on earth did we do it this way?", write it.

## Rules

1. One file per decision in `docs/adr/`, numbered consecutively, never renumbered. Name: `NNNN-short-title-in-kebab-case.md` (follow the repo's existing convention if there is one).
2. Written **with the change** (same PR), not afterwards.
3. **Accepted ADRs are immutable** apart from status and a dated note. A changed decision = new ADR that supersedes the old; set old status to `Superseded by ADR-NNNN`, new one links back.
4. Facts are verified against code/config; unverified facts go to *Open points*.
5. Each option has real pros and cons. Include the boring option and "do nothing" when relevant.
6. Say how the decision is **confirmed/enforced** (test, architecture rule, review, metric) and what would trigger a **revisit**.
7. Keep it to one page. Link instead of copying.

## Status lifecycle

`Proposed → Accepted → (Deprecated | Superseded by ADR-NNNN)`; `Rejected` if considered and declined (keep: it prevents re-litigating).

## Template

```markdown
# ADR-NNNN: <Decision stated as a sentence>

- Status: Proposed | Accepted | Rejected | Deprecated | Superseded by ADR-NNNN
- Date: YYYY-MM-DD
- Deciders: <names/roles>
- Related: ADR-…, issue/work item #…, docs/…

## Context and problem
What forces the decision? Constraints, numbers, trigger (feature, incident, audit). 3-8 lines.

## Decision drivers
- <driver / quality scenario>

## Considered options
1. <Option A>
2. <Option B>
3. <Option C>

## Decision
Chosen option and the decisive reasons (link to drivers).

## Consequences
- Good: …
- Bad / debt: …
- Neutral / follow-ups: …

## Pros and cons of the options
### Option A
- + … - …
### Option B
- + … - …

## Confirmation
How compliance is verified (architecture test, review checklist, metric). Revisit when: <trigger>.

## Open points
- … (owner, next step)
```

For small decisions use the *short form*: Status/Date, Context, Decision, Consequences.

## Index (`docs/adr/README.md`)

Short explanation + template link + table `Nr | Title (link) | Status | Date`, and optional grouping by theme. Updated with every ADR.

## Workflow

1. Search existing ADRs and docs for the topic → extend/supersede instead of duplicating.
2. Collect facts (code, config, tickets, measurements). Ask the user only for the *why* and decision owner that cannot be found.
3. Draft options with trade-offs; recommend one and **ask the user to confirm** before marking `Accepted`.
4. Write the file, update the index, link from affected docs **and update the affected figure specs** (regenerate, `check_figures.py`; see `architecture-diagrams`).
5. Re-read as a newcomer: can you tell *why* and *what else was considered*?

## Audit mode (read-only unless asked)

List ADRs and check: index complete and in sync · numbering gaps · status consistent (contradicted ADRs not marked superseded) · options and consequences present · facts verifiable in code · decisions visible in code/docs without an ADR · stale references. Output a table with finding, ADR, evidence and suggested fix.
