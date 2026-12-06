# Accessibility and performance reference

Baseline: **WCAG 2.2 Level AA**. Verify the current standard version against the W3C site when planning; re-check if the project targets a different conformance level.

## Accessibility techniques (AA)

### Contrast and visuals
- Body text >= 4.5:1; large text (>= 24px, or >= 18.66px bold) >= 3:1.
- UI components and meaningful graphical objects >= 3:1 against adjacent colors (focus rings, input borders, icons carrying meaning).
- Never color alone: pair with icon, underline, text or pattern.
- Text resizable to 200% without loss of content/function; reflow to 320px CSS width / 400% zoom without two-dimensional scrolling (exception: essential layouts like tables/documents).

### Keyboard
- All functionality reachable and operable by keyboard (no mouse-only gestures for core flows).
- Logical focus order following the visual/reading order; no `tabindex > 0`.
- Visible focus indicator on every focusable element; do not remove outlines without an equally visible replacement.
- No keyboard traps (dialogs, embeds); Esc closes overlays; focus moves into overlays on open and returns to the trigger on close.
- Skip link as the first tab stop on pages with repeated navigation regions.

### Semantics and structure
- Native elements first: `button` (actions) vs `a` (navigation), real forms, real tables.
- One `h1` per page; no skipped heading levels; landmarks (`main`, `nav`, `header`, `footer`) with unique labels when multiple exist.
- Lists for groups of items; `scope` on table headers; `caption`/`aria-labelledby` for complex tables.
- Page title unique and descriptive; language declared (`<html lang>`).
- ARIA only as a fallback when no native element fits; wrong ARIA (e.g. `role="button"` on a div without keyboard handlers) is a defect.

### Forms and input
- Every input has a programmatic label (`<label for>`, `aria-label`, `aria-labelledby`) - visible label preferred; placeholder is not a label.
- Instructions and errors associated (`aria-describedby`); errors identified in text and located next to the field; `role="alert"` or live region for async validation results.
- Required/invalid state exposed (`required`, `aria-invalid`); `autocomplete` on name/email/phone/address/password fields; `inputmode` for numeric/phone entry.
- Error prevention: reversible (confirm/correct step) for legal/financial submissions.

### Targets and motion
- Target size (2.2.5) >= 24x24 CSS px minimum; prefer ~44x44 for touch-primary controls with spacing to prevent mis-taps.
- Respect `prefers-reduced-motion`: remove or reduce non-essential animation/parallax/auto-play.

### Dynamic content
- Route changes move focus to the main heading (or announce the new page title).
- Async updates (new list items, totals, status) announced politely via `aria-live="polite"`; urgent errors via `role="alert"`.
- Modals: `role="dialog"` + `aria-modal`, labelled, focus managed (see Keyboard).

### Test procedure (run and record)
1. Keyboard-only walkthrough of every flow (Tab/Shift+Tab/Enter/Space/arrows/Esc).
2. Automated audit (browser accessibility panel or axe-style tool) on each changed page - triage every violation, do not blindly auto-fix.
3. Contrast check of all new color pairs (including dark mode).
4. Zoom test: 200% and 400% reflow; text-only zoom if tooling allows.
5. Spot-check with a screen reader for critical flows (labels announced, errors announced, live regions).
6. Forced-colors/high-contrast mode sanity check.

## Performance

### Budgets
- Core Web Vitals at 75th percentile: **LCP <= 2.5s** good / **INP <= 200ms** good / **CLS <= 0.1** good (field data preferred; lab data for diagnosis).
- User-specified budgets override; otherwise record `TARGET: NOT SPECIFIED` in the plan.
- Always measure before and after; store real numbers. Never fabricate or extrapolate without saying so.

### Vitals - typical causes and fixes

| Metric | Common causes | Fixes |
|---|---|---|
| LCP (Largest Contentful Paint) | Render-blocking CSS/JS, late-discovered hero image, web font blocking, slow server/TTFB, client-side rendering the hero | Preload/priority for LCP image (`fetchpriority="high"`, not lazy), inline critical CSS, defer non-critical JS, `preload` key font, cache/static optimization, SSR/prerender where the stack supports it |
| INP (Interaction to Next Paint) | Long tasks during input handling, heavy hydration, large bundles, synchronous third-party scripts, layout thrashing | Split code, defer third-party, break long tasks (scheduler/idle callbacks), debounce/coalesce handlers, remove unnecessary hydration/work, profile the handler |
| CLS (Cumulative Layout Shift) | Images/ads/embeds without dimensions, injected banners, late-loading fonts with metric mismatch, content inserted above existing content | Always set width/height (or `aspect-ratio`), reserve space for dynamic regions, `font-display` + `size-adjust`/`fallback` metrics, append rather than prepend, avoid non-user-triggered popovers above content |

### Tactics (measure first, then change)
- **Images:** modern formats (AVIF/WebP with fallback), responsive `srcset`/`sizes`, lazy-load below the fold, compress to perceptual quality, hero prioritized, don't lazy-load above-the-fold LCP media.
- **Fonts:** subset, limit weights, `font-display: swap` (or `optional` with fallback design), preload the critical face, self-host to control caching, avoid layout-shift-prone metric changes.
- **JavaScript:** route-level code splitting, dynamic import for heavy widgets, tree shaking on, audit/drop unused dependencies, no premature memoization, async/defer third-party, keep hydration targeted.
- **CSS:** small critical path, avoid unused huge utility payloads in the critical render path, minimize deep selector chains, batch DOM reads/writes.
- **Data:** paginate, field-select responses, cache with explicit invalidation, dedupe identical in-flight requests, cancel superseded ones.
- **Network:** fingerprinted immutable assets with long cache, HTTP/2+ where available, compress (gzip/brotli), preconnect/prefetch only for proven-needed origins.
- **Runtime:** no memory leaks (clean up listeners/timers/observers/subscriptions on unmount), avoid per-frame allocations in loops/animations, virtualize only when lists are measured to be slow.

### Verification
1. Run the project's build/lint/type-check (real output as evidence).
2. Measure affected routes (Lighthouse/DevTools/project tooling): record score and Vitals values before/after changes.
3. Throttle-network and CPU-throttle pass to simulate mid-tier mobile.
4. Confirm no console errors, no failed requests, no unexpected layout shift on load (CLS trace flat).
5. Confirm images/fonts load with correct priorities; check the network panel for double-fetches and unused large payloads.
