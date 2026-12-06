# UI state matrix and copy rules

Every page, region and interactive element ships with its states designed, implemented and verified. Missing states are the most common frontend defect: the happy path works and the user hits a spinner forever.

## Page / region level

| State | Trigger | What the UI must do |
|---|---|---|
| Initial loading | First data request | Skeleton mirroring the final layout (preferred) or a local spinner; content never flashes empty -> full |
| Refresh / revalidate | Background refetch | Keep current content visible; show subtle staleness indicator, do not blank the page |
| Empty | Zero results, first use | Explain what is empty and the next action ("No projects yet - Create your first project"); never a blank list |
| Validation error | Client input invalid | Inline field errors + summary on long forms; preserve input |
| Server error (5xx) | API failure | Plain-language message + Retry; no stack traces, SQL, paths, env |
| Timeout | Request exceeded budget | Distinct from error: "took too long" + Retry |
| Network / offline | No connection | Detect via failed fetch/offline event; offer retry; queue nothing unless designed |
| Unauthorized (401) | Session missing/expired | Global handling: re-auth prompt or redirect to login with return path; never a raw 401 dumped into a component |
| Forbidden (403) | Authenticated, not permitted | Explain lack of permission; no sensitive data leakage; no "hidden by CSS" data |
| Not found (404) | Resource absent | Clear message + way back; do not render an empty shell of the missing thing |
| Success | Action completed | Visible confirmation (inline result, toast for transient info); announce via `aria-live` if async |
| Partial / degraded | Some sources fail | Show what loaded, mark what did not, retry the failed part |
| Rate limited (429) | Throttled | Say so, suggest/perform backoff with Retry; do not hammer |

## Component / control level

| State | Rules |
|---|---|
| Default | Matches design tokens; readable contrast |
| Hover | Supplementary only - never information available *only* on hover |
| Focus | Visible focus ring (3:1 against adjacent colors), never `outline: none` without a replacement |
| Active/pressed | Clear affordance for buttons/links/controls |
| Disabled | Visually distinct, not focusable/clickable, `aria-disabled` or native `disabled`; prefer hiding over disabling when the action makes no sense in context |
| Loading | Control shows progress (spinner/label); input locked against double submit; layout space reserved |
| Error | Inline, associated with the control (`aria-describedby`), text + icon not color alone |
| Success | Confirmation of the completed action; revert control to default when appropriate |

## Form-level rules

- Validate on blur; validate again on submit; never block typing with aggressive mid-keystroke errors.
- First invalid field receives focus on submit; error summary at the top links to each field (long forms).
- Server errors map to their field when attributable; otherwise a general form-level message.
- Preserve every user-entered value after any failure.
- Required fields: expose required state programmatically (`required`/`aria-required`), not only an asterisk.

## Async action rules

- Every mutating action has pending, success and failure presentations.
- Pending state prevents duplicate submits (disable/lock + idempotency where the API supports it).
- Failure states the consequence and a recovery action; never a silent no-op.
- Optimistic updates roll back visibly on failure.
- Toasts/snackbars: transient, non-critical information only; critical failures stay on the page until acknowledged.

## Copy rules

- Plain language, no internal jargon, no exception text, no codes without explanation.
- Say what happened and what to do next ("We couldn't save your changes. Check your connection and try again.").
- Never blame the user ("Invalid input!") - say what is expected ("Enter a date as YYYY-MM-DD").
- Consistent terminology with the rest of the product (one word for the same thing).
- Empty states teach; error states recover; success states confirm.

## Skeleton vs spinner

- Skeleton when the layout is known (lists, cards, tables) - it preserves layout and reduces perceived latency.
- Spinner when shape is unknown or for inline control-level waits.
- Never show both a skeleton and a spinner for the same region; never show a spinner indefinitely - if a request can hang, it has a timeout and the timeout has a state.

## Verification checklist

- [ ] Force every row above (dev tools: offline, block requests, empty DB, 401/403/404/500/429/timeout fixtures) and observe the correct UI.
- [ ] Double-click every submit: exactly one request.
- [ ] Kill the network mid-action: failure state, recoverable, input preserved.
- [ ] Tab through: focus visible everywhere, overlays trap and restore focus.
- [ ] Screen reader spot-check of async announcements (new results, errors).
