#!/bin/bash
# /dev guardrail installer (idempotent).
#   1. Ensures .gitignore blocks local-only files (.dev/, .dev/worklog.md)
#   2. Copies the fail-closed guard into <project>/hooks/dev-guard.py
#   3. Unless --no-hooks: merges a PreToolUse hook into .claude/settings.json
# Usage: bash install-guardrails.sh [--no-hooks] [project-root]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
HOOKS=1
ROOT="."
for arg in "$@"; do
  case "$arg" in
    --no-hooks) HOOKS=0 ;;
    -*) echo "Unknown flag: $arg" >&2; exit 1 ;;
    *) ROOT="$arg" ;;
  esac
done

ROOT="$(cd "$ROOT" && pwd)"
MARKER="# /dev local-only files (never push)"

# --- 1. gitignore ---------------------------------------------------------
GI="$ROOT/.gitignore"
touch "$GI"
if grep -qF "$MARKER" "$GI" 2>/dev/null; then
  echo "gitignore: already contains /dev local-file block"
else
  {
    printf '\n%s\n' "$MARKER"
    printf '.dev/\n'
    printf '.dev/worklog.md\n'
  } >> "$GI"
  echo "gitignore: added .dev/ and .dev/worklog.md"
fi
if grep -qE '^[^#]*\.dev/?$' "$GI" && grep -qE '^[^#]*\.agent-worklog\.md$' "$GI"; then
  echo "gitignore: verified both patterns present"
else
  echo "gitignore: VERIFICATION FAILED - check $GI manually" >&2
  exit 1
fi

# --- 2. guard copy --------------------------------------------------------
mkdir -p "$ROOT/hooks"
cp "$SCRIPT_DIR/guard.py" "$ROOT/hooks/dev-guard.py"
chmod +x "$ROOT/hooks/dev-guard.py"
echo "guard: installed hooks/dev-guard.py"

# --- 3. hook wiring (Claude-compatible settings) --------------------------
if [ "$HOOKS" -eq 1 ]; then
  python3 - "$ROOT" <<'PY'
import json, os, sys
root = sys.argv[1]
settings_path = os.path.join(root, ".claude", "settings.json")
os.makedirs(os.path.dirname(settings_path), exist_ok=True)
settings = {}
if os.path.exists(settings_path):
    try:
        with open(settings_path, encoding="utf-8") as f:
            settings = json.load(f)
    except Exception as e:
        print(f"settings: existing settings.json unreadable ({e}); NOT overwriting.", file=sys.stderr)
        sys.exit(1)
cmd = '"$CLAUDE_PROJECT_DIR"/hooks/dev-guard.py'
hooks = settings.setdefault("hooks", {})
pre = hooks.setdefault("PreToolUse", [])
already = any(
    isinstance(entry, dict)
    and any(isinstance(h, dict) and "dev-guard.py" in str(h.get("command", "")) for h in entry.get("hooks", []))
    for entry in pre
)
if already:
    print("hooks: dev-guard.py already wired in .claude/settings.json")
else:
    pre.append({
        "matcher": "Bash|Write|Edit|MultiEdit|NotebookEdit|Delete",
        "hooks": [{"type": "command", "command": cmd}],
    })
    with open(settings_path, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)
        f.write("\n")
    print("hooks: wired dev-guard.py as PreToolUse in .claude/settings.json")
PY
  echo "hooks: other agents (Cursor/Qoder/etc.) - point their pre-tool hook at hooks/dev-guard.py per their docs."
else
  echo "hooks: skipped (--no-hooks). Wire hooks/dev-guard.py manually when wanted."
fi

echo "install-guardrails: done. Local-only files: .dev/ (plan, progress, user docs) and .dev/worklog.md - never pushed."
