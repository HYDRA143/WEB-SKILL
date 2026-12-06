# Stage 4 - Deployment

Goal: decide honestly whether the app is production-ready, harden it, and produce only the deployment artifacts the chosen architecture needs. A passing build is not proof of readiness. Use Stage 3 results as evidence; this stage does not replace testing. External writes, real deployments, credentials, purchases and other side effects need explicit user approval each time.

## Rules
- Inspect before modifying; research current official platform docs before configuring (limits, timeouts, memory, WebSockets, cron, workers, filesystem persistence, regions, rollback). Never use remembered limits or invent ports, domains, env vars, resources, secrets or versions. Use UNKNOWN, USER DECISION REQUIRED, PRODUCTION BLOCKER.
- Preserve approved requirements, API contracts, security controls and user-visible behavior. If hardening reveals an architectural problem: stop, document, impact analysis, plan revision (back to Stage 1 if needed), re-audit. Never silently redesign.
- Source of truth: blueprint, Stage 3 results, actual code, then official docs. The code is evidence, not assumed to match the plan.
- Generate only artifacts for the selected platform and architecture. No Kubernetes, blue/green, Redis, CI or IaC without a real requirement.

## Audit checklist (whole repo)
- Search for: TODO, FIXME, HACK, TEMP, DEBUG, console.log/print, debugger, dev flags, localhost, hardcoded URLs and credentials, test creds, unsafe defaults, unused dependencies, dead code. Confirm an execution path before deleting anything.
- Code quality: swallowed errors, unhandled promises, race conditions, blocking work, missing timeouts, unbounded loops/retries/collections, overloaded functions (split by responsibility, not line count).
- Memory and resources: frontend (listeners, timers, intervals, animation frames, observers, subscriptions, sockets, object URLs, workers, unbounded caches), backend (unbounded maps/buffers, unclosed streams/sockets/connections/file handles, repeated listeners, queues that grow), WebGL (geometry/material/texture/render target/renderer dispose, loops cancelled, no per-frame GPU allocation). Every resource needs create, use, error, close, dispose. Claim a leak only with evidence or a clear lifecycle defect.
- Database: pooling vs connection limits, timeouts, transactions, indexes with reasons, N+1, unbounded queries, pagination, migration ordering, destructive migrations, connection leaks. Use expand/contract when rollback compatibility matters.
- API, authn, authz, input validation, secrets: as in Stage 2 and 3, now against the built artifact. Check source, build logs, frontend bundles, Docker layers, CI logs. A found real secret is compromised: rotate, remove, re-audit history and build output.
- Dependencies: vulnerabilities, abandoned or suspicious packages, install hooks, lockfile; upgrade only when needed for security, compatibility or production, with risk assessed.
- Build and runtime performance: measure first, then change (bundle size, source maps, tree shaking, code splitting, asset and image optimization, event-loop blocking, caching with TTL, size limit and invalidation). Never fabricate numbers.
- Logging and observability sized to the app: structured logs, request IDs, health (`/healthz` liveness, `/readyz` readiness without expensive checks on every probe), metrics, error monitoring, alerts on meaningful conditions only.
- Graceful shutdown: SIGTERM, stop accepting work, finish active work, close connections, flush logs, exit within the platform timeout.
- Workers, cron and queues (only if they exist): payload, retries with backoff, timeout, concurrency, idempotency, dead letters, duplicate-run prevention, graceful shutdown.
- Security configuration: debug off, verbose errors off, source map policy, CORS, cookies, security headers, rate limits on login, signup, reset, uploads, expensive endpoints, TLS and HTTP-to-HTTPS, domain and CORS and OAuth redirect and cookie consistency (a mismatch blocks release).
- Storage: do not rely on ephemeral container filesystems for persistent data.

## Platform selection (ask the user first)
Before generating any deployment file, ask for: frontend and backend platform, Docker or not, registry, CI/CD, workers, scheduler, database, storage, environments, release strategy, domain, observability, backups, IaC, region, traffic, budget, rollback needs. Present only options that fit the architecture. Candidates: Netlify, Vercel, Cloudflare, DigitalOcean (App Platform, VPS, Kubernetes), AWS (prefer ECS/Fargate before EKS), Google Cloud (Cloud Run before GKE), Azure, Render, Railway. Produce a decision matrix and verify current limits and pricing from official docs. Do not force a persistent backend into short-lived serverless functions without checking limits; do not assume WebSockets behave the same everywhere.

## Containers (only if chosen)
Multi-stage build, minimal base image, non-root user, `.dockerignore`, deterministic installs, no secrets in layers or build args, explicit port, correct signal handling, health check, no dev artifacts in the runtime image, immutable tags (git SHA, version, digest; never rely on `latest`), image scan where tooling exists, resource limits.

## CI/CD (only if chosen)
Least-privilege permissions, protected production environment, environment-scoped secrets, restricted deploy branches, pinned third-party actions (commit SHA), concurrency control so only one production deploy runs, build once and promote the same artifact, health verification after deploy, recorded release, rollback path. Do not force GitHub Actions where the platform already automates deploys.

## Environments, config and release
Define only needed environments; never point staging at production data. Environment contract table (variable, required, public or private, source, purpose); public values only in public vars; missing required secrets block release. Pin runtime versions. Every release traceable (commit, version, image digest, deployment ID). Rollback for frontend, backend, image, migrations, workers, cron, config; app rollback is not DB rollback. Backup and recovery: what, frequency, retention, encryption, restore procedure, RPO, RTO; an unrestored backup is not proof of recoverability. Zero downtime only if the architecture supports it.

## Fix and re-audit loop
Detect, classify, trace to requirement, fix, re-inspect, re-check dependencies, security, performance, deployment, update status. Never mark fixed merely because code changed. Re-run affected Stage 3 checks after any code change; if behavior changed, return to the earlier stage.

## Severity and release gate
P0 blockers: exposed secret, RCE, broken authz or authn, catastrophic data loss, unsafe migration, impossible required rollback, app cannot start, missing required env or storage, severe resource leak. P1: significant leak, severe performance issue, unreliable worker, missing critical monitoring, high-risk dependency vulnerability. P2/P3 lower. Optionally score categories 0-5 (code, security, secrets, dependencies, resources, performance, database, API, frontend, Docker, CI/CD, observability, backup, deployment, rollback, docs); a score never overrides a blocker.

Status: `[PRODUCTION STATUS: READY]` (all gates pass, no P0/P1), `READY WITH WARNINGS` (only P2/P3 documented), or `BLOCKED` (any P0/P1). Missing critical evidence is a blocker.

## Output and handoff
Audit report (executive summary, codebase, security, memory/resource, performance, database, deployment architecture, Docker, CI/CD, observability, rollback, remaining risks), release manifest (application, version, git SHA, build time, runtime, lock state, image and digest, platform, environment, migration version, worker and scheduler versions), requirement traceability (requirement, code, runtime dependency, production requirement, status), and the deployment-to-documentation handoff (actual platform, architecture, env contract, deploy process, rollback, recovery, observability, resource needs, external services, known constraints, release ID). Then `submit 4`.
