"""Fail the PR when snyk-agent-scan reports blocking findings.

Ignore entries (.snyk-agent-scan-ignore.json): code, reason, optional skills
(list), and one of url / url_pattern / message_pattern.

url and url_pattern are searched in the issue message plus the JSON-serialized
extra_data. message_pattern is searched in the issue message only, the
human-readable text Snyk prints. Snyk emits one issue per code per skill and
writes file locations to extra_data, not to the message, so message_pattern
cannot pin locations. Anchor it on the complete accepted message
("^...\\Z", special characters escaped) so any change to the finding text
re-blocks.
"""
import glob
import json
import os
import re
import signal
import sys

BLOCKING = re.compile(r'^(E\d+|W007|W008|W011|W012|W013)$')


def load_ignores(path='.snyk-agent-scan-ignore.json'):
    try:
        with open(path) as f:
            data = json.load(f)
    except FileNotFoundError:
        return []
    except Exception as e:
        print(f'ERROR: could not parse ignore file {path}: {e}')
        sys.exit(1)
    if not isinstance(data, list) or not all(isinstance(e, dict) for e in data):
        print(f'ERROR: ignore file {path} must be a JSON list of objects')
        sys.exit(1)
    return data


def _search(entry, key, message):
    pattern = entry.get(key)
    if not pattern:
        return False
    try:
        return bool(re.search(pattern, message))
    except (re.error, TypeError) as e:
        print(f'WARN [ignore-file]: invalid {key} {pattern!r}: {e}')
        return False


def ignored_reason(code, message, ignores, skill=None, issue_message=None):
    """issue_message: text for message_pattern (defaults to message)."""
    if issue_message is None:
        issue_message = message
    for entry in ignores:
        if entry.get('code') != code:
            continue
        entry_skills = entry.get('skills')
        if isinstance(entry_skills, str):
            entry_skills = [entry_skills]
        elif 'skills' in entry and (not isinstance(entry_skills, list) or not entry_skills):
            print(f'WARN [ignore-file]: invalid skills {entry_skills!r}; entry skipped')
            continue
        if entry_skills and (not skill or skill not in entry_skills):
            continue
        url = entry.get('url', '')
        if (url and isinstance(url, str) and re.search(
                r'(?<![/\w])' + re.escape(url) + r'(?![a-zA-Z0-9_/\-]|\.[a-zA-Z0-9])', message)) \
                or _search(entry, 'url_pattern', message) \
                or _search(entry, 'message_pattern', issue_message):
            return entry.get('reason', 'no reason given')
    return None


def check_findings(report_glob='snyk-agent-scan-*.json', ignores=None):
    if ignores is None:
        ignores = load_ignores()

    failed = False
    for path in sorted(glob.glob(report_glob)):
        if path == 'snyk-agent-scan-combined.json':
            continue
        try:
            with open(path) as f:
                data = json.load(f)
        except Exception as e:
            print(f'ERROR: could not parse {path}: {e}')
            failed = True
            continue

        # Extract skill name from filename (e.g. "snyk-agent-scan-skill-plugins-auth0-skills-auth0-expo.json" -> "auth0-expo")
        skill = None
        match = re.search(r'snyk-agent-scan-skill-.*?-skills-(.+)\.json$', path)
        if match:
            skill = match.group(1)

        if isinstance(data, dict):
            results = list(data.values())
        elif isinstance(data, list):
            results = data
        else:
            results = [data]
        for scan_result in results:
            if scan_result is None:
                continue
            if not isinstance(scan_result, dict):
                print(f'ERROR: unexpected report structure in {path}')
                failed = True
                continue
            if scan_result.get('error'):
                print(f'ERROR: scan reported an error in {path}: {str(scan_result["error"])[:200]}')
                failed = True
            issues = scan_result.get('issues')
            if issues is None:
                continue
            if not isinstance(issues, list):
                print(f'ERROR: "issues" is not a list in {path}')
                failed = True
                continue
            for issue in issues:
                if not isinstance(issue, dict):
                    print(f'ERROR: unexpected issue structure in {path}')
                    failed = True
                    continue
                code = issue.get('code')
                if not isinstance(code, str):
                    print(f'ERROR: issue without a string code in {path}')
                    failed = True
                    continue
                if not BLOCKING.match(code):
                    continue
                msg = issue.get('message') or ''
                extra = issue.get('extra_data') or {}
                message = str(msg) + ' ' + json.dumps(extra)
                reason = ignored_reason(code, message, ignores, skill=skill,
                                        issue_message=str(msg))
                title = extra.get('title', code) if isinstance(extra, dict) else code
                if reason:
                    print(f'IGNORED [{path}]: {code} ({title}) — {reason}')
                else:
                    print(f'BLOCKED [{path}]: {code} ({title})')
                    print(f'  {str(msg)[:300]}')
                    failed = True

    return failed


if __name__ == '__main__':
    # Backstop: a pathological ignore regex (stdlib re has no timeout) must not
    # hang the CI job; fail closed instead.
    if hasattr(signal, 'SIGALRM'):
        def _timeout(*_):
            print('ERROR: findings gate timed out')
            sys.exit(1)
        signal.signal(signal.SIGALRM, _timeout)
        signal.alarm(int(os.environ.get('SNYK_GATE_TIMEOUT', '60')))
    sys.exit(1 if check_findings() else 0)