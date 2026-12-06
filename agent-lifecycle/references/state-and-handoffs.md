# State and handoff reference

## state.json (managed by scripts/lifecycle_state.py)

```
project, artifact_root, created, updated
stages: { "1": {name, gate, approved_at, evidence, history[]}, ... "8": ... }
approvals: [{stage, at, text}]
```

Gate values: LOCKED, READY_TO_START, IN_PROGRESS, AWAITING_USER_APPROVAL, APPROVED, REJECTED, INVALIDATED. Only one stage may be IN_PROGRESS or AWAITING_USER_APPROVAL. All later stages are LOCKED or INVALIDATED.

Keep the requirement ledger, decision log and change log as markdown or JSON beside the state file. Requirement states: DISCOVERED, PLANNED, APPROVED, IMPLEMENTED, VERIFIED, DEPLOYMENT_READY, COMPLETED, MODIFIED, REPLACED, REMOVED, REJECTED, DEFERRED, BLOCKED, UNKNOWN.

## Evidence file template (one per stage submit)

```
Stage:
Summary of work:
Requirements addressed:
Requirements NOT addressed (and why):
Files changed:
Commands run (exact command, real output excerpt):
Verification results (PASS / FAIL / BLOCKED / NOT EXECUTED each):
Risks and blockers:
Handoff to next stage:
Exact approval and start phrases for the user:
```

## Handoffs

Plan -> Code: approved blueprint in full, requirement and feature ledgers, architecture and design decisions, security, data, API and UI requirements, performance requirements, constraints, user approvals, known risks, non-goals, Phase-2 selections.

Code -> Test: implemented and changed files, requirement and feature mapping, known limitations, expected behavior, security controls, performance expectations, database and config changes.

Test -> Deployment: verdict, defect log, traceability matrix, unresolved issues, regression summary. Do not deploy known mismatches.

Deployment -> Documentation: actual platform and architecture, runtime, env requirements, production config, deploy process, rollback, recovery, observability, resource needs, external services, constraints, release identifier.

## Change classification

NEW, MODIFIED, REMOVED, REPLACED, DEFERRED, REJECTED, BUG FIX, SECURITY FIX, PERFORMANCE FIX, REFACTOR, CONFIG, DEPENDENCY, INFRASTRUCTURE. For each: what changed, why, who asked, what it affects, what becomes invalid, what must be re-verified.

Impact examples: UI change -> re-check Plan, Code, Test, Docs. Schema change -> Plan through Docs plus recovery. Auth change -> Plan, Code, Security, Test, Deploy, Docs. Deployment config change -> Deployment, Final production gate, Docs. Use the smallest verification scope that impact analysis justifies.
