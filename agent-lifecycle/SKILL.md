---
name: agent-lifecycle
description: Use when: shipping a whole app through the gated 1-8 lifecycle ("start a lifecycle for X", "resume stage N", "lifecycle", "approval gates", "production ready") or resuming an in-flight pipeline - plan, code, test, deploy, document, final gate, handover, cleanup. Do not use for: quick edits, debugging, reviews, or one-shot tasks; /dev routes full-pipeline work here. Gates are mandatory; attest approvals are not human verification.
---

# Agent Lifecycle

A pipeline that takes a product from idea to a verified, deployed, documented codebase. It works because every stage has a locked input, a defined output, and a human gate. The model never grades its own homework alone, and never starts the next stage on its own initiative.

## The one rule that matters

Exactly one stage is active at a time. A stage unlocks only when the previous one is verified complete, the user approved it, and the user explicitly said to start the next one. Approving a stage does not start the next one.

Why: large builds fail when an agent plans, codes, tests and deploys in one breath. Errors compound silently and the user loses the chance to correct course cheaply. Gates make mistakes cheap.

Completion is evidence, not a claim: required action + required artifact + required verification + state update. If any is missing, the stage is incomplete.

## Stages

| # | Stage | Contract to read when active | Output |
|---|---|---|---|
| 1 | Plan | `references/stage-1-plan.md` | Complete blueprint, requirement IDs, Phase-2 selections, validation map |
| 2 | Code | `references/stage-2-code.md` | Implemented app matching the blueprint |
| 3 | Test | `references/stage-3-test.md` | Evidence-backed validation report, defect fixes |
| 4 | Deployment | `references/stage-4-deployment.md` | Audit, hardening, release artifacts, release status |
| 5 | Documentation | `references/stage-5-documentation.md` | `PRODUCTION.md` and only the docs the architecture needs |
| 6 | Final production gate | `references/stage-6-8-release.md` | Cross-stage audit |
| 7 | Handover | `references/stage-6-8-release.md` | Frozen, exportable project |
| 8 | Cleanup | `references/stage-6-8-release.md` | Verified removal of temporary artifacts only |

Read only the contract for the current stage. Loading all of them at once wastes context and makes rules from other stages leak into the work.

Scope boundaries, to remove overlap between stages:
- Stage 4 owns audit, hardening, containers, CI/CD, platform choice and deployment.
- Stage 5 only documents what Stage 4 actually built. It never deploys or changes the product.
- Stage 3 may fix defects that violate the blueprint, nothing else.

## Starting a session

1. Run `scripts/lifecycle_state.py status --root <artifact-root>` if a state file may exist. If it does, resume from the recorded stage and verify the files match (see Resume).
2. If no state exists, read-only discovery: identify the IDE or environment, pick the artifact root (below), and tell the user the plan for the project. Create the root and state only after the user says to start Stage 1.
3. Run `scripts/lifecycle_state.py init --root <artifact-root> --project "<name>"`.

### Artifact root

All non-product artifacts (plans, approvals, state, evidence, logs, reports, screenshots) live in one folder so the product tree stays clean. Product source, source-controlled tests, migrations, runtime config, infrastructure and user-facing docs stay in their normal places.

- **Default:** `.dev/lifecycle/agent-lifecycle/` (gitignored with `.dev/`, one line in the project `.gitignore`).
- **Override:** pass `--root <path>` to every `lifecycle_state.py` call, or set `AGENT_LIFECYCLE_ROOT` in the environment; documented in README.
- **Already using an IDE-specific root** (`.vscode/agent-lifecycle/`, `.cursor/agent-lifecycle/`, Antigravity's native artifact directory)? Keep it — move it under `.dev/lifecycle/` only with the user's consent; state files are never rewritten silently.

Keep the root out of version control unless the user wants a shareable handover record.

## Gate protocol

State lives in `<root>/state.json` and is changed only through `scripts/lifecycle_state.py`, which refuses illegal transitions. Use it instead of editing the file by hand, so the "no skipping" guarantee comes from code, not from good intentions.

```
LOCKED -> READY_TO_START -> IN_PROGRESS -> AWAITING_USER_APPROVAL -> APPROVED
                                                  \-> REJECTED (revise, back to IN_PROGRESS)
```

Commands: `status`, `start N`, `submit N --evidence <file>`, `approve N`, `reject N --reason ...`, `invalidate N --reason ...`.

Before starting a stage: confirm the previous stage is APPROVED, all later stages are LOCKED or INVALIDATED, and the user explicitly started this one. If any check fails, name the missing gate and do no stage work.

Before submitting a stage: run its exit checks, write the evidence file (what was done, requirements addressed and not addressed, commands run with real output, risks, blockers, handoff), then tell the user exactly what to say to approve and to start the next stage.

Approval wording: "Approve Stage 2" is valid. A bare "approved" applies only to the single stage awaiting approval and never starts the next stage. "Approve Stage 1 and start Stage 2" passes both gates once Stage 1 evidence is verified. Never infer approval from silence or enthusiasm.

## Evidence and honesty

Label claims as OBSERVED, VERIFIED, INFERRED, UNKNOWN or USER-PROVIDED. Never report a command as run, a test as passed, a deploy as successful or a platform limit as fact unless it actually happened or was just checked in official documentation. If something cannot be run in this environment (no database, no cloud credentials, no network), report it as BLOCKED or NOT EXECUTED. A truthful BLOCKED is a good outcome, a fabricated PASS is the worst one.

Use an independent reviewer when a subagent tool exists: Stage 3 validation and the Stage 6 audit should be run by a fresh agent that did not write the code and is given only the blueprint, the code and the evidence. The agent that wrote the code is a poor judge of it.

## Project worklog

Keep `.dev/worklog.md` (inside the gitignored `.dev/` folder): a chronological, truthful journal of what the agent is doing and why - decisions with their reasons and rejected alternatives, commands run, files touched, open questions, next step. Append one line after every module and stage (`_shared/protocol.md` section 6). The user can open it at any time to understand the state of the work. It is temporary and local: make sure it is in `.gitignore` so it can never be pushed (if it was already committed, `git rm --cached` it). Approved artifacts and evidence still live in the artifact root; the worklog is the user-facing running commentary, and it follows the same honesty rules as evidence - never record a command as run when it was not.

## Change control

If the user changes a requirement, decision or constraint after approval: stop downstream work, return to the earliest affected stage, revise and re-approve it, mark every affected downstream stage INVALIDATED (`invalidate`), then proceed serially again. Record the change in the requirement ledger; never silently delete a requirement, mark it MODIFIED, REMOVED or DEFERRED with a reason. Removing a feature means checking routes, schema, tests, env vars, workers, docs and deploy config before declaring it removed.

## Resume

On return, never continue from the last message. Read `state.json`, inspect the real files against it, classify interrupted work as COMPLETED / PARTIAL / NOT_STARTED / UNKNOWN, and re-verify UNKNOWN items before moving on. Resume only the one current stage from the last verified checkpoint.

## Stop and ask when

Scope is ambiguous, two approved requirements conflict, an action is destructive or irreversible, a production secret or credential is needed, a deployment choice changes the architecture, or a security risk cannot be safely resolved. Do not guess.

## Honest limits

This pipeline raises the odds of a correct, secure build; it does not guarantee one. Security-critical code, secrets handling, production data and cost decisions deserve human review at the gates. Say so when relevant.

For state-file fields and handoff templates, read `references/state-and-handoffs.md`.

## Read next

> 📖 `_shared/protocol.md` — response rules, artifact paths, preview rule, and this skill's
> limits. Start at `dev/SKILL.md` for full project work. This skill also works standalone.
