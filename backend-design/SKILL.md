---
name: backend-design
description: Use when: designing or reviewing server-side structure - domain model, SQL/NoSQL schema, pooling, API contracts, auth, validation - in the language/framework/database the USER chose after system-design ("design the backend only", "schema/API design for X"). Do not use for: frontend UI, browser tests, code review, or debugging. Standalone or via /dev; never pick the stack yourself.
---

# Backend design

Design against the approved system design (data flows, tier, scale) and the user-selected stack. This skill is **language-independent**: it produces contracts, schemas and structures in neutral terms (tables, collections, endpoints, flows, policies). Syntax, drivers and framework specifics come from the chosen stack's **current official documentation** - never from memory, never assumed.

## Entry checks

- Approved system design: data flows, tier/architecture, scale assumptions. Missing -> stop and get it (or run `system-design` first).
- User-selected: **language, framework, database (SQL/NoSQL), hosting.** Not selected -> ask with a decision matrix; never assume a language.
- Research the chosen stack's current official docs (official repo/org docs, driver/ORM guides, MDN for platform APIs, OWASP for security). Record source + date in the research ledger and `.dev/worklog.md`. No network -> mark BLOCKED / INFERRED and say so.

## Design order

1. **Domain model**: entities, relationships, invariants, lifecycles. Draw the ER model (Mermaid). Write the invariants as sentences ("an order always belongs to exactly one customer") - the schema exists to enforce them.
2. **Storage class**: SQL vs NoSQL by **access pattern**, not fashion (table below). When the choice shapes architecture or cost, the user confirms it.
3. **Schema design** -> `references/database-design.md`:
   - Fields: type, nullability, defaults, constraints, unique keys, unicode/length/timezone care.
   - Relationships: the integrity mechanism actually used (FKs or application-enforced) - say which and why.
   - Indexes: one per documented access pattern, each with the query it serves; no speculative indexes.
   - Migrations: forward, ordered, reversible where rollback matters (expand/contract when old and new code must coexist).
   - Retention and deletion rules for personal data.
4. **Connections and access layer**:
   - Pool sized against the database/platform's documented limits (state assumptions; verify official docs).
   - Timeouts everywhere: connect, query, transaction. Bounded retries only for idempotent operations.
   - Transaction boundaries where atomicity is required; a transaction never spans an external HTTP call.
   - No N+1: design batch/load patterns; pagination with stable ordering and a max page size; filter/sort fields allowlisted.
   - Caches/read replicas only with a stated need and an invalidation plan.
5. **API design** -> `references/api-design.md`: style (REST default; GraphQL/events only if selected or justified), then a contract per endpoint: method, path, auth, authz, validation, request/response shape, error format and status codes, pagination, idempotency, rate limit, caching. Stable endpoint IDs for traceability; one consistent response/error envelope; a versioning policy; an API documentation artifact.
6. **Authentication and authorization**: authn method chosen by the architecture (do not default to JWT); authz matrix resource x action x role including object-level and tenant isolation; session/token lifecycle (issue, refresh, revoke, expiry); re-authentication for sensitive actions.
7. **Validation pipeline** for every entry point: parse -> validate -> normalize -> authorize -> process. Server-side always; frontend validation is UX only. Unknown fields rejected where required.
8. **Security baseline** -> `references/security-baseline.md`: OWASP Top 10 (awareness) and ASVS (verifiable requirements), API Security Top 10 - re-check current versions when planning; secrets externalized; injection; mass assignment; safe errors; CORS; rate limits on auth and expensive endpoints; uploads; webhook signatures/replay; SSRF; logging without secrets or sensitive personal data.
9. **Observability sized to the tier**: structured logs with request/correlation IDs, health endpoints (`/healthz` liveness, `/readyz` readiness without expensive checks per probe), error monitoring hooks.
10. **Modular structure**: one responsibility per module, explicit dependency direction, forbidden paths (e.g. routes -> services -> repositories; no shortcuts past services). **Every module and file gets a one-line reason it exists**, recorded in `.dev/worklog.md` and the file-responsibility matrix - so the user can see why each piece was introduced. Nothing is created "just in case".

## SQL vs NoSQL (reasoning default; confirm with the user when it shapes the architecture)

| Choose SQL when | Choose NoSQL when |
|---|---|
| Strong relationships, joins, referential integrity | Document/key-value/access-pattern-shaped data dominates |
| Transactions across related records | Horizontal scale by key is the primary driver |
| Ad-hoc querying/reporting over structured data | Shape evolves often and migrations are costly |
| Constraints are the enforcement mechanism | Data naturally nests per aggregate |

Both require: access patterns first, indexes tied to real queries, defined pagination, a backup/restore story, and a stated consistency expectation. Polyglot persistence only with a written reason.

## Hard rules

- **Language-neutral output**: no language syntax, no framework APIs, no guessed driver calls. If an example helps, use pseudo-contract notation and label it as such.
- **Never invent** versions, package names, limits, env keys or config syntax - check current official docs (research ledger) or mark UNKNOWN.
- **No placeholders, no future prediction**: no speculative endpoints, tables, fields, flags or queue "for later". Unplanned needs are DEFERRED with a reason.
- **Every structural choice carries a why** - rationale (and rejected alternatives) in `.dev/worklog.md` (temporary, local, gitignored; see README); the approved contracts themselves go to the blueprint / design doc.
- **Stop and ask**: conflicting requirements, destructive migrations, a new external service, auth-model changes, cost or lock-in implications.

## Output

- ER/data model diagram + schema spec (entities, constraints, indexes with reasons, migrations).
- Connection, transaction, timeout, retry and pagination policy.
- Full API contract set + error catalog + versioning policy.
- Authn/authz matrix (resource x action x role/tenant).
- Security checklist mapped to concrete controls.
- Module map with reasons + dependency/forbidden-path rules.
- Env contract (variable, required, public/private, source, purpose).
- Research ledger + worklog entries for every decision.

## Exit

The user has approved the backend design. Next: `frontend-development` (which asks the user for colors, fonts and icons) - or Stage 1 submission under `agent-lifecycle`. Implementation happens in Stage 2 - not here.

## References

- `references/database-design.md` - SQL and NoSQL schema method, indexing, migrations, data safety.
- `references/api-design.md` - contract template, REST conventions, errors, pagination, idempotency, versioning.
- `references/security-baseline.md` - security controls checklist mapped to the design.

## Read next

> 📖 `_shared/protocol.md` — response rules, artifact paths, preview rule, and this skill's
> limits. Start at `dev/SKILL.md` for full project work. This skill also works standalone.
