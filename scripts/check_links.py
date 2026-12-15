#!/usr/bin/env python3
"""Check that every relative markdown link in the playbook points to a file that exists.

Usage (from the playbook root):  python3 scripts/check_links.py
Exits 1 and lists the broken links if any are found. External (http) links are not checked.
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
SKIP_DIRS = {"_templates", ".git", "node_modules"}

broken = []
for md in sorted(ROOT.rglob("*.md")):
    if SKIP_DIRS & set(md.relative_to(ROOT).parts):
        continue
    text = re.sub(r"```.*?```", "", md.read_text(), flags=re.S)  # ignore code blocks
    text = re.sub(r"`[^`\n]*`", "", text)  # ignore inline code
    for target in LINK.findall(text):
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        path = unquote(target.split("#", 1)[0])
        if path and not (md.parent / path).exists():
            broken.append(f"{md.relative_to(ROOT)}: {target}")

if broken:
    print(f"{len(broken)} broken link(s):")
    print("\n".join(f"  {b}" for b in broken))
    sys.exit(1)
print("All relative links OK.")
