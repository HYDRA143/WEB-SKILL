# Failure modes: symptom -> likely causes

Shortcuts for ranking hypotheses. These are starting points ranked by frequency - confirm with evidence, do not assume.

## Frontend

| Symptom | Likely causes (check in order) |
|---|---|
| Blank page / nothing renders | Build/runtime JS exception (read console first), route misconfig, missing env var at build, wrong base path, error boundary swallowing |
| Styles missing or unstyled flash | CSS import chain broken, build not picking up stylesheet, FOUC from unblocking CSS, CDN/blocked stylesheet, wrong theme token override |
| Works locally, fails elsewhere | Env var differences, API base URL/proxy/CORS, HTTPS vs HTTP mixed content, different runtime/dependency versions, cache/Service Worker serving old assets |
| Stale UI after change | Hard cache, Service Worker, CDN, React Query/SWR-style cache without invalidation, browser bfcache, user needs refresh (fix the invalidation, not the user) |
| Layout jumps on load (CLS) | Images/embeds without dimensions, late fonts (metric mismatch), content injected above existing content, async banners |
| Hydration/SSR mismatch | Server and client render different data (time, randomness, locale), non-deterministic render, client reading state the server did not have |
| Click does nothing | Element covered (z-index/pointer-events), handler not attached (conditional render), disabled state, event never reaches target (stopPropagation), JS exception earlier in handler |
| Works in dev, breaks in build | Minification-sensitive code (reliance on `function.name`, `with`, etc.), NODE_ENV branches, missing polyfills, tree-shaken side effects, source-map-hidden error |
| Only one user/browser affected | Personalization data, stored preferences, stale Service Worker per user, ad-blockers/extensions, font/system differences, consent state |

## Backend / API

| Symptom | Likely causes (check in order) |
|---|---|
| 500 with no useful message | Unhandled exception (read server logs with the request ID), missing required env at runtime, DB connection exhaustion, dependency down |
| 401 unexpectedly | Expired token/session, clock skew (exp/iat), wrong issuer/audience/secret, cookie not sent (SameSite/Secure/path/domain), logout invalidation elsewhere |
| 403 unexpectedly | Missing role/permission, object-level ownership check failing, tenant mismatch, middleware order (authz skipped or over-applied) |
| Timeouts | Slow query/N+1, missing index, no timeout on external call, huge payload, deadlock/lock wait, connection pool starved |
| Intermittent failures under load | Race condition (missing transaction/idempotency), pool exhaustion, rate limiting, queue backlog, non-atomic multi-step work |
| Wrong data returned | Cache without invalidation, pagination ordering unstable, filter/sort allowlist bugs, eventual consistency, client-side merge bugs |
| Duplicate records | No unique constraint, retry without idempotency, double submit (frontend), concurrent create race |

## Database

| Symptom | Likely causes (check in order) |
|---|---|
| Migration fails | Wrong order, applied partially (no transaction around DDL per engine rules), lock held by long query, missing expand/contract step, data backfill failing constraints |
| Query got slow | Missing/duplicate index, stats stale, data volume growth, N+1 from ORM, unbounded query, leading-wildcard search, function on indexed column |
| Constraint error in prod only | Test data never hits the constraint; NULLs, duplicates, length/encoding differences in real data |
| Deadlocks | Concurrent multi-row updates in inconsistent order; missing transaction boundaries |

## Environment / build / CI

| Symptom | Likely causes (check in order) |
|---|---|
| Works on my machine | Runtime version drift (no `.nvmrc`/version pin), uncommitted lockfile change, OS path/case/line-ending differences, host-only config (`/etc/hosts`, ports), local data/seed state |
| Fails only in CI | Missing secrets/vars, headless differences, no network access to a resource, resource limits (memory/disk), cold cache, different OS image, parallelism exposing shared state |
| Fails only in production | Debug-only code paths, multi-instance state (sticky sessions, local caches), ephemeral filesystem, real data scale, CDN/proxy layer, TLS/cert issues, feature flags |
| Intermittent CI failure | Flaky tests (see `browser-automation/references/e2e-strategy.md`), shared fixtures, port collisions, unawaited async in tests, time-dependent assertions |

## Data / input edge cases

| Symptom | Likely causes (check in order) |
|---|---|
| Crashes on some records | NULL/empty/zero values, boundary values (min/max/off-by-one), duplicate keys, deleted parents (orphans), already-processed items |
| Wrong text/format | Timezone/DST handling, locale formatting (dates, numbers, separators), Unicode (emoji, combining chars, RTL), encoding (UTF-8 vs latin-1), HTML escaping |
| Works for short input, fails long | Length limits (DB column, validation, payload size), truncation, pagination of large sets, regex catastrophic backtracking |
| Order-of-execution bugs | Unordered iteration (hash maps), parallel promises completing out of order, missing `await`, event ordering assumptions |

## Cross-check

When the symptom fits several rows, pick the hypothesis that explains **all** facts (including the ones that are "working"), design the cheapest disconfirming experiment from `playbook.md`, and log the result. One symptom, one confirmed mechanism, one fix - with a regression test.
