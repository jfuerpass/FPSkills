# Quality attributes and scenarios

Use this list to pick the 3-5 attributes that really drive the design, then write a scenario for each (`source – stimulus – environment – response – measure`).

| Attribute | Questions | Typical measure | Typical tactics |
|---|---|---|---|
| Performance / latency | How fast per request, at what load? | p95/p99 latency, throughput | caching, indexes, async work, batching, locality |
| Scalability | What growth must be absorbed, and how fast? | users/data x N at cost y | statelessness, partitioning, queues, autoscaling |
| Availability | How much downtime is acceptable? | SLO (e.g. 99.9 %), RTO | redundancy, health checks, graceful degradation, rolling deploys |
| Resilience | What happens when a dependency fails? | recovery time, blast radius | timeouts, retries with backoff + jitter, circuit breaker, bulkheads, idempotency |
| Durability / recovery | What data may never be lost? | RPO, backup restore test | replication, backups, transactional outbox, immutable logs |
| Security | Who may do what; what are we protecting? | threat model coverage, findings | least privilege, authN/Z at the boundary, secrets mgmt, input validation, encryption, audit |
| Privacy / compliance | Which data classes, which rules? | audit pass, retention rules | data minimisation, classification, retention jobs, access logs |
| Modifiability | Which changes are likely? | lead time / files touched per change | modular boundaries, ports/adapters, feature flags, contracts |
| Testability | Can behaviour be verified cheaply? | test time, coverage of risks | dependency injection, pure domain logic, test seams |
| Deployability | How often and how safely do we ship? | deploy frequency, change-failure rate, rollback time | CI/CD, IaC, blue-green/canary, backward-compatible migrations |
| Observability | Can we explain behaviour in production? | time to detect/diagnose | structured logs, metrics, traces, correlation ids, SLO alerts |
| Operability / cost | Who runs it, what does it cost? | cost per unit, toil hours | managed services, automation, right-sizing, runbooks |
| Interoperability | Who must integrate, with which contracts? | integration lead time | open standards, versioned APIs, anti-corruption layer |
| Usability / accessibility | Who are the users? | task time, WCAG level | UX research, accessible components |

## Scenario template

> **Source** (who/what) **does Stimulus** under **Environment** → system **Response** → measured by **Measure**.

Example (resilience): *A downstream payment provider times out (stimulus) during peak load (environment); checkout still accepts the order, queues the payment and confirms within 2 s p95 (response); no order lost, ≥99.5 % of queued payments settle within 15 min (measure).*

## Conflicts to surface

Performance vs. security (encryption, checks) · availability vs. consistency · modifiability vs. performance (abstractions) · time-to-market vs. everything · cost vs. redundancy. Name the conflict and the chosen side in the ADR.
