---
name: browser-automation
description: Use when: driving a real browser - Playwright/Puppeteer E2E and UI tests, reproducing rendered bugs, form flows, screenshots/PDFs, network mocking, CI browser checks ("test this in the browser", "screenshot this page"). Do not use for: backend logic, system design, or code review. Standalone or via /dev; read-only on user sites unless the user approves changes.
---

# Browser automation

Use a real browser to observe real behavior. A claim that UI "works" without a executed browser run is UNKNOWN, not PASS. This skill covers choosing the tool, writing tests and scripts that do not flake, and reporting honest results.

## Choose the tool

| Need | Tool |
|---|---|
| E2E test suite, assertions, multiple browsers, traces, CI | **Playwright** (default for testing) |
| Chrome-only scripting, quick one-off page scripts, scraping, screenshots/PDFs | **Puppeteer** (or `puppeteer-core` against an existing browser) |
| Chrome DevTools powers: performance traces, CDP-only domains, deep protocol work | **CDP** (via Playwright's CDP session or Puppeteer) |
| An existing Selenium/WebDriver stack | Keep it - do not migrate for taste; apply the same rules below |

Before scaffolding, check the **current official docs** for the install/scaffold command, API names and version support. Never guess package names, import paths or CLI flags from memory; record the version actually used.

## Hard rules

1. **Stable locators, in priority order:** role + accessible name (`getByRole('button', { name: 'Save' })`) -> label -> test id (a documented contract, last resort) -> simple structural CSS. Never absolute XPath/index chains, never deep `nth-child` paths, never text that changes per run (dates, random data).
2. **Assert on user-visible outcomes**, using auto-waiting web-first assertions (visible, text, value, URL, count) - not class names, JS state or "no exception thrown".
3. **No fixed sleeps.** Wait for conditions. If a wait is needed, name the condition you are waiting for; a bare `sleep` is a flake with a timer.
4. **Test isolation:** every test creates its own data, passes alone, in any order, in parallel. No shared mutable state between tests; no dependence on a previous test's leftovers.
5. **Determinism:** mock or stub third-party services (payments, email, maps, CDNs) inside tests; never call live external APIs from a suite; control time/clock only when the scenario needs it and the tool supports it.
6. **Evidence on failure:** screenshots, trace, video, console and network logs are captured automatically on failure locally and uploaded as CI artifacts.
7. **Secrets:** credentials come from environment/config for test environments only. Never commit them; never point automation at production data or production systems without explicit user approval.
8. **Headless in CI, headed + trace viewer locally** for debugging. The same suite must pass headless before it is called green.
9. **Honesty:** report what actually ran - command, environment, pass/fail counts, real excerpt. A test not executed is `NOT EXECUTED`; an unrun suite is never PASS.
10. **Respect the target:** for scraping/crawling, honor rate limits, `robots.txt`/terms where applicable, and never run destructive or load-heavy automation against systems you do not own.
11. **Do not test third-party internals:** embeds and payment frames are mocked or covered by their own contracts.
12. **Pin dependencies** (lockfile) so local and CI run the same versions.

## Workflow

1. Define the journey and its assertions first (precondition, action, expected user-visible outcome) - tests are a specification, not a script of clicks.
2. Scaffold with the official tool command; configure one project for local browsers, one for CI.
3. Write specs using stable locators and web-first assertions; extract intent-level helpers (`loginAs(user)`, `createOrder(...)`) so selectors live in one place.
4. Run locally until green **three times in a row** - one green run proves little.
5. Wire CI: headless, artifacts on failure, limited retries (1-2) as a safety net only, parallelism that keeps data isolation.
6. Flake audit: run the full suite repeatedly (locally and in CI); any flake is a defect - fix the cause, do not raise retries.
7. Report evidence: what ran, counts, excerpt, environment, known gaps.

## Anti-patterns (reject these in any review)

- `waitForTimeout(3000)` / bare sleeps instead of conditions.
- Assertions on implementation details (`classList`, store state) instead of what the user sees.
- One giant end-to-end test covering the whole app; tests that depend on execution order.
- Live calls to payment, email or other external providers from tests.
- Sleeping through animations to "stabilize" - disable or wait for animation end conditions.
- Retry-until-green with no investigation; deleting or skipping a failing test to get a green pipeline.
- Reusing one account/record across parallel workers.
- Claiming results for a run that did not happen.

## Reporting

Mirror notable steps - tool/version choices, config decisions, run results, flake investigations - into `.dev/worklog.md` (temporary, local, gitignored - see README) so the user can see what was done and why. For every run: tool and version, command, environment (OS, browser, headless?), counts (passed/failed/skipped/flaky), a real output excerpt, artifacts produced, and an honest verdict. Distinguish OBSERVED results from INFERRED behavior. If the environment cannot run browsers (no display/deps), report BLOCKED with the exact error - never simulate output.

## References

- `references/playwright.md` - locators, assertions, config, mocking, fixtures, traces, parallelism.
- `references/puppeteer-cdp.md` - Puppeteer patterns and direct CDP work.
- `references/e2e-strategy.md` - what to cover, flake control, CI and test data.

## Read next

> 📖 `_shared/protocol.md` — response rules, artifact paths, preview rule, and this skill's
> limits. Start at `dev/SKILL.md` for full project work. This skill also works standalone.
