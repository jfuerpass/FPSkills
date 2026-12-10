---
name: architecture-design
description: Design or evolve a software architecture from requirements to a justified decision — clarify drivers and constraints, turn quality attributes into testable scenarios, generate and compare options with explicit trade-offs, choose the simplest structure that meets the drivers, and define fitness functions. Technology-agnostic. Use when starting a new system or major feature, choosing between architectural options (monolith vs services, sync vs async, storage, integration style), modernising a legacy system, or when asked "how should we structure this?". Pairs with architecture-adr (record the decision), architecture-diagrams (draw it), architecture-docs (document it) and architecture-review (check it).
---

# Architecture design

Architecture = the decisions that are **expensive to change**. Spend effort there, keep everything else simple and reversible.

## Principles (apply in this order when they conflict)

1. **Drivers first.** Business goals, quality-attribute scenarios and constraints decide structure — not fashion, not the last project.
2. **Simplest thing that meets the drivers.** Start with a modular monolith/one deployable unless a driver (independent scaling, team autonomy, isolation, different tech lifecycle) *proves* otherwise. Every added moving part needs a named driver.
3. **Make trade-offs explicit.** There is no best architecture, only one that fits these drivers. Every option has costs; write them down.
4. **Defer irreversible decisions; take reversible ones fast.** Put volatile choices behind a boundary (port/adapter, anti-corruption layer) so they can change later.
5. **Optimise for change and comprehension.** High cohesion inside modules, low coupling between, explicit dependency direction, one concept = one place.
6. **Design for operations.** Observability, deployability, failure handling and cost are design concerns, not afterthoughts.
7. **Security and privacy by design.** Trust boundaries, least privilege and data classification are part of the first sketch.
8. **Evidence over opinion.** Prototype/measure the risky 10 %; guard the result with automated fitness functions.

## Method

### 1. Frame (stop and ask if missing)
- Purpose, users, stakeholders, success measure, lifetime.
- **Constraints:** budget, team skills/size, deadlines, mandated tech, compliance, existing systems, hosting.
- **Scope & context:** what is in/out; neighbouring systems and who owns them.
- **Scale & shape of load:** users, requests/s, data volume/growth, peaks, read/write ratio. Numbers, even rough.

Only ask what changes the design; otherwise state an assumption and mark it.

### 2. Quality attributes → scenarios
Rank the top 3-5 attributes (see `references/quality-attributes.md`) and write each as a **testable scenario**: *source – stimulus – environment – response – measure*. Example: "During peak (500 req/s), when one dependency times out, the API returns degraded data within 300 ms p95 and recovers automatically within 60 s." Attributes without a measure are wishes.

### 3. Identify the hard parts
List the few decisions that are costly to reverse: system boundaries, data ownership and consistency model, integration style, identity/trust model, hosting model, core domain model. Everything else follows later.

### 4. Generate options
For each hard part produce **2-3 genuinely different options** (include "do nothing/keep" and the boring option). Use `references/tradeoffs.md` as a prompt list, not as an answer.

### 5. Evaluate
Score each option against the scenarios, plus cost, risk, team fit, reversibility and time to first value. Prefer a small weighted table over prose. Identify the **top risks** per option and a cheap experiment (spike, load test, proof of concept) for each risk that could invalidate the choice.

### 6. Decide and record
Choose; write an ADR (`architecture-adr`) with options and consequences. State what would make you revisit (trigger conditions).

### 7. Shape the structure
- Split by **business capability / bounded context**, not by technical layer alone; each module owns its data and exposes a narrow interface.
- Dependencies point from volatile to stable; domain logic does not depend on frameworks, transport or storage.
- Cross-cutting concerns (authN/Z, logging, config, resilience) are handled once, centrally, not per feature.
- Integration: prefer the least coupling that satisfies the scenario (in-process call < sync API < async messages/events); make contracts explicit and versioned.
- Data: one owner per dataset; consistency chosen per use case (strong where money/safety, eventual where tolerable); migration path planned.
- Evolution: plan the strangler/branch-by-abstraction path for legacy; avoid big-bang unless justified.

### 8. Guard it
Define **fitness functions** (automated checks) for the critical drivers: dependency rules (architecture tests), performance budgets, security scans, contract tests, deployment frequency, cost limits. An architecture rule nobody checks will erode.

### 9. Output
A short design note: context · drivers (scenarios) · hard decisions with chosen option and ADR link · structure sketch (C4 context + container, see `architecture-diagrams`) · risks and experiments · fitness functions · open questions. Keep it to what a newcomer needs to challenge the design. When the design is adopted, update docs, ADR and figure specs together (`architecture-docs` → "Update triggers").

## Anti-patterns to call out

Resume-driven design · distributed monolith (services sharing a DB or release train) · premature microservices/event sourcing/CQRS · golden hammer · big design up front without feedback · shared "common" library that couples everything · architecture by diagram (never validated in code) · ignoring Conway's law · no failure/rollback story · "we'll add security/observability later".

## Rules of thumb

- If you cannot name the scenario a component serves, remove it.
- A boundary you cannot test (contract, architecture test) is not a boundary.
- Reversible → decide in a day; irreversible → decide with evidence and an ADR.
- Prefer boring, well-understood technology for the core; spend novelty budget where it creates real advantage.
