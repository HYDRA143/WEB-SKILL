# Refactoring safety protocol

Refactoring = change structure, preserve behavior. Any behavior change smuggled into a refactor is a defect and, under `agent-lifecycle`, a change-control event (return to the affected stage, re-approve).

## Before the first edit

1. **Confirm scope:** which behavior must remain identical? Write it down (inputs -> outputs, side effects, contracts, user-visible states).
2. **Characterization tests:** if the suite does not pin that behavior, add focused tests *first* - they must pass on the current code. This is the safety net; no green net, no refactor.
3. **Baseline:** run build, type-check, linter, full relevant suite; record real output. If the baseline is red, fix or stop - never refactor on a red baseline (you cannot tell what you broke).
4. **Slice the work:** list small behavior-preserving steps; each step must be independently green and reviewable. No big-bang branches.

## During

- **One concern per commit/step:** pure rename, pure move, pure extraction, pure inlining - not "rename + change logic".
- **Mechanical where possible:** renames and moves via IDE/tooling; human review focuses on the few semantic edits (extraction boundaries, changed call order, altered defaults).
- **Preserve the contract:** exported names, API shapes, event names, serialized formats, timing/order guarantees users observe - unless the step explicitly says otherwise (then it is not a refactor).
- **Watch the subtle carriers of behavior:** default values, evaluation order, error types/messages that tests assert, `this` binding, rounding, iteration order, null/undefined distinctions, caching.
- **Green after every step:** run the focused tests after each step, the full relevant suite before the next. Red -> revert the step, do not accumulate fixes.
- **No riders:** no bug fixes, no "opportunistic" cleanups, no dependency upgrades in the same step. They go in their own changes with their own tests.

## Extraction checklist (the most common risky move)

- [ ] All callers updated; nothing relies on the old location/side effect.
- [ ] Parameters passed by value as expected; no shared mutable aliasing introduced.
- [ ] Error handling and logging still fire at the same points (extraction often moves the try/catch).
- [ ] Async behavior preserved: same await points, same failure propagation, same event ordering.
- [ ] Performance profile not regressed on the hot path (if it is hot, measure - INFERRED claims are not enough).

## Stop conditions (halt and report instead of pushing on)

- The characterization tests cannot express current behavior without flakiness.
- The suite is red and you cannot attribute it to a pre-existing failure.
- A required step would change an observable contract, user-visible behavior, security posture or data format.
- The slice balloons past its estimate - re-slice; do not merge "just one more thing".
- You discover a real bug during refactor: log it, fix it in a **separate** change with its own test - do not let it ride inside the refactor.

## Verification before handoff

1. Full relevant suite + build + type-check + linter: green, with real output recorded.
2. Diff review pass: every hunk is explainable as behavior-preserving; anything else is extracted to its own change.
3. Contract check: API/exports/events/schema unchanged (or the change is explicitly labeled a behavior change for change control).
4. Coverage of the refactored area is equal or better than baseline (no deleted tests without recorded reasons).
5. Report: what moved, why, the safety net used (characterization tests), baseline vs final command output.

## Mapping to `agent-lifecycle`

- Refactor inside Stage 2/3 that preserves the blueprint: allowed; log it like any Stage 3 fix (every code change visible to the user).
- Refactor that touches requirements, contracts, security posture or architecture: change control - invalidate downstream, revise, re-approve.
- Stage 6 finds structural drift with no behavior change: schedule as a controlled refactor with this protocol; do not silently redesign during the audit.
