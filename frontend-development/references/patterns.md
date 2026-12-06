# Frontend patterns reference

## State placement

Classify every piece of state; put it in the cheapest tier that works. (Aligns with `agent-lifecycle` Stage 1/2 state rules.)

| Tier | Holds | Examples | Tool |
|---|---|---|---|
| Local/UI | Ephemeral view state of one component | open/closed, hover, tab index, local input draft | Component state |
| URL | Shareable, refreshable navigation state | filters, sort, pagination, selected entity, modal-permalink | Router/query params |
| Server | Source of truth from the API | lists, entities, session | API client + cache |
| Global | Cross-tree, low-frequency state | theme, locale, auth session (in-memory) | Context/store - only when prop-drilling or duplication forces it |
| Form | Validation + submission of inputs | form fields, errors, submit status | Form library or careful local state |

Rules: do not duplicate server state into a global store; do not lift state that one component owns; URL state survives refresh and back/forward; if two components need it, decide ownership instead of copying.

## CSS architecture

- **Tokens first:** one file of custom properties (color, space, radius, type scale, elevation, motion). Components consume tokens only for themeable values.
- **One organization scheme** and stick to it: either component-scoped styles (CSS Modules / scoped styles) or a consistent BEM-like naming; not both mixed with utilities.
- **Layers/sections in a fixed order:** tokens -> reset/base -> layout -> components -> utilities -> overrides. No `!important` except documented one-offs.
- **Responsive:** mobile-first `min-width` queries; breakpoint values derived from content, defined once as tokens/variables where the preprocessor allows.
- **Theming:** light/dark by reassigning token values under `prefers-color-scheme` (or a class strategy if the product has a manual toggle - then both must work); never branch colors inside components.
- **Motion:** durations/easings as tokens; wrap non-essential motion in `prefers-reduced-motion`.
- **Avoid:** magic numbers scattered through components, dead utility classes, selectors deeper than needed, styling by ID.

## Component structure

- **Container/presentational split where it pays:** containers fetch/own data and map it to props; presentational components render and emit events. In frameworks without the distinction, keep fetch logic out of leaf views.
- **Props in, events out:** components do not reach into parents or global stores ad hoc; dependencies are explicit.
- **Composition over configuration:** children/slots for structural variation instead of prop explosions (`header`, `footer`, `emptyState` slots beat 8 boolean props).
- **Lists:** stable keys/ids from data (never array indexes for mutable lists); handle empty/loading/error per list component; virtualize only after measurement shows a problem.
- **Forms:** single source of truth per field; validation functions pure and shared with tests; submit handlers own pending/error; reset explicitly after success.
- **Errors:** boundary/level closest to the failure that can still render recovery; never swallow - log with context and surface a state (see `ui-states.md`).
- **No business rules in render:** calculations that decide product behavior live in domain/service code where they are testable without rendering.

## Progressive enhancement and resilience

- Core content and navigation render and work with JavaScript disabled where practical (forms may fall back to standard submission); JS upgrades UX.
- Handle offline/failed requests explicitly; the app must not white-screen on a single failed call (error boundaries per route).
- Respect user environment: `prefers-color-scheme`, `prefers-reduced-motion`, `forced-colors`, system font scaling, safe-area insets on notched devices.
- Design for interruption: users leave and come back - persist drafts where the product needs it; refresh must not lose critical input silently.
- Print styles for printable views if the product prints (receipts, invoices).

## Data fetching patterns

- **One API client:** base URL, auth, JSON parsing, error taxonomy (network/timeout/4xx/5xx), timeouts - components never call raw `fetch` with hand-rolled URLs.
- **Request lifecycle per region:** idle -> loading (skeleton) -> success | empty | error(+retry). Regions are independent: one failing panel does not blank the page.
- **Race safety:** cancel superseded requests (AbortController) or ignore out-of-order responses by request id/epoch.
- **Retries:** automatic only for idempotent GETs, bounded, backoff; mutations retry only with an idempotency key or explicit user action.
- **Caching:** define freshness per resource; show staleness during revalidate; invalidate predictably after mutations.
- **Pagination:** stable ordering server-side; keyset/cursor preferred for live data; append vs replace chosen deliberately.

## Verification of patterns

- Search the change for: raw `fetch(` outside the client, new hex/px values outside tokens, `localStorage`/`sessionStorage` for secrets or server state, `innerHTML`/`dangerouslySetInnerHTML` with variables, `setTimeout`-driven state sync, `outline: none` without replacement, index keys in mutable lists, `console.log` left behind.
