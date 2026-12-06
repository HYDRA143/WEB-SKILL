# Playwright reference

Playwright is the default choice for E2E and UI testing. **Before writing code, check the current official docs (playwright.dev) for the install command, API names and options** - record the version you actually installed. Patterns below are structural; verify exact syntax against current docs.

## Install and scaffold

- Use the official scaffold from current docs (typically creating a test project with `@playwright/test` and browser downloads). Never guess CLI flags from memory.
- Commit the config, specs and lockfile; keep browser binaries a CI-cache concern, not a repo file.
- Record which browsers the suite actually runs (Chromium/Chrome, Firefox, WebKit) - multi-browser claims need multi-browser runs.

## Locator strategy (priority order)

| Priority | Example | Notes |
|---|---|---|
| 1. Role + accessible name | `page.getByRole('button', { name: 'Save' })` | Best signal; doubles as an a11y assertion |
| 2. Label | `page.getByLabel('Email')` | Forms |
| 3. Placeholder (only if stable) | `page.getByPlaceholder('Search…')` | Weaker - copy changes break it |
| 4. Text | `page.getByText('Order confirmed')` | Content assertions, small widgets |
| 5. Test id | `page.getByTestId('checkout-summary')` | A deliberate contract; document ids |
| 6. Simple CSS | `page.locator('.cart-total')` | Structural fallback; never deep chains |

Rules: prefer `getBy*` over raw `page.locator(css)`; never absolute XPath or index-based chains; never depend on text that contains dates, names or random data (use exact/partial carefully, or test ids).

## Assertions (web-first, auto-waiting)

- Visibility/state: `toBeVisible`, `toBeHidden`, `toBeEnabled`, `toBeChecked`.
- Content: `toHaveText`, `toContainText`, `toHaveValue`, `toHaveCount`.
- Navigation: `toHaveURL`, `toHaveTitle`.
- Non-DOM conditions: `expect.poll(...)` with a named condition instead of sleeps.
- Assertions wait for the condition up to the configured timeout - this replaces `waitForSelector` + sleep sequences.

## Configuration shape (verify current options in docs)

- `testDir`, `testMatch` - keep specs organized by journey.
- `webServer` - the config starts/owns the dev server for tests; no manually pre-started servers that CI forgets.
- `projects` - browser and viewport matrices (e.g. desktop Chromium + mobile emulation) as separate named projects.
- `retries` - 0 locally, 1-2 in CI as a *safety net*; a retried failure is still investigated.
- `workers` - parallelism; data isolation must hold at max workers.
- `reporter` - list + HTML (local) + JUnit/JSON (CI).
- `use.trace` - `'on-first-retry'`; `screenshot: 'only-on-failure'`; `video: 'retain-on-failure'`.

## Mocking and control

- Intercept app API calls: `page.route('**/api/orders', ...)` to fulfill with fixtures - tests never depend on live third-party behavior.
- Seed data through the API or a test helper before the spec, not through slow UI setup (unless UI setup *is* the journey under test).
- Time: prefer scenarios that do not depend on wall-clock; if the tool's clock control fits the need, use it - check current docs.
- Geolocation/permissions/viewport: set per-project, not per-random-test.

## Fixtures and page objects

- Model pages/flows as fixtures exposing **intent** methods: `loginAs(user)`, `cart.add(product)` - selectors live in one place.
- Keep selectors out of assertions' business logic; assertions read like requirements.
- Avoid a heavy inherited page-object hierarchy: composition of small flow helpers scales better.

## Debugging

- `--debug` / headed mode + trace viewer for time-travel inspection (DOM, network, console).
- Codegen to explore and learn selectors, then **replace** generated brittle selectors with stable ones.
- On failure, artifacts (trace/screenshot/video/console) are the first evidence to read.

## Parallelism and isolation

- Unique entities per test (users, orders, ids) - factory helpers with random suffixes.
- No test reads another test's data; no global mutable server state seeded once per run unless read-only.
- Server under test runs once per worker or shared read-only; migrations/seeds idempotent.

## CI

- Headless; install browsers with caching; upload HTML report/trace on failure.
- Same suite green locally headed and in CI headless before declaring done.
- Flaky policy: investigate every flake; quarantine with a ticket rather than deleting; never "fix" by adding sleeps.
