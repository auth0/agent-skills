#!/usr/bin/env python3
"""Fail when a link in the skill's Markdown is broken.

Relative links must point at a file that exists, and a `#anchor` at a heading
in it. External links must not return 404 or 410. Other errors (401, 403, 429,
5xx, timeouts) are only warnings, because those are usually the host
rate-limiting the runner. An Auth0 docs page passes if either its `.md` form or
the page itself loads.

It reads the Markdown these files use: inline links, bare URLs, fenced code
blocks (skipped) and `#` headings. Reference-style links, Setext headings and
HTML anchors aren't used here, so they aren't parsed.
"""
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent / "plugins" / "auth0"
URL = re.compile(r"https?://[^\s)>\"'`,\]]+")
REL = re.compile(r"\]\(<?([^()\s>]+)>?(?:\s+\"[^\"]*\")?\)")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
PLACEHOLDER = re.compile(
    r"[<>{}$*]|localhost|127\.0\.0\.1|example\.(com|org)|your[-_.]|YOUR_|"
    r"my-tenant|\.\.\.|tenant\.auth0\.com|\.us\.auth0\.com|%7B|"
    r"schemas\.microsoft\.com|openid\.net/specs|auth0\.com/(oauth|claims)/|"
    r"leaves\.mintlify\.com|auth0\.com/docs/mcp|acme\.com|external-api\.com|\.json$",
    re.I,
)
DEAD = {404, 410}


def find_urls(text):
    return [u.rstrip(".:;!?") for u in URL.findall(text) if not PLACEHOLDER.search(u)]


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
        except Exception as e:  # timeouts, DNS and TLS errors only warn
            last = type(e).__name__
    return last


def prose(md):
    """(line number, line) for every line outside a fenced code block."""
    fence = ""
    for n, line in enumerate(md.read_text(errors="replace").splitlines(), 1):
        text = line.strip()
        if fence:
            # closes only on the same character, at least as long, with nothing after it
            if text.startswith(fence) and not text.strip(fence[0]):
                fence = ""
        elif m := FENCE.match(line):
            fence = m.group(1)
        else:
            yield n, line


def slug(heading):
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)  # a link in a heading keeps its text
    text = re.sub(r"(?<!\w)_+(?=\S)|(?<=\S)_+(?!\w)", "", text)  # emphasis, not snake_case
    return re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")


@cache
def anchors(md):
    """Heading slugs GitHub makes for a file; a repeated heading gets -1, -2, ..."""
    out = set()
    for _, line in prose(md):
        if m := re.match(r" {0,3}#{1,6}\s+(.*?)\s*#*$", line):
            base = cand = slug(m.group(1))
            k = 0
            while cand in out:
                k += 1
                cand = f"{base}-{k}"
            out.add(cand)
    return out


def main():
    refs, errors = {}, []
    repo = ROOT.parent.parent.resolve()
    for md in sorted(ROOT.rglob("*.md")):
        for n, line in prose(md):
            where = f"{md.relative_to(repo)}:{n}"
            for dest in REL.findall(re.sub(r"(`+).*?\1", "", line)):  # a link shown as code is an example
                u = urlsplit(dest)
                if u.scheme or u.netloc:
                    continue
                rel, frag = unquote(u.path), unquote(u.fragment)
                target = (repo / rel.lstrip("/") if rel.startswith("/") else md.parent / rel) if rel else md
                if not target.resolve().is_relative_to(repo) or not target.exists():
                    errors.append(f"{where}: missing file {rel}")
                elif frag and target.suffix == ".md" and frag.lower() not in anchors(target):
                    errors.append(f"{where}: no heading #{frag} in {rel or md.name}")
            for url in find_urls(line):
                refs.setdefault(url, where)

    def check(url):
        for t in targets(url):
            code = status(t)
            if code not in DEAD:
                break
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
