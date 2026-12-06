#!/usr/bin/env python3
"""Gate enforcement for the agent-lifecycle skill.

Keeps <root>/state.json and refuses illegal stage transitions.
Commands: init, status, start, submit, approve, reject, invalidate.
Standard library only.
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

STAGES = {
    1: "Plan", 2: "Code", 3: "Test", 4: "Deployment",
    5: "Documentation", 6: "Final production gate", 7: "Handover", 8: "Cleanup",
}
ACTIVE = ("IN_PROGRESS", "AWAITING_USER_APPROVAL")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def state_path(root):
    return Path(root) / "state.json"


def load(root):
    p = state_path(root)
    if not p.exists():
        die(f"No state at {p}. Run init first (only after the user says to start Stage 1).")
    return json.loads(p.read_text())


def save(root, st):
    st["updated"] = now()
    state_path(root).write_text(json.dumps(st, indent=2))


def die(msg):
    print(f"REFUSED: {msg}", file=sys.stderr)
    sys.exit(1)


def log(st, n, event, note=""):
    st["stages"][str(n)]["history"].append({"at": now(), "event": event, "note": note})


def gate(st, n):
    return st["stages"][str(n)]["gate"]


def cmd_init(a):
    p = state_path(a.root)
    if p.exists():
        die(f"State already exists at {p}. Use status to resume.")
    Path(a.root).mkdir(parents=True, exist_ok=True)
    st = {
        "project": a.project, "artifact_root": str(a.root),
        "created": now(), "updated": now(), "approvals": [],
        "stages": {str(n): {"name": name, "gate": "LOCKED", "approved_at": None,
                            "evidence": None, "history": []}
                   for n, name in STAGES.items()},
    }
    st["stages"]["1"]["gate"] = "READY_TO_START"
    log(st, 1, "READY_TO_START", "initialized")
    save(a.root, st)
    print(f"Initialized. Stage 1 (Plan) is READY_TO_START. Waiting for explicit 'Start Stage 1'.")


def cmd_status(a):
    st = load(a.root)
    print(f"Project: {st['project']}  (updated {st['updated']})")
    for n in range(1, 9):
        s = st["stages"][str(n)]
        print(f"  Stage {n} {s['name']:<24} {s['gate']}")
    cur = next((n for n in range(1, 9) if gate(st, n) in ACTIVE), None)
    if cur:
        print(f"Current stage: {cur} ({gate(st, cur)})")
    else:
        nxt = next((n for n in range(1, 9) if gate(st, n) == "READY_TO_START"), None)
        print(f"Next: Stage {nxt} is READY_TO_START, needs an explicit start." if nxt
              else "No stage is active or ready (all approved, or blocked by rejection/invalidation).")


def cmd_start(a):
    st = load(a.root)
    n = a.stage
    for m in range(1, 9):
        if m != n and gate(st, m) in ACTIVE:
            die(f"Stage {m} is {gate(st, m)}. Only one stage may be active.")
    g = gate(st, n)
    if g == "REJECTED":
        st["stages"][str(n)]["gate"] = "IN_PROGRESS"
        log(st, n, "IN_PROGRESS", "restarted after rejection")
    elif g == "READY_TO_START":
        st["stages"][str(n)]["gate"] = "IN_PROGRESS"
        log(st, n, "IN_PROGRESS", "user started")
    else:
        die(f"Stage {n} is {g}; it must be READY_TO_START (previous stage approved).")
    save(a.root, st)
    print(f"Stage {n} ({STAGES[n]}) is IN_PROGRESS.")


def cmd_submit(a):
    st = load(a.root)
    n = a.stage
    if gate(st, n) != "IN_PROGRESS":
        die(f"Stage {n} is {gate(st, n)}; must be IN_PROGRESS to submit.")
    ev = Path(a.evidence)
    if not ev.exists() or ev.stat().st_size < 50:
        die(f"Evidence file {ev} missing or empty. Completion needs evidence, not a claim.")
    st["stages"][str(n)]["gate"] = "AWAITING_USER_APPROVAL"
    st["stages"][str(n)]["evidence"] = str(ev)
    log(st, n, "AWAITING_USER_APPROVAL", str(ev))
    save(a.root, st)
    nxt = f"Approve Stage {n}" + (f" / Start Stage {n+1}" if n < 8 else "")
    print(f"Stage {n} awaiting user approval. User should say: {nxt}. Later stages stay locked.")


def cmd_approve(a):
    st = load(a.root)
    n = a.stage
    if gate(st, n) != "AWAITING_USER_APPROVAL":
        die(f"Stage {n} is {gate(st, n)}; must be AWAITING_USER_APPROVAL.")
    st["stages"][str(n)]["gate"] = "APPROVED"
    st["stages"][str(n)]["approved_at"] = now()
    st["approvals"].append({"stage": n, "at": now(), "text": a.text or f"Approve Stage {n}"})
    log(st, n, "APPROVED", a.text or "")
    if n < 8 and gate(st, n + 1) in ("LOCKED", "INVALIDATED"):
        st["stages"][str(n + 1)]["gate"] = "READY_TO_START"
        log(st, n + 1, "READY_TO_START", f"Stage {n} approved")
        print(f"Stage {n} APPROVED. Stage {n+1} is READY_TO_START but NOT started; wait for 'Start Stage {n+1}'.")
    else:
        print(f"Stage {n} APPROVED.")
    save(a.root, st)


def cmd_reject(a):
    st = load(a.root)
    n = a.stage
    if gate(st, n) != "AWAITING_USER_APPROVAL":
        die(f"Stage {n} is {gate(st, n)}; only a stage awaiting approval can be rejected.")
    st["stages"][str(n)]["gate"] = "REJECTED"
    log(st, n, "REJECTED", a.reason)
    save(a.root, st)
    print(f"Stage {n} REJECTED: {a.reason}. Revise, then start it again.")


def cmd_invalidate(a):
    st = load(a.root)
    n = a.stage
    hit = []
    for m in range(n, 9):
        if gate(st, m) not in ("LOCKED",):
            st["stages"][str(m)]["gate"] = "INVALIDATED"
            st["stages"][str(m)]["approved_at"] = None
            log(st, m, "INVALIDATED", a.reason)
            hit.append(m)
    # the earliest affected stage can be redone; later ones stay invalidated until it is approved
    if n in hit:
        st["stages"][str(n)]["gate"] = "READY_TO_START"
        log(st, n, "READY_TO_START", "redo after invalidation")
    save(a.root, st)
    print(f"Invalidated stages {hit}. Stage {n} must be re-run and re-approved first.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["init", "status", "start", "submit", "approve", "reject", "invalidate"])
    ap.add_argument("stage", nargs="?", type=int)
    ap.add_argument("--root", required=True)
    ap.add_argument("--project", default="unnamed")
    ap.add_argument("--evidence")
    ap.add_argument("--reason", default="")
    ap.add_argument("--text", default="")
    a = ap.parse_args()
    if a.command not in ("init", "status") and a.stage not in STAGES:
        die("stage must be 1-8")
    if a.command == "submit" and not a.evidence:
        die("--evidence <file> is required")
    {"init": cmd_init, "status": cmd_status, "start": cmd_start, "submit": cmd_submit,
     "approve": cmd_approve, "reject": cmd_reject, "invalidate": cmd_invalidate}[a.command](a)


if __name__ == "__main__":
    main()
