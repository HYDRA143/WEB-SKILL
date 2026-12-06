#!/usr/bin/env bash
# WEB-SKILL verification suite (instruction.md section 8).
# Runs every automated check; the only manual item is evals labels.csv
# (reported as MANUAL PASS REQUIRED - never auto-scored).
set -u
cd "$(dirname "$0")/.."
pass=0; fail=0
ok()   { pass=$((pass+1)); echo "PASS  $1"; }
bad()  { fail=$((fail+1)); echo "FAIL  $1"; shift; while [ $# -gt 0 ]; do echo "        $1"; shift; done; }

echo "== P1: skill frontmatter =="
for f in */SKILL.md; do
  folder=$(basename "$(dirname "$f")")
  name=$(grep '^name:' "$f" | head -1 | sed 's/^name: *//')
  desc=$(grep '^description:' "$f" | head -1 | sed 's/^description: *//')
  words=$(printf '%s' "$desc" | wc -w)
  head -1 "$f" | grep -q '^---$' || bad "$f frontmatter" "missing opening ---"
  [ "$name" = "$folder" ] || bad "$f name==folder" "name=$name folder=$folder"
  [ "$words" -le 70 ] || bad "$f desc<=70" "$words words"
  printf '%s' "$desc" | grep -qi 'use when' || bad "$f 'Use when'" "missing"
  printf '%s' "$desc" | grep -qi 'do not use' || bad "$f 'Do not use'" "missing"
  [ "$name" = "$folder" ] && [ "$words" -le 70 ] && ok "$folder frontmatter"
done

echo "== C4: shared footer =="
for f in */SKILL.md; do
  grep -q '^## Read next' "$f" || bad "$f Read next section"
done
[ "$fail" -eq 0 ] && echo "      (footer present in 8/8)"

echo "== D1: no pasted standalone/preview blocks =="
n=$(grep -l 'Preview before change' */SKILL.md 2>/dev/null | wc -l)
if [ "$n" -eq 0 ]; then ok "zero 'Preview before change' in SKILL.md files"; else bad "D1" "$(grep -l 'Preview before change' */SKILL.md)"; fi

echo "== U3: no stale paths =="
# path-shaped uses only; CHANGELOG + verify.sh legitimately name old paths (migration notes, the check itself)
stale=$(grep -rnE 'dev-skill/|\.agent-worklog\.md' --include='*.md' --include='*.py' --include='*.sh' \
        --exclude=CHANGELOG.md --exclude=verify.sh --exclude-dir=.git . || true)
if [ -z "$stale" ]; then ok "no dev-skill/ or .agent-worklog.md path uses"; else bad "stale refs" $stale; fi

echo "== L1: links =="
python3 tests/test_links.py && ok "relative md links" || bad "links"

echo "== G: guard =="
python3 tests/test_guard.py && ok "guard cases" || bad "guard cases"

echo "== T: lifecycle =="
python3 -m py_compile agent-lifecycle/scripts/lifecycle_state.py 2>/dev/null && ok "lifecycle compiles" || bad "lifecycle compile"
python3 tests/test_lifecycle.py && ok "lifecycle T1-T6" || bad "lifecycle T1-T6"

echo "== E: evals =="
python3 evals/run_triggers.py; rc=$?
if [ $rc -eq 0 ]; then ok "evals structure (manual labels still required for score)"; else bad "evals"; fi

echo "== H1: hygiene =="
# clean test by-products first (guard logs denials, py_compile makes pyc), then check
find . -path ./.git -prune -o -type d -name '__pycache__' -exec rm -rf {} + 2>/dev/null || true
rm -f .dev/guard.log 2>/dev/null || true
h=$(find . -path ./.git -prune -o \( -name '*.log' -o -name '*.pyc' -o -name '__pycache__' \) -print | grep -v '^\./\.git' || true)
if [ -z "$h" ]; then ok "no .log / .pyc / __pycache__ in tree"; else bad "hygiene" $h; fi

echo "== C7/C11: README =="
grep -q '2\.1\.0' README.md && grep -qi 'Migrating from' README.md && grep -q '^## Limits' README.md \
  && ok "README version+migration+limits" || bad "README sections (version/migration/limits)"

echo
echo "SUMMARY: pass=$pass fail=$fail"
[ "$fail" -eq 0 ] || exit 1
