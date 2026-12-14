"""Chaos / fail-closed tests for scripts/check_snyk_findings.py.

Every case runs the real script in a subprocess (except the in-process
race test) and checks: no Python traceback, expected exit code, and that a
blocking finding is never swallowed.
Set SNYK_GATE_SCRIPT to test a different copy of the script.
"""
import importlib.util
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SCRIPT = Path(os.environ.get("SNYK_GATE_SCRIPT", REPO / "scripts" / "check_snyk_findings.py")).resolve()
IGNORE = ".snyk-agent-scan-ignore.json"
SKILL_FILE = "snyk-agent-scan-skill-plugins-auth0-skills-auth0.json"


def blocked_issue(code="W011", **kw):
    d = {"code": code, "message": "blocking finding", "extra_data": {"title": "T"}}
    d.update(kw)
    return d


def rep(*issues):
    return {"plugins/auth0/skills": {"issues": list(issues)}}


def run(ws, timeout=30):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPT)], cwd=ws, capture_output=True, timeout=timeout, env=env)
    out, err = r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    assert "Traceback" not in err, err[-2000:]
    assert r.returncode in (0, 1), (r.returncode, err[-500:])
    return r.returncode, out, err


def put(ws, name, content):
    p = Path(ws) / name
    if isinstance(content, bytes):
        p.write_bytes(content)
    elif isinstance(content, str):
        p.write_text(content, encoding="utf-8")
    else:
        p.write_text(json.dumps(content), encoding="utf-8")
    return p


# ------------------------------------------------------------- bad reports

BAD_REPORTS = {
    "empty": b"",
    "truncated": b'{"a": {"issues": [{"code": "W01',
    "binary": bytes(range(256)) * 4,
    "bom": b"\xef\xbb\xbf" + json.dumps(rep(blocked_issue())).encode(),
    "latin1": b'{"a": {"issues": [{"code": "W011", "message": "caf\xe9"}]}}',
    "whitespace": b"  \n\t ",
}


@pytest.mark.parametrize("name", BAD_REPORTS)
def test_unparseable_report_fails_closed(tmp_path, name):
    put(tmp_path, SKILL_FILE, BAD_REPORTS[name])
    code, out, _ = run(tmp_path)
    assert code == 1
    assert "ERROR" in out


@pytest.mark.parametrize("raw", ["null", "[]", "{}", "[1,2]", '"str"', "42", "true", "[null]", "[[]]"])
def test_odd_top_level_never_crashes(tmp_path, raw):
    put(tmp_path, SKILL_FILE, raw)
    code, _, _ = run(tmp_path)  # 0 (no findings) or 1 (ERROR) both acceptable
    if raw == "{}":
        assert code == 0


@pytest.mark.parametrize("raw", ["[1,2]", '"str"', "42"])
def test_garbage_top_level_is_not_silently_green_when_paired_with_real_finding(tmp_path, raw):
    put(tmp_path, SKILL_FILE, raw)
    put(tmp_path, "snyk-agent-scan-skill-plugins-auth0-skills-other.json", rep(blocked_issue()))
    assert run(tmp_path)[0] == 1


def test_top_level_list_of_dicts_is_scanned(tmp_path):
    put(tmp_path, SKILL_FILE, [{"issues": [blocked_issue()]}])
    assert run(tmp_path)[0] == 1


def test_issues_missing_or_null_means_no_findings(tmp_path):
    put(tmp_path, SKILL_FILE, {"x": {}})
    put(tmp_path, "snyk-agent-scan-skill-plugins-auth0-skills-b.json", {"x": {"issues": None}})
    assert run(tmp_path)[0] == 0


@pytest.mark.parametrize("issues", [{}, "abc", 5, {"code": "W011"}])
def test_issues_wrong_type_fails(tmp_path, issues):
    put(tmp_path, SKILL_FILE, {"x": {"issues": issues}})
    code, out, _ = run(tmp_path)
    assert code == 1 and "ERROR" in out


MALFORMED_ISSUES = {
    "missing_code": {"message": "m"},
    "code_null": {"code": None, "message": "m"},
    "code_int": {"code": 11, "message": "m"},
    "code_list": {"code": ["W011"], "message": "m"},
    "extra_data_null": {"code": "W001", "message": "m", "extra_data": None},
    "message_null": {"code": "W001", "message": None},
    "issue_is_string": "W011",
    "issue_is_null": None,
}


@pytest.mark.parametrize("name", MALFORMED_ISSUES)
def test_malformed_issue_alone_does_not_crash(tmp_path, name):
    put(tmp_path, SKILL_FILE, rep(MALFORMED_ISSUES[name]))
    run(tmp_path)  # exit 0 or 1, no traceback


@pytest.mark.parametrize("name", MALFORMED_ISSUES)
def test_malformed_issue_does_not_swallow_following_block(tmp_path, name):
    put(tmp_path, SKILL_FILE, rep(MALFORMED_ISSUES[name], blocked_issue()))
    code, _, _ = run(tmp_path)
    assert code == 1


@pytest.mark.parametrize("field,value", [
    ("extra_data", None), ("extra_data", "str"), ("extra_data", [1]), ("message", None), ("message", 5),
])
def test_blocking_issue_with_bad_optional_field_still_blocks(tmp_path, field, value):
    it = blocked_issue()
    it[field] = value
    put(tmp_path, SKILL_FILE, rep(it))
    assert run(tmp_path)[0] == 1


def test_unicode_rtl_nul_message_blocks(tmp_path):
    msg = "\u202eevil\u202c \x00 NUL \ud83d\ude00 \u05e9\u05dc\u05d5\u05dd \\u0000"
    put(tmp_path, SKILL_FILE, rep(blocked_issue(message=msg)))
    code, out, _ = run(tmp_path)
    assert code == 1 and "BLOCKED" in out


def test_10mb_message_blocks_and_truncates(tmp_path):
    put(tmp_path, SKILL_FILE, rep(blocked_issue(message="A" * (10 * 1024 * 1024))))
    t = time.time()
    code, out, _ = run(tmp_path, timeout=20)
    assert code == 1
    assert len(out) < 2000, "message must be truncated in output"
    assert time.time() - t < 15


def test_10mb_message_with_message_pattern_ignore_still_fast(tmp_path):
    put(tmp_path, SKILL_FILE, rep(blocked_issue(message="A" * (10 * 1024 * 1024))))
    put(tmp_path, IGNORE, [{"code": "W011", "message_pattern": "needle", "reason": "r"}])
    t = time.time()
    assert run(tmp_path, timeout=20)[0] == 1
    assert time.time() - t < 15


def test_2000_clean_files(tmp_path):
    for i in range(2000):
        put(tmp_path, f"snyk-agent-scan-skill-plugins-p-skills-s{i}.json", rep({"code": "W001", "message": "m"}))
    t = time.time()
    code, out, _ = run(tmp_path, timeout=25)
    assert code == 0 and "BLOCKED" not in out
    assert time.time() - t < 20


def test_2000_files_one_blocking_is_not_lost(tmp_path):
    for i in range(2000):
        bad = i == 1337
        put(tmp_path, f"snyk-agent-scan-skill-plugins-p-skills-s{i}.json",
            rep(blocked_issue() if bad else {"code": "W001", "message": "m"}))
    code, out, _ = run(tmp_path, timeout=25)
    assert code == 1
    assert out.count("BLOCKED [") == 1 and "s1337.json" in out


@pytest.mark.skipif(os.geteuid() == 0, reason="root ignores file modes")
def test_unreadable_report_fails_closed(tmp_path):
    p = put(tmp_path, SKILL_FILE, rep(blocked_issue()))
    p.chmod(0)
    try:
        code, out, _ = run(tmp_path)
    finally:
        p.chmod(0o600)
    assert code == 1 and "ERROR" in out


def test_directory_named_like_report(tmp_path):
    (tmp_path / SKILL_FILE).mkdir()
    run(tmp_path)  # no traceback, 0 or 1


def test_directory_named_like_report_does_not_hide_other_block(tmp_path):
    (tmp_path / SKILL_FILE).mkdir()
    put(tmp_path, "snyk-agent-scan-skill-plugins-auth0-skills-b.json", rep(blocked_issue()))
    assert run(tmp_path)[0] == 1


def test_symlink_loop(tmp_path):
    os.symlink(SKILL_FILE, tmp_path / SKILL_FILE)
    code, _, _ = run(tmp_path)
    assert code in (0, 1)


def test_dangling_symlink_with_other_block(tmp_path):
    os.symlink(tmp_path / "nope.json", tmp_path / SKILL_FILE)
    put(tmp_path, "snyk-agent-scan-skill-plugins-auth0-skills-b.json", rep(blocked_issue()))
    assert run(tmp_path)[0] == 1


# ------------------------------------------------------------- ignore file

def test_missing_ignore_file_is_empty_list(tmp_path):
    put(tmp_path, SKILL_FILE, rep(blocked_issue()))
    assert run(tmp_path)[0] == 1
    (tmp_path / SKILL_FILE).unlink()
    assert run(tmp_path)[0] == 0


BAD_IGNORES = {
    "empty": b"",
    "invalid_json": b"[{",
    "dict": b"{}",
    "null": b"null",
    "string": b'"x"',
    "list_of_strings": b'["a", "b"]',
    "list_of_null": b"[null]",
    "list_of_lists": b"[[]]",
    "binary": bytes(range(128, 256)),
}


@pytest.mark.parametrize("name", BAD_IGNORES)
def test_malformed_ignore_file_fails_even_on_clean_reports(tmp_path, name):
    put(tmp_path, SKILL_FILE, rep())
    put(tmp_path, IGNORE, BAD_IGNORES[name])
    code, out, err = run(tmp_path)
    assert code == 1
    assert out.strip() or err.strip(), "must print an error"


@pytest.mark.parametrize("name", BAD_IGNORES)
def test_malformed_ignore_file_never_unblocks(tmp_path, name):
    put(tmp_path, SKILL_FILE, rep(blocked_issue("W012", message="https://x.example/y")))
    put(tmp_path, IGNORE, BAD_IGNORES[name])
    assert run(tmp_path)[0] == 1


def test_ignore_entry_with_non_string_fields(tmp_path):
    put(tmp_path, SKILL_FILE, rep(blocked_issue("W012", message="https://x.example/y")))
    put(tmp_path, IGNORE, [{"code": "W012", "url": 5, "url_pattern": ["x"], "message_pattern": {}, "reason": None}])
    assert run(tmp_path)[0] == 1


def test_ignore_entry_code_null_or_missing(tmp_path):
    put(tmp_path, SKILL_FILE, rep(blocked_issue("W012", message="https://x.example/y")))
    put(tmp_path, IGNORE, [{"code": None, "url_pattern": ".*"}, {"url_pattern": ".*"}, {}])
    assert run(tmp_path)[0] == 1


# Beyond spec: on the old script a string `skills` was a substring test
# (skills:"auth0" also matched skill "auth"). Expected: exact match / list-of-one.
def test_skills_as_string_does_not_substring_match(tmp_path):
    name = "snyk-agent-scan-skill-plugins-auth0-skills-auth.json"  # skill == "auth"
    put(tmp_path, name, rep(blocked_issue("W012", message="https://x.example/y")))
    put(tmp_path, IGNORE, [{"code": "W012", "skills": "auth0", "url": "https://x.example/y", "reason": "r"}])
    assert run(tmp_path)[0] == 1


@pytest.mark.parametrize("skills", ["auth0", {"auth0": 1}, [None], [["auth0"]]])
def test_skills_odd_types_never_crash(tmp_path, skills):
    put(tmp_path, SKILL_FILE, rep(blocked_issue("W012", message="https://x.example/y")))
    put(tmp_path, IGNORE, [{"code": "W012", "skills": skills, "url": "https://x.example/y", "reason": "r"}])
    run(tmp_path)


def test_skills_int_never_crashes(tmp_path):
    put(tmp_path, SKILL_FILE, rep(blocked_issue("W012", message="https://x.example/y")))
    put(tmp_path, IGNORE, [{"code": "W012", "skills": 7, "url": "https://x.example/y", "reason": "r"}])
    assert run(tmp_path)[0] == 1


def test_redos_pattern_fails_closed_via_timeout(tmp_path, monkeypatch):
    """Catastrophic regex `(a+)+$` vs 40 'a's + a non-matching tail.

    stdlib re has no timeout; the script arms SIGALRM (SNYK_GATE_TIMEOUT) and
    exits 1 instead of hanging the CI job.
    """
    if not hasattr(signal, "SIGALRM"):
        pytest.skip("no SIGALRM on this platform")
    monkeypatch.setenv("SNYK_GATE_TIMEOUT", "2")
    put(tmp_path, SKILL_FILE, rep(blocked_issue("W012", message="a" * 40 + "!")))
    put(tmp_path, IGNORE, [{"code": "W012", "url_pattern": "(a+)+$", "reason": "r"}])
    code, out, _ = run(tmp_path, timeout=15)
    assert code == 1  # pattern cannot match the tail -> stays blocked


def test_url_pattern_invalid_regex_is_fail_closed_with_warning(tmp_path):
    put(tmp_path, SKILL_FILE, rep(blocked_issue("W012", message="https://x.example/y")))
    put(tmp_path, IGNORE, [{"code": "W012", "url_pattern": "[", "reason": "r"}])
    code, out, err = run(tmp_path)
    assert code == 1
    assert "BLOCKED" in out
    assert "WARN [ignore-file]" in out + err


def test_message_pattern_invalid_regex_is_fail_closed_with_warning(tmp_path):
    put(tmp_path, SKILL_FILE, rep(blocked_issue("W011")))
    put(tmp_path, IGNORE, [{"code": "W011", "message_pattern": "(", "reason": "r"}])
    code, out, err = run(tmp_path)
    assert code == 1 and "BLOCKED" in out
    assert "WARN [ignore-file]" in out + err


def test_invalid_regex_entry_does_not_disable_later_valid_entries(tmp_path):
    put(tmp_path, SKILL_FILE, rep(blocked_issue("W011", message="logs list")))
    put(tmp_path, IGNORE, [
        {"code": "W011", "message_pattern": "[", "reason": "bad"},
        {"code": "W011", "message_pattern": "logs list", "reason": "good"},
    ])
    code, out, _ = run(tmp_path)
    assert code == 0 and "IGNORED" in out and "good" in out


def test_match_everything_pattern_scoped_to_other_skill_does_not_leak(tmp_path):
    put(tmp_path, SKILL_FILE, rep(blocked_issue("W011"), blocked_issue("W012", message="https://x.example/y")))
    put(tmp_path, IGNORE, [
        {"code": "W011", "skills": ["auth0-expo"], "message_pattern": ".*", "reason": "r"},
        {"code": "W012", "skills": ["auth0-expo"], "url_pattern": ".*", "reason": "r"},
    ])
    code, out, _ = run(tmp_path)
    assert code == 1 and out.count("BLOCKED [") == 2 and "IGNORED" not in out


def test_match_everything_pattern_unscoped_is_honoured_but_only_for_its_code(tmp_path):
    put(tmp_path, SKILL_FILE, rep(blocked_issue("W011"), blocked_issue("W013")))
    put(tmp_path, IGNORE, [{"code": "W011", "message_pattern": ".*", "reason": "all w011"}])
    code, out, _ = run(tmp_path)
    assert code == 1
    assert "IGNORED [" in out and ": W011" in out and "BLOCKED [" in out and ": W013" in out


def test_duplicate_ignore_entries(tmp_path):
    put(tmp_path, SKILL_FILE, rep(blocked_issue("W011", message="logs list")))
    e = {"code": "W011", "message_pattern": "logs list", "reason": "dup"}
    put(tmp_path, IGNORE, [e, dict(e), dict(e)])
    code, out, _ = run(tmp_path)
    assert code == 0 and out.count("IGNORED [") == 1


def test_huge_ignore_file_many_entries(tmp_path):
    put(tmp_path, SKILL_FILE, rep(blocked_issue("W011", message="needle")))
    entries = [{"code": "W011", "message_pattern": f"nomatch{i}", "reason": "r"} for i in range(20000)]
    entries.append({"code": "W011", "message_pattern": "needle", "reason": "last"})
    put(tmp_path, IGNORE, entries)
    t = time.time()
    code, out, _ = run(tmp_path, timeout=20)
    assert code == 0 and "last" in out
    assert time.time() - t < 15


# ------------------------------------------------- in-process FS races

def _load_module():
    spec = importlib.util.spec_from_file_location("check_snyk_findings_under_test", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_report_deleted_between_glob_and_open(tmp_path, monkeypatch):
    mod = _load_module()
    monkeypatch.chdir(tmp_path)
    gone = SKILL_FILE
    monkeypatch.setattr(mod.glob, "glob", lambda pattern: [gone])
    assert not (tmp_path / gone).exists()
    assert mod.check_findings(ignores=[]) is True  # unreadable report => fail closed


def test_race_does_not_hide_remaining_blocks(tmp_path, monkeypatch, capsys):
    mod = _load_module()
    monkeypatch.chdir(tmp_path)
    real = put(tmp_path, "snyk-agent-scan-skill-plugins-auth0-skills-b.json", rep(blocked_issue()))
    monkeypatch.setattr(mod.glob, "glob", lambda pattern: ["snyk-agent-scan-skill-plugins-auth0-skills-a.json", real.name])
    assert mod.check_findings(ignores=[]) is True
    out = capsys.readouterr().out
    assert "ERROR" in out and "BLOCKED [snyk-agent-scan-skill-plugins-auth0-skills-b.json]" in out


def test_cwd_without_ignore_file_and_reports(tmp_path):
    assert run(tmp_path)[0] == 0


def test_script_is_run_from_other_cwd_with_relative_globs(tmp_path):
    """Gate globs relative to CWD, not to the script location."""
    sub = tmp_path / "sub"
    sub.mkdir()
    put(tmp_path, SKILL_FILE, rep(blocked_issue()))
    assert run(sub)[0] == 0   # no reports in CWD
    assert run(tmp_path)[0] == 1


def test_scan_result_error_fails_gate(tmp_path):
    put(tmp_path, SKILL_FILE, {"p": {"issues": [], "error": {"message": "scan failed"}}})
    code, out, _ = run(tmp_path)
    assert code == 1 and "ERROR" in out


@pytest.mark.parametrize("skills", [[], {}, 0, 7])
def test_empty_or_invalid_skills_entry_is_skipped_not_global(tmp_path, skills):
    put(tmp_path, SKILL_FILE, rep(blocked_issue("W012", message="https://x.example/y")))
    put(tmp_path, IGNORE, [{"code": "W012", "skills": skills, "url": "https://x.example/y", "reason": "r"}])
    assert run(tmp_path)[0] == 1
