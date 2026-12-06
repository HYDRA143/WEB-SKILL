# E2E strategy reference

## What E2E is for

Cover the **critical user journeys** end to end - the paths whose failure means the product is broken (signup, login, core create/read/update flow, checkout, key permission boundary). E2E proves the wiring: frontend + API + database + auth together.

Do **not** use E2E to duplicate unit/integration coverage. A useful split:

| Layer | Owns | Count |
|---|---|---|
| Unit | Pure logic, rules, transformations | Many, fast |
| Integration/component | API contracts, component behavior with mocked boundaries | Moderate |
| E2E | Journey wiring and real browser behavior | Few, high-value |

If an E2E test only checks one function's math, move it down a layer.

## Test design

- Write from the requirement: precondition -> action -> expected user-visible outcome. The assertion should read like the acceptance criteria.
- One journey per test; setup through helpers/API, assertion through the UI.
- Assert what the user sees (text, visibility, URL, state), not classes or store internals.
- Negative paths count: validation messages, forbidden routes, failed-request recovery - at least for critical flows.
- Permission boundaries deserve explicit E2E: wrong role gets the forbidden experience, not a hidden button only.

## Flake control (root causes -> rules)

| Root cause | Rule |
|---|---|
| Fixed sleeps | Wait for conditions/assertions only; no `sleep` in specs |
| Shared state | Unique data per test; no cross-test reads; parallel-safe factories |
| Live external calls | Mock/stub third parties inside the test (route interception) |
| Order dependence | Each test passes alone, in any order, at any parallelism |
| Animations/transitions | Wait for end conditions or disable animations for tests |
| Unstable selectors | Role/name > label > test id; never indices or deep chains |
| Time/clock dependence | Control the clock or design the scenario not to depend on wall time |
| Flaky environment | Stable dev-server startup (`webServer`), fixed seeds, cleaned DB per run |
| Retries hiding defects | Retries are a safety net, not a fix - every flake gets investigated |

Policy: a test that fails once in CI is reported and diagnosed; quarantine with a ticket if it blocks the pipeline, never delete or silently skip.

## Test data

- Factory/fixture helpers that create **unique** entities per test (random suffixes, UUIDs).
- Seed through API/CLI for speed; seed through UI only when UI setup is the journey under test.
- Clean up by ownership (test-created rows tagged/cascaded) rather than truncating shared tables mid-run.
- Never use production data; generate synthetic data instead.
- Users with different roles/tenants are first-class fixtures - permission tests need them.

## CI wiring

- Headless run; browser install cached; dev server started by the test config itself.
- Artifacts on failure: trace, screenshot, video, HTML report, console/network logs - uploaded and linked in the failure output.
- Retries: 0 local, 1-2 CI; flaky count tracked.
- Split smoke (critical journeys, every PR) vs full suite (scheduled or pre-release) if runtime demands it - and say which one ran.
- Report real counts and an output excerpt; a suite that did not run is NOT EXECUTED.

## Debugging a failing suite

1. Read the failure artifact first (trace/screenshot) - what did the user-visible state actually look like?
2. Reproduce locally with the same project config (headed + trace).
3. Classify: product defect, test defect, environment defect, flake. Each has a different fix; never "fix" a product defect by loosening the assertion.
4. Run the full suite after any change to shared helpers - one helper edit can break many specs.

## Anti-patterns checklist (reject in review)

- [ ] No bare sleeps anywhere.
- [ ] No assertions on implementation details (class names, store, internal callbacks).
- [ ] No live calls to payment/email/maps/other third parties.
- [ ] No single mega-test covering the whole app.
- [ ] No test depends on another test's state or execution order.
- [ ] No hardcoded credentials or production URLs.
- [ ] No deleted/skipped failing test without a recorded reason and ticket.
- [ ] No claim of "E2E green" without a real run's output.
