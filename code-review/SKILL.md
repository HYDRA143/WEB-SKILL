---
name: code-review
description: Use when: reviewing a PR, diff, branch, or file set with evidence - correctness, security, architecture drift, tests, perf, maintainability ("review this diff", "check my PR") - and at lifecycle Stage 3/6 independent-review gates. Do not use for: writing new features, debugging, or browser tests. Standalone or via /dev; read-only unless the user asks for fixes (preview first).
---

# Code review

Review against requirements and agreed standards, not personal taste. Every finding points at a location, carries a severity, and says why it matters. The author of the code should not be its only reviewer: when the project runs under `agent-lifecycle`, this skill is the independent pass for Stage 3 validation and the Stage 6 audit.

## Principles

1. **Requirements first.** Read the blueprint/issue and the tests before the diff. A change can be elegant and still wrong for the product; a plain change that meets the approved requirements is correct.
2. **Evidence, not vibes.** Claims about behavior come from running something (build, lint, tests, a browser) or from a concrete code path you traced. Quote it. If you did not run it, label it INFERRED.
3. **Severity with discipline:** P0 - security breach, auth/authz bypass, cross-tenant exposure, data corruption, app cannot start, core flow unavailable. P1 - core feature, important API, DB integrity, major flow broken. P2 - secondary feature, significant UX or performance degradation. P3 - cosmetic. Never downgrade a security finding because the feature otherwise works.
4. **Three kinds of output:** FINDING (defect or risk), QUESTION (genuine uncertainty - ask, do not assume), NIT (style/preference - batch, optional). Linter and formatter output is not a review - run the tools instead of reporting their output as findings.
5. **Read enough context.** A diff hides callers, callers' contracts and invariants. Open the surrounding files before claiming correctness.
6. **No invented requirements.** If the requirement itself is unclear, mark it QUESTION and stop - do not "fix" the code against your assumption of intent.

## Review order (separate passes; do not mix them)

1. **Purpose and fit** - Does the change do what it claims? Matches approved requirements? No scope creep, no unselected features, no dead code, no unrelated edits smuggled in?
2. **Correctness** - Logic, boundary conditions (0/1/min/max/null/duplicate/expired), error handling, async ordering and races, resource cleanup, contract match between frontend and backend (URL, method, params, body, status, error shape).
3. **Security** - Input validation server-side, authn/authz including object-level checks on every `/:id`, mass assignment, injection (SQL/NoSQL/command/XSS), secrets handling, CORS and headers, safe error messages, unrestricted uploads/URL fetch, SSRF. Checklist: `references/checklist.md`.
4. **Architecture** - Layering and dependency direction respected, no new framework/service/field beyond the plan, duplication of business logic, speculative abstractions, forbidden-path imports.
5. **Tests** - Do they assert real behavior (not mocks agreeing with mocks)? Would they fail on the bug they target? Any flakes, sleeps, secrets, or order dependence? Coverage of the change's paths including negative cases.
6. **Performance and resources** - N+1 queries, unbounded queries/collections, missing pagination, leaks (listeners, timers, streams, connections), per-frame allocations, blocking work on hot paths. Numbers only if measured; otherwise INFERRED with the reasoning.
7. **Maintainability** - Naming, cohesion, justified dependencies (versions compatible, no duplicates), public contract docs, comments that explain *why* not *what*, no commented-out corpses.

## Finding format

```
[P0-P3] path:line — <what is wrong> — <why it matters: the failure it causes>
Evidence: <observed output / traced path> (OBSERVED | INFERRED)
Fix suggestion: <smallest correct direction, not necessarily a patch>
Confidence: HIGH | MEDIUM | LOW
```

Sort findings by severity. One root cause expressed in five places is one finding with five locations, not five findings.

## Refactor safety

Refactoring changes structure without changing behavior - and it must stay that way:

1. **Characterization first:** if tests do not pin the current behavior, add them (or a focused fixture test) *before* refactoring. Green before you start.
2. **Small steps, each green:** every step is a behavior-preserving slice that passes the suite; never batch a big-bang rewrite.
3. **One concern per change:** no behavior change, feature work or "while we're here" fixes mixed into a refactor - those go through change control (`agent-lifecycle`: return to the affected stage).
4. **Mechanical when possible:** renames and moves via tools; review focuses on the few semantic edits.
5. **Verify after:** full relevant suite, build, lint/type-check; re-check security boundaries touched by moved code.
6. **Stop conditions:** if the tests cannot pin behavior, if the slice would change an observable contract, or if the suite is red - stop and report instead of pushing on.

Full protocol: `references/refactoring-safety.md`.

## Before you write findings

- Run what the environment supports: build, type-check, linter, tests - record real output; mark the rest NOT EXECUTED.
- For behavior claims, trace the actual path or run it; for security claims, check both the check *and* its placement (server-side? every route?).
- Confirm each finding is not already handled elsewhere (another layer, middleware, test).

## Output template

Keep `.dev/worklog.md` (temporary, local, gitignored - see README) updated as the review proceeds: what was checked, what was run, findings and why - so the user can see the review's reasoning before reading the final report.

```
Verdict: APPROVE | APPROVE WITH NITS | REQUEST CHANGES
What I ran: (commands, real result excerpt) or NOT EXECUTED: <reason>
Findings: [P0..P3] list in format above (grouped by severity)
Questions: open uncertainties for the author/user
Scope check: (requirements met / unselected features present / contract drift)
```

## Never

- Approve code you did not read, or rubber-stamp because tests are green.
- Request changes for personal preference, alternative libraries or imaginary future needs.
- Rewrite the author's implementation wholesale unless asked to.
- Mark anything PASS without running or tracing it; fabricate review output.
- Skip the security pass because "it looks simple".

## Read next

> 📖 `_shared/protocol.md` — response rules, artifact paths, preview rule, and this skill's
> limits. Start at `dev/SKILL.md` for full project work. This skill also works standalone.
