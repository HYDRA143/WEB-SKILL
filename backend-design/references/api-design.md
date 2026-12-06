# API design reference

The API is a contract: frontend, integrators and future-you depend on it. Design every endpoint explicitly before code; the contract is traceable (stable endpoint IDs) and testable (both sides assert the same shapes).

## Style decision

| Style | Choose when |
|---|---|
| **REST** (default) | Resource-shaped CRUD, standard caching needs, broad ecosystem familiarity |
| GraphQL | Client-shape diversity is real and measured; a team can afford the complexity and the security review of query depth/complexity limits |
| Events/queues (async) | Work is fire-and-forget or time-tolerant; the user should not wait for it |
| RPC-style actions | Non-resource operations that genuinely do not fit resource modeling (e.g. "export") - still with full contracts |

Style is a user decision when it shapes architecture. Mix only with a written reason (e.g. REST + webhooks).

## Endpoint contract template (one row per endpoint)

| Field | Content |
|---|---|
| Endpoint ID | Stable identifier for traceability (e.g. API-ORD-03) |
| Method + path | `GET /orders/{id}` - nouns in paths, methods with their semantics |
| Auth | How the caller is identified (session/token/OIDC per architecture) |
| Authz | Role/tenant/ownership check - server-side, object-level where an ID is in the path |
| Validation | Params/body: types, formats, lengths, ranges, enums, unknown-field policy |
| Request | Exact shape; required vs optional; defaults |
| Response | Exact shape; status codes on success |
| Errors | Catalog entries with status + safe message + machine code |
| Pagination | Cursor default for live data; max page size; stable ordering |
| Idempotency | Safe to retry? Idempotency-Key or natural idempotency for mutations |
| Rate limit | Policy for this endpoint (auth and expensive endpoints always) |
| Caching | Cacheability, key, TTL, invalidation trigger |
| Notes | Side effects, events emitted, webhooks triggered |

## REST conventions

- Resources are nouns; actions live in methods and sub-resources: `POST /orders/{id}/cancellation`, not `POST /cancelOrder`.
- Status codes that mean what they say: `200` ok, `201` created (+ Location), `204` no content, `400` malformed, `401` unauthenticated, `403` authenticated-but-not-allowed, `404` absent (or hidden when leaking is a risk - pick one policy), `409` conflict, `412` precondition failed, `422` semantic validation failure, `429` rate limited, `500` unexpected, `503` unavailable. Never 200-for-errors.
- **One error envelope everywhere**: code (machine), message (safe human text), details (field errors), request ID. No stack traces, SQL, file paths, env values or internal hostnames in responses.
- **One success envelope** (or a documented bare-resource policy - consistent either way).
- IDs are opaque strings to clients; timestamps ISO 8601 UTC; money as integer minor units + currency; enums closed and versioned carefully.
- Filtering/sorting/search: allowlisted fields only; unknown sort field -> 400, not silently ignored.
- Pagination: cursor/keyset for anything live; offset acceptable only for small, stable sets; always a server-side max page size.
- Conditional requests (ETag/If-Match) where concurrent edits matter.

## Idempotency, retries and delivery

- GET/PUT/DELETE designed idempotent; POST retries need an `Idempotency-Key` (or a natural unique key) with the duplicate returning the original outcome.
- 429 responses carry `Retry-After`. Clients back off with jitter; the server's rate limiter is authoritative.
- Webhooks: signed (HMAC-style) with timestamp, replay window, at-least-once delivery, documented retry/backoff, and an endpoint that verifies before parsing. Consumers must be idempotent.

## Versioning and evolution

- Pick one strategy (path version or header) and apply it uniformly; do not version opportunistically per endpoint.
- Additive changes are the default (new optional fields); breaking changes get a version bump, a migration note and a deprecation window.
- The contract artifact (e.g. an OpenAPI document for REST - verify current tooling from official docs) is generated/maintained alongside the code and is the source both sides test against.

## Security rules for every endpoint

- Validate server-side on every entry point (body, query, path, headers, files).
- Object-level authorization on every `/{id}` route: ownership, role, tenant - assume the ID is attacker-supplied.
- Rate limits on authentication, password reset, export, upload and any expensive query.
- Explicit CORS origins (no wildcard with credentials); security headers; cookies `HttpOnly`/`Secure`/`SameSite` when cookies are used.
- Mass assignment protection: explicit writable fields per endpoint; role/permission/ownership/audit fields are never client-writable.

## Verification (design-time)

- [ ] Every endpoint has a complete contract row; both frontend and backend will test against the same artifact.
- [ ] Error catalog covers every failure mode the flow can produce.
- [ ] Pagination, idempotency and rate-limit policies stated for every mutation and list.
- [ ] Authz column filled for every endpoint including object-level checks.
- [ ] No endpoint exists without an access-pattern row or an approved requirement (no speculative APIs).
- [ ] Reason for the style choice and versioning strategy recorded in `.dev/worklog.md`.
