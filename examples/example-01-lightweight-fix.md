# Example 1 — lightweight cycle (single skill: debugging)

**Request (user):** "Debug this error: `TypeError: Cannot read properties of undefined (reading 'map')` on /dashboard after the last deploy."

**Agent route:** Routing to: single-skill - debugging (lightweight cycle; no planning pipeline, no three docs).

1. **Restate (one line):** the dashboard crashes on render because `items` is undefined; fix the cause and prove it with a regression test.
2. **Preview before change:**
   - `src/Dashboard.jsx` — guard `items` with a default and render an empty state
   - `src/Dashboard.test.jsx` — add a regression test with an undefined payload
   - *proceed / adjust / cancel?* → user: **proceed**
3. **Act:** reproduce locally (OBSERVED: console trace points at `Dashboard.jsx:14`),
   isolate (OBSERVED: API returns `{}` when the cache is cold), fix the cause.
4. **Verify:** test suite green (VERIFIED: `npm test` exit 0), cold-cache render no
   longer throws (VERIFIED: Playwright screenshot in `.dev/reports/`).
5. **Records:** one line appended to `.dev/worklog.md`; `.dev/progress.md` updated —
   what was fixed, what is left (other cold-cache endpoints still unguarded — reported, not touched; scope lock).

Nothing outside the preview was modified. No plan was invented retroactively.
