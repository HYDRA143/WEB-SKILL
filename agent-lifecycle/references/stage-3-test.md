# Stage 3 - Test

Goal: prove the implementation matches the approved blueprint, with evidence, and repair defects that violate it. Never change requirements to make code pass. If the requirement itself is contradictory, stop and ask. Use an independent reviewer subagent if available; the author of the code should not be the only judge of it.

## Core loop
Requirement -> expected behavior -> implemented behavior -> evidence -> verdict -> correction -> re-validation. Repeat until verified or genuinely blocked.

## Verdicts
PASS (behavior satisfies requirement, with evidence), FAIL (contradicts requirement), BLOCKED (missing prerequisite such as no database, service or clarification), NOT EXECUTED, UNVERIFIED, NOT APPLICABLE. Never convert UNKNOWN into PASS or FAIL. Never report an unrun test as passed. Never fabricate logs, screenshots, API responses, benchmarks, coverage numbers or security results.

False-pass traps: page loads, API returns 200, button exists, row exists, function runs, no exception. Verify actual expected behavior (200 with the wrong body is FAIL; authenticated access to someone else's resource is FAIL). False-fail traps: personal preference, better library exists, optional behavior absent. Compare only against the approved requirement.

## Source of truth order
Approved requirements and architecture, then selections, then implementation, runtime behavior, build/lint output, test output, project docs, official external docs. External research verifies technical correctness, never product scope.

## Maps to build before broad testing
Requirement, feature (IMPLEMENTED / PARTIAL / MISSING / INCORRECT / UNSELECTED BUT PRESENT = scope violation / BLOCKED), user flow (end to end), API contract (frontend and backend agree on URL, method, params, body, status, error format, pagination), data flow, security (threat -> control -> attack scenario -> observed -> verdict), UI state, dependency, database, performance. A file existing does not mean a feature is implemented; it must be connected and functional.

## Stages of validation
1. Ingest requirements; build the requirement map. Do not test code yet.
2. Discover the implementation; build the other maps.
3. Static: syntax, types, imports, broken references, config, API and schema mismatches, missing validation or authorization. Use project-native type checker, linter, compiler.
4. Boot: frontend, backend, DB connection, env, routes, auth init. Capture exact errors, find root cause, fix if the fix is supported by the blueprint.
5. Core functional per requirement: precondition, action, expected, actual, evidence, verdict.
6. Negative: missing, empty, invalid, wrong type, boundary, huge, duplicate, unauthenticated, unauthorized, wrong owner, invalid ID, expired or invalid token, repeated requests, dependency failures, concurrency. It must fail safely.
7. Edge cases that are real for this feature (0, 1, min, max, max+1, null, duplicate, expired, deleted, already processed). Do not invent business rules.
8. Authentication: registration, login (valid, invalid, unknown account, rate limiting, expiry), logout invalidation, recovery (token security, expiry, single use).
9. Authorization: unauthenticated, wrong role, insufficient permission, correct permission, owner vs non-owner, tenant A vs B, admin. Server-side enforcement.
10. Object-level authorization on every identifier route. Any unauthorized access is critical.
11. Input validation: types, formats, lengths, ranges, enums, nested objects, unknown fields, malformed payloads, server-side even if the UI validates.
12. Injection and output safety with safe controlled payloads: SQL/NoSQL/command/template injection, XSS, path traversal, header injection. No destructive testing.
13. Uploads (if present): allowed, wrong extension, wrong MIME, oversized, empty, malformed, dangerous names, unauthorized upload and download.
14. API: valid, invalid, unauthorized, forbidden, missing resource, conflict, rate limit, server error; schema and database effect.
15. Database: CRUD, relationships, constraints, uniques, nulls, transactions and rollbacks, ownership, pagination, filtering, sorting.
16. Frontend behavior and states (rendering alone is not a pass); 17. documented design requirements only (distinguish functional, visual, UX, accessibility failures); 18. responsive for the selected devices; 19. accessibility if selected; 20. SEO if selected.
21. Real-time, 22. background jobs (success, failure, retry, duplicate, invalid payload; never claim exactly-once unless guaranteed), 23. external integrations (invalid, timeout, rate limit, malformed responses), 24. observability (request IDs, no secrets in logs), 25. performance only against stated requirements (measure, find bottleneck, optimize, re-measure).

## Defects
Record: ID, requirement ID, feature, severity, source, expected, actual, reproduction, evidence, root cause, affected area, fix, regression test, final status. Find root cause before patching. Severity: P0 (security breach, auth/authz bypass, cross-tenant exposure, data corruption, app cannot start, core flow unavailable), P1 (core feature, important API, DB integrity, major flow), P2 (secondary, significant UX, performance degradation), P3 (cosmetic). Never downgrade a security defect because the feature otherwise works.

## Allowed fixes
Bugs, logic, API mismatches, validation, authorization, DB operations, UI behavior, state, security, integration, performance, removing accidental unselected functionality, finishing what Stage 2 left incomplete. Not allowed: new requirements, unrelated features, product-behavior changes without authorization, architecture swaps, speculative functionality, weakening security, bypassing auth to get green tests, removing failing tests, suppressing errors. A good fix addresses root cause, breaks nothing else, adds no security regression, and passes the original failing test plus related regression. Log every code change made in this stage so the user sees what Stage 3 amended in Stage 2's output.

## Regression
After any code change: re-run the failing test, related tests, dependent flows, affected security boundaries, API contracts and data integrity, and previously passing requirements that could be affected.

## Final report
Validation summary (total, verified, failed, blocked, unverified), feature summary, defects by severity (resolved and unresolved), security summary (authn, authz, validation, data protection, API, files, secrets, logging), regression summary, final traceability matrix, and exactly one verdict: VERIFIED (all applicable critical and required requirements pass with evidence, no blocking defects), NOT VERIFIED (fixable failures remain, keep iterating), or BLOCKED (only for genuinely unavailable information or environment; do not use as a shortcut).

Then `submit 3` with the report as evidence. A BLOCKED or NOT VERIFIED result is submitted honestly; it does not unlock Stage 4 unless the user explicitly accepts the residual risk in writing.
