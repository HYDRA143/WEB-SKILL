#!/usr/bin/env python3
"""Gate enforcement for the agent-lifecycle skill.

Keeps <root>/state.json and refuses illegal stage transitions.
Commands: init, status, start, submit, approve, reject, invalidate, verify, migrate.

Approval requires human presence:
  - interactive mode (stdin is a TTY): the user types the approval phrase;
  - attested mode (no TTY): only with --attest "<the user's own words>",
    recorded as verified=false, mode=attested (NOT human-verified).
approve also refuses if the evidence file changed since submit.

Every mutation appends to <root>/events.jsonl, a hash-chained event log
(prev_hash + sha256). `verify` recomputes the chain and compares the current
state digest to the last event, so hand-edits of state.json are detected.
A missing chain (legacy state) is reported as LEGACY, UNVERIFIED (exit 0);
`migrate` starts the chain.

Standard library only.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

STAGES = {
    1: "Plan", 2: "Code", 3: "Test", 4: "Deployment",
    5: "Documentation", 6: "Final production gate", 7: "Handover", 8: "Cleanup",
}
ACTIVE = ("IN_PROGRESS", "AWAITING_USER_APPROVAL")
GATES = ("LOCKED", "READY_TO_START", "IN_PROGRESS", "AWAITING_USER_APPROVAL",
         "APPROVED", "REJECTED", "INVALIDATED")
ZERO = "0" * 64


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def state_path(root):
    return Path(root).expanduser() / "state.json"


def events_path(root):
    return Path(root).expanduser() / "events.jsonl"


def die(msg):
    print(f"REFUSED: {msg}", file=sys.stderr)
    sys.exit(1)


def load(root):
    p = state_path(root)
    if not p.exists():
        die(f"No state at {p}. Run init first (only after the user says to start Stage 1).")
    try:
        st = json.loads(p.read_text())
    except (json.JSONDecodeError, OSError) as e:
        die(f"state.json at {p} is unreadable ({e}). Restore it or re-init in a fresh root; do not hand-edit it.")
    stages = st.get("stages")
    if not isinstance(stages, dict):
        die(f"state.json at {p} has no stages map; refusing to operate on a corrupt file.")
    for n in STAGES:
        s = stages.get(str(n))
        if not isinstance(s, dict) or s.get("gate") not in GATES:
            die(f"state.json at {p} has a corrupt entry for stage {n}; refusing to operate on it.")
    return st


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def state_digest(st):
    return hashlib.sha256(canonical(st).encode("utf-8")).hexdigest()


def read_events(root):
    p = events_path(root)
    if not p.exists():
        return None
    events = []
    for line in p.read_text().splitlines():
        if line.strip():
            events.append(json.loads(line))
    return events


def append_event(root, st, op, extra=None):
    events = read_events(root) or []
    prev = events[-1]["hash"] if events else ZERO
    core = {"at": now(), "op": op, "prev_hash": prev, "digest": state_digest(st)}
    if extra:
        core.update(extra)
    core["hash"] = hashlib.sha256((prev + canonical(core)).encode("utf-8")).hexdigest()
    with open(events_path(root), "a", encoding="utf-8") as f:
        f.write(canonical(core) + "\n")


def save(root, st, op, extra=None):
    st["updated"] = now()
    p = state_path(root)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(st, indent=2))
    os.replace(tmp, p)
    append_event(root, st, op, extra)


def log(st, n, event, note=""):
    st["stages"][str(n)]["history"].append({"at": now(), "event": event, "note": note})


def gate(st, n):
    return st["stages"][str(n)]["gate"]


def normalize(text):
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def required_phrases(n):
    phrases = {f"approve stage {n}"}
    if n < 8:
        phrases.add(f"approve stage {n} and start stage {n + 1}")
    return phrases


def presence(a, n, verb, phrase, require_phrase):
    """Interactive: user types phrase. Attested: --attest, recorded unverified."""
    if sys.stdin.isatty():
        typed = input(f'Type "{phrase}" to {verb}: ')
        if require_phrase and normalize(typed) != phrase:
            die(f'Wrong wording. Expected: "{phrase}".')
        return typed, True, "interactive"
    if not a.attest or not a.attest.strip():
        die('No TTY (non-interactive shell). Run this yourself in a terminal, '
            'or pass --attest "<the user\'s own words, verbatim>" '
            "(recorded as attested, NOT human-verified).")
    if require_phrase and normalize(a.attest) not in required_phrases(n):
        die(f'Wrong wording for --attest. Expected: "Approve Stage {n}" '
            f'(optionally "... and start Stage {n + 1}").')
    return a.attest, False, "attested"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def cmd_init(a):
    root = Path(a.root).expanduser()
    p = state_path(root)
    if p.exists():
        die(f"State already exists at {p}. Use status to resume.")
    root.mkdir(parents=True, exist_ok=True)
    st = {
        "project": a.project, "artifact_root": str(root),
        "created": now(), "updated": now(), "approvals": [],
        "stages": {str(n): {"name": name, "gate": "LOCKED", "approved_at": None,
                            "evidence": None, "evidence_sha256": None, "history": []}
                   for n, name in STAGES.items()},
    }
    st["stages"]["1"]["gate"] = "READY_TO_START"
    log(st, 1, "READY_TO_START", "initialized")
    save(root, st, "init", {"project": a.project})
    print("Initialized. Stage 1 (Plan) is READY_TO_START. Waiting for explicit 'Start Stage 1'.")


def cmd_status(a):
    st = load(a.root)
    print(f"Project: {st['project']}  (updated {st['updated']})")
    for n in range(1, 9):
        s = st["stages"][str(n)]
        shown = s["gate"]
        if s["gate"] == "APPROVED":
            recs = [x for x in st.get("approvals", []) if x.get("stage") == n]
            if recs and not recs[-1].get("verified", True):
                shown = "APPROVED (attested, not human-verified)"
        print(f"  Stage {n} {s['name']:<24} {shown}")
    cur = next((n for n in range(1, 9) if gate(st, n) in ACTIVE), None)
    if cur:
        print(f"Current stage: {cur} ({gate(st, cur)})")
        return
    nxt = next((n for n in range(1, 9) if gate(st, n) == "READY_TO_START"), None)
    if nxt:
        print(f"Next: Stage {nxt} is READY_TO_START, needs an explicit start.")
        return
    rej = next((n for n in range(1, 9) if gate(st, n) == "REJECTED"), None)
    if rej:
        print(f"Stage {rej} ({STAGES[rej]}) is REJECTED; start it again to revise.")
        return
    if all(gate(st, n) == "APPROVED" for n in range(1, 9)):
        print("All 8 stages APPROVED. Lifecycle complete.")
    else:
        print("No stage is active or ready (blocked by invalidation).")


def cmd_start(a):
    st = load(a.root)
    n = a.stage
    for m in range(1, 9):
        if m != n and gate(st, m) in ACTIVE:
            die(f"Stage {m} is {gate(st, m)}. Only one stage may be active.")
    g = gate(st, n)
    if g not in ("REJECTED", "READY_TO_START"):
        die(f"Stage {n} is {g}; it must be READY_TO_START (previous stage approved).")
    text, verified, mode = presence(a, n, "start", f"start stage {n}", require_phrase=False)
    if not verified and not text.strip():
        die("--attest must contain the user's words.")
    st["stages"][str(n)]["gate"] = "IN_PROGRESS"
    log(st, n, "IN_PROGRESS", "restarted after rejection" if g == "REJECTED" else "user started")
    save(a.root, st, "start", {"stage": n, "text": text, "verified": verified, "mode": mode})
    suffix = "" if verified else " (attested: NOT human-verified)"
    print(f"Stage {n} ({STAGES[n]}) is IN_PROGRESS{suffix}.")


def cmd_submit(a):
    st = load(a.root)
    n = a.stage
    if gate(st, n) != "IN_PROGRESS":
        die(f"Stage {n} is {gate(st, n)}; must be IN_PROGRESS to submit.")
    ev = Path(a.evidence).expanduser().resolve()
    if not ev.is_file() or ev.stat().st_size < 50:
        die(f"Evidence file {ev} missing or under 50 bytes. Completion needs evidence, not a claim.")
    digest = sha256_file(ev)
    st["stages"][str(n)]["gate"] = "AWAITING_USER_APPROVAL"
    st["stages"][str(n)]["evidence"] = str(ev)
    st["stages"][str(n)]["evidence_sha256"] = digest
    log(st, n, "AWAITING_USER_APPROVAL", str(ev))
    save(a.root, st, "submit", {"stage": n, "evidence": str(ev), "sha256": digest})
    if n < 8:
        print(f"Stage {n} awaiting user approval. User should say: Approve Stage {n} and start Stage {n + 1}. Later stages stay locked.")
    else:
        print(f"Stage {n} awaiting user approval. User should say: Approve Stage 8.")


def cmd_approve(a):
    st = load(a.root)
    n = a.stage
    if gate(st, n) != "AWAITING_USER_APPROVAL":
        die(f"Stage {n} is {gate(st, n)}; must be AWAITING_USER_APPROVAL.")
    # evidence must exist and be unchanged since submit
    ev = st["stages"][str(n)].get("evidence")
    ev_sha = st["stages"][str(n)].get("evidence_sha256")
    if not ev or not Path(ev).is_file():
        die(f"Evidence file for Stage {n} is missing; cannot approve without evidence.")
    if not ev_sha or sha256_file(ev) != ev_sha:
        die(f"Evidence file for Stage {n} changed since submit; re-submit it first.")
    # human presence + exact wording
    text, verified, mode = presence(a, n, "approve", f"approve stage {n}", require_phrase=True)
    st["stages"][str(n)]["gate"] = "APPROVED"
    st["stages"][str(n)]["approved_at"] = now()
    st["approvals"].append({"stage": n, "at": now(), "text": text,
                            "verified": verified, "mode": mode})
    log(st, n, "APPROVED", text)
    extra = {"stage": n, "text": text, "verified": verified, "mode": mode}
    if n < 8 and gate(st, n + 1) in ("LOCKED", "INVALIDATED"):
        st["stages"][str(n + 1)]["gate"] = "READY_TO_START"
        log(st, n + 1, "READY_TO_START", f"Stage {n} approved")
        save(a.root, st, "approve", extra)
        note = "" if verified else " (attested: NOT human-verified)"
        print(f"Stage {n} APPROVED{note}. Stage {n + 1} is READY_TO_START but NOT started; wait for 'Start Stage {n + 1}'.")
    else:
        save(a.root, st, "approve", extra)
        note = "" if verified else " (attested: NOT human-verified)"
        print(f"Stage {n} APPROVED{note}.")


def cmd_reject(a):
    st = load(a.root)
    n = a.stage
    if gate(st, n) != "AWAITING_USER_APPROVAL":
        die(f"Stage {n} is {gate(st, n)}; only a stage awaiting approval can be rejected.")
    st["stages"][str(n)]["gate"] = "REJECTED"
    log(st, n, "REJECTED", a.reason)
    save(a.root, st, "reject", {"stage": n, "reason": a.reason})
    print(f"Stage {n} REJECTED: {a.reason}. Revise, then start it again.")


def cmd_invalidate(a):
    st = load(a.root)
    n = a.stage
    if gate(st, n) == "LOCKED":
        die(f"Stage {n} is LOCKED; it never unlocked, so there is nothing to invalidate.")
    hit = []
    for m in range(n, 9):
        if gate(st, m) != "LOCKED":
            st["stages"][str(m)]["gate"] = "INVALIDATED"
            st["stages"][str(m)]["approved_at"] = None
            st["stages"][str(m)]["evidence"] = None
            st["stages"][str(m)]["evidence_sha256"] = None
            log(st, m, "INVALIDATED", a.reason)
            hit.append(m)
    if n in hit:
        st["stages"][str(n)]["gate"] = "READY_TO_START"
        log(st, n, "READY_TO_START", "redo after invalidation")
    save(a.root, st, "invalidate", {"stage": n, "reason": a.reason, "hit": hit})
    print(f"Invalidated stages {hit}. Stage {n} must be re-run and re-approved first.")


def cmd_verify(a):
    st = load(a.root)
    events = read_events(a.root)
    if events is None:
        print("LEGACY, UNVERIFIED: no event log at "
              f"{events_path(a.root)}; run 'migrate' to start the hash chain.")
        return
    if not events:
        print("LEGACY, UNVERIFIED: empty event log; run 'migrate'.")
        return
    prev = ZERO
    for i, e in enumerate(events):
        if e.get("prev_hash") != prev:
            die(f"event {i}: prev_hash mismatch (log edited, reordered or truncated).")
        core = {k: v for k, v in e.items() if k != "hash"}
        expect = hashlib.sha256((prev + canonical(core)).encode("utf-8")).hexdigest()
        if e.get("hash") != expect:
            die(f"event {i}: hash mismatch (event edited).")
        prev = e["hash"]
    if state_digest(st) != events[-1].get("digest"):
        die("state.json does not match the last event digest (state.json was hand-edited).")
    print(f"OK: {len(events)} events, chain valid, state.json matches the last event.")


def cmd_migrate(a):
    st = load(a.root)
    events = read_events(a.root)
    if events:
        die(f"Event log already exists at {events_path(a.root)} with {len(events)} events.")
    append_event(a.root, st, "migrate", {"note": "chain started from legacy state"})
    print("Migrated: hash chain started. Future state changes are chained and verifiable.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["init", "status", "start", "submit", "approve",
                                        "reject", "invalidate", "verify", "migrate"])
    ap.add_argument("stage", nargs="?", type=int)
    ap.add_argument("--root", default=None,
                    help="artifact root (default: $AGENT_LIFECYCLE_ROOT or .dev/lifecycle/agent-lifecycle)")
    ap.add_argument("--project")
    ap.add_argument("--evidence")
    ap.add_argument("--reason", default="")
    ap.add_argument("--text", default="")      # accepted for compatibility; never sufficient alone
    ap.add_argument("--attest", default="")    # required in non-interactive mode for start/approve
    a = ap.parse_args()
    a.root = (a.root or os.environ.get("AGENT_LIFECYCLE_ROOT")
              or os.path.join(".dev", "lifecycle", "agent-lifecycle"))
    if a.command not in ("init", "status", "verify", "migrate") and a.stage not in STAGES:
        die("stage must be 1-8")
    if a.command == "init" and not a.project:
        die('--project "<name>" is required for init')
    if a.command == "submit" and not a.evidence:
        die("--evidence <file> is required")
    if a.command in ("reject", "invalidate") and not a.reason.strip():
        die("--reason is required for reject/invalidate; change control needs a recorded reason")
    {"init": cmd_init, "status": cmd_status, "start": cmd_start, "submit": cmd_submit,
     "approve": cmd_approve, "reject": cmd_reject, "invalidate": cmd_invalidate,
     "verify": cmd_verify, "migrate": cmd_migrate}[a.command](a)


if __name__ == "__main__":
    main()
