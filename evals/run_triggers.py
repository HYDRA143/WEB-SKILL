#!/usr/bin/env python3
"""Evals runner for WEB-SKILL (instruction.md section 8).

Two clearly separated passes:

1. AUTOMATED (this script, always runs):
   - triggers.json loads and matches the skill folders on disk
   - every skill has >= 10 cases, >= 5 triggers, >= 5 near-misses
   - ids unique, kinds valid

2. MANUAL (needs evals/labels.csv - id,predicted_skill one row per case):
   - a human reads each request + the skill descriptions and records the
     skill they would route to (or "none")
   - this script then computes per-skill precision/recall against the
     trigger/near-miss ground truth (a near-miss predicted as its listed
     skill is a false positive) and applies the target >= 0.9

Without labels.csv the script prints the manual sheet and reports
MANUAL PASS REQUIRED - it never invents a routing score.

Exit code: 0 = automated pass (manual still pending unless labels pass),
1 = automated failure, or labels present but target missed.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVALS = Path(__file__).resolve().parent
TARGET = 0.9


def skill_folders():
    return sorted(p.name for p in ROOT.iterdir()
                  if p.is_dir() and (p / "SKILL.md").exists())


def structural(data, folders):
    errors = []
    skills = data.get("skills", {})
    for s in skills:
        if s not in folders:
            errors.append(f"unknown skill folder: {s}")
    for s in folders:
        if s not in skills:
            errors.append(f"missing evals for skill: {s}")
            continue
        t = skills[s].get("triggers", [])
        n = skills[s].get("near_misses", [])
        if len(t) + len(n) < 10:
            errors.append(f"{s}: {len(t)+len(n)} cases < 10")
        if len(t) < 5:
            errors.append(f"{s}: {len(t)} triggers < 5")
        if len(n) < 5:
            errors.append(f"{s}: {len(n)} near-misses < 5")
    ids = [c["id"] for s in skills.values()
           for c in s.get("triggers", []) + s.get("near_misses", [])]
    if len(ids) != len(set(ids)):
        errors.append("duplicate case ids")
    return errors


def ground_truth(data):
    """id -> (skill, kind)"""
    gt = {}
    for s, v in data["skills"].items():
        for c in v.get("triggers", []):
            gt[c["id"]] = (s, "trigger")
        for c in v.get("near_misses", []):
            gt[c["id"]] = (s, "near_miss")
    return gt


def score(labels, gt):
    """per-skill precision/recall from human predictions"""
    per = {}
    for cid, (skill, kind) in gt.items():
        pred = labels.get(cid, "none")
        d = per.setdefault(skill, {"tp": 0, "fp": 0, "fn": 0})
        if kind == "trigger":
            if pred == skill:
                d["tp"] += 1
            else:
                d["fn"] += 1
        else:  # near-miss predicted as the listed skill = FP
            if pred == skill:
                d["fp"] += 1
        # predictions of other skills on this case: FP for that other skill
        if pred not in ("none", skill):
            pd = per.setdefault(pred, {"tp": 0, "fp": 0, "fn": 0})
            if not (kind == "trigger" and pred == skill):
                pd["fp"] += 1
    rows, worst = [], 1.0
    for s, d in sorted(per.items()):
        prec = d["tp"] / (d["tp"] + d["fp"]) if (d["tp"] + d["fp"]) else 1.0
        rec = d["tp"] / (d["tp"] + d["fn"]) if (d["tp"] + d["fn"]) else 1.0
        rows.append((s, prec, rec))
        worst = min(worst, prec, rec)
    return rows, worst


def main():
    path = EVALS / "triggers.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"FAIL: triggers.json unreadable: {e}")
        sys.exit(1)
    folders = skill_folders()
    errors = structural(data, folders)
    gt = ground_truth(data)
    print(f"AUTOMATED structure: {len(folders)} skills, {len(gt)} cases -> ",
          "PASS" if not errors else "FAIL")
    for e in errors:
        print("  -", e)

    labels_path = EVALS / "labels.csv"
    manual_failed = False
    if labels_path.exists():
        labels = {}
        with open(labels_path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                labels[row["id"]] = row["predicted_skill"].strip()
        rows, worst = score(labels, gt)
        print("MANUAL labels: precision/recall per skill (target >= 0.9)")
        for s, p, r in rows:
            flag = "ok" if min(p, r) >= TARGET else "LOW"
            print(f"  {s:22s} precision={p:.2f} recall={r:.2f} {flag}")
        manual_failed = worst < TARGET
        if manual_failed:
            print(f"FAIL: worst score {worst:.2f} < {TARGET}")
    else:
        print("MANUAL PASS REQUIRED: create evals/labels.csv "
              "(columns: id,predicted_skill) after a human routing pass; "
              "target precision/recall >= 0.9. Not scored here - never invent results.")

    if errors or manual_failed:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
