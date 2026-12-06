# The three user-check documents

After the plan is approved, generate exactly three documents in **`.dev/user/`**. The user opens each one **once** and checks it before any development starts. This is the Three-Doc gate - the agent waits for an explicit approval and records it in `.dev/progress.md`.

## The review script (say this to the user)

1. "Planning is done. Three documents are ready for your check - please open each once:"
   - `.dev/user/01-tree-wireframe.md` - what will be created, as a tree and as wireframes.
   - `.dev/user/02-spec.md` - everything planned, in proper organized form.
   - `.dev/user/03-user-input.md` - your input vs my suggestions.
2. "Tell me: **checked** to start development, or what to change."
3. Wait. Do not start development on silence, enthusiasm, or a partial reply. Partial replies = still waiting; only an explicit approval of all three passes the gate.

## 1. `01-tree-wireframe.md` - tree structure + wireframes

Purpose: the user sees the whole shape - files and screens - before anything exists.

```markdown
# Project structure & wireframes: <project>

## Folder / file tree (planned)
Every planned file, one line, with its purpose. Mark MILESTONE (M1, M2...) per file.
src/
  app.ts            - bootstrap: config load, server start (M1)
  routes/
    health.ts       - GET /healthz (M1)
    orders.ts       - order endpoints, validation (M2)
...
Never-created items are absent (no placeholder files in the tree).

## Screens / views (wireframes)
For each planned screen: an ASCII box wireframe with regions + the states it must cover.

### Home
+--------------------------------------------------+
| Header: logo   nav            account / login     |
+--------------------------------------------------+
| Hero / primary action                             |
+----------------------+---------------------------+
| List / content       | Sidebar / filters         |
+----------------------+---------------------------+
| Footer                                    |
+--------------------------------------------------+
States: loading, empty, error+retry, unauthorized (per spec §5)

## Navigation flow
Mermaid flowchart: Home -> Login -> Dashboard -> Detail -> ...

## Data flow (one glance)
Mermaid flowchart: user action -> frontend -> API -> service -> DB (from system-design)
```

Rules: only planned files appear (nothing speculative); every screen in `02-spec.md` has a wireframe; every wireframe's states are listed; diagrams must match the spec exactly - if they disagree, fix both before the review.

## 2. `02-spec.md` - the plan in proper form

The browsable, complete specification - the same content as `.dev/plan.md` but organized for reading end to end:

1. Overview & scope summary (the "this much planned" block, restated)
2. Requirements table (IDs, priority, acceptance criteria, source: user vs agent)
3. Architecture: data flow diagrams, tier choice, stack (user-selected), research ledger
4. Data model: ER diagram, entities, indexes with reasons, migration outline
5. API contracts: endpoint table, error envelope, pagination, idempotency, versioning
6. UI: screens, navigation, per-screen states, accessibility level, performance budgets
7. Security baseline: authn/authz, controls mapped, data handling
8. Coding style: language version, tooling, naming, folder conventions, test approach, comment policy
9. Milestones M1..Mn with requirement IDs
10. Decisions log (why, alternatives rejected, decided by) and deferred list

Rules: traceable (every requirement has an ID and an acceptance criterion); no invented facts (UNKNOWN stays UNKNOWN); numbers only if measured or sourced; nothing in the spec that the user did not approve (agent suggestions are marked as suggestions and were approved during planning).

## 3. `03-user-input.md` - what the user gave vs what the agent added

Purpose: the user can verify their own words were not silently changed.

```markdown
# User input vs agent suggestions

## A. Your input (verbatim)
- <exact quotes from the user's messages / pasted plans, dated>
- Pasted plan: <full text preserved>

## B. My suggestions (clearly separated)
| # | Suggestion | Why | Status (approved / pending / rejected) |
| 1 | Use cursor pagination for orders | live data, stable ordering | approved ("looks good") |

## C. Classifications of your pasted items
| Item | IN SCOPE / DEFERRED / CONFLICTING / REJECTED | Reason |

## D. What I assumed (you did not say these)
| Assumption | Where it matters | Correct? (user to confirm) |
```

Rules: section A is never paraphrased; every agent-originated requirement, default or opinion lives in B or D with an assumption flag; conflicts you found during planning are listed in C - never silently resolved.

## After approval

1. Record in `.dev/progress.md`: `Three-doc gate: PASSED (<date>) - user: "<their words>"`.
2. Initialize `.dev/progress.md` fully (memory map + first milestone) per `development-mode.md`.
3. Confirm the gitignore covers `.dev/` and `.dev/worklog.md` (run `scripts/install-guardrails.sh` if not already done - the user chose this during planning).
4. Enter development mode: first milestone from the approved plan.

## If the user wants changes

Changes to any of the three docs are **change control**: update the affected docs (and `.dev/plan.md` if requirements changed), show what changed (diff summary), and get re-approval of the changed doc(s) before development. Never edit an approved doc silently.
