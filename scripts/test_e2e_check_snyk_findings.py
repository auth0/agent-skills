"""E2E tests: run scripts/check_snyk_findings.py as a subprocess in a tmp dir
that mimics the CI workspace of .github/workflows/snyk_agent_scan.yml.

Set SNYK_GATE_SCRIPT to test a different copy of the script.
"""
import copy
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SCRIPT = Path(os.environ.get("SNYK_GATE_SCRIPT", REPO / "scripts" / "check_snyk_findings.py")).resolve()
FIXTURES = Path(__file__).resolve().parent / "fixtures" / "snyk"
REAL_REPORT = FIXTURES / "snyk-agent-scan-skill-plugins-auth0-skills-auth0.json"
WORKFLOW = REPO / ".github" / "workflows" / "snyk_agent_scan.yml"


def _real_ignore_file():
    # Prefer the ignore file that lives next to the script under test.
    for base in (SCRIPT.parent.parent, REPO):
        p = base / ".snyk-agent-scan-ignore.json"
        if p.exists():
            return p
    raise FileNotFoundError("no .snyk-agent-scan-ignore.json")


def report_name(plugin, skill):
    # Mirrors the workflow: skill_name=$(echo "$skill_dir" | tr '/' '-')
    skill_dir = f"plugins/{plugin}/skills/{skill}"
    return f"snyk-agent-scan-skill-{skill_dir.replace('/', '-')}.json"


def issue(code, message, title=None, **extra):
    """Issue shaped like the real snyk-agent-scan 0.5.1 one."""
    real = json.loads(REAL_REPORT.read_text())
    tmpl = copy.deepcopy(next(iter(real.values()))["issues"][0])
    tmpl["code"] = code
    tmpl["message"] = message
    tmpl["extra_data"]["title"] = title or f"{code} title"
    tmpl["extra_data"].update(extra)
    return tmpl


def report(*issues):
    real = json.loads(REAL_REPORT.read_text())
    body = copy.deepcopy(next(iter(real.values())))
    body["issues"] = list(issues)
    return {"plugins/auth0/skills": body}


@pytest.fixture
def ws(tmp_path):
    """CI-like workspace with the real ignore file."""
    shutil.copy(_real_ignore_file(), tmp_path / ".snyk-agent-scan-ignore.json")
    return tmp_path


def write_report(ws, data, plugin="auth0", skill="auth0"):
    p = ws / report_name(plugin, skill)
    p.write_text(json.dumps(data))
    return p


def combine(ws):
    """The workflow's 'Combine scan results' step."""
    parts = sorted(p for p in ws.glob("snyk-agent-scan-*.json") if p.name != "snyk-agent-scan-combined.json")
    (ws / "snyk-agent-scan-combined.json").write_bytes(b"".join(p.read_bytes() for p in parts))


def run(ws, timeout=30):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPT)], cwd=ws, capture_output=True, timeout=timeout, env=env)
    out, err = r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    assert "Traceback" not in err, err
    return r.returncode, out, err


def w012_real_url_issues():
    ign = json.loads(_real_ignore_file().read_text())
    urls = [e["url"] for e in ign if e.get("code") == "W012" and "url" in e
            and (not e.get("skills") or "auth0" in e["skills"])]
    return [issue("W012", f"Fetches untrusted content from {u} at runtime.") for u in urls], urls


# ---------------------------------------------------------------- real data

def test_real_report_fixture_is_real_shaped():
    data = json.loads(REAL_REPORT.read_text())
    (res,) = data.values()
    assert {"issues", "client", "path"} <= set(res)
    assert res["issues"][0]["code"] == "W013"


def test_clean_run_exits_0(ws):
    write_report(ws, report())
    write_report(ws, report(issue("W001", "prompt injection-ish, non blocking")), skill="auth0-expo")
    code, out, _ = run(ws)
    assert code == 0
    assert "BLOCKED" not in out


def test_no_reports_at_all_exits_0(ws):
    assert run(ws)[0] == 0


def test_real_w013_finding_is_blocked_by_real_ignore_file(ws):
    """The live W013 finding has no entry in the shipped ignore file."""
    shutil.copy(REAL_REPORT, ws / REAL_REPORT.name)
    code, out, _ = run(ws)
    assert code == 1
    assert f"BLOCKED [{REAL_REPORT.name}]: W013 (Attempt to modify system services in skill instructions detected)" in out


def test_real_w012_urls_covered_by_real_ignore_file(ws):
    issues, urls = w012_real_url_issues()
    assert urls
    write_report(ws, report(*issues))
    code, out, _ = run(ws)
    assert code == 0, out
    assert out.count("IGNORED") == len(urls)
    assert "BLOCKED" not in out


@pytest.mark.parametrize("msg,frag", [
    ("GET https://api.github.com/repos/auth0/auth0-cli/releases/latest", "First-party Auth0 repo API"),
    ("GET https://api.brandfetch.io/v2/brands/example.com", "Brandfetch"),
    ("<script src=https://cdn.auth0.com/js/auth0-spa-js/2.1/auth0-spa-js.js>", "SPA JS SDK"),
])
def test_real_w012_url_patterns_ignored(ws, msg, frag):
    ign = _real_ignore_file().read_text()
    if frag not in ign:
        pytest.skip("pattern entry not present in ignore file")
    write_report(ws, report(issue("W012", msg)))
    code, out, _ = run(ws)
    assert code == 0 and "IGNORED" in out and frag in out


def test_unlisted_w012_url_is_blocked(ws):
    write_report(ws, report(issue("W012", "Fetches https://evil.example.com/x.sh")))
    code, out, _ = run(ws)
    assert code == 1 and "BLOCKED" in out


def test_w012_url_prefix_collision_is_blocked(ws):
    """Ignored url must not match a longer, different URL."""
    write_report(ws, report(issue("W012", "Fetches https://auth0.com/pricing.md.evil.example/x")))
    assert run(ws)[0] == 1


def test_injected_w011_blocks(ws):
    write_report(ws, report(issue("W011", "Third-party content exposure: `auth0 logs list`.", "Third-party content exposure")))
    code, out, _ = run(ws)
    assert code == 1
    assert "BLOCKED [snyk-agent-scan-skill-plugins-auth0-skills-auth0.json]: W011 (Third-party content exposure)" in out


def test_injected_w013_blocks(ws):
    write_report(ws, report(issue("W013", "M2M app created, grant, rotate-secret.", "Modify system services")))
    code, out, _ = run(ws)
    assert code == 1 and "BLOCKED" in out and ": W013 (" in out


def _ignore(ws, *entries):
    (ws / ".snyk-agent-scan-ignore.json").write_text(json.dumps(list(entries)))


def test_w011_accepted_via_message_pattern(ws):
    write_report(ws, report(issue("W011", "Third-party content exposure: `auth0 logs list`.")))
    _ignore(ws, {"code": "W011", "skills": ["auth0"], "message_pattern": "auth0 logs list", "reason": "owner accepted"})
    code, out, _ = run(ws)
    assert code == 0
    assert "IGNORED [snyk-agent-scan-skill-plugins-auth0-skills-auth0.json]: W011" in out
    assert "owner accepted" in out


def test_real_w013_accepted_via_message_pattern(ws):
    shutil.copy(REAL_REPORT, ws / REAL_REPORT.name)
    _ignore(ws, {"code": "W013", "skills": ["auth0"], "message_pattern": r"auth0 acul config set", "reason": "accepted"})
    code, out, _ = run(ws)
    assert code == 0 and "IGNORED" in out


def test_message_pattern_matches_message_not_extra_data(ws):
    write_report(ws, report(issue("W011", "Third-party: `auth0 logs list`.", hidden="only-in-extra-data")))
    _ignore(ws, {"code": "W011", "message_pattern": "only-in-extra-data", "reason": "x"})
    assert run(ws)[0] == 1


def test_anchored_message_pattern_rejects_appended_text(ws):
    msg = "Third-party: `auth0 logs list`."
    _ignore(ws, {"code": "W011", "message_pattern": r"^Third-party: `auth0 logs list`\.\Z", "reason": "x"})
    write_report(ws, report(issue("W011", msg)))
    assert run(ws)[0] == 0
    write_report(ws, report(issue("W011", msg + " Also fetches new content.")))
    assert run(ws)[0] == 1


def test_non_string_issue_code_fails(ws):
    bad = issue("W011", "m")
    bad["code"] = None
    write_report(ws, report(bad))
    code, out, _ = run(ws)
    assert code == 1 and "without a string code" in out


def test_message_pattern_scoped_to_other_skill_does_not_leak(ws):
    write_report(ws, report(issue("W011", "Third-party: `auth0 logs list`.")))
    _ignore(ws, {"code": "W011", "skills": ["auth0-expo"], "message_pattern": "logs list", "reason": "x"})
    assert run(ws)[0] == 1


def test_message_pattern_wrong_code_does_not_apply(ws):
    write_report(ws, report(issue("W013", "Third-party: `auth0 logs list`.")))
    _ignore(ws, {"code": "W011", "message_pattern": "logs list", "reason": "x"})
    assert run(ws)[0] == 1


def test_entry_without_matcher_is_not_a_wildcard(ws):
    write_report(ws, report(issue("W011", "anything")))
    _ignore(ws, {"code": "W011", "reason": "no matcher"})
    assert run(ws)[0] == 1


def test_mixed_ignored_and_blocked_exits_1(ws):
    ignorable, _ = w012_real_url_issues()
    write_report(ws, report(*ignorable[:2], issue("W011", "exposure")))
    code, out, _ = run(ws)
    assert code == 1
    assert out.count("IGNORED") == 2 and out.count("BLOCKED") == 1


def test_multiple_skills_one_bad_file_fails_run(ws):
    write_report(ws, report(), skill="auth0-react")
    write_report(ws, report(), skill="auth0-expo")
    write_report(ws, report(issue("W013", "grant")), skill="auth0-vue")
    code, out, _ = run(ws)
    assert code == 1
    assert "auth0-skills-auth0-vue.json]: W013" in out
    assert "auth0-react" not in out


def test_combined_file_is_skipped(ws):
    """The combined file (concatenated JSON objects) is not valid JSON and must be skipped."""
    write_report(ws, report(), skill="auth0-react")
    write_report(ws, report(), skill="auth0-expo")
    combine(ws)
    with pytest.raises(json.JSONDecodeError):
        json.loads((ws / "snyk-agent-scan-combined.json").read_text())
    code, out, _ = run(ws)
    assert code == 0 and "ERROR" not in out


def test_combined_file_does_not_double_report(ws):
    shutil.copy(REAL_REPORT, ws / REAL_REPORT.name)
    combine(ws)
    code, out, _ = run(ws)
    assert code == 1
    assert out.count("BLOCKED [") == 1
    assert "combined" not in out


def test_skill_scoping_derived_from_filename(ws):
    """An entry scoped to auth0-expo applies to the auth0-expo report only."""
    msg = "Third-party: `auth0 logs list`."
    write_report(ws, report(issue("W011", msg)), skill="auth0-expo")
    write_report(ws, report(issue("W011", msg)), skill="auth0-react")
    _ignore(ws, {"code": "W011", "skills": ["auth0-expo"], "message_pattern": "logs list", "reason": "r"})
    code, out, _ = run(ws)
    assert code == 1
    assert "IGNORED [snyk-agent-scan-skill-plugins-auth0-skills-auth0-expo.json]" in out
    assert "BLOCKED [snyk-agent-scan-skill-plugins-auth0-skills-auth0-react.json]" in out


def test_stdout_format_blocked_and_truncation(ws):
    long_msg = "x" * 500
    write_report(ws, report(issue("W012", long_msg, "My Title")))
    code, out, _ = run(ws)
    assert code == 1
    lines = out.splitlines()
    assert lines[0] == "BLOCKED [snyk-agent-scan-skill-plugins-auth0-skills-auth0.json]: W012 (My Title)"
    assert lines[1] == "  " + "x" * 300
    assert len(lines) == 2


def test_stdout_format_ignored(ws):
    ignorable, urls = w012_real_url_issues()
    write_report(ws, report(ignorable[0]))
    code, out, _ = run(ws)
    assert code == 0
    assert re.fullmatch(
        r"IGNORED \[snyk-agent-scan-skill-plugins-auth0-skills-auth0\.json\]: W012 \(W012 title\) \u2014 .+\n", out)


def test_title_falls_back_to_code(ws):
    it = issue("W011", "m")
    del it["extra_data"]["title"]
    write_report(ws, report(it))
    code, out, _ = run(ws)
    assert code == 1 and "BLOCKED [" in out and ": W011 (W011)" in out


# ------------------------------------------------------------------ wiring

def test_workflow_runs_gate_after_scan_and_combine():
    text = WORKFLOW.read_text()
    steps = re.split(r"\n    - name: ", "\n" + text)
    names = [s.split("\n", 1)[0].strip() for s in steps[1:]]
    gate = [i for i, s in enumerate(steps[1:]) if "python3 scripts/check_snyk_findings.py" in s]
    scan = [i for i, s in enumerate(steps[1:]) if "snyk-agent-scan@" in s and "tee" in s]
    assert len(gate) == 1, names
    assert scan and scan[0] < gate[0]
    gate_step = steps[1 + gate[0]]
    assert "!cancelled()" in gate_step  # must still run if the scan step failed
    assert "continue-on-error" not in gate_step
    # Report files must be named like the gate expects.
    assert 'snyk-agent-scan-skill-${skill_name}.json' in text
    assert "tr '/' '-'" in text
