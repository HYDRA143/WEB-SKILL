# Code review checklist

Run as separate passes (see review order in the main skill). Check only what applies; mark the rest N/A explicitly in the report. Every finding uses the finding format with severity and evidence.

## 1. Purpose and fit

- [ ] Change matches the stated requirement/issue; acceptance criteria visible in the diff or its tests.
- [ ] No scope creep: no unselected features, no drive-by refactors, no unrelated formatting churn.
- [ ] No dead code, commented-out code, debug leftovers (`console.log`, `debugger`, temp flags, `TODO` without owner).
- [ ] Public contracts (API shapes, exported APIs, events) intentionally changed and communicated - not accidentally.
- [ ] Config/env changes are declared (new vars documented in the env contract, templates updated).

## 2. Correctness

- [ ] Boundary inputs: 0, 1, min, max, max+1, null/empty, duplicate, expired, deleted, already-processed.
- [ ] Error paths: failures handled at the right layer; errors propagate or recover deliberately - nothing swallowed silently.
- [ ] Async: every promise awaited/handled; no race between concurrent requests; cancellation of superseded work; ordering assumptions verified.
- [ ] State transitions: illegal states unrepresentable or guarded; reset/cleanup paths exist (listeners, timers, transactions).
- [ ] Frontend/backend contract: URL, method, params, body, status codes, error format, pagination match on both sides.
- [ ] Idempotency/retries: mutations safe under retry or not retried automatically.

## 3. Security

- [ ] All external input validated server-side (body, query, params, headers, files, webhooks, external responses).
- [ ] Authentication: modern hashing, no secrets/hashes exposed, expiry/invalidation/logout work, brute-force protection on sensitive endpoints, no account enumeration in recovery.
- [ ] Authorization on **every** protected operation including object-level checks on `/:id` (ownership, role, tenant, permission) - server-side.
- [ ] Mass assignment: explicit writable fields; role/permissions/ownership/tenant/audit fields server-managed.
- [ ] Injection: parameterized queries/safe ORM; no string-built SQL/shell/template; XSS: escaping/sanitization on output; no unsafe `innerHTML`.
- [ ] Secrets: none hardcoded; env templates only; nothing sensitive in logs, errors, URLs, client bundles.
- [ ] CORS: explicit origins, no wildcard with credentials; security headers present; cookies `HttpOnly`/`Secure`/`SameSite` as designed.
- [ ] Files/URLs: upload size/type/content validation, path traversal safe; user-supplied URLs fetched with SSRF protections (allowlist/scheme checks).
- [ ] Dependencies: no suspicious/abandoned packages, no new install hooks without review, lockfile updated intentionally.

## 4. API and data

- [ ] Consistent response/error shape per contract; correct status codes (not 200-for-everything); error messages safe for users.
- [ ] Validation: types, formats, lengths, ranges, enums, unknown fields rejected where required; normalization before processing.
- [ ] Pagination present with max page size and stable ordering; filter/sort/search fields allowlisted.
- [ ] DB: constraints/indexes match usage; transactions around multi-step atomic work; no N+1 introduced; migrations reversible/expand-contract where rollback matters; destructive migration called out.
- [ ] Retention/PII: data minimized; deletion paths exist where required.

## 5. Frontend

- [ ] All applicable UI states present (loading, empty, error+retry, unauthorized, forbidden, not found, success) - see `frontend-development` skill.
- [ ] Accessibility: labels, keyboard operation, focus management, contrast of new colors, no color-only meaning, async announcements.
- [ ] Responsive: new UI reflows at 320/768/1280; no horizontal scroll; targets sized for touch.
- [ ] Performance: no new unbounded lists/polling/listeners/timers; images sized; no unnecessary re-renders or global-store dumping; bundle additions justified.
- [ ] No secrets in client code; no auth decisions enforced only client-side.

## 6. Tests

- [ ] Tests assert user-visible behavior/contracts, not implementation details or mock-to-mock conversations.
- [ ] The tests would fail if the bug they target reappears (mentally invert the fix: does the test go red?).
- [ ] Negative and boundary paths covered for the changed logic.
- [ ] No sleeps, no order dependence, no shared mutable fixtures, no real external calls, no credentials.
- [ ] Changed behavior has updated tests; deleted tests have a recorded reason.

## 7. Performance and resources

- [ ] No new N+1, unbounded queries/loops/collections, missing pagination.
- [ ] Hot paths: no blocking work added (sync file/CPU on request path), no per-frame/per-item allocation explosions.
- [ ] Frontend: no leaks (listeners/timers/observers/subscriptions cleaned up), no unnecessary full-list re-renders.
- [ ] Any perf claim carries a measurement or is labeled INFERRED.

## 8. Operations and maintainability

- [ ] Logging: structured where the project does so; includes IDs for tracing; never secrets/PII beyond policy.
- [ ] Health/graceful shutdown/config changes handled if touched; feature flags documented and removable.
- [ ] Naming, cohesion, layering; duplication removed *once* (rule of three, not speculative abstraction).
- [ ] Dependencies justified, versions compatible with the rest of the lockfile.
- [ ] Docs updated where contracts/ops changed (README, `PRODUCTION.md`, env contract, ADR if architectural).
