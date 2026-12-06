# Stages 6-8 - Final production gate, Handover, Cleanup

Each is its own gated stage. Do not combine them. Do not start Stage 7 or 8 work during Stage 6.

## Stage 6 - Final production gate

Run the cross-stage audit, ideally by an independent reviewer agent that sees only the blueprint, code, and evidence.

For every requirement ask: was it planned, implemented, validated, accounted for in deployment, documented, still required, actually present? Any unanswered question is UNKNOWN and must be resolved before approval.

Consistency checks (reconcile before release):
- Plan has a feature the code lacks, or code has a feature the plan lacks
- Tests validate behavior that no longer exists
- Deployment config references removed infrastructure
- Docs describe obsolete behavior
- Env vars, routes, permissions, migrations or worker jobs remain for removed features
- CI/CD or Docker reference deleted files

Final lifecycle matrix, with no requirement allowed to vanish:

| Requirement | Plan | Code | Test | Deploy | Docs | Production | Final |

Final states: COMPLETE, MODIFIED, REMOVED, DEFERRED, BLOCKED, REJECTED.

Production completion requires: plan, code, test, deployment and documentation verified; production config verified; no critical blockers; every requirement has a final state; removed features reconciled; required artifacts exist; unnecessary artifacts identified (not yet deleted); codebase integrity verified (build, imports, configs, scripts, links, CI and Docker references). Then status PRODUCTION COMPLETE, otherwise BLOCKED or NOT READY. Submit with the matrix as evidence.

## Stage 7 - Handover / export

Needs Stage 6 approved and an explicit start. Do not delete anything here.
1. Freeze the final state and record the release identifier and final commit if available.
2. Verify required files exist: source, lockfiles, config, migrations, deployment files, required docs, env templates, license, security policy where applicable.
3. Verify no secret files are included and no secrets appear in docs, logs or artifacts.
4. List temporary artifacts that remain (candidates for Stage 8), each with phase, purpose, whether it is needed for runtime, build, deployment or docs, and whether it is safe to delete.
5. Verify the build still works from a clean checkout where possible.
6. Produce the export or handover package only in the form the user asked for (repo, archive, push-ready tree). Keep lifecycle records out of the package unless the user asked for them as a handover record.
7. Write the final project state: phases, requirements totals (completed, modified, removed, deferred, blocked), features, production summary (security, performance, memory, database, infrastructure, observability, backup, rollback), final status.

## Stage 8 - Cleanup

Needs Stage 7 approved, an explicit start, and separate permission for any deletion. Safety beats tidiness: if unsure, keep.

Process: discover, classify, dependency check, runtime check, repository check, mark safe, delete only confirmed artifacts, rebuild and verify. Show the exact list to be deleted and get approval before deleting; never run broad commands like "delete all generated files", all markdown, all hidden files, all logs, or all planning files. Prefer moving to a `_to_delete/` folder when deletion permission is not granted.

Candidates: phase execution logs, temporary planning snapshots, intermediate outputs, scratch files, temporary reports, debug artifacts, temporary build artifacts, lifecycle state not needed at runtime.

Never auto-delete: `.gitignore`, `.gitattributes`, package manifests, lockfiles, source, required config, deployment files, required docs, migrations, intentional env templates, CI workflows, Dockerfiles, license, security policies, authoritative records (requirement history, architecture decisions, feature removal history, release history, accepted risks, final production state).

After cleanup: rebuild, check imports, configs, manifests, deployment references, scripts, doc links, CI and Docker references, env templates, repository status. Cleanup must never break the production build. Record the result and `submit 8`.
