# Stage 2 - Code

Goal: implement exactly the locked blueprint and its Phase-2 selections, as a coherent working app. Minimum complete code, nothing speculative. Do not redefine requirements, run the Stage 3 validation process, deploy or write production docs.

## Entry checks
Blueprint present and approved, Phase-2 selections present, no conflicts. If the blueprint is missing, incomplete, contradictory (e.g. JWT plus session assumptions, GraphQL plus REST-only contract, no database plus persistent CRUD, WebSockets on a non-persistent runtime) or versions are incompatible: stop and report the exact conflict. Do not guess and do not generate the affected code.

## Embargoes
- No placeholders: no TODO, FIXME, stubs, fake API responses, mock implementations, empty handlers, incomplete functions.
- No unselected features: no service, model, route, dependency, UI or config for anything not selected.
- No architectural guesswork: no new frameworks, databases, auth providers, services, endpoints, roles, permissions or fields beyond the blueprint.
- No dead code, speculative abstractions, duplicate business logic, unused dependencies.

## Build order
1. Validate blueprint and selections; resolve conflicts.
2. Check dependency and runtime compatibility.
3. Backend foundation: config, DB connection, bootstrap, middleware, validation, error handling, security, authn, authz.
4. Database: schema exactly as planned (relationships, constraints, uniques, planned indexes), data access, transactions where atomicity is needed.
5. Business logic: services, rules, workflows, integrations.
6. API: routes, validation, authorization, responses, errors.
7. Frontend: shell, routes, components, forms, state, centralized API client, loading/empty/error/success states.
8. Selected integrations only: uploads, notifications, real-time, workers, queues, caching, webhooks, external APIs, analytics.
9. Security review, performance review (selected optimizations only), architecture review (no drift, no accidental features).

## Security rules
- Validate all external input server-side (body, query, params, headers, files, webhooks, external responses). Frontend validation is UX only.
- Auth: modern password hashing, never expose hashes or secrets to the client, expiration, logout/invalidation, brute-force protection, safe recovery flows (no account enumeration), secure transport, re-auth for sensitive actions.
- Sessions: HttpOnly, Secure, SameSite, rotation, invalidation. No secrets in localStorage, sessionStorage, URLs or frontend code.
- JWT (only if selected): strong keys from config, verify signature, expiry, algorithm, issuer/audience; never trust unverified claims; no sensitive payload; refresh only if selected; do not default to localStorage.
- Authorization on the server for every protected operation, including object-level checks on every `/resource/:id` (ownership, role, tenant, permission). Never rely on hidden buttons or route guards.
- Mass assignment: explicit writable fields; never `update(request.body)`. Role, permissions, ownership, tenant, verification state and audit fields are server-managed.
- API: consistent response and error format per the blueprint, correct status codes (not 200 for everything), CORS with explicit origins (no wildcard with credentials), security headers, safe error messages (no stack traces, SQL, paths, env, secrets).
- Database: parameterized queries or safe ORM use, transactions for multi-step atomic work, no N+1, field selection, pagination with a max page size and stable ordering, allowlists for filter/sort/search fields.
- Uploads (if selected): size and type limits, content validation (not only extension or MIME), sanitized safe names, path traversal protection, authz on upload and download, controlled storage.
- Email, jobs, real-time, webhooks, external APIs (if selected): provider keys server-side, queue separation, retries and idempotency where needed, authenticated and authorized connections, signature verification and replay protection for webhooks, timeouts and validation for external calls, SSRF protection for user-supplied URLs.
- Logging (if selected): structured, request/correlation IDs, never passwords, tokens, keys or sensitive personal data.
- Secrets externalized; validate required env at startup if selected, without printing values.

## Frontend rules
Production-oriented per the selected mode and responsive target. State classified (local, server, form, global, URL); global store only when needed. Centralized API client (base URL, auth, parsing, errors, timeouts). Cohesive components, no business logic in presentation, no duplicated API calls. Semantic HTML, labels, keyboard support, focus states where accessibility is selected. SEO only for public pages and only if selected. Optimizations only if selected and justified.

## Dependencies
Prefer what the framework already provides, established maintained libraries, no duplicates, compatible versions, never swap the selected stack for taste.

## Output
IMPLEMENTATION SUMMARY (selected class, stack, security, DB, auth, authz, API, frontend mode, backend features), IMPLEMENTATION PLAN, then the actual files written into the product tree. Do not summarize files instead of writing them.

## Compliance gate before submitting
Blueprint and selections followed; no unselected features; backend config, DB, validation, server-side authz, centralized errors, consistent API contract; frontend states and no leaked secrets; no plaintext passwords, hardcoded secrets, client-only authz, IDOR, mass assignment, unsafe SQL, unrestricted uploads, sensitive info in errors or logs; no unbounded queries; no TODOs, placeholders, dead code, duplicate logic, unused imports or dependencies, debug statements.

Failure conditions (implementation FAILED): any item above violated, or frontend and backend disagree on the API contract.

Run the project's own build, type-check and linter and record real output as evidence. Write the Code-to-Test handoff: files, requirement and feature mapping, known limitations, expected behavior, security controls, DB and config changes. Then `submit 2`.
