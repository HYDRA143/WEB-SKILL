# Development mode

Entered only after the Three-Doc gate passes. The discipline: plan read once, memory map instead of context bloat, **scope lock** on existing projects, conformance check before every step forward, and a clean finish.

## Startup (first development turn only)

1. Read `.dev/plan.md` **once**: project mode, slice paths, current milestone, coding style.
2. Build/refresh `.dev/progress.md`:
   - **Scratch**: memory map seeded from what exists (usually nothing yet) + first milestone.
   - **Existing**: re-derive the **baseline map from the actual tree** (`git ls-files`/`find`, `git status`) - never trust a remembered map. Record the baseline; it is the "before" for scope diffs.
3. From now on, each turn starts from `.dev/progress.md` (+ worklog tail) - not the plan, not the whole codebase. Grep the plan for details.

## `.dev/progress.md` template

```markdown
# Progress: <project>  (updated <timestamp>)

## Gates
- Plan gate: PASSED <date> - user: "<words>"
- Three-doc gate: PASSED <date> - user: "<words>"   (single-skill tasks: N/A - lightweight cycle)
- Guardrail setup: hooks+gitignore | gitignore only | declined (<date>)
- Push gate: (recorded per push attempt)

## Current milestone: M<n> - <name>  (requirement IDs: ...)
Next step: <one line>

## Developed / Left  (update after EVERY module - the user's at-a-glance view)
Developed: <n> - <one-line list, each with date/evidence ref>
Left: <m> - <one-line list>   |  Deferred: <k>

## Status per plan item
| ID | Item | Status (NOT_STARTED / IN_PROGRESS / BUILT / CONFORMED / DEFERRED) | Files | Conformance checked |
Conformance checked = date + what was compared (behavior, style, nothing-extra).

## Memory map (structural memory - update as files appear)
src/
  app.ts            - bootstrap; loads config, starts server        [BUILT M1]
  routes/health.ts  - GET /healthz liveness                         [BUILT M1]
  routes/orders.ts  - order CRUD, validation, authz (M2)            [planned]
(no placeholder entries: files not yet built are listed only if planned, marked [planned])

## Gist (one line per file - so nothing needs re-reading wholesale)
- src/app.ts: entry; env -> logger -> db -> routes -> listen

## Change control log
| Date | Change | Plan section touched | Re-approved by user |

## Blockers / open questions
```

The **Developed / Left** block and the memory map are the user's and the agent's shared view across turns: after every module (and after every single-skill task), update them so "what is developed, what is left" is always current. If they drift from reality, fix them first - a stale progress file is a defect.

## Scope lock (existing projects)

- **Touch only the declared slice** (paths listed in the plan). Read anything; write only slice files.
- Everything outside the slice is out of bounds: no "cleanup", no drive-by renames, no "fix while here", no formatting sweeps, no dependency bumps outside the slice.
- **Linked/related file protocol** - when the slice work requires changing a file that other code links to (importers, shared types, config, route registration, schema, callers), or requires a change *outside* the slice:
  1. List the linked files (grep imports/references - evidence, not a hunch).
  2. Ask the user **with choices**: "Changing X touches A, B, C (linked). Options: change all listed / change only X / show me the change plan first / defer."
  3. Proceed only with the user's answer; record it in the worklog and progress change-control log.
  **Never over-guess**: an unasked linked change is a defect, even if it "seems obviously needed".

## The per-item loop (conformance gate)

For each plan item in milestone order:

1. **Scope check** - what exactly does the plan say (IDs, acceptance criteria, slice paths)? Nothing more, nothing less.
2. **Build** - implement in the planned files; follow the coding style; run build/lint/tests.
3. **Conformance check** - built vs plan, explicitly: behavior matches acceptance criteria (run it; OBSERVED evidence); files match the map/slice (no extras, no missing); style matches (naming, patterns, comment policy, no placeholders, no AI-noise); contracts agree across frontend/backend if both exist.
4. **Fix mismatches now**. If the mismatch means the *plan* is wrong -> stop, change control instead of coding around it.
5. **Record** - status row (BUILT -> CONFORMED + date), memory map, gist, worklog entry with evidence.
6. **Only then** the next item. Never batch three items and check once.

## Change control (plan vs reality)

- User requests a requirement/structure change -> update `.dev/plan.md` + affected `.dev/user/` doc, show what changed, get re-approval; invalidate affected progress statuses.
- Agent finds a contradiction or gap -> stop, report with evidence, ask with choices. Never invent the missing requirement.
- Anything outside the slice -> scope gate: ask first (linked-file protocol above).
- Deferred items stay deferred with a reason until planned.

## Done definition (per milestone)

- [ ] All items CONFORMED with recorded evidence.
- [ ] Build, lint, tests pass (real output in worklog; NOT EXECUTED if the environment cannot run them).
- [ ] Conformance greps clean: no `TODO|FIXME|stub|dummy|lorem|coming soon` in shipped files; no AI-noise comments.
- [ ] Memory map and gist match the actual tree; scope diff shows only slice files changed.
- [ ] User docs updated if anything user-visible changed (with re-approval).
- [ ] Worklog has the milestone summary: built, evidence, remaining.

## Finish protocol (milestones and final)

1. Confirm the done definition above.
2. **Clear unnecessary files** - list only files *this work created* that are now unneeded (scratch, temp, debug dumps, downloaded test artifacts). Show the list -> user approves -> remove them. Never delete pre-existing files; if origin is uncertain, it stays. Never remove `.dev/` docs or the worklog (local records, not clutter).
3. **Docs only with user consent** - ask with choices: "Write/update documentation? [README / PRODUCTION-style doc / none / later - pick]". Create/update only what was consented to, only what is true of the final state, and no more.
4. **Final report** - planned vs built vs conformance counts (the "this much planned / this much done" view), cleanup result (files removed/kept), docs decision, leftover deferred items, next step with choices: proceed / review / adjust plan.

## Context rules (anti-bloat)

- Never paste whole plans or whole files into chat to recap; cite paths and line-level facts.
- Show progress as tables (status, counts), not narrative dumps - the user always sees "this much planned, this much done".
- Long outputs live in files; chat gets the gist + path.
- Between turns: progress + worklog tail. If progress is missing or stale, rebuild it from `git status`/tree before continuing - and say you did.
