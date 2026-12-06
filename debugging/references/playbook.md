# Debugging playbook

Techniques with when-to-use and how. Pick from evidence, not habit. Keep a running log: facts observed, hypotheses tested, results.

## Read the error completely

- Read top **and** bottom of the stack: the top shows where it was noticed, the bottom shows the origin. In minified code, load source maps before judging frames.
- Note the *first* frame in your own code, not in a library.
- Capture the full message including nested causes (`caused by` chains) and any error codes.
- For UI failures, capture console errors, failed network requests and the rendered state together - they usually disagree in an informative way.

## Establish "when it started"

- `git log --oneline -n 20` and `git diff <known-good>..<now>` for recent changes.
- Blame the failing lines; a recent change to an old line still counts as recent change.
- Check dependency drift: lockfile diff, `npm ls`/`pip list`/equivalent, CI image or base-image changes, OS/runtime version changes.

## git bisect (worked before, broken now)

1. Identify known-good and known-bad commits.
2. `git bisect start <bad> <good>`.
3. Prefer `git bisect run <test-command>` so the search is automatic; the command must exit 0 for good, non-zero for bad (treat "cannot test" distinctly - `git bisect skip`).
4. At the culprit commit: read the diff, understand the mechanism, then fix - do not just revert blindly without checking dependents.

## Minimize (delta debugging)

- Shrink input: halve the dataset/JSON/payload; remove fields until the failure disappears; the removed part is implicated.
- Shrink steps: delete UI steps/API calls from the repro; the first step you cannot delete is the trigger.
- Shrink code: comment out halves of the failing module's call path (or use feature flags) to bisect the flow; restore immediately after.
- Goal: a minimal, deterministic repro you can hand to anyone - including a regression test.

## Hypothesis experiments

Format: **If X is the cause, then doing Y should produce Z.** Run Y, observe, record Z-or-not. Design Y to *disconfirm* as cheaply as possible. If Z does not occur, kill the hypothesis explicitly (write it down) so you do not retry it later under a new name.

## Instrumentation

- **Logging:** log at boundaries (entry/exit of the suspect stage) with correlation/request IDs; log inputs, outputs, branch decisions. Never log secrets or full sensitive payloads.
- **Debuggers:** conditional breakpoints on the exact record/id; watch the value's first divergence from expectation, not the final crash.
- **Traces:** performance flame graphs for CPU, allocation sampling for leaks; network waterfalls for timing; compare against a known-good run.
- **Probes in tests:** temporarily assert intermediate states in a failing test to see *which* invariant breaks first.

## Environment matrix

When behavior differs by place, enumerate the axes and test them one at a time: OS, runtime version, dependency versions, env vars, database version/data, clock/timezone/locale, feature flags, proxy/TLS, file system case sensitivity, line endings. Clean-room runs (fresh clone, clean install, cleared caches) eliminate stale-build and cache hypotheses fast.

## Intermittent bugs

- Make it deterministic: fixed seeds, controlled clock, forced ordering, injected delays at the suspected race point (then remove).
- Loop the repro N times with counters; record which inputs/timings correlate with failure.
- Suspects in order: shared state, race conditions, unawaited async work, caching, external latency, timezones/DST, data growth.
- Never "fix" by adding retries/sleeps without finding the race - the race will surface elsewhere.

## Rubber duck (seriously)

Explain out loud, line by line: what the code *should* do vs what it *does*, and where your expectation first diverges. The act of narrating usually locates the wrong assumption. Write the explanation down; a written explanation is reusable evidence.

## Production incidents

- **Mitigation first, diagnosis second:** rollback, feature flag off, traffic shift - reversible mitigations only; record what you did.
- Read-only investigation: logs, metrics, traces by correlation ID; never poke prod data mutatively to "see what happens".
- Preserve evidence (screenshots, log excerpts, timestamps with timezone) before it rotates.
- Root cause and postmortem get the same discipline as any debugging: mechanism, contributing factors, what would have caught it earlier.
