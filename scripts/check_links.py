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
from functools import cache
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent / "plugins" / "auth0"
URL = re.compile(r"https?://[^\s)>\"'`,\]]+")
REL = re.compile(r"\]\(<?([^()\s>]+)>?\)")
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
        except Exception as e:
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
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading).replace("`", "").replace("*", "")
    text = re.sub(r"(?<!\w)_+(?=\S)|(?<=\S)_+(?!\w)", "", text)
    return re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")


@cache
def anchors(md):
    """Link targets GitHub makes for a file: heading slugs (a repeat gets -1, -2, ...) and HTML ids."""
    out, prev = set(), ""
    for _, line in prose(md):
        out.update(re.findall(r"<a\s[^>]*?(?:id|name)=[\"']([^\"']+)", line))
        m = re.match(r"#{1,6}\s+(.*?)\s*#*$", line)
        underline = re.fullmatch(r"(=+|-+)\s*", line) and not prev.startswith("#")
        title = m.group(1) if m else prev if underline else ""
        prev = line.strip()
        if title.strip():
            base, k, cand = slug(title), 0, slug(title)
            while cand in out:
                k += 1
                cand = f"{base}-{k}"
            out.add(cand)
    return out


def main():
    refs, errors = {}, []
    repo = ROOT.parent.parent
    for md in sorted(ROOT.rglob("*.md")):
        for n, line in prose(md):
            where = f"{md.relative_to(repo)}:{n}"
            for dest in REL.findall(re.sub(r"`[^`]*`", "", line)):  # a link shown as code is an example
                u = urlsplit(dest)
                if u.scheme or u.netloc:
                    continue
                rel, frag = unquote(u.path), unquote(u.fragment)
                target = (repo / rel.lstrip("/") if rel.startswith("/") else md.parent / rel) if rel else md
                if not target.exists():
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
