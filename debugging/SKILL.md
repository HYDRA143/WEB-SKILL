---
name: debugging
description: Use when: something is broken - failing tests, crashes, regressions, flakes, wrong UI behavior, CI-only issues ("debug this error", "why is X broken", "fix this") - run the reproduce-minimize-hypothesize-isolate-fix loop and prove the fix with a regression test. Do not use for: greenfield design, code review, or browser testing. Standalone or via /dev; preview before every edit.
---

# Debugging

The goal is the root cause, not a green screen. A fix that removes the symptom (swallowed errors, blanket retries, disabled checks, deleted tests) creates the next bug. Every claim in a diagnosis carries evidence: OBSERVED, VERIFIED, INFERRED, UNKNOWN - never "should be fixed now".

## Prime rules

1. **Reproduce before fixing.** Record the exact reproduction: command, environment, inputs, expected vs actual. If it cannot be reproduced yet, you are still investigating - say so.
2. **Root cause before patch.** Find why it happened, not only where it surfaced. The crash site is often the victim, not the culprit.
3. **One hypothesis at a time.** Write the hypothesis and your prediction *before* running the experiment. An experiment whose outcome you cannot state in advance is just poking.
4. **One variable per experiment.** Change nothing else, or you cannot attribute the result. Keep a running log of facts gathered and hypotheses ruled out.
5. **Minimize.** Shrink the failing case until it is the smallest input, file, call or steps that still fail. The minimal case usually reveals the cause.
6. **Fix at the cause, smallest diff.** No collateral changes, no speculative cleanup in the same step.
7. **Prove the fix.** The original reproduction must now pass, a regression test must be added that fails on the old code and passes on the new, and related flows must be re-checked.
8. **Check siblings.** Same class of bug elsewhere? Search for the pattern once the cause is known.

## The loop

Throughout the diagnosis, append each experiment and its result (hypothesis, prediction, outcome) to `.dev/worklog.md` (temporary, local, gitignored - see README) so the user can follow the reasoning in real time - the final diagnosis report is the summary, the worklog is the trail.

1. **Understand** - read the *entire* error (first and last stack frames, both ends), expected vs actual behavior, when it started (recent commits: `git log`, `git diff`), and scope (which environment, data, users, routes).
2. **Reproduce** - run the exact failing path. Intermittent? Force it: loop N times, add load, use the failing dataset, pin the timing/seed.
3. **Minimize** - trim inputs, comments, steps, and code until the failure is isolated (delta debugging).
4. **Hypothesize** - list ranked candidate causes from evidence; pick the top one; design the experiment that would disprove it.
5. **Isolate** - bisect, instrument, and narrow (table below) until one cause remains.
6. **Fix** - smallest correct change at the cause; follows the project's conventions and security rules.
7. **Prove** - repro passes, regression test added, related tests and security boundaries re-run; record the real output.
8. **Watch** - scan for the same pattern elsewhere; note any residual risk honestly.

## Isolation toolkit

| Technique | Use when |
|---|---|
| `git bisect` (+ `bisect run` with a failing test) | It worked at version A, broke at B |
| Read the full stack trace; source maps | Any exception - first *and* last frames, both library and app frames |
| Recent changes (`git log --since`, diff, blame) | "It broke recently" |
| Structured logging at boundaries | Flow or data is unclear; add IDs, log inputs/outputs, never secrets |
| Debugger + conditional breakpoints | State at a specific record/event matters |
| Binary search through the flow (flag-gated halves) | Long pipelines, unclear which stage corrupts data |
| Data slicing (halve the dataset/records) | Fails only for some inputs |
| Environment matrix (local/CI/prod, OS, versions, env vars) | Works in one place only |
| Clean-room run (fresh clone, clean install, cleared caches) | Suspicion of stale builds, caches, lockfile drift |
| Network inspection (requests, responses, HAR) | Wrong data crossing a boundary |
| Profiler (CPU/heap, flame graph) | Performance regressions and leaks |
| Loop/stress with fixed seed | Intermittent, timing, concurrency, race hypotheses |

Full catalog with procedures: `references/playbook.md`. Symptom -> likely-cause shortcuts: `references/failure-modes.md`.

## Hypothesis discipline

- Rank causes by evidence, not by how easy the fix would be.
- State the prediction: "If X is the cause, then changing Y should produce Z." Run it. If Z does not happen, the hypothesis dies - record it and move on.
- Prefer the hypothesis that explains *all* observed facts; an explanation that fits only some facts is not the root cause yet.
- When several causes are plausible, design the cheapest experiment that separates them.

## Fix quality bar

- Addresses the root cause; no band-aids (ignore-errors, retry-everything, sleep-longer, disable-the-check).
- Smallest diff that is correct; no unrelated refactors mixed in.
- Adds or updates a regression test that fails before the fix and passes after; re-runs related tests and affected security boundaries.
- No new TODOs, no weakened validation/auth, no suppressed warnings.
- If the "fix" would change a requirement, product behavior or architecture - stop: that is change control, not a bug fix (under `agent-lifecycle`, return to the affected stage).

## Flaky tests

A flake is a defect - in the test or in the product. Root causes are almost always shared state, timing/waits, external calls, test-data collisions, or parallel interference. Fix the cause; never "fix" flakiness by adding retries, sleeps, or skipping the test. Increase retries only as a temporary safety net while investigating, and say so.

## Stuck protocol

Timebox attempts (agree with the user; default ~30-60 minutes of focused attempts). If still stuck, escalate with a structured report: exact symptom and repro, environment, what was tried with results, hypotheses ruled out, ranked remaining hypotheses, and the specific ask (access, decision, environment fact). Ask the user when blocked on secrets, credentials, destructive actions, missing environment facts or product decisions - do not guess.

## Forbidden moves

- Changing many things at once and hoping something worked.
- Deleting, skipping or weakening a failing test to get green.
- Catching-and-ignoring the error, or returning a fake default that hides it.
- Reporting UNVERIFIED as fixed, or fabricating logs/output.
- Blaming the user or "the environment" without evidence.
- Closing with "should work now" without running the original reproduction.

## Diagnosis report template

```
Symptom: (what was observed, exact error text)
Repro: (command/steps, environment) - or BLOCKED: why it cannot be reproduced
Root cause: (the actual mechanism) - evidence: OBSERVED/VERIFIED/INFERRED
Hypotheses ruled out: (and the experiment that ruled each out)
Fix: (files changed, why this is the cause-level fix)
Proof: (regression test added/failed-then-passed, real output excerpt)
Related risk: (same pattern elsewhere, residual UNKNOWNs)
```

## Read next

> 📖 `_shared/protocol.md` — response rules, artifact paths, preview rule, and this skill's
> limits. Start at `dev/SKILL.md` for full project work. This skill also works standalone.
