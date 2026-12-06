#!/usr/bin/env python3
"""C1 / section-8 T-tests for agent-lifecycle/scripts/lifecycle_state.py.

T1 approve --text "ok" denied · T2 no TTY + no --attest denied · T3 attest with
exact phrase accepted and labelled · T4 tampered evidence denied · T5 hand-edited
state fails verify · T6 illegal stage start denied · legacy verify/migrate ·
hash-chain tamper detected. Run: python3 tests/test_lifecycle.py
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S = ROOT / "agent-lifecycle" / "scripts" / "lifecycle_state.py"
EVIDENCE = "Evidence line one with enough characters to exceed fifty bytes total.\n"


def run(script_args, cwd, env=None):
    p = subprocess.run([sys.executable, str(S)] + script_args,
                       cwd=cwd, capture_output=True, text=True, env=env)
    return p.returncode, p.stdout + p.stderr


def ev(path):
    path.write_text(EVIDENCE, encoding="utf-8")


def main():
    fails = []

    def chk(label, want_rc, args, cwd):
        rc, out = run(args, cwd)
        if rc != want_rc:
            fails.append(f"{label}: want rc={want_rc} got {rc} :: {out[:200]}")
        return rc, out

    # T1 + T2 + T3 on one root
    with tempfile.TemporaryDirectory() as t:
        ev(Path(t) / "e.md")
        chk("init", 0, ["init", "--root", t, "--project", "t1"], t)
        chk("start", 0, ["start", "1", "--root", t, "--attest", "start stage 1"], t)
        chk("submit", 0, ["submit", "1", "--root", t, "--evidence", f"{t}/e.md"], t)
        chk("T1 text-only", 1, ["approve", "1", "--root", t, "--text", "ok"], t)
        chk("T2 no attest", 1, ["approve", "1", "--root", t], t)
        rc, out = chk("T3 attest", 0,
                      ["approve", "1", "--root", t, "--attest", "Approve Stage 1"], t)
        st_rc, st_out = run(["status", "--root", t], t)
        if "attested, not human-verified" not in st_out:
            fails.append("T3: status missing 'attested, not human-verified' label")
        # T4 evidence tampered
        chk("start2", 0, ["start", "2", "--root", t, "--attest", "start stage 2"], t)
        chk("submit2", 0, ["submit", "2", "--root", t, "--evidence", f"{t}/e.md"], t)
        with open(f"{t}/e.md", "a", encoding="utf-8") as f:
            f.write("TAMPERED extra line appended after submit.\n")
        chk("T4 tampered evidence", 1,
            ["approve", "2", "--root", t, "--attest", "Approve Stage 2"], t)

    # T5 hand-edited state fails verify
    with tempfile.TemporaryDirectory() as t:
        ev(Path(t) / "e.md")
        chk("init", 0, ["init", "--root", t, "--project", "t5"], t)
        chk("start", 0, ["start", "1", "--root", t, "--attest", "start stage 1"], t)
        chk("submit", 0, ["submit", "1", "--root", t, "--evidence", f"{t}/e.md"], t)
        p = Path(t) / "state.json"
        st = json.loads(p.read_text())
        st["stages"]["1"]["gate"] = "APPROVED"   # hand edit, no event
        p.write_text(json.dumps(st))
        chk("T5 verify detects hand-edit", 1, ["verify", "--root", t], t)

    # T6 illegal stage start
    with tempfile.TemporaryDirectory() as t:
        chk("init", 0, ["init", "--root", t, "--project", "t6"], t)
        chk("T6 start stage 2 first", 1, ["start", "2", "--root", t], t)

    # legacy -> migrate -> chain tamper
    with tempfile.TemporaryDirectory() as t:
        ev(Path(t) / "e.md")
        chk("init", 0, ["init", "--root", t, "--project", "legacy"], t)
        chk("start", 0, ["start", "1", "--root", t, "--attest", "start stage 1"], t)
        chk("submit", 0, ["submit", "1", "--root", t, "--evidence", f"{t}/e.md"], t)
        (Path(t) / "events.jsonl").unlink()          # simulate pre-audit install
        rc, out = chk("legacy verify", 0, ["verify", "--root", t], t)
        if "LEGACY, UNVERIFIED" not in out:
            fails.append(f"legacy verify missing LEGACY label: {out[:160]}")
        chk("migrate", 0, ["migrate", "--root", t], t)
        chk("verify after migrate", 0, ["verify", "--root", t], t)

    # chain tamper on a full-history root (events use compact JSON separators)
    with tempfile.TemporaryDirectory() as t:
        ev(Path(t) / "e.md")
        chk("init", 0, ["init", "--root", t, "--project", "chain"], t)
        chk("start", 0, ["start", "1", "--root", t, "--attest", "start stage 1"], t)
        chk("submit", 0, ["submit", "1", "--root", t, "--evidence", f"{t}/e.md"], t)
        chk("approve", 0, ["approve", "1", "--root", t, "--attest", "Approve Stage 1"], t)
        log = Path(t) / "events.jsonl"
        txt = log.read_text()
        new = txt.replace('"op":"approve"', '"op":"APPROVE"').replace('"op": "approve"', '"op": "APPROVE"')
        if new == txt:
            fails.append("chain tamper test broken: no approve event found to alter")
        log.write_text(new)
        chk("chain tamper detected", 1, ["verify", "--root", t], t)

    if fails:
        print(f"FAIL: {len(fails)} lifecycle checks")
        for f in fails:
            print("  -", f)
        sys.exit(1)
    print("PASS: lifecycle T1-T6 + legacy/migrate + chain tamper")


if __name__ == "__main__":
    main()
