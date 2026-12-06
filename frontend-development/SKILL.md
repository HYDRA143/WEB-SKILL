---
name: frontend-development
description: Use when: building, reviewing, or refactoring user-facing web UI in any stack - semantic HTML, CSS tokens, responsive layout, full UI states, WCAG 2.2 AA, Core Web Vitals, forms, frontend security ("design frontend only", "fix this screen"). Do not use for: backend schema/API design, browser E2E runs, or code review. Standalone or via /dev; design choices are always asked.
---

# Frontend development

A frontend is a contract with the user: it must work for everyone (accessibility), on real devices and viewports (resilience), under bad conditions (states, offline, slow), fast (performance), and safely (no secrets, no XSS). This skill is framework-agnostic: structure, states, accessibility, performance and security rules apply the same in plain HTML or any framework. Framework-specific mechanics follow the project's existing conventions - never swap the stack for taste.

## Design choices come from the user (ask before building)

Colors, typography, icon set, logo, imagery style, density, motion intensity and overall visual direction are **product decisions, not implementation defaults**. Before building any UI:

1. **Ask the user** for the design inputs: brand colors (or permission to propose), fonts, icon style/set, spacing feel, dark-mode requirement, and any reference designs. The language/framework was already chosen by the user in `system-design` - do not assume it either.
2. If the user wants proposals, present **2-3 concrete options** and let them pick: named palettes with hex values, font pairings with fallback stacks, icon families with license noted. Never silently choose.
3. Whatever the user picks is law: encode as design tokens, preserve exactly (including supplied colors and fonts), and never "improve" or swap later without asking.
4. If the user says "you decide", record each choice as ASSUMED in `.dev/worklog.md`, keep everything swappable through tokens, and say clearly that they were assumed.

Icons and fonts: prefer the user's existing assets; otherwise propose from well-known open-licensed sets (record the license) as a user choice - never drop in whatever is convenient.

## Research current guidelines first

Before designing, check current official sources and record what you used (source, date, what it changed) in `.dev/worklog.md` and the research ledger:

- **Google Chrome / web platform** - developer.chrome.com and web.dev: performance, Core Web Vitals, HTML/CSS/UX guidance.
- **MDN** (Mozilla) for platform API correctness.
- **Google Material Design** for structure, motion and accessibility patterns (when the product's visual language is Material-like or the user asks).
- **Meta/React official docs** when React is the selected stack - component, state and rendering guidance only.
- **W3C WCAG** for the conformance level (default AA; confirm if the product needs more).
- The chosen framework's **official repository/docs on GitHub** (trusted org only).

Never design from remembered versions, guessed APIs or stale best practices. If the network is unavailable, mark research BLOCKED and uncertain facts INFERRED, and say so.

## Build order

Log each step's what/why to `.dev/worklog.md` (temporary, local, gitignored - see README) as you go.

1. Flows and content: what the user does, entry -> action -> validation -> state -> API -> response -> UI -> recovery.
2. Design tokens: semantic color, spacing, radius, typography, elevation, motion. Preserve user-supplied brand colors and fonts.
3. Semantic structure: HTML elements by meaning, landmarks, heading order, forms with real labels.
4. Components: cohesive, presentational, no business logic in the view.
5. States: every page and interactive element gets its full state set (below).
6. Accessibility pass against the checklist.
7. Performance pass: measure first, then optimize.
8. Verification (bottom of this file) before claiming done.

## Non-negotiables

- Never ship UI without all applicable states: loading/skeleton, empty, validation error, unauthorized, forbidden, not found, server/network error, timeout, retry, success. Reference: `references/ui-states.md`.
- Server is the authority: frontend validation is UX only; never rely on it for security, authorization or data integrity.
- No secrets, tokens or keys in frontend code, URLs, localStorage or sessionStorage. Auth state lives in HttpOnly cookies or short-lived in-memory tokens per the backend design.
- Never inject untrusted HTML (`innerHTML` with user data, `dangerouslySetInnerHTML`, unsanitized rich text). Escape by default.
- Never use color as the only carrier of meaning (pair with icon, text or pattern).
- No layout shift from media: always declare image/embed dimensions; never insert content above loaded content without reserved space.
- No keyboard traps; everything operable and visible via keyboard with a visible focus indicator.
- Do not add a library, framework, state store, CSS system or build tool the project does not already use (or the blueprint did not select) to solve a one-liner.
- No speculative code: no dead branches, unused props, "future-proof" abstractions or placeholder content.

## Structure and semantics

- Elements by role: `<button>` for actions, `<a>` for navigation, real `<form>`/`<input>`/`<label>` pairs, `<nav>`/`<main>`/`<header>`/`<footer>` landmarks, one `<h1>` per page, no skipped heading levels.
- Progressive enhancement: core content and navigation should render without JavaScript where practical; JS upgrades the experience.
- Lists are `<ul>`/`<ol>`; tables only for tabular data with `<th>` and `scope`; media has `alt` (empty `alt` for decorative).
- ARIA only when no native element fits: `aria-label`, `aria-describedby`, `aria-live` for async updates, `role="alert"` for errors. Wrong ARIA is worse than none.

## Design tokens and theming

- Name by semantics (`--color-surface`, `--color-on-surface`, `--color-danger`), not by appearance (`--blue-500`), so light/dark and brand swaps are one change.
- Light and dark via tokens + `prefers-color-scheme`; motion via `prefers-reduced-motion`; respect `forced-colors` where feasible.
- One spacing scale, one type scale, one radius scale - no one-off values scattered through components.
- Tokens live in one file; components consume tokens, never raw hex/px for themeable properties.

## Accessibility baseline (WCAG 2.2 AA)

Run this as a checklist on every UI change; details in `references/a11y-performance.md`.

- Contrast: 4.5:1 body text, 3:1 large text and UI/graphical indicators.
- Keyboard: full operation, logical tab order, visible focus, no traps, skip link on multi-region pages.
- Forms: every input has a programmatic label; instructions and errors associated (`aria-describedby`); errors identified in text, not color alone; required state exposed; `autocomplete`/`inputmode` where they help.
- Targets: interactive targets at least 24x24 CSS px (prefer 44x44 on touch), adequate spacing.
- Reflow: no horizontal scrolling at 320 px width and 400% zoom; text resizable to 200%.
- Images and media: meaningful alt; captions/transcripts where required.
- Dynamic content: async results announced (`aria-live`), focus managed on route change and modal open/close (focus returns to trigger).
- Test: keyboard-only walkthrough, browser accessibility audit (axe/devtools), contrast check of every new color pair.

## Performance baseline

Measure before and after every optimization; record real numbers. Budgets only if the user specified targets, otherwise record `TARGET: NOT SPECIFIED`.

- Core Web Vitals (75th percentile, field or lab): LCP <= 2.5s good, INP <= 200ms good, CLS <= 0.1 good.
- Images: correct format (AVIF/WebP where supported), `srcset`/`sizes` for responsive art direction, `loading="lazy"` below the fold, explicit width/height, compressed to perceptual quality, hero images prioritized (`fetchpriority="high"`, not lazy).
- Fonts: subset, `font-display: swap` (or optional with a plan), preload only critical faces, limit weights, size-adjust to kill reflow (CLS).
- JavaScript: route-level code splitting, lazy-load heavy non-critical widgets, tree-shaking enabled, no blanket `memoization`, no long tasks on input handlers (chunk/debounce with care), third-party scripts audited and loaded async/defer with a budget.
- CSS: keep the critical path small, avoid huge unused utility dumps in critical CSS, no layout-thrashing patterns (read-then-write batching).
- Cache: static assets fingerprinted and long-lived; HTML no-store or short; API caching only with an invalidation plan.
- Verify with a real measurement (Lighthouse, DevTools performance, or the project's tooling); never fabricate numbers.

## Responsive

- Breakpoints from content behavior, not device names; mobile-first, then add complexity upward.
- Fluid type/spacing where sensible; reflow tested at 320, 768, 1280; no horizontal scroll, no clipped text, no overlapping controls.
- Navigation adapts (menus collapse before items wrap into uselessness); tables and wide content get a plan (scroll container with access, reflow, or card layout).
- Touch and pointer both considered: hover-only information must also be reachable by focus/tap.

## Forms

- Label -> input association, visible label (placeholder is not a label).
- Validate on blur and on submit; show inline errors next to the field plus an error summary for long forms; preserve user input on failure.
- Server errors map to fields when attributable; unknown errors get a general message plus retry - never raw exception text.
- Submit disables or locks with progress to prevent double submits; success gives clear feedback; asynchronous results are announced.
- `autocomplete`, `inputmode`, correct `type` (email, tel, number, date) so mobile keyboards help the user.

## Data fetching

- One centralized API client (base URL, auth, parsing, error taxonomy, timeouts) - no ad-hoc `fetch` scattered through components.
- Cancel in-flight requests on unmount/route change (`AbortController`); guard against out-of-order responses overwriting newer state.
- Error taxonomy: network, timeout, 4xx (validation/auth/forbidden/not found), 5xx - each maps to the right UI state with a sane retry affordance (retry only idempotent operations by default).
- Loading states are per-region, not a global spinner hiding the whole page; skeleton mirrors the final layout.
- Caching and revalidation have an explicit policy; optimistic updates require rollback on failure.

## Security

- Escape by default; sanitize rich content with an audited sanitizer if the product allows HTML.
- CSP-compatible code: no inline handlers/scripts where the project enforces CSP; avoid `javascript:` URLs.
- External links: `rel="noopener noreferrer"`; validate any user-supplied URL before rendering as a link.
- Never trust client-side authorization: hidden buttons and route guards are UX, the server enforces.
- Handle session expiry globally (redirect or re-auth prompt) instead of dumping raw 401s into components.

## Verification before done

Run and record real output for what the environment supports; mark the rest BLOCKED/NOT EXECUTED:

1. Project build, type-check and linter pass.
2. Every state above is reachable - force them (stop the network, empty the list, 401, 404, slow the API) and confirm the UI behaves.
3. Keyboard-only pass: reach and operate every control, visible focus, no traps, focus managed on overlays and route changes.
4. Accessibility audit tool run on the changed pages; new colors contrast-checked.
5. Responsive check at 320/768/1280 and 200% zoom; no horizontal scroll, no overlap.
6. Performance measured on the affected route with numbers recorded (and compared to baseline if you changed something).
7. No console errors/warnings, no failed network requests, no layout shift on load.
8. Secrets scan of the bundle: nothing sensitive shipped to the client.

## References

- `references/ui-states.md` - full page/component state matrix, copy rules, retry and skeleton guidance.
- `references/a11y-performance.md` - WCAG 2.2 AA techniques and test procedure; Vitals causes and fixes.
- `references/patterns.md` - CSS architecture, component structure, state placement, progressive enhancement.

## Read next

> 📖 `_shared/protocol.md` — response rules, artifact paths, preview rule, and this skill's
> limits. Start at `dev/SKILL.md` for full project work. This skill also works standalone.
