#!/usr/bin/env python3
"""Fail when a link in the skill's Markdown is broken.

Relative links must point at a file that exists, and a `#anchor` at a heading
in it. Links in fenced code blocks are skipped. External links must not
return 404 or 410. Other errors (401, 403, 429, 5xx, timeouts) are only
warnings, because those are usually the host rate-limiting the runner.
An Auth0 docs page passes if either its `.md` form or the page itself loads.
"""
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "plugins" / "auth0"
URL = re.compile(r"https?://[^\s)>\"'`,\]]+")
REL = re.compile(r"\]\((?!https?:|mailto:)((?:[\w./-]+\.\w+)?)(?:#([\w-]+))?\)")
PLACEHOLDER = re.compile(
    r"[<>{}$*]|localhost|127\.0\.0\.1|example\.(com|org)|your[-_.]|YOUR_|"
    r"my-tenant|\.\.\.|tenant\.auth0\.com|\.us\.auth0\.com|%7B|"
    r"schemas\.microsoft\.com|openid\.net/specs|auth0\.com/(oauth|claims)/|"
    r"leaves\.mintlify\.com|auth0\.com/docs/mcp|acme\.com|external-api\.com|\.json$",
    re.I,
)
DEAD = {404, 410}


def clean(url):
    return url.rstrip(".:;!?")


def find_urls(text):
    return [clean(u) for u in URL.findall(text) if not PLACEHOLDER.search(u)]


def targets(url):
    """The URL itself, preceded by its .md form for an Auth0 docs page."""
    path = url.split("#")[0].split("?")[0]
    if path.startswith("https://auth0.com/docs/") and "." not in path.rsplit("/", 1)[-1]:
        return [path.rstrip("/") + ".md", url]
    return [url]


def status(url):
    for _ in range(2):
        req = urllib.request.Request(url, headers={"User-Agent": "agent-skills-link-check"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status
        except urllib.error.HTTPError as e:
            if e.code in DEAD:
                return e.code
            last = e.code
        except Exception as e:
            last = type(e).__name__
    return last


def prose(md):
    """(line number, line) for every line outside a fenced code block."""
    fence = False
    for n, line in enumerate(md.read_text(errors="replace").splitlines(), 1):
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        elif not fence:
            yield n, line


def anchors(md):
    """GitHub-style heading slugs, with -1, -2 for repeats."""
    seen, out = {}, set()
    for _, line in prose(md):
        m = re.match(r"#{1,6}\s+(.*?)\s*#*$", line)
        if m:
            slug = re.sub(r"[^\w\- ]", "", m.group(1).lower().replace("`", "")).replace(" ", "-")
            k = seen.get(slug, 0)
            seen[slug] = k + 1
            out.add(slug if k == 0 else f"{slug}-{k}")
    return out


def main():
    refs, errors = {}, []
    for md in sorted(ROOT.rglob("*.md")):
        for n, line in prose(md):
            where = f"{md.relative_to(ROOT.parent.parent)}:{n}"
            for rel, frag in REL.findall(line):
                dest = md.parent / rel if rel else md
                if not dest.exists():
                    errors.append(f"{where}: missing file {rel}")
                elif frag and dest.suffix == ".md" and frag not in anchors(dest):
                    errors.append(f"{where}: no heading #{frag} in {rel or md.name}")
            for url in find_urls(line):
                refs.setdefault(url, where)

    def check(url):
        for t in targets(url):
            code = status(t)
            if code not in DEAD:
                return url, code
        return url, code

    with ThreadPoolExecutor(16) as pool:
        results = list(pool.map(check, refs))

    warnings = []
    for url, code in results:
        if code in DEAD:
            errors.append(f"{refs[url]}: {code} {url}")
        elif not isinstance(code, int) or code >= 400:
            warnings.append(f"{refs[url]}: {code} {url}")

    print(f"checked {len(refs)} links")
    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
