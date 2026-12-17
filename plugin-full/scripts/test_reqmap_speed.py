"""Speed fixes that must not change an answer: the regex-literal lookback in the
JS mask (linear, same verdict as the anchored pattern it replaced) and one
design review per `sync` (the advisory tail reuses the map's summary).

    python -X utf8 -m unittest test_reqmap_speed -v
"""
import io
import os
import re
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reqmap as R  # noqa: E402
from reqmap_engine import design_report, jsmask  # noqa: E402
from test_reqmap_common import _ac_body, _write, tag  # noqa: E402

# The pattern `_regex_before` replaced, kept here as the oracle.
ORACLE = re.compile(r"(?:^|[(,=:\[!&|?{};+\-*%<>~^]|\breturn|\btypeof)\s*$")

FIXTURES = [
    "const half = total / 2;",
    "const re = /ab+c/i.test(name);",
    "if (!/^\\d+$/.test(code)) return /x/;",
    "return /y/", "returns / 2", "xreturn /x/", "_return /x/", "typeof /x/",
    "  /lead/", "(/a/)", "a\u00a0/ b", "\u00e9return /x/", "1return /x/",
    "x = a /b/ c", "arr[i] / arr[j] / 3", "url = 'a/b' + c / d",
    "\treturn\t\t/t/", "", "/", "  ", "x/", "obj.return /x/", "{ /x/ }",
]


class RegexBefore(unittest.TestCase):  # tested-by: REQ-SCAN-992 @unit
    def test_same_verdict_as_the_anchored_pattern(self):
        n = 0
        for s in FIXTURES:
            for j, ch in enumerate(s):
                if ch == "/":
                    n += 1
                    self.assertEqual(jsmask._regex_before(s, j), bool(ORACLE.search(s, 0, j)),
                                     (s, j))
        self.assertGreater(n, 25)

    def test_the_old_pattern_is_no_longer_in_the_engine(self):
        self.assertFalse(hasattr(jsmask, "_REGEX_BEFORE_RE"))

    def test_a_long_line_with_many_slashes_is_linear(self):
        line = ("a = b / c; " * 5000).ljust(200_000, " ")
        t0 = time.perf_counter()
        jsmask.strip_js_strings(line, False)
        self.assertLess(time.perf_counter() - t0, 1.0)


class DesignSeesEdits(unittest.TestCase):
    def test_a_second_call_in_the_same_process_reads_the_tree_again(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(R._design_summary(d))
            _write(os.path.join(d, "dirty.py"), "def go():\n    return 1\n")
            self.assertEqual(R._design_summary(d)["files"], 1)
            _write(os.path.join(d, "bad.py"), "def (:\n    pass\n")
            self.assertEqual(R._design_summary(d).get("unparsed"), ["bad.py"])
            os.remove(os.path.join(d, "bad.py"))
            self.assertNotIn("unparsed", R._design_summary(d))
            os.remove(os.path.join(d, "dirty.py"))
            self.assertIsNone(R._design_summary(d))


class SyncReviewsDesignOnce(unittest.TestCase):
    def test_a_passing_sync_reviews_the_tree_once_and_still_prints_the_line(self):
        with tempfile.TemporaryDirectory() as d:
            reqs_dir = os.path.join(d, "requirements")
            _write(os.path.join(reqs_dir, "A-FOO-001.md"),
                   "---\nid: A-FOO-001\nstatus: confirmed\nlayer: bus\n---\n\n" + _ac_body())
            _write(os.path.join(d, "a.py"), tag("A-FOO-001") + "\nclass Box:\n    pass\n")
            real, calls = design_report._design_findings, []

            def counted(*a, **k):
                calls.append(a)
                return real(*a, **k)
            old_argv, out = sys.argv, io.StringIO()
            sys.argv = ["reqmap", "sync", "--root", d, "--code", d]
            try:
                with mock.patch.object(design_report, "_design_findings", counted), \
                        redirect_stdout(out), redirect_stderr(io.StringIO()):
                    rc = R.main()
            finally:
                sys.argv = old_argv
            self.assertEqual(rc, 0, out.getvalue())
            self.assertEqual(len(calls), 1)
            # the advisory line is the same one a direct review would print
            from reqmap_engine.audittail import _design_candidate_line
            expected = _design_candidate_line(d, reqs_dir)
            if expected:
                self.assertIn(expected, out.getvalue())


if __name__ == "__main__":
    unittest.main()
