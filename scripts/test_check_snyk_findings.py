import contextlib, io, json, os, tempfile, unittest
from pathlib import Path
from check_snyk_findings import (BLOCKING, load_ignores, ignored_reason,
                                 check_findings)

SKILL_FILE = 'snyk-agent-scan-skill-plugins-auth0-skills-auth0-expo.json'


def _report(*issues):
    return {'/some/path': {'issues': list(issues)}}


def _issue(code, message='msg', **extra):
    return {'code': code, 'message': message, 'extra_data': extra}


class _TmpCwd(unittest.TestCase):
    def setUp(self):
        self._old = os.getcwd()
        self._tmp = tempfile.TemporaryDirectory()
        os.chdir(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)
        self.addCleanup(os.chdir, self._old)

    def write(self, name, data):
        Path(name).write_text(data if isinstance(data, str) else json.dumps(data))

    def run_check(self, ignores=None):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            failed = check_findings(ignores=[] if ignores is None else ignores)
        return failed, out.getvalue()


class TestBlocking(unittest.TestCase):
    def test_blocked_codes(self):
        for c in ['E001', 'E123', 'W007', 'W008', 'W011', 'W012', 'W013']:
            self.assertTrue(BLOCKING.match(c), c)

    def test_not_blocked_codes(self):
        for c in ['W001', 'W009', 'W010', 'W014', 'X011', 'W0110', '', 'E']:
            self.assertFalse(BLOCKING.match(c), c)


class TestIgnoredReason(unittest.TestCase):
    def test_url_exact_with_boundary(self):
        ig = [{'code': 'W012', 'url': 'https://a.com/x', 'reason': 'r'}]
        self.assertEqual(ignored_reason('W012', 'see https://a.com/x now', ig), 'r')
        self.assertIsNone(ignored_reason('W012', 'see https://a.com/xyz', ig))

    def test_url_pattern(self):
        ig = [{'code': 'W012', 'url_pattern': r'a\.com/.*', 'reason': 'r'}]
        self.assertEqual(ignored_reason('W012', 'https://a.com/q', ig), 'r')
        self.assertIsNone(ignored_reason('W012', 'https://b.com/q', ig))

    def test_message_pattern(self):
        ig = [{'code': 'W011', 'message_pattern': 'auth0 logs list', 'reason': 'r'}]
        self.assertEqual(ignored_reason('W011', 'runs auth0 logs list', ig), 'r')
        self.assertIsNone(ignored_reason('W011', 'something else', ig))

    def test_skills_scoping(self):
        ig = [{'code': 'W011', 'message_pattern': '.', 'skills': ['auth0-expo'], 'reason': 'r'}]
        self.assertEqual(ignored_reason('W011', 'm', ig, skill='auth0-expo'), 'r')
        self.assertIsNone(ignored_reason('W011', 'm', ig, skill='other'))
        self.assertIsNone(ignored_reason('W011', 'm', ig))

    def test_skills_as_string_is_not_substring_match(self):
        ig = [{'code': 'W011', 'message_pattern': '.', 'skills': 'auth0-expo'}]
        self.assertIsNone(ignored_reason('W011', 'm', ig, skill='auth0'))

    def test_code_mismatch(self):
        ig = [{'code': 'W012', 'message_pattern': '.'}]
        self.assertIsNone(ignored_reason('W011', 'm', ig))

    def test_entry_without_matcher_matches_nothing(self):
        self.assertIsNone(ignored_reason('W011', 'm', [{'code': 'W011', 'reason': 'r'}]))

    def test_invalid_regex_warns_and_does_not_match(self):
        for key in ('url_pattern', 'message_pattern'):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                r = ignored_reason('W011', 'm', [{'code': 'W011', key: '['}])
            self.assertIsNone(r)
            self.assertIn('WARN [ignore-file]', out.getvalue())


class TestLoadIgnores(_TmpCwd):
    def test_missing(self):
        self.assertEqual(load_ignores('nope.json'), [])

    def test_valid(self):
        self.write('i.json', [{'code': 'W011'}])
        self.assertEqual(load_ignores('i.json'), [{'code': 'W011'}])

    def test_malformed_exits_nonzero(self):
        for bad in ['{not json', '', '{}', '["x"]', '[1]']:
            self.write('i.json', bad)
            with contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(SystemExit) as cm:
                    load_ignores('i.json')
            self.assertNotEqual(cm.exception.code, 0, bad)


class TestCheckFindings(_TmpCwd):
    def test_w011_blocked(self):
        self.write(SKILL_FILE, _report(_issue('W011', 'third party', title='T')))
        failed, out = self.run_check()
        self.assertTrue(failed)
        self.assertIn(f'BLOCKED [{SKILL_FILE}]: W011 (T)', out)
        self.assertIn('  third party', out)

    def test_w013_blocked(self):
        self.write(SKILL_FILE, _report(_issue('W013', 'm')))
        self.assertTrue(self.run_check()[0])

    def test_w011_ignored_via_message_pattern(self):
        self.write(SKILL_FILE, _report(_issue('W011', 'auth0 logs list')))
        ig = [{'code': 'W011', 'message_pattern': 'logs list', 'reason': 'ok'}]
        failed, out = self.run_check(ig)
        self.assertFalse(failed)
        self.assertIn('IGNORED', out)
        self.assertIn('— ok', out)

    def test_non_blocking_passes(self):
        self.write(SKILL_FILE, _report(_issue('W001')))
        failed, out = self.run_check()
        self.assertFalse(failed)
        self.assertEqual(out, '')

    def test_skill_derived_from_filename(self):
        self.write(SKILL_FILE, _report(_issue('W011', 'm')))
        ig = [{'code': 'W011', 'message_pattern': 'm', 'skills': ['auth0-expo']}]
        self.assertFalse(self.run_check(ig)[0])
        ig = [{'code': 'W011', 'message_pattern': 'm', 'skills': ['auth0-react']}]
        self.assertTrue(self.run_check(ig)[0])

    def test_multiple_skills_one_blocked(self):
        self.write(SKILL_FILE, _report(_issue('W013')))
        self.write('snyk-agent-scan-skill-plugins-auth0-skills-auth0-react.json',
                   _report(_issue('W001')))
        failed, out = self.run_check()
        self.assertTrue(failed)
        self.assertEqual(out.count('BLOCKED'), 1)

    def test_combined_skipped(self):
        self.write('snyk-agent-scan-combined.json', '{"a":1}{"b":2}')
        failed, out = self.run_check()
        self.assertFalse(failed)
        self.assertNotIn('ERROR', out)

    def test_empty_glob(self):
        self.assertFalse(self.run_check()[0])

    def test_unparseable_report_fails(self):
        self.write(SKILL_FILE, '{trunc')
        failed, out = self.run_check()
        self.assertTrue(failed)
        self.assertIn('ERROR', out)

    def test_issues_null_or_missing_is_clean(self):
        self.write(SKILL_FILE, {'p': {'issues': None}, 'q': {}})
        self.assertFalse(self.run_check()[0])

    def test_malformed_shapes_fail_without_raising(self):
        for bad in ['null', '[1,2]', '"s"', '{"p": {"issues": {}}}', '{"p": 5}',
                    '{"p": {"issues": [1]}}']:
            self.write(SKILL_FILE, bad)
            failed, out = self.run_check()
            if bad == 'null':
                continue  # nothing to scan; must merely not raise
            self.assertTrue(failed, bad)
            self.assertIn('ERROR', out)

    def test_odd_issue_fields_do_not_raise(self):
        self.write(SKILL_FILE, {'p': {'issues': [
            {'code': None}, {'message': 'x'}, {'code': 11},
            {'code': 'W011', 'message': None, 'extra_data': None}]}})
        failed, out = self.run_check()
        self.assertTrue(failed)
        self.assertEqual(out.count('BLOCKED'), 1)


if __name__ == '__main__':
    unittest.main()
