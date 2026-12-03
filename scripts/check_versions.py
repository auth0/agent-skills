#!/usr/bin/env python3
"""Fail when the skill's version differs from a plugin or marketplace manifest."""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "plugins/auth0/skills/auth0/SKILL.md"
MANIFESTS = [*REPO.glob("plugins/auth0/**/*.json"), *REPO.glob(".*-plugin/marketplace.json")]


def main():
    stamp = re.search(r"^\s+version:\s*['\"]?([^'\"\s]+)", SKILL.read_text(), re.M).group(1)
    bad = [
        f"{m.relative_to(REPO)}: {v} (SKILL.md has {stamp})"
        for m in MANIFESTS
        for v in re.findall(r'"version":\s*"([^"]+)"', m.read_text())
        if v != stamp
    ]
    print(f"skill version {stamp}, checked {len(MANIFESTS)} manifests")
    for b in bad:
        print(f"error: {b}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
