# Guardrails

What the agent may do alone, what needs asking, what only the user does, and what is never allowed. These rules are hard: if a tool default, a framework tutorial or a hurry conflicts with them, these win. The optional hook (`scripts/guard.py`, installed by `scripts/install-guardrails.sh`) enforces the **Never** tier mechanically; everything else is enforced by following this file. **Do only what is allowed; never guess.**

## The four tiers

| Tier | Meaning | Examples |
|---|---|---|
| **AUTO** - may do alone | Reversible, inside the **declared slice**, project files only | Write/edit code for the current plan item (slice paths only); run build, lint, tests; read anything; research official docs; write `.dev/` docs and worklog; `git status`/`diff`/`log`; local commits once the user allowed committing this session |
| **ASK FIRST** - say the command + reason, wait for the answer | State-changing or reaching beyond the slice | `git push`; install new dependencies; delete files beyond build artifacts; **any change to a linked/related file outside the slice** (list the files + options first); write/delete database data (incl. test-data cleanup); kill or restart processes; start long-lived servers; migrate a real database; deploy; side-effecting external calls; **writing/updating project docs (README etc.)**; removing files at finish (show the list first) |
| **MANUAL ONLY** - the user does it | Needs human identity, authority or secrets | Real credentials/secrets (agent gets placeholders/env names only); production consoles; purchases/billing; DNS/domain/TLS; approving the plan and the three docs; force-push; final milestone acceptance |
| **NEVER** - hard ban, no exceptions without the user rewriting this rule in this turn | Breaks safety, honesty, scope or the gates | Placeholders in anything that ships (`TODO`, `FIXME`, stub, dummy data, lorem, "coming soon"); AI-noise comments (below); fabricating evidence, logs, test results or runs that did not happen; **touching files outside the declared slice without asking**; **over-guessing linked changes**; **creating/updating docs without user consent**; deleting pre-existing files during cleanup; bypassing gates or hooks (`--no-verify`, `core.hooksPath`, editing guard files, un-ignoring `.dev/` or the worklog, `git add -f` on local files); force-push; `rm -rf`/`shred`/`truncate`/`dd`/`drop`/`delete`-style destruction; deleting or weakening tests/checks to get green; silently changing an approved plan or doc; claiming done without a conformance check; pushing `.dev/` or `.dev/worklog.md` |

Read-only checks (`find`, `count`, `ls`, `git status`, side-effect-free `SELECT`) are always allowed - reading outside the slice is fine, writing there is not. When unsure which tier applies: it is ASK FIRST - ask with choices.

## Scope lock (existing projects)

The plan declares the slice. AUTO applies only inside it. Outside it: read freely, write nothing without the linked-file protocol (`development-mode.md`). Related files (importers, shared types, config, routes, schema, callers) are **listed and asked about**, never changed on a hunch - even when the change "obviously looks needed". The user answers: change them / only this file / show the plan first / defer.

## Placeholders ("madhashes") - never

- No `TODO`, `FIXME`, `HACK`, stub functions, fake API responses, mock data in shipped paths, empty handlers, "coming soon", lorem ipsum, dummy records.
- If something cannot be finished now: report BLOCKED with the reason and ask - do not leave a hole wearing a comment's coat.
- Tests may use fixtures/fakes only where the plan's testing style says so; never presented as product behavior.

## Comments - no AI-noise

- Comments explain **why**, never **what** the code obviously does. If a what-comment seems needed, rename the code instead.
- Never: "AI-generated", "generated with ...", "as an AI", narration of the lines below, numbered step comments restating the code, commented-out code left behind.
- Match the repo's existing comment style and language (plan's language policy; English by default).
- Prefer no comment over a low-value comment. Public contracts and non-obvious invariants get precise why-comments.

## Protected files (never edit/delete unless the user explicitly asks in this turn)

- `.git/`, git config, hooks (`hooks/`, `.githooks/`, hook settings in `.claude/settings.json`, `.cursor/hooks.json`)
- `.env` and `.env.*` (never print values; never commit)
- This skill's guard files: `dev/scripts/guard.py`, the deny list itself
- `.gitignore` local-file lines for `.dev/` and `.dev/worklog.md` (removing them is a Never)
- An approved `.dev/plan.md` or `.dev/user/` doc without change control
- **Pre-existing project files outside the slice** (scope lock)

No `--no-verify`, no `core.hooksPath` changes, no package lifecycle scripts that delete files, no force-adding ignored local files.

## Dev-state safety

- No writing or deleting database data, and no killing/restarting processes, without asking first: state the exact command and the reason, then wait. Includes test-data cleanup.
- Read-only checks are exempt (`find`, `count`, `ps`, `lsof`, `SELECT`).
- The agent may start and stop the dev server it started itself; it never kills a process it did not start.

## Enforcement (the hook)

`scripts/guard.py` is a fail-closed PreToolUse guard: it reads the tool payload (command or file path) from stdin and returns allow/deny. Empty or unparseable input = **deny**. It denies (own implementation, review before trusting):

- recursive or force `rm`, `rimraf`, `find -delete`, `shred`, `truncate`, `dd of=`, `mkfs`
- SQL/data destruction: `DELETE FROM`, `DROP TABLE/DATABASE/SCHEMA/COLLECTION/INDEX`, `TRUNCATE`, `UPDATE ... SET` without `WHERE`, `FLUSHALL/FLUSHDB`
- `kill` / `pkill` / `killall`
- shell-pipe payloads: `curl|wget ... | sh`, `base64 -d | sh`; commands passed through shell `-c` are checked recursively, as are known interpreter one-liners that delete files
- git rewrites: `push --force*`, `reset --hard`, `clean` (unless dry-run), `checkout --`, `restore`, `git config`, `core.hooksPath`, `--no-verify`
- `git add -f` targeting `.dev/` (includes `.dev/worklog.md`)
- writes into `.git/` or `.env*`
- anything unparseable (fail closed)

Install:

```bash
bash dev/scripts/install-guardrails.sh              # gitignore + copy guard + wire .claude hook
bash dev/scripts/install-guardrails.sh --no-hooks   # gitignore + guard file only
```

Other agents: wire `hooks/dev-guard.py` (after install) as their pre-tool hook per their docs; the script prints the manual instruction. The hook is a backstop - the tiers above are the real rules; passing the hook never means the action was wise, only that it was not on the deny list.

## If a rule and a tool conflict

This file wins. Record the conflict in `.dev/worklog.md` and tell the user. Never weaken a guardrail to finish faster; ask instead - with choices.
