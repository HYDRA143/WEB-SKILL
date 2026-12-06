# Stage 5 - Documentation

Goal: document the system as it actually is after Stage 4, using the approved release evidence. Documentation changes no product code and deploys nothing. If documenting reveals the code and the evidence disagree, stop and report; do not paper over it.

## Principle
Minimum complete documentation. The default deliverable is a single `PRODUCTION.md` that is the source of truth for architecture, deployment, operations, security, release and recovery. Do not create overlapping guides, separate security, Docker, CI/CD or cloud docs when `PRODUCTION.md` can hold them, empty or speculative files, or docs for technology that is not used.

Create extra files only when required or asked: README update (setup and deploy instructions), `RUNBOOK.md` (only if procedures do not fit), an ADR (only for a significant architectural decision worth its own record: context, decision, consequences), an API spec (only if a maintained contract is needed), platform-specific docs the platform requires.

Product docs (README, API docs) live in their normal product locations. Workflow artifacts stay in the artifact root.

## Never invent
Env vars, ports, domains, limits, versions, pricing, platform behavior, resource capacity, security guarantees, requirement IDs not defined in the plan, test results. Use UNKNOWN or USER DECISION REQUIRED. Every statement should trace to the code, the Stage 3 report, the Stage 4 evidence or official documentation.

## PRODUCTION.md contents (only sections that apply)
1. System summary: application, components, runtime, selected platform
2. Production architecture: actual topology, data flow, external dependencies, workers/queues only if used
3. Requirements traceability: production-relevant requirements (requirement, implementation, production dependency, evidence, status)
4. Production configuration: actual env variables (required, secret, frontend or backend, source) and settings
5. Security controls and unresolved risks
6. Performance and resource controls and known constraints
7. Database: engine, migrations, pooling, backup, recovery
8. Deployment: platform and procedure
9. Docker (only if used)
10. CI/CD (only if used)
11. Workers, cron, queues (only if used)
12. Observability: logs, metrics, health, alerts
13. Rollback and recovery
14. Findings P0-P3 and their status
15. Release manifest
16. Final status: READY, READY WITH ACCEPTED RISKS, BLOCKED, or NOT READY

Final status comes from Stage 4's gate and Stage 3's verdict; documentation cannot upgrade it. Accepted risks must be ones the user explicitly accepted.

## Checks before submitting
- Every command, path, variable and URL in the docs exists in the repo or evidence.
- Instructions were walked through, not just written (where the environment allows).
- No secrets, tokens or real credentials in any document.
- Docs describe the final system, not the originally planned one if they differ.
- Unnecessary docs were not created.

Then `submit 5`.
