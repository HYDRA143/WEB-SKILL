# Example 3 — lifecycle gate with attestation (agent-lifecycle)

**Request (user):** "Start a lifecycle for the payments service."

**Agent:** artifact root default `.dev/lifecycle/agent-lifecycle/` (no IDE root present);
state created only after the user says to start Stage 1.

```bash
python3 scripts/lifecycle_state.py init --project payments
python3 scripts/lifecycle_state.py start 1 --attest "start stage 1"
python3 scripts/lifecycle_state.py submit 1 --evidence .dev/reports/plan-review.md
python3 scripts/lifecycle_state.py approve 1 --attest "Approve Stage 1 and start Stage 2"
python3 scripts/lifecycle_state.py verify
```

**What is enforced (VERIFIED by tests/test_lifecycle.py):**

- `approve 1 --text "ok"` → **exit 1** (a bare phrase is not an approval).
- `approve` in a non-TTY shell without `--attest` → **exit 1**.
- Evidence is sha256-hashed at submit; if the file changes before approval → refuse.
- `events.jsonl` is a hash chain; hand-edits make `verify` exit 1.
- Legacy state (no event log) reads `LEGACY, UNVERIFIED` until `migrate` runs.

**Honesty note:** `--attest` records an *attestation*, not human verification —
`status` prints `APPROVED (attested, not human-verified)` for exactly that reason.
Stage 2 does not start until the user says to start it.
