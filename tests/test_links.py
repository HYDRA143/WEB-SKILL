#!/usr/bin/env python3
"""L1: every relative markdown link in every .md file resolves (file or dir).

Skips external URLs, mailto, and pure anchors. Run: python3 tests/test_links.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def main():
    broken, checked = [], 0
    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts:
            continue
        text = md.read_text(encoding="utf-8", errors="replace")
        for target in LINK.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = target.split("#", 1)[0]
            if not target:
                continue
            checked += 1
            resolved = (md.parent / target).resolve()
            if not resolved.exists():
                broken.append(f"{md.relative_to(ROOT)} -> {target}")
    if broken:
        print(f"FAIL: {len(broken)} broken links of {checked} checked:")
        for b in broken:
            print("  -", b)
        sys.exit(1)
    print(f"PASS: {checked} relative links all resolve ({len(list(ROOT.rglob('*.md')))} md files)")


if __name__ == "__main__":
    main()
