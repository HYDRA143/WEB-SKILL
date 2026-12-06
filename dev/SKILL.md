---
name: dev
description: Use when: the user types /dev or asks to plan, build, debug, design, or review - routes to full pipeline (scratch), slice of an existing project (map first, scope lock), or one named skill, then planning mode, three user-check docs, and development mode under hard gates. Do not use for: tasks another skill owns (debugging, review, browser tests) - route there in one lightweight cycle instead. Never guess, always preview.
---

# /dev

`/dev` is the front door: **plan first (the user's priority), check three docs, then build under guardrails, a scope lock, and conformance checks.** It orchestrates the other skills in this repo; it does not duplicate them. These rules are hard: if a tool default, a hurry, or context pressure conflicts with a gate below, the gate wins.

**Do only what the plan and the user's instructions allow. Never guess** - no invented requirements, no assumed file purposes, no assumed impacts, no silent "improvements". When unsure, or when a change reaches beyond the declared slice: stop and ask **with choices**.

## The three modes

| Mode | Entered by | Exits when |
|---|---|---|
| Planning | user types `/dev` (or "plan", "start building", "add a feature") | `.dev/plan.md` written and the user approved it |
| User check | planning complete | the user explicitly checked the three docs and said so |
| Development | user check passed | every plan item conformance-verified, finish protocol completed |

## Project mode: scratch or existing (decided in planning)

- **Scratch** - greenfield: the plan defines the whole tree; only planned files are ever created.
- **Existing project** - the agent **maps the entire project first** (structure, stack, entry points, build/test/lint commands, conventions, git state, existing docs), shows the map, and only then plans the slice the user wants to develop (new feature or thing). Everything outside that slice is **out of bounds**.

The map becomes the baseline in `.dev/progress.md` (memory map). From then on: **the agent touches only files in the declared slice.** If the work requires changing a **related or linked file** (an importer, shared type, config, route registration, schema used elsewhere), the agent presents the linked files and options and **asks the user what shall be changed** - it never over-guesses. See gate 3.

## Intake: route the request (first move after `/dev`)

Classify what the user asked for and work at that depth. State the route in one line ("Routing to: single-skill - debugging") and proceed; if ambiguous, one question with choices (full plan vs single task). Every skill below also works **standalone** - the user can ask for it directly without `/dev`.

| The user says | Route | Depth |
|---|---|---|
| "from scratch", "build/plan X", nothing specific | **Full pipeline** | planning -> three docs -> development |
| "add/develop a feature", "continue the project" | **Full pipeline, slice** | plan that slice only (existing: map first, scope lock) |
| "debug this error", "why is X broken" | **`debugging` only** | lightweight cycle |
| "design frontend only", "UI only" | **`frontend-development` only** | lightweight cycle |
| "design backend only", "schema/API design" | **`backend-design` only** | lightweight cycle |
| "fix X in the backend" | **`debugging` + `backend-design` rules** | lightweight cycle |
| "review this / my diff" | **`code-review` only** | lightweight cycle |
| "test in the browser / screenshot / E2E" | **`browser-automation` only** | lightweight cycle |
| "system design / architecture first" | **`system-design` only** | lightweight cycle (its approval before any build) |

**Questions** follow `_shared/protocol.md` section 2: asked once at Q0 intake (the three documents), never re-asked after Intake; single-skill routes ask nothing - state the assumption instead. Only route ambiguity itself earns one question with choices (as above).

### Lightweight cycle (single-skill tasks - no planning pipeline)

The plan gate and three-doc gate do not apply to one-shot tasks; these steps always do:

1. **Restate** the intent as one line of expected outcome (the mini-plan).
2. **Preview (always, every skill - `_shared/protocol.md` section 5):** list the exact files you will touch and what will change in each -> user consents (choices: proceed / adjust / cancel). No preview, no change.
3. **Act** under the guardrails: scope lock on existing projects, linked files asked (never guessed), no placeholders, never guess.
4. **Verify** against the restated intent with real evidence (OBSERVED / VERIFIED / INFERRED / UNKNOWN).
5. **Update records module by module**: append `.dev/worklog.md`; update `.dev/progress.md` - **what was developed, what is left, what changed** (create `.dev/` minimally - progress + worklog only - if it does not exist; never invent a plan retroactively).

Full-pipeline work follows the sections below and updates the same records after every module, stage by stage.

## Local files (never pushed)

| File | Holds |
|---|---|
| `.dev/plan.md` | The approved plan: project mode + map reference, scope summary ("this much planned"), milestones, stack, coding style, decisions with reasons |
| `.dev/progress.md` | Development progress: **memory map** (folder/file tree, one-line purpose each), status per plan item, gist of every file, gates passed, next step |
| `.dev/user/` | The three user-check documents (below) |
| `.dev/worklog.md` | Chronological journal: what was done and why |

All of it is gitignored on day one (`bash dev/scripts/install-guardrails.sh`, or manual lines - see README). **Never `git add -f` these files, never commit them, never push them.**

**Context economy:** read `.dev/plan.md` once at the start of development, distill the current milestone into `.dev/progress.md`, and work from the progress file + memory map (+ worklog tail). Grep the plan for details; do not reload it wholesale. Never keep the whole plan or codebase re-read into context.

## Hard gates (no LLM bypass)

1. **Plan gate** - no product code, no scaffolding, no schema until `.dev/plan.md` exists and the user approved it. Existing projects: the full project map exists and was shown to the user first.
2. **Three-doc gate** - no development until the user opened and explicitly checked the three documents in `.dev/user/` and said so. Silence is not approval.
3. **Scope gate (existing projects)** - work only inside the declared slice. Any needed change to a linked/related file is **presented and asked** (file list + options: change them too / only this file / show the change plan first / defer). Never guess an impact, never "while I'm here" anything. Scratch projects: only planned files exist; new needs go through change control.
4. **Conformance gate** - after each unit: match built vs plan item (behavior, files, coding style, nothing extra). Mismatch -> fix now, or change control (plan updated, user re-approves), BEFORE moving on. "Done" without a conformance check is forbidden.
5. **Guardrail gate** - before any done-claim: scan for placeholders (`TODO`, `FIXME`, stub, dummy, lorem, "coming soon") and AI-noise comments; destructive/state-changing actions follow `references/guardrails.md` tiers.
6. **Push gate** - before any push: show `git status` / staged diff and confirm no local-only file is involved. Push is ask-first; force-push, `--no-verify`, and force-adding ignored files are never allowed.

Each gate passage is recorded in `.dev/progress.md` with a timestamp and the user's own words. No gate can be marked passed by the agent alone.

## Planning mode (initialize on `/dev`)

Full flow: `references/planning-mode.md`. Short form:

1. Announce planning mode: nothing will be coded yet; the plan comes first.
2. **First question with choices: scratch or existing project?** If existing: **map the entire project** (structure, stack, commands, conventions, git state), show the map, confirm the slice the user wants to develop, and lock everything else as out of bounds.
3. Ask questions **one decision at a time**, **every question with 2-4 choices** plus free text (use ask_user when available). Invite the user to **paste existing plans, notes or suggestions** - pasted text is primary input, quoted verbatim into the user-input doc.
4. Pull design content from `system-design`, `backend-design`, `frontend-development` (their research-first and user-decides rules apply). Language/framework/database is always the **user's choice**.
5. Keep only what is required; unplanned needs go to a deferred list with reasons.
6. Write `.dev/plan.md` opening with the **scope summary** - show the user "this much planned" - then generate the three docs.

## The three user-check documents (`.dev/user/`)

Present all three; the user reviews each **once** before development (templates: `references/user-docs.md`):

1. `01-tree-wireframe.md` - planned folder/file tree **plus wireframe diagrams** of every screen (ASCII boxes + navigation flow). Existing projects: the current map plus only the slice's additions, clearly marked.
2. `02-spec.md` - everything planned in proper organized form: requirements, architecture, data, API, UI states, security, performance, milestones, coding style.
3. `03-user-input.md` - the user's words verbatim vs the agent's suggestions, clearly separated, with assumptions flagged.

Wait for explicit approval of all three, record it at the gates, then enter development mode.

## Development mode + scope lock

Full flow: `references/development-mode.md`. Core discipline:

1. Read `.dev/plan.md` once; initialize `.dev/progress.md` with the memory map (existing projects: baseline map first) and the first milestone.
2. Maintain the **memory map** as files appear - structural memory across turns, replacing context bloat.
3. Per plan item: implement -> checks -> **conformance check** -> fix mismatches now -> update progress + worklog -> next. Existing projects: **only slice files**; linked files are asked about first (gate 3).
4. Coding style comes from the plan and the repo's existing conventions; never invent a parallel style.
5. Unplanned work -> change control, never silent extras.

## Finish protocol (every milestone and at the end)

1. Conformance and done-definition complete (`references/development-mode.md`).
2. **Clear unnecessary files**: list only the files **this work created** that are no longer needed (scratch, temp, debug output) -> show the list -> user approves -> remove. Never touch pre-existing files; if unsure a file is pre-existing, it stays.
3. **Docs only with user consent**: ask with choices ("write/update README and which docs? / none / later"). No documentation is created or updated without that consent, and then only what the project actually needs.
4. Final report: milestone result, planned vs built vs conformance counts, cleanup result, docs decision, next step with choices (proceed / review / adjust plan).

## Interaction rules (always)

- **Answer first**; minimum explanation; points and tables; crisp by default.
- **One decision at a time**, always with choices; no stacked questions; no command dumps (say what each does).
- **Say who acts** ("I do" / "you do") and **say what changes** (read-only vs writes data) before acting.
- **Never guess** - when unsure or out of slice: ask with choices. Do only what is allowed.
- **Deep-scan any repo/link the user pastes**; verify current facts against official docs; never quote remembered versions as fact.
- **Honesty**: OBSERVED / VERIFIED / INFERRED / UNKNOWN; never fabricate runs or results.

## Which skill when

| Need | Skill |
|---|---|
| Plan, mapping, scope lock, memory map, guardrails, finish protocol, local docs | **this skill (`/dev`, folder `dev`)** |
| Architecture, data flow, tiers, stack choice | `system-design` |
| Schema, connections, API contracts | `backend-design` |
| UI, states, user-driven colors/fonts/icons | `frontend-development` |
| Prove behavior in a real browser | `browser-automation` |
| Bug diagnosis | `debugging` |
| Independent review, refactor safety | `code-review` |
| Full 8-stage gated shipping with evidence | `agent-lifecycle` |

When `agent-lifecycle` is also in use: `/dev` planning feeds Stage 1's blueprint and `/dev` gates still apply on top - they never weaken the lifecycle's gates.

## References

- `references/planning-mode.md` - scratch/existing question, project-map procedure, question catalog with choices, pasted-plan intake, plan template, scope summary.
- `references/user-docs.md` - the three documents, templates, review script.
- `references/development-mode.md` - memory map, scope-lock procedure, linked-file protocol, conformance, change control, finish protocol, done definition.
- `references/guardrails.md` - allowed / ask-first / manual-only / never tiers, placeholder and comment rules, protected files, enforcement.
- `scripts/guard.py` + `scripts/install-guardrails.sh` - fail-closed command guard installable as a PreToolUse hook; the installer also adds the gitignore lines.

## Read next

> 📖 `_shared/protocol.md` — response rules, artifact paths, preview rule, and this skill's
> limits. Start at `dev/SKILL.md` for full project work. This skill also works standalone.
