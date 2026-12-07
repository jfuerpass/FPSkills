# Trade-off prompts for the hard decisions

Not answers — questions and typical costs to feed step 4/5 of the design method. Each choice depends on the drivers.

## System decomposition
| Option | Choose when | Costs |
|---|---|---|
| Modular monolith | one team/few teams, shared release, evolving domain, need for simple ops and consistency | discipline needed to keep modules apart; scales as one unit |
| Services (few, coarse) | clear bounded contexts, independent scaling/lifecycle/team autonomy | network failure modes, distributed data, contract/version mgmt, ops overhead |
| Many fine-grained services | very large org, strong platform/ops maturity | complexity tax, latency, hard debugging, distributed transactions |
| Serverless / functions | spiky, event-driven, short tasks | cold starts, vendor coupling, local-dev/test friction, limits |

Heuristic: split along business capabilities and data ownership; if two parts always change together or share a DB, they are one unit.

## Integration style
- **In-process call** → simplest, atomic; couples release.
- **Sync API (REST/gRPC)** → simple request/response; temporal coupling, cascading failure → needs timeouts, retries, circuit breakers, versioning.
- **Async messaging/events** → decoupling, buffering, fan-out; eventual consistency, ordering, duplicates → need idempotent consumers, outbox, dead-letter handling, schema evolution.
- **Shared database** → avoid across ownership boundaries (hidden coupling).
- **File/batch** → fine for bulk/low-frequency; latency, partial failure, reconciliation.

## Data and consistency
- One owner per dataset; others read via API, events or replicas.
- Strong consistency where invariants/money/safety demand it; otherwise eventual + compensation (sagas) with idempotency.
- Relational by default for transactional business data; specialised stores (document, search, cache, time-series, graph) only for access patterns that need them.
- CQRS/event sourcing only for proven needs (audit-by-design, complex read models, temporal queries) — they raise complexity permanently.
- Schema evolution: expand → migrate → contract; backward-compatible changes; rollback possible.

## State, scaling, caching
- Stateless services + external state scale horizontally.
- Cache with a defined owner, TTL and invalidation story; measure before adding.
- Partition/shard only after simpler fixes (indexes, queries, read replicas, caching) are exhausted.

## Resilience
Timeouts everywhere · bounded retries with exponential backoff and jitter · idempotent operations · circuit breaker/bulkhead for shared resources · backpressure/queues for load · graceful degradation · health checks + automatic restart · chaos/failure tests for critical paths.

## Security architecture
Define trust boundaries and data classification first. Authenticate at the edge, authorise close to the data; least privilege for services (managed identities, short-lived tokens); secrets in a vault; validate input at boundaries; encrypt in transit and at rest; audit security-relevant actions; threat-model (STRIDE) new boundaries.

## Build vs buy vs adopt
Core differentiator → build. Commodity → buy/managed service. Evaluate exit cost (data portability, API lock-in), total cost over lifetime, operational burden, support.

## Migration / modernisation
Strangler fig (route gradually), branch by abstraction, parallel run for verification, anti-corruption layer between old and new models, data sync strategy (dual-write is risky; prefer outbox/CDC), explicit cut-over and rollback criteria. Big-bang only with strong justification.

## Frontend / API contracts
Contract-first APIs, explicit versioning, consistent error model, pagination for collections, idempotency keys for unsafe retries, backwards-compatible evolution; backend-for-frontend when clients differ significantly.
