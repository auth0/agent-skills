import glob
import json
import re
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


def ignored_reason(code, message, ignores, skill=None):
    for entry in ignores:
        if entry.get('code') != code:
            continue
        entry_skills = entry.get('skills')
        if isinstance(entry_skills, str):
            entry_skills = [entry_skills]
        elif entry_skills and not isinstance(entry_skills, list):
            print(f'WARN [ignore-file]: invalid skills {entry_skills!r}; entry skipped')
            continue
        if entry_skills and (not skill or skill not in entry_skills):
            continue
        url = entry.get('url', '')
        if (url and isinstance(url, str) and re.search(
                r'(?<![/\w])' + re.escape(url) + r'(?![a-zA-Z0-9_/\-]|\.[a-zA-Z0-9])', message)) \
                or _search(entry, 'url_pattern', message) \
                or _search(entry, 'message_pattern', message):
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
                if not isinstance(code, str) or not BLOCKING.match(code):
                    continue
                msg = issue.get('message') or ''
                extra = issue.get('extra_data') or {}
                message = str(msg) + ' ' + json.dumps(extra)
                reason = ignored_reason(code, message, ignores, skill=skill)
                title = extra.get('title', code) if isinstance(extra, dict) else code
                if reason:
                    print(f'IGNORED [{path}]: {code} ({title}) — {reason}')
                else:
                    print(f'BLOCKED [{path}]: {code} ({title})')
                    print(f'  {str(msg)[:300]}')
                    failed = True

    return failed


if __name__ == '__main__':
    sys.exit(1 if check_findings() else 0)