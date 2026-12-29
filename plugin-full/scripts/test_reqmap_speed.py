"""A speed fix that must not change an answer: the regex-literal lookback in the
JS mask (linear, same verdict as the anchored pattern it replaced).

    python -X utf8 -m unittest test_reqmap_speed -v
"""
import os
import re
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reqmap_engine import jsmask  # noqa: E402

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


if __name__ == "__main__":
    unittest.main()
