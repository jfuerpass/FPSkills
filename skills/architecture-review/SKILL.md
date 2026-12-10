---
name: architecture-review
description: Review an existing or proposed architecture (code repo, design doc, PR) against its own drivers and universal architecture principles — structure and dependencies, coupling, data ownership, resilience, security, observability, deployability, evolvability, documentation and decision hygiene. Produces an evidence-based findings report with severity and recommended ADRs. Technology-agnostic. Use when asked to review/assess/audit an architecture, check a design before implementation, find architectural risks or tech debt, or verify that code still matches the documented architecture.
---

# Architecture review

Goal: find the **few findings that matter** and prove them with evidence. Not a style audit.

## Rules

- **Evidence or it did not happen.** Every finding cites a file/path/line, config, doc or measurement. No evidence → list under *Unverified questions*, not as a finding.
- Review against the system's **own drivers** (scenarios, constraints) first, then universal principles. A "violation" of a generic rule that does not hurt a driver is at most *info*.
- Read-only. Do not change code or docs unless asked.
- Separate **fact**, **interpretation**, **recommendation**.
- Prefer a small number of high-value findings (≤ 10 detailed) over an exhaustive list; summarise the rest.

## Process

1. **Scope & drivers** — what is reviewed; find stated goals/scenarios/constraints (docs, ADRs, README). If none exist, that is finding #1; infer provisional drivers and say so.
2. **Reconstruct the actual architecture from code** — modules/projects and their dependencies, entry points, data stores and owners, external calls, deployment units, config/secrets handling, tests. (See `architecture-diagrams` → "Deriving facts from code".)
3. **Compare** actual vs. documented/intended: drift, undocumented decisions, orphaned docs.
4. **Walk the checklist** (below) and probe risky areas deeper.
5. **Rate** each finding and propose a remedy with effort and the ADR/experiment it needs.
6. **Report** (format below).

## Checklist

**Structure & coupling**
- Clear modules/bounded contexts with a narrow public interface? Dependency direction explicit and acyclic? Domain logic independent of frameworks/transport/storage?
- Any "shared kernel/common" library that everything depends on? Cyclic or hidden dependencies (shared DB tables, shared mutable config)?
- Unnecessary layers/abstractions with one implementation and no boundary reason? Or missing boundaries around volatile parts?

**Data**
- One owner per dataset? Consistency model stated per use case? Migrations backward compatible and reversible? Large queries paged/bounded? Retention and classification defined?

**Integration**
- Contracts explicit, versioned, tested? Timeouts, retries (bounded, jittered), idempotency, error model, rate limits? Async paths: duplicates, ordering, dead letters?

**Resilience & operations**
- Failure of each dependency analysed? Graceful degradation? Health checks, restart, backups with *tested* restore? Capacity/limits known?
- Observability: structured logs with correlation ids, metrics tied to SLOs, traces, actionable alerts, runbooks?

**Security & privacy**
- Trust boundaries and data classes identified? AuthN at edge, AuthZ near data, enforced server-side? Secrets out of repo/logs? Least-privilege identities? Input validation, dependency/supply-chain scanning, audit trail? Threat model for new boundaries?

**Delivery & evolvability**
- Reproducible build, automated tests at the right levels, deployment automated with rollback? Infrastructure as code? Feature flags / progressive delivery where risk warrants?
- Fitness functions exist for critical drivers (architecture tests, perf budgets, contract tests)? Change cost: how many places for a typical change?

**Documentation & decisions**
- Context/container views current? Decisions recorded as ADRs with alternatives? Docs match code? Onboarding path exists?
- Figures: generated from a spec, in sync (`check_figures.py`), every figure has alt text and a text twin, planned vs. implemented marked? Missing standard views (overview, runtime flow, deployment, data/privacy flow)?

**Cost & sustainability**
- Cost drivers known? Over-provisioning or lock-in without exit story?

## Severity

| Level | Meaning |
|---|---|
| **Critical** | threatens a top driver now (data loss, security breach, outage risk, blocked delivery) |
| **High** | likely to hurt within the planning horizon; fix soon |
| **Medium** | erodes changeability/operability; plan it |
| **Low / Info** | worth knowing; no action required |

## Report format

```markdown
# Architecture review — <system> (<date>)

## Summary
3-5 lines: overall assessment, top risks, what is good.

## Scope, drivers, assumptions
...

## Findings
| # | Severity | Area | Finding (fact) | Evidence | Impact | Recommendation | Effort |
|---|---|---|---|---|---|---|---|

## Strengths
What to keep (with evidence).

## Drift between docs and code
...

## Decisions needed (candidate ADRs)
...

## Unverified questions
...
```

Close with a prioritised next-steps list (max 5) and which findings should become ADRs or fitness functions.
