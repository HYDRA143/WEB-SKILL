# WEB-SKILL - 1

**Version 2.1.0.** A collection of agent skills for building, shipping and maintaining web software. Each folder is one self-contained skill: a `SKILL.md` (rules and workflow the agent follows) plus optional `references/` (progressive disclosure - read only when the stage needs it) and `scripts/` (small stdlib-only tools).

**Migrating from 1.x / 2.0.x:** the skill folder `dev-skill` is now `dev` (the command stays `/dev`), the worklog moved to `.dev/worklog.md`, and the lifecycle artifact root defaults to `.dev/lifecycle/agent-lifecycle/`. Full notes in [CHANGELOG.md](CHANGELOG.md).

## Skills

| Skill | Type | Use when |
|---|---|---|
| [`dev`](dev/SKILL.md) | Orchestration - **`/dev`** | The entrypoint (folder `dev`, command `/dev`): **routes any request to the right depth** - full pipeline from scratch, one feature of a project, or a single-skill task ("debug this error", "design frontend only", "design/fix backend only", "review only" - each skill also usable standalone, without `/dev`); then planning mode for **scratch or existing projects** (map the entire existing project first, then plan only your slice), one question at a time always with choices, accepts pasted plans; three user-check documents (tree/wireframe, spec, user input) before any code; development under a **scope lock** (only what you're developing; linked files are asked about, never guessed), folder memory map, plan-conformance gates, finish protocol (clear unnecessary files, docs only with your consent), and hard guardrails (allowed / ask-first / manual-only / never, no placeholders, no AI-noise comments, local files never pushed). Includes an installable fail-closed command guard. |
| [`agent-lifecycle`](agent-lifecycle/SKILL.md) | Meta - pipeline | Building, shipping or productionizing a whole app end to end through approval-gated stages: Plan → Code → Test → Deployment → Documentation → Final production gate → Handover → Cleanup. Also for resuming a project already under the pipeline. |
| [`system-design`](system-design/SKILL.md) | Design - first step | FIRST step for any new app or major feature: discuss data flow, pick the architecture tier (1/2/3-tier, monolith vs modular vs services), set scale/consistency/failure expectations, and get the **user's** selection of language, framework, database and hosting. Research official sources before deciding. |
| [`backend-design`](backend-design/SKILL.md) | Design - server | Language-independent backend design: domain model, SQL/NoSQL schema, connections/pooling/transactions, API contracts, authn/authz matrix, security baseline. Every module's reason to exist is recorded. |
| [`frontend-development`](frontend-development/SKILL.md) | Craft - UI | Implementing, reviewing or auditing any user-facing web UI: structure, design tokens, states, WCAG 2.2 AA accessibility, Core Web Vitals, forms, data fetching, frontend security. Framework-agnostic; colors, fonts and icons are **asked from the user** before building. |
| [`browser-automation`](browser-automation/SKILL.md) | Tooling - browser | E2E/UI testing (Playwright default), Chrome scripting (Puppeteer/CDP), scraping and extraction, screenshots/PDFs, network mocking, CI browser tests. Proves a UI actually works. |
| [`debugging`](debugging/SKILL.md) | Meta - diagnosis | Any bug, failure, crash, regression or flake: reproduce → minimize → hypothesize → isolate → fix the cause → prove with a regression test. |
| [`code-review`](code-review/SKILL.md) | Meta - review | Reviewing a PR/diff/branch before merge or ship; independent review at lifecycle gates (Stage 3/6); safe behavior-preserving refactoring. |

The meta skills are designed to work together: `agent-lifecycle` gates the overall build, `code-review` provides the independent review pass, `debugging` handles defect diagnosis inside Stage 3 (or standalone), `frontend-development` and `browser-automation` carry the craft and verification rules.

## How to use

1. **Copy the skill folders** you want into your agent's skills directory (see Install) - each folder is standalone, take one or all.
2. **Run the guard installer** once per project: `bash <skills>/dev/scripts/install-guardrails.sh` (gitignores `.dev/`, installs the fail-closed command guard).
3. **Start with `/dev`** for anything project-shaped, or ask any skill directly ("review this diff", "design the backend only") - every skill works standalone and routes back through `/dev` only when you want the full pipeline.

## Install

Copy the skill folders you want into your agent's skills directory - each folder is standalone, so take one or all:

```bash
# example: Claude Code project-level skills (command stays /dev)
mkdir -p .claude/skills
cp -r dev agent-lifecycle system-design backend-design frontend-development browser-automation debugging code-review .claude/skills/

# example: personal skills
mkdir -p ~/.claude/skills
cp -r dev agent-lifecycle system-design backend-design frontend-development browser-automation debugging code-review ~/.claude/skills/

# then, inside the project you will build (scratch or existing):
bash .claude/skills/dev/scripts/install-guardrails.sh   # gitignore local files + install the fail-closed guard
```

For other agents, copy into whatever directory that agent loads skills from (see its skills documentation). Requirements:

- `agent-lifecycle` needs `python3` (standard library only - no pip installs).
- The other skills are pure guidance; the agent uses whatever tools the environment already has.

## The full development loop

**Start with `/dev`.** It runs planning mode (scratch project, or **map the entire existing project first** and plan only your slice), gets the three user-check documents approved, then walks this loop under guardrails, a scope lock (only what you're developing; linked files are asked about, never guessed), and conformance gates; at the finish it clears unnecessary files and writes docs only with your consent. `agent-lifecycle` can gate the same work with its 8-stage evidence pipeline:

1. **`/dev` planning** - the entire application planned first, user decisions with choices, scope summary shown ("this much planned"), three docs checked by the user.
2. **`system-design`** - discuss data flow first, choose the architecture tier, set scale/consistency expectations; the **user selects** the language, framework, database and hosting (researched against official sources first).
3. **`backend-design`** - domain model, SQL/NoSQL schema, connections and transactions, API contracts, authn/authz, security baseline - in the user's chosen language, never assumed.
4. **`frontend-development`** - **the user provides** colors, fonts and icons (or picks from proposed options); then structure, states, WCAG 2.2 AA accessibility, responsiveness and Core Web Vitals performance.
5. **`browser-automation`** - prove the UI works in a real browser; E2E evidence.
6. **`debugging`** and **`code-review`** - defect triage and independent review at the gates.

No placeholders, no speculative features, no future prediction anywhere in the loop: build only what the approved plan needs, as a modular structure where every module has a recorded reason. Every built item is matched against the user's plan docs before the next one starts.

**Every skill also works standalone** - ask for just one ("debug this error", "design frontend only", "design backend only", "review my diff") and it runs directly, with `/dev` optional as the router. Two rules apply everywhere, pipeline or standalone (defined once in [`_shared/protocol.md`](_shared/protocol.md)):

- **Preview before change** - no file is touched without first showing exactly what will change and getting your consent (proceed / adjust / cancel).
- **Records after every module** - `.dev/worklog.md` appended, `.dev/progress.md` updated: what is developed, what is left, what changed.

## Shared files (versioned)

| Path | Holds |
|---|---|
| [`_shared/protocol.md`](_shared/protocol.md) | Cross-skill rules: footer pointer, when to ask questions, artifact paths, response style, preview rule, records |
| [`tests/`](tests/) | `test_guard.py` (78 guard cases), `test_lifecycle.py` (T1-T6 + migration), `test_links.py` (L1) |
| [`evals/`](evals/) | `triggers.json` - 80 routing cases (8 skills x 5 triggers + 5 near-misses); `run_triggers.py` |
| [`examples/`](examples/) | Three realistic transcripts: lightweight fix, existing-project slice, lifecycle gate |
| [`scripts/verify.sh`](scripts/verify.sh) | Runs every automated check below |

## Local files (temporary, local, never pushed)

Local-only state keeps the user informed and the context small. Everything under `.dev/` is gitignored by `bash dev/scripts/install-guardrails.sh` (or by the repo's own `.gitignore`):

```gitignore
# /dev local-only files (never push)
.dev/
```

| File | Holds |
|---|---|
| `.dev/plan.md` | The approved plan: scope summary, milestones, stack, coding style, decisions with reasons |
| `.dev/progress.md` | Development progress: folder/file **memory map**, status per plan item, gist of every file, gates passed, next step |
| `.dev/user/` | The three documents the user checks once before development: tree+wireframes, spec, user input vs agent suggestions |
| `.dev/worklog.md` | Chronological journal: what was done and why (appends only) |
| `.dev/lifecycle/<skill>/` | Lifecycle state + hash-chained events (default artifact root) |
| `.dev/reports/` | Dated reports; never overwritten |

These files are the user's view of the work - open them at any time. They are never committed, never `git add -f`'d, never pushed; the guard script mechanically denies force-adding them. If one was ever committed, remove it with `git rm --cached <file>`. They are disposable: nothing that matters exists only there (approved blueprints and evidence live in the `agent-lifecycle` artifact root or the project's normal docs).

## agent-lifecycle quick reference

State lives in `<artifact-root>/state.json` (default `.dev/lifecycle/agent-lifecycle/`; override with `--root` or `AGENT_LIFECYCLE_ROOT`) and is only changed through the gate script, which refuses illegal transitions:

```bash
S=.claude/skills/agent-lifecycle/scripts/lifecycle_state.py   # adjust to your install path

python3 $S init     --project "<name>"              # Stage 1 -> READY_TO_START (--root optional)
python3 $S status                                     # shows stage gates + attestation mode
python3 $S start   1 --attest "start stage 1"        # exact phrase; TTY prompt also accepted
python3 $S submit  1 --evidence <file>               # evidence >= 50 bytes, sha256 recorded
python3 $S approve 1 --attest "Approve Stage 1 and start Stage 2"
python3 $S reject  2 --reason "<why>"                # --reason required
python3 $S invalidate 1 --reason "<change>"           # --reason required
python3 $S verify                                    # hash chain + state digest
python3 $S migrate                                   # rebuild events for pre-2.1 state files
```

Gate flow: `LOCKED → READY_TO_START → IN_PROGRESS → AWAITING_USER_APPROVAL → APPROVED` (or `REJECTED` → revise → restart; `INVALIDATED` when an upstream change invalidates it). Approving never starts the next stage - the user must say to start it. In a non-TTY shell, `start`/`approve` require `--attest`; a bare `--text "ok"` is never enough. **`--attest` records an attestation, not human verification** - `status` says so explicitly. Pre-2.1 state files read `LEGACY, UNVERIFIED` until `migrate` runs.

## Conventions used across these skills

- **Evidence, not claims:** OBSERVED / VERIFIED / INFERRED / UNKNOWN / BLOCKED / NOT EXECUTED. Never report an unrun command as run.
- **Severity:** P0 (security, data loss, core down) → P1 (core feature/API/DB) → P2 (secondary, significant UX/perf) → P3 (cosmetic).
- **Progressive disclosure:** `SKILL.md` holds the rules; `references/` holds the detail - load only what the current job needs.
- **No guessed facts:** versions, ports, limits, prices and APIs are checked against current official docs before use.

## Limits

- The command guard is a **backstop, not a sandbox**: it only sees commands run through the hooked tools, patterns can be incomplete, and a determined bypass is possible. Security still depends on review and the user.
- `--attest` approvals in non-TTY shells are **attestations, not human verification**; interactive TTY approval is the human path, and even it is only as good as the phrase check.
- No claim of "no LLM bypass" is made unless `tests/test_lifecycle.py`'s TTY checks pass in an interactive session (currently: non-TTY paths automated, TTY path documented, not machine-tested here).
- Legacy lifecycle state is **unverified** until `migrate` runs; the script never silently rewrites old records.
- Evals report precision/recall only from a human `labels.csv`; the automated pass validates structure, never routing quality.
- Language, framework, and database selection always belong to the user; skills never pick the stack.

## How to verify this repo

```bash
bash scripts/verify.sh
```

Runs (all automated): frontmatter/name/description checks (P1), shared footers (C4), zero pasted preview blocks (D1), stale-path scan (U3), link resolution (L1), 78 guard cases (G1-G3), lifecycle T1-T6 + migration + tamper tests (T), evals structure (80 cases), hygiene (H1), and README sections (C7/C11).

**Manual (never auto-scored):** routing precision/recall - fill `evals/labels.csv` (`id,predicted_skill`) after reading the skill descriptions; `run_triggers.py` then scores against the target ≥ 0.9 and prints per-skill precision/recall. Until then it prints `MANUAL PASS REQUIRED`.

Example transcripts for eyeballing behavior: [`examples/`](examples/).
