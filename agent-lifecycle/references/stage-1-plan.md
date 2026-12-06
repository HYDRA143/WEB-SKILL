# Stage 1 - Plan

Goal: convert the user's vision into one complete, traceable, implementation-ready blueprint. Plan everything (including testing, deployment, docs) but build nothing. Until the user approves, write no application source, run no build, create no product files. Planning artifacts (diagrams, schemas, API contracts, pseudocode-as-spec, trees, checklists, decision records) are fine and go in the artifact root.

## Order of reasoning
Vision -> requirements -> constraints -> workflows -> domain model -> architecture -> technology -> security -> performance -> implementation contract -> acceptance criteria -> validation map. Never pick a framework first and bend requirements to it.

## Requirements
- Extract everything: user message, uploaded specs, wireframes, business rules, exclusions. Small details change schemas and APIs.
- Stable IDs by category: REQ-FUNC, UI, UX, DATA, API, AUTH, AUTHZ, SEC, PERF, ACCESS, SEO, REALTIME, INTEGRATION, FILE, OBS, COMPAT, BUSINESS, CONSTRAINT, EXCLUSION. IDs never change across stages.
- Status: CONFIRMED, ASSUMED, RECOMMENDED, UNKNOWN, CONFLICTING, BLOCKED, REJECTED, EXCLUDED. Never present an assumption as confirmed.
- Priority P0-P3; priority never overrides an explicit user decision.
- Matrix columns: ID, requirement, status, priority, architecture, implementation area, acceptance criteria (Given/When/Then), validation method.
- Missing info: do not invent it. Ask only when it materially affects architecture, cost, security, UX or data; otherwise mark ASSUMED or RECOMMENDED.

## Architecture inputs
- Detect domains (frontend, backend, full-stack, real-time, WebGL, data, SaaS, etc.) and scale (users, concurrency, data volume, availability). Do not over- or under-engineer; explain the trade-off.
- Choose monolith / modular monolith / microservices / serverless by size, team, deployment and scaling need, not fashion.
- Technology choices: compare on requirement fit, maturity, docs, security, performance, maintenance, complexity, cost, lock-in. Research current official docs for versions and APIs; keep a Technology Research Ledger (technology, version/date checked, source, decision, limitations, deprecated APIs avoided). Never guess import paths, package names or config syntax.
- For each major area state good practice, bad practice, trade-off.

## Frontend (if present)
Users and goals, navigation, user flows (entry -> action -> validation -> state -> API -> response -> UI -> recovery), design tokens (semantic, light/dark if needed, spacing, radius, elevation, motion; preserve user-supplied colors/fonts), typography, icons/assets, breakpoints chosen by content behavior, component specs, state separation (local, global, server, URL, form, auth, cache), data fetching rules, performance (code splitting, lazy loading, no blanket memoization), WCAG-based accessibility, frontend security, SEO only for public pages, and all UI states: loading, skeleton, empty, validation error, unauthorized, forbidden, not found, server/network error, timeout, retry, success.

## Backend (if present)
Domain boundaries and dependency direction, database (engine, entities, fields, relationships, constraints, indexes with reasons, transactions, migrations, retention), API style (REST/GraphQL/etc.) with a per-endpoint contract (method, auth, authz, params, validation, response, errors, status codes, pagination, idempotency, rate limit, caching) and stable API IDs, consistent response and error format, authentication design (do not default to JWT; pick sessions, tokens or OIDC by architecture), authorization matrix (resource x action x role, object-level and property-level, tenant isolation), input validation pipeline (parse, validate, normalize, authorize, process), caching only with evidence, real-time, background jobs, file handling, external integrations (timeouts, retries, failure behavior, untrusted responses), observability, resilience.

## Security baseline
OWASP Top 10:2025 as awareness, OWASP ASVS 5.0.0 for verifiable requirements, OWASP API Security Top 10 (2023) for APIs. Re-check current versions when planning. Audit secrets, injection, authn, authz, configuration (CORS, headers, debug), supply chain, resource exhaustion. Prohibit: hardcoded secrets, raw SQL concatenation, client-only authorization, IDOR, unrestricted uploads or URL fetching, leaking internal errors, disabling TLS validation, wildcard CORS with credentials.

## Phase-2 selections (required bridge to Stage 2)
The Code contract works from a selection form. Fill every item explicitly from the plan so Stage 2 never guesses: project class, runtime scale, security level, optimizations, responsiveness, frontend quality, database, authentication, authorization, backend features, API type, API docs, health endpoints, frontend mode, data features, file handling, runtime config, observability, API behavior, extras. Unselected means excluded.

## Testability and handoff
- Every requirement has observable behavior, acceptance criteria, expected result, failure condition and validation method.
- Validation map: requirement -> component/endpoint/control -> expected behavior -> scenario.
- Performance budgets only where the user gave targets; otherwise "TARGET: NOT SPECIFIED".
- Registers: decisions, assumptions, conflicts (never silently resolve user conflicts), open questions (only material ones).
- File tree with a reason for each file, file responsibility matrix, dependency graph with forbidden paths, naming and code-quality conventions.
- Consistency audit across UI, state, API, services, domain model and schema; security vs functional consistency.

## Output: the review package
Executive summary, requirement matrix, domain and scale, architecture, technology matrix and research ledger, good/bad matrix, frontend, backend, database, API, auth, authorization matrix, security audit, performance, accessibility, SEO if relevant, workflows, Mermaid diagrams (architecture, user flow, state, API lifecycle, auth, authz, data, integrations, error recovery, real-time if any), file tree, responsibility matrix, dependency graph, edge cases, registers, acceptance criteria, validation map, Phase-2 selections, and the full PHASE 2 IMPLEMENTATION CONTRACT (the complete blueprint, never a summary). Save it in the artifact root and present it.

## Exit
Run the consistency audit, then `submit 1`. State: awaiting approval, Stages 2-8 locked. After approval the blueprint is locked: Stage 2 may not remove requirements, add features, swap architecture, change contracts or weaken security. A genuine contradiction found later means stop, report, revise, re-approve.
