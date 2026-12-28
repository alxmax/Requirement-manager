"""`gate --results`: a JUnit XML report read against the `verifies:` tags.

Part of the `test_reqmap` suite — run it through the aggregator
(`python scripts/test_reqmap.py`), or on its own with
`python -m unittest test_reqmap_results`.
"""
import json
import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_reqmap_refusals import _run
from test_reqmap_since import _Repo

V = "verifies" + ": PAY-A-001#CASE-"
ENDS = {"failed": "<failure message='no'/>", "skipped": "<skipped/>", "passed": ""}


def case(name, classname="", end="passed", **extra):
    more = "".join(" {}='{}'".format(k, v) for k, v in extra.items())
    return "<testcase name='{}' classname='{}'{}>{}</testcase>".format(
        name, classname, more, ENDS[end])


class _Results(_Repo):
    def spec_cases(self, count):
        text = "".join("CASE-{0} — c{0}\n  Given  a\n  When   b\n  Then   c\n\n".format(n + 1)
                       for n in range(count))
        self.put("requirements/PAY-A-001.md",
                 "---\nid: PAY-A-001\nstatus: confirmed\nlayer: feature\nowner: me\n---\n\n"
                 "# Pay\n\n## Description\n- `pay` pays.\n\n## Cases\n" + text)
        self.put("pay.py", "# " + "implements: PAY-A-001\ndef pay():\n    return 1\n")

    def report(self, *cases, path="out/r.xml"):
        self.put(path, "<testsuites><testsuite name='s'>" + "".join(cases)
                 + "</testsuite></testsuites>")

    def gate(self, *flags, results="out/r.xml"):
        return _run(self.d, "gate", "--no-map-check", "--no-lint", "--results", results, *flags)

    def statuses(self):
        r = self.gate("--json")
        self.assertEqual(0, r.returncode, r.stderr)
        return [c["status"] for c in json.loads(r.stdout)["results"]["cases"]]


# tested-by: ARCH-TESTRESULT-085 @integration
class Matching(_Results):  # tested-by: REQ-TESTRESULT-1218 @unit
    PY = ("import unittest\n\n\nclass T(unittest.TestCase):\n"
          "    def test_a(self):  # {0}1\n        pass\n\n"
          "    # {0}2\n    def test_b(self):\n        pass\n\n"
          "    def test_c(self):\n        x = 1  # {0}3\n\n"
          "    def test_d(self):  # {0}4\n        pass\n").format(V)

    def test_the_four_answers(self):  # verifies: REQ-TESTRESULT-1218#CASE-1
        self.spec_cases(5)
        self.put("tests/test_pay.py", self.PY)
        self.report(case("test_a", "tests.test_pay.T"),
                    case("test_b", "tests.test_pay.T", "failed"),
                    case("test_c", "tests.test_pay.T", "skipped"))
        self.assertEqual(["passed", "failed", "skipped", "not in the report", "no test"],
                         self.statuses())
        # verifies: ARCH-TESTRESULT-085#CASE-1
        r = self.gate()
        self.assertEqual(0, r.returncode)
        self.assertIn("  failed  PAY-A-001#CASE-2  tests/test_pay.py:8  T.test_b\n", r.stdout)
        self.assertIn("5 case(s) of confirmed requirements: 1 no test, 1 passed, 1 skipped, "
                      "1 not in the report, 1 failed\n", r.stdout)
        self.assertTrue(r.stdout.strip().splitlines()[-1].startswith("gate: PASS"))

    def test_the_worst_parameter_counts(self):  # verifies: REQ-TESTRESULT-1218#CASE-2
        self.spec_cases(1)
        self.put("test_pay.py", "def test_p(n):  # {}1\n    pass\n".format(V))
        self.report(case("test_p[1]", "test_pay"), case("test_p[2]", "test_pay", "failed"))
        self.assertEqual(["failed"], self.statuses())

    def test_a_namesake_elsewhere_is_no_match(self):  # verifies: REQ-TESTRESULT-1218#CASE-3
        self.spec_cases(1)
        self.put("test_pay.py", "def test_a():  # {}1\n    pass\n".format(V))
        self.report(case("test_a", "test_other"), case("test_ab", "test_pay"))
        self.assertEqual(["not in the report"], self.statuses())

    def test_the_longer_path_wins(self):
        self.spec_cases(1)
        self.put("a/test_pay.py", "def test_a():  # {}1\n    pass\n".format(V))
        self.report(case("test_a", "a.test_pay"), case("test_a", "b.test_pay", "failed"))
        self.assertEqual(["passed"], self.statuses())

    def test_two_that_fit_are_unclear(self):  # verifies: REQ-TESTRESULT-1218#CASE-4
        self.spec_cases(2)
        self.put("a/test_pay.py", "class T:\n    def test_a(self):  # {0}1\n        pass\n\n\n"
                 "def helper():  # {0}2\n    pass\n".format(V))
        self.report(case("test_a", "x.a.test_pay.T"), case("test_a", "y.a.test_pay.T"))
        self.assertEqual(["unclear", "unclear"], self.statuses())

    def test_a_tag_on_a_helper_inside_a_test(self):
        self.spec_cases(2)
        self.put("test_pay.py", "class TestT:\n    def test_a(self):\n        # {0}1\n"
                 "        class Deny:\n            pass\n        Deny()\n\n"
                 "    def setUp(self):  # {0}2\n        pass\n".format(V))
        self.report(case("test_a", "test_pay.TestT"))
        self.assertEqual(["passed", "unclear"], self.statuses())

    def test_a_tag_on_a_class_speaks_for_its_tests(self):
        self.spec_cases(1)
        self.put("test_pay.py", "class T:  # {}1\n    def test_a(self):\n        pass\n".format(V))
        self.report(case("test_a", "test_pay.T"), case("test_b", "test_pay.T", "skipped"),
                    case("test_c", "test_pay.U", "failed"))
        self.assertEqual(["skipped"], self.statuses())

    def test_google_test_and_javascript(self):  # verifies: REQ-TESTRESULT-1218#CASE-5
        self.spec_cases(3)
        self.put("delay_test.cpp", "// {0}1\nTEST(Delay, Edge) {{\n  EXPECT_TRUE(1);\n}}\n\n"
                 "TEST_P(Range, Low) {{\n  EXPECT_TRUE(1);  // {0}2\n}}\n".format(V))
        self.put("web/a.test.mjs", "// {}3\ntest(\"opens late\", () => {{}});\n".format(V))
        self.report(case("Edge", "Delay"), case("Edge", "Other", "failed"),
                    case("Low/0", "All/Range"), case("Low/1", "All/Range", "skipped"),
                    case("door opens late", "test", file="C:\\w\\web\\a.test.mjs"),
                    case("opens late", "test", "failed", file="/w/web/b.test.mjs"))
        self.assertEqual(["passed", "skipped", "passed"], self.statuses())

    def test_a_tag_in_a_body_is_not_the_next_test(self):  # verifies: REQ-TESTRESULT-1218#CASE-6
        self.spec_cases(1)
        self.put("a.test.mjs", "test(\"one\", () => {{\n  // {}1\n  run();\n}});\n"
                 "test(\"two\", () => {{}});\n".format(V))
        self.report(*[case(n, "test", end, file="/w/a.test.mjs")
                      for n, end in (("one", "failed"), ("two", "passed"))])
        self.assertEqual(["failed"], self.statuses())


class NoBorrowedPass(_Results):  # tested-by: REQ-TESTRESULT-1218 @unit
    """A pass that belongs to another test is never given to this one."""

    def test_python_function_method_and_nested_class(self):
        self.spec_cases(3)
        self.put("test_pay.py", "def test_a():  # {0}1\n    pass\n\n\nclass T:\n"
                 "    def test_b(self):  # {0}2\n        pass\n\n"
                 "    class In:\n        def test_c(self):  # {0}3\n"
                 "            pass\n".format(V))
        self.report(case("test_a", "test_pay.Other"), case("test_b", "test_pay.Out.T"),
                    case("test_c", "test_pay.T.In"))
        self.assertEqual(["not in the report", "not in the report", "passed"], self.statuses())

    def test_the_same_file_name_in_another_folder(self):
        self.spec_cases(2)
        self.put("a/test_pay.py", "def test_a():  # {}1\n    pass\n".format(V))
        self.put("web/a.test.mjs", "test(\"opens\", () => {{}});  // {}2\n".format(V))
        self.report(case("test_a", "b.test_pay"), case("opens", "test", file="/w/lib/a.test.mjs"))
        self.assertEqual(["not in the report"] * 2, self.statuses())

    def test_a_helper_after_a_test_is_no_test(self):
        self.spec_cases(5)
        self.put("d_test.cpp", "TEST(Delay, Edge)\n{{\n#ifdef X\n  // {0}1\n#endif\n  go();\n}}\n\n"
                 "void helper() {{\n  go();  // {0}2\n}}\n".format(V))
        self.put("a.test.mjs", "test(\"one\", () => {{\n  run();\n}});\n"
                 "function helper() {{\n  run();  // {0}3\n}}\n"
                 "test(\"out\", async (t) => {{\n  await t.test(\"in\", () => {{\n    run();\n"
                 "  }});\n  run();  // {0}4\n}});  // {0}5\n".format(V))
        self.report(case("Edge", "Delay"), *[case(n, "test", file="/w/a.test.mjs")
                                             for n in ("one", "out")])
        self.assertEqual(["passed", "unclear", "unclear", "passed", "passed"], self.statuses())

    def test_every_type_of_a_typed_test_counts(self):
        self.spec_cases(2)
        self.put("d_test.cpp", "TYPED_TEST(Delay, Edge) {{  // {0}1\n}}\n\n"
                 "TYPED_TEST(Delay, Low) {{  // {0}2\n}}\n".format(V))
        self.report(case("Edge", "Delay/0"), case("Edge", "Delay/1", "failed"),
                    case("Low", "Delay/0"), case("Low", "Delay/1"))
        self.assertEqual(["failed", "passed"], self.statuses())

    JS = ("describe(\"door\", () => {{\n  test(\"opens\", () => {{}});  // {0}1\n}});\n"
          "describe(\"gate\", () => {{\n  test(\"opens\", () => {{}});  // {0}2\n}});\n"
          "test(\"opens\", () => {{}});  // {0}3\n").format(V)

    def test_two_describe_blocks_with_one_title(self):
        self.spec_cases(3)
        self.put("a.test.mjs", self.JS)
        at = {"file": "/w/a.test.mjs"}
        for name in ("gate opens", "gate &gt; opens"):      # Jest, Vitest
            with self.subTest(name):
                self.report(case(name, "x", **at))
                self.assertEqual(["unclear", "passed", "unclear"], self.statuses())
        self.put("out/r.xml", "<testsuites><testsuite name='gate'>" + case("opens", "test", **at)
                 + "</testsuite><testsuite name='door'>" + case("opens", "test", "failed", **at)
                 + "</testsuite>" + case("opens", "test", "skipped", **at) + "</testsuites>")
        self.assertEqual(["failed", "passed", "skipped"], self.statuses())      # node

    def test_javascript_with_no_file_named(self):
        self.spec_cases(2)
        self.put("a.test.mjs", "test(\"shuts\", () => {{}});  // {0}1\n"
                 "describe(\"door\", () => {{\n  test(\"opens\", () => {{}});  // {0}2\n"
                 "}});\n".format(V))
        self.report(case("shuts", "x"), case("door opens", "door"))
        self.assertEqual(["unclear", "passed"], self.statuses())


class Reading(_Results):  # tested-by: REQ-TESTRESULT-1217 @unit
    def setUp(self):
        super().setUp()
        self.spec_cases(1)
        self.put("test_pay.py", "def test_a():  # {}1\n    pass\n".format(V))

    def test_a_folder(self):  # verifies: REQ-TESTRESULT-1217#CASE-1
        self.report(case("test_a", "test_pay"))
        self.report(case("test_z", "test_z"), path="out/z.xml")
        self.put("out/coverage.xml", "<coverage/>")
        r = self.gate(results="out")
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn("Test results: 2 test(s)", r.stdout)

    def test_what_cannot_be_read(self):  # verifies: REQ-TESTRESULT-1217#CASE-2
        self.put("out/broken.xml", "<testsuites><testsuite>")
        self.put("out/doc.xml", "<!DOCTYPE x [<!ENTITY a 'b'>]><testsuites>"
                 + case("test_a", "test_pay") + "</testsuites>")
        self.put("out/other.xml", "<coverage/>")
        self.report(path="out/empty.xml")
        for name in ("missing", "broken", "doc", "other", "empty"):
            with self.subTest(name):
                r = self.gate(results="out/{}.xml".format(name))
                self.assertEqual(2, r.returncode)
                self.assertIn("gate --results: ", r.stderr)
                self.assertNotIn("gate: ", r.stdout)

    def test_a_document_type_in_a_message_is_text(self):
        self.put("out/r.xml", "<testsuites><testcase name='test_a' classname='test_pay'><failure>"
                 "<![CDATA[<!DOCTYPE html>]]></failure></testcase></testsuites>")
        self.assertEqual(["failed"], self.statuses())

    def test_flags_that_do_not_go_together(self):  # verifies: REQ-TESTRESULT-1217#CASE-3
        self.report(case("test_a", "test_pay"))
        self.assertEqual(2, _run(self.d, "gate", "--results-commit", "HEAD").returncode)
        self.assertEqual(2, self.gate("--risk").returncode)

    def test_json(self):  # verifies: REQ-TESTRESULT-1217#CASE-4
        self.report(case("test_a", "test_pay", "failed"))
        doc = json.loads(self.gate("--json").stdout)
        self.assertTrue(doc["ok"])
        self.assertEqual(1, doc["results"]["counts"]["failed"])
        self.assertEqual([{"id": "PAY-A-001", "case": "CASE-1", "status": "failed", "tests": [
            {"loc": "test_pay.py:1", "name": "test_a", "status": "failed"}]}],
            doc["results"]["cases"])
        self.assertNotIn("results", json.loads(_run(self.d, "gate", "--json").stdout))


class Commit(_Results):  # tested-by: REQ-TESTRESULT-1219 @unit
    def setUp(self):
        super().setUp()
        self.spec_cases(1)
        self.put("test_pay.py", "def test_a():  # {}1\n    pass\n".format(V))
        self.git("init", "-q", "-b", "main")
        self.commit()
        self.report(case("test_a", "test_pay"))
        self.sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.d, check=True,
                                  capture_output=True, text=True).stdout.strip()

    def test_current_edited_old(self):  # verifies: REQ-TESTRESULT-1219#CASE-1
        self.assertIn("run on {}, the code here".format(self.sha[:12]),
                      self.gate("--results-commit", self.sha).stdout)
        self.put("pay.py", "# " + "implements: PAY-A-001\ndef pay():\n    return 2\n")
        self.assertIn("Files changed since", self.gate("--results-commit", self.sha).stdout)
        self.commit()
        self.assertIn("OLD: run on " + self.sha[:12],
                      self.gate("--results-commit", self.sha).stdout)

    def test_unstated_and_unknown(self):  # verifies: REQ-TESTRESULT-1219#CASE-2
        self.assertIn("commit not stated", self.gate().stdout)
        self.assertIn("this clone does not have",
                      self.gate("--results-commit", "f" * 40).stdout)


class LongList(_Results):
    def test_ten_then_the_rest(self):  # verifies: REQ-TESTRESULT-1219#CASE-3
        self.spec_cases(12)
        self.put("test_pay.py", "".join("def test_a{0}():  # {1}{0}\n    pass\n\n\n".format(
            n + 1, V) for n in range(12)))
        self.report(*[case("test_a{}".format(n + 1), "test_pay", "failed") for n in range(12)])
        out = self.gate().stdout
        self.assertEqual(10, out.count("  failed  PAY-A-001#"))
        self.assertIn("\n  ... 2 more\n", out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
