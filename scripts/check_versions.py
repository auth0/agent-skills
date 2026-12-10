#!/usr/bin/env python3
"""Fail when the skill's version differs from a plugin or marketplace manifest."""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "plugins/auth0/skills/auth0/SKILL.md"
PLUGINS = [*REPO.glob("plugins/auth0/**/plugin.json"), REPO / "plugins/auth0/gemini-extension.json"]
MARKETPLACES = list(REPO.glob(".*-plugin/marketplace.json"))


def stamps(manifest):
    """The version fields a manifest must carry; a missing one comes back as None."""
    data = json.loads(manifest.read_text())
    if manifest in PLUGINS:
        return [data.get("version")]
    meta = [data["metadata"].get("version")] if "version" in data.get("metadata", {}) else []
    return meta + [p.get("version") for p in data.get("plugins", [])] or [None]


def main():
    front = SKILL.read_text().split("---")[1]
    m = re.search(r"^metadata:\s*\n(?:[ \t]+.*\n)*?  version:\s*['\"]?([^'\"\s]+)", front, re.M)
    if not m:
        print(f"error: no metadata.version in {SKILL.relative_to(REPO)}")
        return 1
    stamp = m.group(1)
    bad = [
        f"{f.relative_to(REPO)}: {v} (SKILL.md has {stamp})"
        for f in PLUGINS + MARKETPLACES
        for v in stamps(f)
        if v != stamp
    ]
    print(f"skill version {stamp}, checked {len(PLUGINS + MARKETPLACES)} manifests")
    for b in bad:
        print(f"error: {b}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
