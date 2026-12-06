# Database design reference

Method: **access patterns first, schema second.** List the queries the application will actually run (from the data flows), then design the structure that serves them efficiently and enforces the invariants.

## Access-pattern worksheet (fill before modeling)

| # | Query/flow | Filters | Sort | Volume | Latency need | Consistency need |
|---|---|---|---|---|---|---|
| 1 | e.g. list a user's orders | user_id, status | created_at desc | high | interactive | read-your-writes |

Every table/collection, index and denormalization must trace to a row here or to an invariant. Anything else is speculative.

## SQL schema discipline

- Normalize to a sensible degree (3NF default); denormalize only with a written reason (a measured query cost) and a sync strategy.
- Keys: surrogate vs natural chosen deliberately; every table has a primary key; FKs enforce relationships unless there is a stated reason not to.
- Constraints do the work: NOT NULL, UNIQUE, CHECK, FK - the database is the last line of defense against bad data, not the application alone.
- Types: exact types for money (integer minor units or DECIMAL - never float), UTC or explicitly documented timezone for timestamps, unicode-safe text (utf8mb4-equivalent), bounded lengths on strings that enter indexes.
- Indexes: one per documented access pattern; composite index column order follows the query (equality first, then range/sort); remember indexes cost writes and storage - no speculative ones; drop indexes that no pattern uses.
- Migrations: versioned, ordered, forward by default; expand/contract (add new, backfill, switch reads, remove old) whenever a deploy must tolerate running old code; destructive steps never ride along silently.
- Query safety: parameterized statements only; pagination with stable ordering (tie-breaker on the key); bound every WHERE; no SELECT * on wide tables in hot paths.

## NoSQL schema discipline (document/key-value)

- **Query-driven modeling**: design around the access patterns; the schema serves the reads, even if that means storing the same fact twice.
- Denormalization is a decision with a cost: document the duplication, who updates each copy, and what happens when a write partially fails (compensating update, version field, or single-writer rule).
- Keys/partition strategy: pick the partition key from the access pattern (cardinality and distribution checked - no hot keys); understand what a scan means for cost and latency.
- Consistency: choose per operation (strong vs eventual) explicitly; read-after-write surprises are the classic defect - document which reads may lag.
- Embedded vs referenced: embed while the child is bounded, owned and read with the parent; reference when it is shared, unbounded or independently queried.
- Validation still matters: application-level schema validation (types, required, ranges) since the database may enforce little.

## Connections and runtime (both worlds)

- Pool: size <= database/platform documented connection limits minus headroom (verify official docs; state the assumption). Undersized pool = latency spikes; oversized = outage under load.
- Timeouts: connect timeout and query/transaction deadline on every call; a hung query must fail visibly, not pile up.
- Retries: only idempotent operations, bounded, with backoff; never retry a transaction whose outcome is unknown without an idempotency story.
- Transactions: define boundaries around invariants; keep them short; never include external HTTP calls inside; know your isolation level's anomaly consequences (read skew, lost update).
- Lazy loading traps: design to avoid N+1 (batch fetch, JOIN, or dataloader-style caching with clear invalidation).

## Data safety and lifecycle

- Backup: what, frequency, retention, encryption, and a **tested restore** procedure (an unrestored backup is not proof of recoverability). Record RPO/RTO expectations if the user cares.
- Personal data: retention period, deletion/export path, PII minimization (store what the flow needs), masking in non-production.
- Seeding: synthetic data only in non-production; never production copies.
- Growth: what table/collection grows without bound, and the plan (partition, archive, purge) - written before launch, not after the first incident.

## Verification (design-time)

- [ ] Every access-pattern row is served by a designed query and an index (or an explicit accept of a scan with justification).
- [ ] Every invariant has an enforcement point (constraint or named application check).
- [ ] Every migration has a rollback/compat story.
- [ ] Connection/timeout/retry policy written; pool assumption sourced or marked UNKNOWN.
- [ ] Backup and restore procedure written; retention/deletion rules written.
- [ ] Reason recorded for each denormalization, index and collection choice in `.dev/worklog.md`.
