# Puppeteer and DevTools Protocol reference

Use Puppeteer for Chrome-centric scripting and quick automation; drop to CDP when you need protocol-level power. For multi-browser **testing** with assertions and CI, prefer Playwright (see `playwright.md`). **Check current official docs before installing** - package names, defaults and APIs evolve; record the version used.

## Choosing the package

| Package | Use when |
|---|---|
| `puppeteer` | You want it to download and manage a compatible Chrome for Testing build - the default for scripts |
| `puppeteer-core` | A browser already exists in the environment (system Chrome/Chromium, container image) - no bundled download |

Never guess the install command from memory; use the current official one and pin the version in the lockfile.

## Standard script skeleton (verify against current docs)

1. Launch: headless by default in CI; pass explicit args only for a documented need (`--no-sandbox` only in disposable containers where required - understand the trade-off).
2. Open page, set viewport/device metrics if the scenario needs them.
3. Navigate with a defined wait condition (selector/domcontentloaded - not blind load where possible).
4. Act: type, click, evaluate.
5. Assert or extract the outcome.
6. Close browser in `finally` - every launch has exactly one guaranteed teardown (leaked browsers eat ports and CPU).

## Common tasks

- **Screenshots/PDF:** full page or element clip; for PDF, headful requirements vary - check docs.
- **Scraping/extract:** `page.evaluate` to pull structured data out of the DOM; return plain serializable data; handle empty/changed markup explicitly (the page is an external contract - it will change).
- **Form automation:** fill by label/selector with waits for actionable state; submit; assert the user-visible result.
- **Waiting:** wait for selectors, conditions or navigation events. **No fixed sleeps** - same rule as the main skill.
- **Request interception:** block/modify/fulfill requests (mock third parties, strip trackers, offline simulation).
- **Authentication:** storage state/cookies for test accounts from env; never hardcode credentials.

## Direct CDP work

Get a session (exact API depends on version - check docs): via Puppeteer's session API or Playwright's `cdpSession()`.

Typical domains and why:

| Domain | Use |
|---|---|
| `Page` | Navigate, lifecycle events, screenshots, print-to-PDF |
| `Network` | Request/response inspection, offline, throttling, HAR-style capture |
| `Runtime` | Evaluate, console API events, exception details |
| `Emulation` | Device metrics, viewport, color scheme, user agent, geolocation |
| `Performance` / tracing | Metrics, load timing, performance traces for diagnosis |
| `DOM` / `Accessibility` | Deep DOM queries, accessibility tree snapshots |

CDP is versioned with the browser: **protocol methods change** - use the bundled protocol types/definitions from the installed tool, never remembered method names from a blog post.

## When to use which

- Assertions, multi-browser, CI artifacts, network mocking at test level -> **Playwright**.
- One-off Chrome script, scraping, screenshots/PDFs, Chrome-only features -> **Puppeteer**.
- Performance traces, emulation edge cases, protocol-only domains -> **CDP** (through either tool if it exposes a session).
- Existing Selenium/WebDriver suite -> keep it; apply the shared hard rules (stable selectors, no sleeps, isolation, honest evidence).

## Guardrails (same as the main skill)

- Test/staging targets only; explicit user approval for anything touching production.
- Rate-limit crawls; respect `robots.txt`/terms where applicable; never destructive automation against systems you do not own.
- Secrets from environment only; artifacts may contain page data - treat them accordingly.
- Report real runs: command, version, environment, outcome excerpt. Unrun = NOT EXECUTED.
