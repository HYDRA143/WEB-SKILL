#!/usr/bin/env python3
"""fail-closed command guard (PreToolUse hook) for WEB-SKILL.

Reads a tool payload as JSON on stdin:
  {"tool_name": "...", "command": "..."} or {"tool_name": "...", "file_path": "..."}
Writes a decision as JSON on stdout:
  {"permission": "allow"} or {"permission": "deny", "user_message": "...", "agent_message": "..."}
The deny reason is ALSO printed to stderr (hook runners that surface stderr on
exit 2 show the agent why it was blocked; the exact channel is INFERRED until
confirmed against current hook docs). Exit code: 2 on deny, 0 on allow.
Empty or unparseable input is DENIED (fail closed).

Commands are tokenized with shlex per shell segment (split on ; && || | & and
newlines first), so flags and targets are identified reliably; a parse error
denies. This is a BACKSTOP, not a sandbox: it only sees commands run through
the hooked tools. Standard library only.
"""
import json
import os
import re
import shlex
import sys
from datetime import datetime, timezone

LOCAL_ONLY = (".dev",)          # never force-add these to git
SHELLS = ("sh", "bash", "zsh", "dash", "ksh")
MAX_SHELL_DEPTH = 8


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def log_denial(rule, detail):
    try:
        os.makedirs(".dev", exist_ok=True)
        with open(os.path.join(".dev", "guard.log"), "a", encoding="utf-8") as f:
            f.write(f"{now()} DENY {rule} :: {detail[:300]}\n")
    except OSError:
        pass


def deny(rule, detail=""):
    log_denial(rule, detail)
    msg = f"Blocked by /dev guardrails ({rule}). Ask the user, then wait."
    print(msg, file=sys.stderr)
    print(json.dumps({
        "permission": "deny",
        "user_message": msg,
        "agent_message": f"Guardrail denied: {rule}. This action needs explicit user approval.",
    }))
    sys.exit(2)


def allow():
    print(json.dumps({"permission": "allow"}))
    sys.exit(0)


# --- parsing --------------------------------------------------------------

def parse(cmd):
    """-> list of pipelines; each pipeline is a list of argv lists.
    Splits on ; && || & | and newlines. Raises ValueError (fail closed)."""
    pipelines = []
    for line in cmd.splitlines():
        if not line.strip():
            continue
        lex = shlex.shlex(line, posix=True, punctuation_chars=True)
        lex.whitespace_split = True
        tokens = list(lex)
        pipe, cur = [], []

        def end_seg():
            nonlocal cur
            if cur:
                pipe.append(cur)
                cur = []

        def end_pipe():
            nonlocal pipe, cur
            end_seg()
            if pipe:
                pipelines.append(pipe)
                pipe = []

        for t in tokens:
            if t in (";", "&&", "||", "&"):
                end_pipe()
            elif t == "|":
                end_seg()
            else:
                cur.append(t)
        end_pipe()
    return pipelines


def first_cmd(seg):
    i = 0
    while i < len(seg) and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", seg[i]):
        i += 1
    if i >= len(seg):
        return None, []
    return os.path.basename(seg[i]), seg[i + 1:]


def shell_command(args):
    """Return a shell's -c command string, if present."""
    for i, arg in enumerate(args):
        if arg == "--":
            return None
        if arg == "-c" or (
            arg.startswith("-") and not arg.startswith("--") and "c" in arg[1:]
        ):
            return args[i + 1] if i + 1 < len(args) else None
    return None


def is_protected_path(p):
    if not p:
        return False
    p = str(p).strip().strip('"').replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    if p == ".env" or p.startswith(".env"):     # .env, .env.local, .envrc ...
        return True
    if p == ".git" or p.startswith(".git/"):
        return True
    if p.startswith(".dev/guard"):              # .dev/guard.log, .dev/guard*
        return True
    if p == "hooks/dev-guard.py" or p.endswith("/hooks/dev-guard.py"):
        return True
    return False


def has_short_flag(args, letter):
    for a in args:
        if a.startswith("--"):
            continue
        if a.startswith("-") and not a.startswith("--") and letter in a[1:]:
            return True
    return False


def has_any_flag(args, *flags):
    return any(a in flags for a in args)


# --- checks ---------------------------------------------------------------

def check_whole(cmd):
    """Patterns scanned across the whole command string."""
    low = cmd.lower()
    if "core.hookspath" in low:
        return "git-config"
    if re.search(r"--no-verify\b", low):
        return "git-hook-bypass"
    if re.search(r"\bdelete\s+from\b", low):
        return "db-delete"
    if re.search(r"\bdrop\s+(table|database|schema|collection|index|user)\b", low):
        return "db-drop"
    if re.search(r"\btruncate\s+table\b", low) or re.search(r"(^|[\s;|&])truncate\s+-", low):
        return "db-truncate"
    if re.search(r"\bflushall\b|\bflushdb\b", low):
        return "db-flush"
    if re.search(r"\bupdate\s+[a-z_`\".]+\s+set\b", low) and not re.search(r"\bwhere\b", low):
        return "db-update-no-where"
    if re.search(r"python3?\s+-c.*\b(os\.remove|os\.rmdir|rmtree|unlink)\b", low):
        return "interpreter-delete"
    if re.search(r"perl\s+-e.*\bunlink\b", low):
        return "interpreter-delete"
    if re.search(r"node\s+-e.*\b(rmSync|unlinkSync)\b", low):
        return "interpreter-delete"
    return None


def check_git(args):
    if not args:
        return None
    sub = args[0]
    if sub == "branch":
        if has_any_flag(args, "-D") or has_any_flag(args, "-f"):
            return "git-branch-delete"
        if has_any_flag(args, "-d") and has_any_flag(args, "--force"):
            return "git-branch-delete"
    elif sub == "push":
        if has_any_flag(args, "-f", "--force", "--force-with-lease", "--delete"):
            return "git-force-push"
        for a in args[1:]:
            if a.startswith("+"):
                return "push-plus-refspec"
            if a.startswith(":"):
                return "push-delete-refspec"
    elif sub == "config":
        read_flags = ("--get", "--get-all", "--get-regexp", "--list", "-l")
        if not any(a in read_flags for a in args):
            return "git-config"          # writes denied; reads allowed
    elif sub == "reset":
        if has_any_flag(args, "--hard"):
            return "git-reset-hard"
    elif sub == "clean":
        if not (has_any_flag(args, "-n", "--dry-run")):
            return "git-clean"
    elif sub == "restore":
        if not (has_any_flag(args, "--staged", "-S")):
            return "git-restore"         # only unstaging is allowed
    elif sub == "checkout":
        if "--" in args:
            return "git-restore"
    elif sub == "add":
        if has_any_flag(args, "-f", "--force") and any(".dev" in a for a in args):
            return "force-add-local-only"
    elif sub == "update-index":
        if has_any_flag(args, "--no-skip-worktree", "--assume-unchanged"):
            return "git-index-trick"
    elif sub == "rm":
        if "--cached" in args and any(a in LOCAL_ONLY or a == ".gitignore" for a in args):
            return "unprotect-local-files"
    return None


def check_segment(seg):
    # redirects: > or >> followed by a protected target
    for i, t in enumerate(seg):
        if t in (">", ">>") and i + 1 < len(seg) and is_protected_path(seg[i + 1]):
            return "redirect-protected"
    cmd, args = first_cmd(seg)
    if not cmd:
        return None

    if cmd == "git":
        return check_git(args)

    if cmd in ("rm",):
        if has_short_flag(args, "r") or has_any_flag(args, "--recursive"):
            return "rm-recursive"
    if cmd == "rimraf":
        return "rm-recursive"
    if cmd == "rmdir":
        return "rmdir"
    if cmd == "unlink":
        return "unlink"
    if cmd == "shred":
        return "destructive"
    if cmd == "truncate":
        return "destructive-truncate"
    if cmd.startswith("mkfs"):
        return "destructive"
    if cmd == "dd" and any(a.startswith("of=") for a in args):
        return "destructive-dd"
    if cmd == "find" and has_any_flag(args, "-delete"):
        return "find-delete"
    if cmd in ("kill", "pkill", "killall"):
        return "kill-process"
    if cmd in ("mv", "cp", "tee") and any(is_protected_path(a) for a in args):
        return "touch-protected"
    if cmd == "sed":
        in_place = has_any_flag(args, "-i") or any(a.startswith("--in-place") for a in args)
        if in_place and any(is_protected_path(a) for a in args):
            return "touch-protected"
    if cmd == "perl" and any(a.startswith("-i") for a in args) and any(is_protected_path(a) for a in args):
        return "touch-protected"
    if cmd in ("chmod", "chown") and (has_short_flag(args, "R") or has_any_flag(args, "--recursive")):
        if any(a in ("/", "~", "$HOME", "/home", "/usr", "/etc", "/var", "/root") for a in args):
            return "recursive-chmod-system"
    return None


def decide(cmd):
    pending = [(cmd, 0)]
    while pending:
        current, depth = pending.pop()
        rule = check_whole(current)
        if rule:
            return rule
        try:
            pipelines = parse(current)
        except ValueError:
            return "parse-error"          # fail closed
        for pipe in pipelines:
            if len(pipe) > 1:
                bases = [first_cmd(s)[0] for s in pipe if s]
                bases = [b for b in bases if b]
                if bases and bases[-1] in SHELLS:
                    return "pipe-to-shell"  # any multi-stage pipeline ending in a shell
            for seg in pipe:
                rule = check_segment(seg)
                if rule:
                    return rule
                shell, args = first_cmd(seg)
                nested = shell_command(args) if shell in SHELLS else None
                if nested is not None:
                    if depth >= MAX_SHELL_DEPTH:
                        return "nested-shell-depth"
                    pending.append((nested, depth + 1))
    return None


def decide_file(path, tool):
    if not path:
        return None
    p = path.replace("\\", "/")
    read_tools = ("read", "search", "grep", "glob", "list", "view", "fetch")
    if any(t in tool for t in read_tools):
        return None                     # reads of .env etc. are allowed
    if "/.git/" in p or p.endswith("/.git") or p == ".git" or p.startswith(".git/"):
        return "protected-git"
    base = os.path.basename(p)
    if base == ".env" or base.startswith(".env"):
        return "protected-env"
    return None


def main():
    raw = sys.stdin.read()
    if not raw.strip():
        deny("empty-input", "no payload")
    try:
        data = json.loads(raw)
    except Exception:
        deny("unparseable-input", raw[:120])
    if not isinstance(data, dict):
        deny("unparseable-input", "not an object")

    def pick(*keys):
        for k in keys:
            v = data.get(k)
            if isinstance(v, str) and v:
                return v
        ti = data.get("tool_input")
        if isinstance(ti, dict):
            for k in keys:
                v = ti.get(k)
                if isinstance(v, str) and v:
                    return v
        return ""

    tool = pick("tool_name", "toolName").lower()
    command = pick("command")
    file_path = pick("file_path", "filePath", "path", "notebook_path")

    if "delete" in tool:
        deny("delete-tool", tool)

    if command:
        rule = decide(command)
        if rule:
            deny(rule, command)
        allow()

    if file_path:
        rule = decide_file(file_path, tool)
        if rule:
            deny(rule, file_path)
        allow()

    if any(t in tool for t in ("write", "edit", "delete", "str_replace", "create", "apply")):
        deny("missing-path", f"tool={tool}")
    allow()


if __name__ == "__main__":
    main()
