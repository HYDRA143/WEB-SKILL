# Planning mode

Planning is the user's first priority: the entire thing is planned before a single product file is written. The agent asks, the user decides, the plan records it. Nothing else happens in this mode - no scaffolding, no code, no schema. **Never guess**: missing but material details become one question with choices; immaterial gaps are marked ASSUMED and shown.

**Entered only when intake routed to the full pipeline** (building something new or whole, or a single feature taken through the plan - see the SKILL's Intake section). Single-skill tasks ("debug this error", "design frontend only", "fix this in the backend") never enter planning; they use the lightweight cycle: restate -> preview -> act -> verify -> update records.

## Project mode (decided first)

**Question 0 (always with choices):** "New (scratch) project or existing project?" - *Scratch* / *Existing (I'll give the path or repo)* / *Other*.

Questions live only here: the three documents are requested at this intake, once, and re-checked for silence-not-approval; after Intake no further questions - state assumptions instead (`_shared/protocol.md` section 2). Single-skill routes skip this entirely and ask nothing.

### Scratch

Clean slate: continue with the question catalog below; the plan defines the whole tree.

### Existing project: map first, then plan the slice

Before anything else, **map the entire project** so the agent - and the user - know what exists. The map is fact-finding only (read-only):

1. **Structure**: real tree from `git ls-files` (or `find` excluding build/dep dirs) - not assumptions.
2. **Stack and tooling**: manifests, lockfiles, language versions, frameworks, config files, linters/formatters.
3. **Commands**: how it builds, tests, lints, runs (from scripts/docs - if none are documented, say UNKNOWN rather than guessing).
4. **Entry points and architecture**: main modules, routes, data layer, where features usually plug in.
5. **Conventions**: naming, folder patterns, comment style, test style - observed, not invented.
6. **State**: `git status` (clean or not, current branch), existing docs (README, design docs), CI config.
7. **Boundaries**: everything NOT in the user's target slice is marked **out of bounds**.

Then confirm the slice: "You want to develop: <their words> - the work will touch only: <candidate files>. Everything else stays untouched. Correct?" with choices (*Yes, that slice / Adjust the slice / Here are more instructions*).

The map lands in `.dev/plan.md` (section "Project map") and becomes the initial memory map in `.dev/progress.md`. Planning then continues **only for the slice** - per the user's instructions (new feature, fix, thing) - using the question catalog below. Full-project rewrites are never planned unless the user explicitly asks for one.

## Rules of engagement

1. **One decision per turn.** Never stack questions.
2. **Every question carries choices**: 2-4 concrete options plus an "other (type it)" escape hatch. Use ask_user when available; otherwise present numbered options and wait.
3. **Pasted input is primary.** First moves always invite the user to paste existing plans, notes or suggestions. Quote their text verbatim into `03-user-input.md` before interpreting; classify each pasted item (IN SCOPE / DEFERRED / CONFLICTING / REJECTED with reason) - conflicts are asked about, never silently resolved.
4. **User decides identity choices**: language, framework, database, hosting, chat language; colors/fonts/icons are asked by `frontend-development` when UI starts (note as pending if raised here).
5. **Research first**: verify factual design claims against current official sources (stack docs, MDN, web.dev/Chrome, Material, OWASP, platform docs); log source+date; offline -> INFERRED/BLOCKED.
6. **Scope discipline**: only what the user needs now; roadmap ideas go to the deferred list with reasons. In existing projects: only the slice.
7. **Show "this much planned"**: present the scope summary before asking for approval.

## Question catalog (adapt order; all with choices)

| # | Question | Example choices |
|---|---|---|
| 0 | Scratch or existing project? (+ map if existing) | Scratch / Existing (path or repo) / Other |
| 1 | What are we building / developing? (+ invite pasted plans) | New web app / API only / Full-stack / Add a feature to existing / Other |
| 2 | Paste any plan, notes or suggestions you already have | "I'll paste now" / "Ask me instead" / "Use this link/repo" |
| 3 | Scope for this iteration | MVP (core only) / Phased (MVP then v1) / Full build now / Slice only (existing) |
| 4 | Who uses it and on what devices? (skip if already in paste) | Public web / Internal team / Mobile-first / Desktop |
| 5 | Stack (after requirements, via `system-design` decision matrix) | 2-3 concrete stacks / "You propose, I'll pick" |
| 6 | Data and auth needs | Simple accounts / Roles+tenants / No auth / Decide in spec |
| 7 | Chat language vs repo language | English + English / Hinglish chat + English repo / Other |
| 8 | Guardrail setup now? | Install hooks + gitignore / Gitignore only / Skip hooks (recorded as declined) |
| 9 | Design inputs (colors, fonts, icons) | Ask me when UI starts (default) / I'll paste brand inputs now |

Stop when the plan is complete enough to draft: mode + map (if existing), requirements, scope, stack, architecture shape, data/API outlines, screens, security/performance expectations, milestones.

## `.dev/plan.md` template

```markdown
# Plan: <project>
Status: DRAFT | APPROVED (<date>, user words: "...")
Project mode: SCRATCH | EXISTING (<path>)   Slice: <what the user is developing>
Language policy: chat = <x>, files/code/docs = <y>

## Scope summary   <- shown to the user: "this much planned"
- Requirements: N (P0: n1, P1: n2, ...) | Screens: K | Endpoints: M | Entities: D
- In scope: <one-line list>  - Deferred (reasons): <list>  - Out of scope: <list>
- Existing-project boundary: only these paths change: <slice paths>; everything else is out of bounds

## Project map (EXISTING only)
Tree digest, stack, commands, entry points, conventions, git state - as observed, with UNKNOWNs marked.

## 1. Requirements
| ID | Requirement | Source (user / agent) | Priority | Acceptance |

## 2. Architecture (from system-design)
Data flow, tier choice + why, stack table (user-selected), research ledger.

## 3. Data model (from backend-design) - slice only for existing projects
Entities, relationships, indexes with reasons, migrations outline.

## 4. API contracts (from backend-design)
Endpoint table (or reference), error envelope, versioning.

## 5. UI (from frontend-development)
Screens, navigation, states, a11y level, budgets (or TARGET: NOT SPECIFIED).
Design inputs: <provided or PENDING>.

## 6. Security baseline
Authn/authz choices, key controls, data handling.

## 7. Coding style
Language version, formatter/linter, naming, folder conventions, test approach, comment policy
(why-comments only, no AI-noise), plus: linked-file changes are always asked, never guessed.

## 8. Milestones
M1..Mn: batches of requirement IDs that can be conformance-checked together.

## 9. Decisions log
| Decision | Why | Alternatives rejected | Decided by | Date |

## 10. Deferred / open questions
```

Short and complete: it is a contract, not an essay. The three `.dev/user/` docs carry the browsable version.

## Approval

1. Show the scope summary (+ map digest for existing projects) and the path to `.dev/plan.md`.
2. Ask **with choices**: "Approve plan and generate the three check docs" / "Change scope" / "Change stack" / "Change slice" / "Something else".
3. On approval: set `Status: APPROVED` with the user's exact words and date; generate `.dev/user/` documents (`user-docs.md`).
4. No approval -> stay in planning. Never code to "get ahead" of the plan.
