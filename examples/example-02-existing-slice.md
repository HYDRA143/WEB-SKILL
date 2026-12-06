# Example 2 — /dev on an existing project (slice, scope lock)

**Request (user):** "Continue the project — add CSV export to the reports page."

**Agent route:** Routing to: full pipeline, slice (existing project).

1. **Map first (read-only):** `git ls-files` + folder walk → memory map written to
   `.dev/progress.md` (real tree, not assumptions).
2. **Q0:** "New (scratch) project or existing project?" → *Existing (repo at ./acme)*.
   Three documents requested **once**; user reviews and approves (silence ≠ approval).
3. **Scope lock:** slice = `reports/` export module only. Linked files identified:
   `api/reports.ts` (route registration), `db/queries.ts` (shared query used elsewhere)
   → **asked, never guessed**: user picks "extend the existing query, add no new table".
4. **Preview before change:** exact file list + per-file change → user: **proceed**.
5. **Act:** implement only the slice files; guard live (`git restore --staged` allowed,
   `sed -i … .env` denied with a reason).
6. **Verify:** tests + typecheck green (VERIFIED); conformance check against the plan item.
7. **Records:** `.dev/worklog.md` append; progress updated — developed: export endpoint +
   button; left: pagination (out of slice, reported).
8. **Finish:** unnecessary-file sweep proposed first (user confirms deletions), docs
   updated **only with user consent**.
