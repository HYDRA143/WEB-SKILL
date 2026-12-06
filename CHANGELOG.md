# Changelog

## 2.1.0 — 2026-12-06

Incremental audit implementation on top of 2.0.x. No skill was removed.

### Migrating from 1.x / 2.0.x

- **Folder rename:** the skill folder `dev-skill` is now `dev`. The command stays
  `/dev`. Update path references only (`cp -r dev ...`, `dev/scripts/...`).
- **Worklog path:** `.agent-worklog.md` (project root) → `.dev/worklog.md`.
  Move the old file's contents once; `.dev/` is gitignored with one line.
- **Lifecycle artifact root:** default is now `.dev/lifecycle/agent-lifecycle/`
  (override: `--root <path>` or `AGENT_LIFECYCLE_ROOT`). Existing IDE-specific
  roots keep working — pass `--root`; nothing is rewritten silently.
- **Guard hook matcher:** now `Bash|Write|Edit|MultiEdit|NotebookEdit|Delete`.
- **Lifecycle approvals are stricter:** `start`/`approve` need an exact-phrase
  `--attest` outside a TTY; evidence is hashed at submit and re-checked at
  approve. Legacy state files read `LEGACY, UNVERIFIED` until `migrate`.

### Changed

- C1 lifecycle attestations, hash-chained events, `verify`/`migrate`.
- C2 guard: shlex tokenization, new denies, false positives removed, deny reason
  on stderr, `tests/test_guard.py`.
- C3–C7 `_shared/protocol.md` (questions, artifacts, response style, preview),
  ≤70-word descriptions with Use/Do-not-use, shared footers, README.
- C8–C11 `.gitignore`, `scripts/verify.sh`, `tests/`, `evals/`, `examples/`,
  `VERSION`, limits documented.
- **License:** none — user decision (2026-12-06): all rights reserved, no
  LICENSE file ships.
