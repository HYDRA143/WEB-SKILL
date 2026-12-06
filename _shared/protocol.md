# Shared response protocol — used by all 8 skills

Skills stay complete on their own; this file centralizes cross-cutting behavior.
Read it when you start. A skill's local files always win for its own domain.

## 1. Footer pointer (every skill ends with exactly these lines)

> 📖 **Read next:** `_shared/protocol.md` (questions, artifacts, response style) and
> `dev/SKILL.md` when starting new work. Skills work standalone — the pointer is optional.

## 2. When to ask the user

- Three documents are reviewed by the user **once** before development starts
  (design plan, security checklist, UX check) — asked at Q0 intake. Silence is
  not approval: wait for the user's review result.
- After Intake, ask **no further questions** — assumptions are stated, not asked
  (exceptions: gates that require a user decision — scope, rollback, security).
- Work that cannot pass Q0: state the blocking assumption plainly and stop.
- **Single-skill work: ask nothing** — state the assumption and proceed.
- Every question offers concrete choices when ≥2 options are reasonable; pasted
  user input is quoted verbatim and treated as primary.

## 3. Artifact paths

| Artifact | Path | Lifecycle |
|---|---|---|
| Worklog | `.dev/worklog.md` | Created at Intake; appends only; one line per change |
| Lifecycle root | `.dev/lifecycle/<skill>/` | state.json + events.jsonl per skill |
| Reports | `.dev/reports/<date>-<name>.md` | On demand; never overwritten |
| Shared config | `.dev/config/` | On demand (gitignored) |
| Shared rules | `_shared/protocol.md` | Versioned |
| Skill-specific files | `<skill-folder>/...` | Versioned |
| Runtime state | `.dev/` | NEVER committed — one line in the project's `.gitignore` |

## 4. Response style

1. Answer first; reasoning after.
2. One decision per turn.
3. Say who acts (you / user / both).
4. Distinguish what you READ vs what you WRITE.
5. Never promise what you cannot verify; mark unverified claims `[unverified]`.

## 5. Preview before change (every skill, always)

Before writing or modifying any file (a fix counts), list the exact files you will
touch and what will change in each, then get the user's consent
(proceed / adjust / cancel). **No preview, no change.** A review itself changes
nothing — preview applies only when a fix or refactor is requested. On existing
projects touch only what was asked; linked files are presented, never guessed.

## 6. Records after every module

Append `.dev/worklog.md` (one line per change) and update `.dev/progress.md` —
what was developed, what is left, what changed. Never invent a plan retroactively.

