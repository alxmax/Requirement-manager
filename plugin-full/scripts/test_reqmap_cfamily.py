"""C and C++ in an audit: which file is a test, what a code draft asks of a C
file, and a value a requirement states against the value its code defines.

Part of the `test_reqmap` suite — run it through the aggregator
(`python scripts/test_reqmap.py`), or on its own with
`python -m unittest test_reqmap_cfamily`.
"""
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reqmap as R
from reqmap_engine import tracecover as _tracecover
from reqmap_engine.bracedefs import c_def_spans_text
R.tracecover = _tracecover
from test_reqmap_common import _ROLE, _spec, _write

ENGINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reqmap.py")
CTAG = "// " + _ROLE + ": "


def _repo(test):
    d = tempfile.mkdtemp()
    test.addCleanup(shutil.rmtree, d, True)
    return d


class CFilesWithNoDraft(unittest.TestCase):  # tested-by: REQ-CANDIDATES-1222 @unit
    """`init` drafts a C or C++ file only when the file does something."""

    def _drafted(self, files):
        d = _repo(self)
        for rel, text in files.items():
            _write(os.path.join(d, *rel.split("/")), text)
        out = subprocess.run([sys.executable, "-X", "utf8", ENGINE, "init"], cwd=d,
                             capture_output=True, text=True, encoding="utf-8").stdout
        names = {f[6:-3] for f in os.listdir(os.path.join(d, "requirements"))
                 if f.startswith("DRAFT-")}
        return names, out

    def test_a_hyphen_in_a_test_directory(self):  # verifies: REQ-CANDIDATES-1222#CASE-1
        for rel in ("unit-test/stubs/app.c", "Unit-Tests/util.h"):
            self.assertTrue(R.tags._is_test_path(rel), rel)
        self.assertFalse(R.tags._is_test_path("unit-testing-guide/app.c"))

    def test_a_file_that_only_declares(self):  # verifies: REQ-CANDIDATES-1222#CASE-2
        names, out = self._drafted({
            "inc/ids.h": "#define A_ID 1\n/* if (x) { */\nenum e { ONE, TWO };\n",
            "inc/types.h": "typedef struct { int a; } t;\nint f(t *x);\n",
            "tables/t1.c": 'struct row r[] = {{1, "f() {"}, {2, "b"}};\n',
            "src/app.c": "int f(int a)\n{\n    return a;\n}\n",
            "SECURITY.md": "# Security\n\nWrite to us.\n"})
        self.assertEqual(names, {"SRC-APP"})
        self.assertIn("3 C or C++ file(s) hold no function", out)

    def test_every_form_of_a_function_is_drafted(self):  # verifies: REQ-CANDIDATES-1222#CASE-3
        names, _out = self._drafted({
            "a/old.c": "int f(a)\nint a;\n{\n  return a;\n}\n",
            "a/inline.h": "static inline int g(void) { return 1; }\n",
            "a/cls.hpp": "class C {\n public:\n  C(int a) : a_(a) {}\n  int a_;\n};\n",
            "a/arrow.hpp": "auto h(int a) -> decltype(a) const {\n  g(a);\n}\n",
            "a/limits.h": "#if N > 16\n#error N is at most 16\n#endif\n",
            "a/check.hpp": 'static_assert(N < 16, "N");\n'})
        self.assertEqual(names, {"A-OLD", "A-INLINE", "A-CLS", "A-ARROW", "A-LIMITS", "A-CHECK"})

    def test_a_skipped_file_is_not_a_gap(self):  # verifies: REQ-CANDIDATES-1222#CASE-4
        d = _repo(self)
        _write(os.path.join(d, "inc", "ids.h"), "#define A_ID 1\n" * 400)
        _write(os.path.join(d, "src", "app.c"), "int f(void)\n{\n    return 1;\n}\n")
        reqs = os.path.join(d, "requirements")
        self.assertEqual(R._scan_untagged(d, reqs), ["src/app.c"])
        self.assertEqual(R.orphan_code_files(d, set(), reqs), [])


class CppTestFiles(unittest.TestCase):  # tested-by: REQ-CANDIDATES-1141 @unit
    """A C/C++ test is known by GoogleTest's file names or by the framework
    it includes; a CamelCase `*Test` name alone is not enough."""

    def test_the_c_and_cpp_names_mark_a_test(self):  # verifies: REQ-CANDIDATES-1141#CASE-1
        for rel in ("src/brake_test.cc", "src/brake_unittest.cpp",
                    "src/brake_tests.c", "src/brake_unittest.c", "src/brake_tests.cxx",
                    "src/brake_test.hpp", "UnitTests/brake.cpp",
                    "unit_tests/brake.c"):
            self.assertTrue(R.tags._is_test_path(rel), rel)
        self.assertFalse(R.tags._is_test_path("src/RamTest.c"))

    def test_an_included_framework_marks_a_test(self):  # verifies: REQ-CANDIDATES-1141#CASE-2
        d = _repo(self)
        for name, head in (("BrakeTest.cpp", "#include <gtest/gtest.h>"),
                           ("BrakeSpec.cpp", '#include "CppUTest/TestHarness.h"'),
                           ("brake_check.c", '#include "unity.h"'),
                           ("RamTest.c", '#include "ram.h"')):
            _write(os.path.join(d, "src", name), head + "\nvoid f(void) {}\n")
        test = lambda n: R.tags._is_test_path(           # noqa: E731
            "src/" + n, os.path.join(d, "src", n))
        self.assertTrue(test("BrakeTest.cpp"))
        self.assertTrue(test("BrakeSpec.cpp"))
        self.assertTrue(test("brake_check.c"))
        self.assertFalse(test("RamTest.c"))        # a production self-test

    def test_a_test_is_paired_with_the_code_it_tests(self):  # verifies: REQ-CANDIDATES-1141#CASE-3
        d = _repo(self)
        _write(os.path.join(d, "BrakeTest.cpp"), "#include <gtest/gtest.h>\n")
        _write(os.path.join(d, "RamTest.c"), '#include "ram.h"\n')
        files = ["brake.cpp", "BrakeTest.cpp", "pedal.c", "pedal_test.cc",
                 "Ram.c", "RamTest.c"]
        idx = {}
        for rel in files:
            stem = R.candidates._tested_stem(rel, d)
            if stem:
                idx.setdefault(stem, []).append(rel)
        self.assertEqual(["BrakeTest.cpp"], idx.get("Brake"))
        self.assertEqual(["pedal_test.cc"], idx.get("pedal"))
        self.assertNotIn("Ram", idx)


class CDraftQuestions(unittest.TestCase):  # tested-by: REQ-EXTRACT-1142 @unit
    """A code draft of a C/C++ file asks about the line each signal is on."""

    SRC = ("#define LIMIT 100\n"
           "static int check(int v) {\n"
           "    if (v > 250) {\n"
           "        return 1;\n"
           "    }\n"
           "    if (v == 0) return 0;\n"
           "    if (v < LIMIT)\n"
           "        return 2;\n"
           "    (void)log_event(v);\n"
           "    return 3;\n"
           "    v++;\n"
           "}\n"
           "int other(int x) {\n"
           "    switch (x) {\n"
           "    case 3: return 4;\n"
           "    default: break;\n"
           "    }\n"
           "    return 0;\n"
           "}\n")

    def test_each_signal_names_its_line(self):  # verifies: REQ-EXTRACT-1142#CASE-1
        asks, more, partial = R.draftquestions.draft_questions("src/c.c", self.SRC)
        self.assertEqual("", partial)
        self.assertTrue(any("c.c:3" in a and "unnamed number" in a for a in asks))
        self.assertTrue(any("c.c:9" in a and "discards a return value" in a
                            for a in asks))
        self.assertTrue(any("c.c:11" in a and "can never run" in a for a in asks))

    def test_a_guarded_exit_and_a_plain_number_ask_nothing(self):  # verifies: REQ-EXTRACT-1142#CASE-2
        asks, _more, _partial = R.draftquestions.draft_questions("src/c.c", self.SRC)
        lines = {a.split("`")[1].split(":")[1] for a in asks}
        self.assertEqual({"3", "9", "11"}, lines)   # not 6, 8, 15, 16

    def test_unbalanced_braces_are_reported_as_not_read(self):  # verifies: REQ-EXTRACT-1142#CASE-3
        asks, _more, partial = R.draftquestions.draft_questions(
            "src/bad.c", "int f() {\n  if (x > 250) return 1;\n")
        self.assertEqual([], asks)
        self.assertIn("braces do not balance", partial[1])


class CppTraceComments(unittest.TestCase):  # tested-by: REQ-SCAN-992 @unit
    def test_literal_tags_do_not_count_as_members_or_coverage(self):
        d = _repo(self)
        src = ('const char *a = "// implements: A-001";\n'
               'const char *b = R"msg(quoted " text\n'
               '// verifies: B-002#CASE-1\n// tested-by: B-002 @unit\n)msg";\n'
               "char c = '/'; /* implements: C-003 */\n"
               'auto x = "quote: \\""; // implements: D-004\n')
        src += "".join(f"auto x{i} = {prefix}'/'; // implements: CHAR-{i}\n"
                       for i, prefix in enumerate(("L", "U", "u", "u8")))
        src += "auto count = 1'000; // implements: COUNT-01\n"
        _write(os.path.join(d, "a.cpp"), src)
        members, ac, levels = R.scan_all(d)
        expected = {"C-003", "D-004", "COUNT-01"} | {f"CHAR-{i}" for i in range(4)}
        self.assertEqual(set(members), expected)
        self.assertEqual((ac, levels), ({}, {}))


class SpecValueAgainstCode(unittest.TestCase):  # tested-by: REQ-RULES-1143 @integration
    """RM038: a value a clause gives a named constant, against its code."""

    REQ = ("---\nid: CFG-001\nstatus: draft\nlayer: feature\n---\n\n"
           "# Retries\n\n## Description\n> Why.\n\nEvery bullet below is binding.\n"
           "{clauses}\n## Cases\nCASE-1 — it retries\n  Given  a\n  When   b\n"
           "  Then   c\n")

    def _gate(self, d, clauses, code, extra=None):
        _write(os.path.join(d, "reqs", "CFG-001.md"),
               self.REQ.format(clauses=clauses))
        _write(os.path.join(d, "src", "cfg.h"), CTAG + "CFG-001\n" + code)
        for name, text in (extra or {}).items():
            _write(os.path.join(d, "src", name), text)
        def run(*args):
            return subprocess.run(
                [sys.executable, "-X", "utf8", ENGINE, "--root", d, "--reqs",
                 os.path.join(d, "reqs"), "--code", d, "gate", *args], cwd=d,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                universal_newlines=True, encoding="utf-8", timeout=120).stdout
        return run("--audit"), run()

    def test_a_different_value_is_reported_with_both_sides(self):  # verifies: REQ-RULES-1143#CASE-1
        full, _bare = self._gate(_repo(self), "- `MAX_RETRIES` is 3 per request.\n",
                                 "#define MAX_RETRIES 5U\n")
        self.assertIn("RM038 CFG-001", full)
        self.assertIn("`MAX_RETRIES` 3", full)
        self.assertIn("src/cfg.h:2 defines 5", full)

    def test_adjacent_wide_integers_remain_distinct(self):
        # verifies: REQ-RULES-1143#CASE-1
        full, bare = self._gate(_repo(self), "- `LIMIT`=9007199254740992.\n",
                                "#define LIMIT (9007199254740993ULL) // 64 bit\n")
        self.assertIn("RM038 CFG-001", full)
        self.assertIn("src/cfg.h:2 defines 9007199254740993", full)
        self.assertNotIn("RM038", bare)

    def test_a_comment_literal_or_expression_is_not_a_definition(self):
        # verifies: REQ-RULES-1143#CASE-3
        full, _ = self._gate(_repo(self), "- `LIMIT`: 16.\n",
                             '/*\n#define LIMIT 9\n*/\n// LIMIT = 7;\n'
                             'const char *s = "LIMIT = 8;";\n#define LIMIT (1 << 4)\n')
        self.assertNotIn("RM038", full)
        d = _repo(self)
        _write(os.path.join(d, "a.py"), '# LIMIT = 7\ns = "LIMIT = 7;"\nLIMIT = 16\n')
        self.assertEqual(R.specvalues.code_values(d, ["a.py"], "LIMIT"),
                         [(16, "a.py", 3, "16")])

    def test_the_same_value_written_otherwise_is_not(self):  # verifies: REQ-RULES-1143#CASE-2
        full, _bare = self._gate(
            _repo(self),
            "- `MASK` is 0x10.\n- `TIMEOUT_MS` = 1,000.\n- `SCALE` (2.5).\n",
            "#define MASK 16u\nstatic const uint32_t TIMEOUT_MS = 1000UL;\n"
            "constexpr float SCALE{2.5f};\n")
        self.assertNotIn("RM038", full)

    def test_prose_and_files_of_other_requirements_are_not_read(self):  # verifies: REQ-RULES-1143#CASE-3
        full, _bare = self._gate(
            _repo(self), "- `gate` retries 3 times, `MAX_RETRIES` is 3.\n",
            "#define MAX_RETRIES 3\n",
            extra={"other.h": "#define MAX_RETRIES 9\n#define gate 4\n"})
        self.assertNotIn("RM038", full)

    def test_a_definition_with_a_comment_underscore_or_eof_is_read(self):  # verifies: REQ-RULES-1143#CASE-2
        for code in ("MAX_RETRIES = 5  # retries\n", "MAX_RETRIES = 5",
                     "MAX_RETRIES = 5 // x\n", "MAX_RETRIES = 0_5\n"):
            full, _bare = self._gate(_repo(self), "- `MAX_RETRIES` is 3.\n", code)
            self.assertIn("RM038 CFG-001", full, code)

    def test_the_bare_gate_does_not_run_it(self):  # verifies: REQ-RULES-1143#CASE-4
        _full, bare = self._gate(_repo(self), "- `MAX_RETRIES` is 3.\n",
                                 "#define MAX_RETRIES 5\n")
        self.assertNotIn("RM038", bare)


class SpecValueReading(unittest.TestCase):  # tested-by: REQ-RULES-1143 @unit
    """The claim grammar and the definition reader, without a gate run."""

    def test_a_connector_makes_a_claim_and_prose_does_not(self):  # verifies: REQ-RULES-1143#CASE-3
        body = ("## Description\n> Why.\n\nEvery bullet below is binding.\n"
                "- `gate` retries 3 times, `MAX_RETRIES` is 3 and `MASK` (0x10).\n")
        claims = [(n, v) for n, v, _lit in R.specvalues.spec_claims(body)]
        self.assertEqual([("MAX_RETRIES", 3.0), ("MASK", 16.0)], claims)

    def test_definitions_compare_by_value(self):  # verifies: REQ-RULES-1143#CASE-2
        d = _repo(self)
        _write(os.path.join(d, "c.h"), "#define MASK 16u\n"
               "static const uint32_t TIMEOUT_MS = 1000UL;\nenum { LIMIT = 3, };\n")
        vals = {n: [v for v, _f, _l, _lit in R.specvalues.code_values(d, {"c.h"}, n)]
                for n in ("MASK", "TIMEOUT_MS", "LIMIT")}
        self.assertEqual({"MASK": [16.0], "TIMEOUT_MS": [1000.0], "LIMIT": [3.0]}, vals)


class TraceBlock(unittest.TestCase):  # tested-by: REQ-MAP-1144 @unit
    """The map's trace block: reach, tested-by suggestions, hygiene, rules."""

    def _ws(self, d, reqs, files):
        for rel, text in files.items():
            _write(os.path.join(d, rel), text)
        os.makedirs(os.path.join(d, "requirements"), exist_ok=True)
        members = R.scan_members(d, os.path.join(d, "requirements"))
        return R.tracecover, reqs, members

    def _req(self, rid, status="confirmed", clauses=("It does a thing.",)):
        body = "## Description\n> Why.\n\nEvery bullet below is binding.\n" + "".join(
            "- {}\n".format(c) for c in clauses)
        return {"meta": {"id": rid, "status": status, "layer": "feature"},
                "body": body, "path": rid + ".md"}

    def test_coverage_counts_files_tags_and_the_lock(self):  # verifies: REQ-MAP-1144#CASE-1
        d = _repo(self)
        tc, _r, members = self._ws(d, {}, {
            "src/a.c": CTAG + "R-1\nint a(void) { return 1; }\n",
            "src/b.c": "int b(void) { return 2; }\n",
            "tests/a_test.c": "int t(void) { return 0; }\n"})
        with open(os.path.join(d, "requirements", "_memberlock.json"), "w") as f:
            f.write('{"members": {"R-1": {"src/a.c#a": "x"}}}')
        cov = tc._coverage(tc._code_files(d, os.path.join(d, "requirements")),
                           members, os.path.join(d, "requirements"))
        self.assertEqual({"code_files": 3, "tagged_files": 1,
                          "production_files": 2, "drift_files": 1}, cov)

    def test_a_test_that_names_the_requirement_is_tier_a(self):  # verifies: REQ-MAP-1144#CASE-2
        d = _repo(self)
        reqs = {rid: self._req(rid) for rid in ("R-1", "R-2", "R-3")}
        tc, reqs, members = self._ws(d, reqs, {
            "src/brake.c": CTAG + "R-1\nint brake(void) { return 1; }\n",
            "src/pedal.c": CTAG + "R-2\nint pedal(void) { return 1; }\n",
            "src/horn.c": CTAG + "R-3\nint horn(void) { return 1; }\n",
            "tests/brake_test.c": "/* R-1 */ void t(void) {}\n",
            "tests/pedal_test.c": "void t(void) {}\n"})
        rd = os.path.join(d, "requirements")
        s = tc._suggestions(reqs, members, tc._code_files(d, rd), d, rd)
        self.assertEqual({"tier": "A", "tests": ["tests/brake_test.c"]}, s["R-1"])
        self.assertEqual({"tier": "B", "tests": ["tests/pedal_test.c"]}, s["R-2"])
        self.assertEqual({"tier": "C", "tests": []}, s["R-3"])

    def test_a_definition_name_is_enough_and_an_exempt_one_is_left_out(self):
        d = _repo(self)
        reqs = {rid: self._req(rid) for rid in ("R-1", "R-2", "R-3", "R-4", "R-5")}
        reqs["R-2"]["meta"]["status"] = "deprecated"
        reqs["R-3"]["meta"]["layer"] = "aggregate"
        reqs["R-4"]["meta"]["test_exempt"] = "manual"
        files = {"src/m{}.c".format(i): CTAG + "R-{}\nint f{}(void) {{ return 1; }}\n".format(i, i)
                 for i in range(1, 6)}
        for sub in "abcd":
            files["tests/{}/m1_test.c".format(sub)] = "void t(void) { f1(); }\n"
            files["tests/{}/m5_test.c".format(sub)] = "void t(void) {}\n"
        tc, reqs, members = self._ws(d, reqs, files)
        rd = os.path.join(d, "requirements")
        _write(os.path.join(rd, "_memberlock.json"), '{"members": {"R-1": {"src/m1.c#f1": "x"}}}')
        s = tc._suggestions(reqs, members, tc._code_files(d, rd), d, rd)
        self.assertEqual(["R-1", "R-5"], sorted(s))
        self.assertEqual(("A", 3), (s["R-1"]["tier"], len(s["R-1"]["tests"])))   # at most three
        self.assertEqual(("B", 3), (s["R-5"]["tier"], len(s["R-5"]["tests"])))

    def test_duplicates_and_empty_confirmed_are_listed(self):  # verifies: REQ-MAP-1144#CASE-3
        reqs = {"R-1": self._req("R-1"), "R-2": self._req("R-2"),
                "R-3": self._req("R-3", clauses=())}
        h = R.tracecover._hygiene(reqs)
        self.assertEqual([["R-1", "R-2"]], h["duplicates"])
        self.assertEqual(["R-3"], h["title_only_confirmed"])
        self.assertEqual(0, h["structural"])
        reqs["R-3"]["meta"].update(source="text", layer="aggregate")
        h = R.tracecover._hygiene(reqs)
        self.assertEqual((1, []), (h["structural"], h["title_only_confirmed"]))

    def test_a_design_rule_counts_production_code_only(self):  # verifies: REQ-MAP-1144#CASE-4
        d = _repo(self)
        for rel, text in {"src/a.cpp": "// throw here\nvoid f() {\n  throw 1;\n}\n",
                          "tests/a_test.cpp": "void t() { throw 2; }\n"}.items():
            _write(os.path.join(d, rel), text)
        old = R.config.DESIGN_RULES
        R.config.DESIGN_RULES = [{"id": "no-exceptions", "pattern": r"\bthrow\b",
                                  "why": "no exceptions"}]
        self.addCleanup(setattr, R.config, "DESIGN_RULES", old)
        rules, problems = R.tracecover._rules(R.tracecover._code_files(d, None))
        self.assertEqual([], problems)
        self.assertEqual(1, rules[0]["count"])
        self.assertEqual({"file": "src/a.cpp", "line": 3}, rules[0]["hits"][0])

    def test_coverage_skips_prose_and_ignored_files(self):  # verifies: REQ-MAP-1144#CASE-5
        if not shutil.which("git"):
            self.skipTest("git is not installed")
        d = _repo(self)
        for rel, text in {"src/a.c": "int a(void) { return 1; }\n",
                          "src/local.c": "int l(void) { return 2; }\n",
                          "docs/notes.md": "# Notes\n",
                          "docs/page.html": "<p>page</p>\n"}.items():
            _write(os.path.join(d, rel), text)
        subprocess.run(["git", "-C", d, "init", "-q"], check=True)
        _write(os.path.join(d, ".git", "info", "exclude"), "/src/local.c\n")
        files = R.tracecover._code_files(d, None)
        self.assertEqual(["src/a.c"], [rel.replace(os.sep, "/") for _a, rel, _t in files])

    def test_sync_writes_the_block_and_the_gate_never_builds_it(self):  # verifies: REQ-MAP-1144#CASE-6
        import json
        d = _repo(self)
        rd = os.path.join(d, "requirements")
        _write(os.path.join(rd, "R-1.md"), _spec("R-1", ["`gate` writes the lock."]))
        _write(os.path.join(d, "src", "a.c"), CTAG + "R-1\nint a(void) { return 1; }\n")
        with redirect_stdout(io.StringIO()):
            R.cmd_map(R.Workspace.load(rd, d), d)
        with open(os.path.join(rd, "_map.json"), encoding="utf-8") as f:
            written = f.read()
        trace = json.loads(written)["trace"]
        self.assertTrue({"coverage", "suggestions", "hygiene"} <= set(trace))
        boom = mock.Mock(side_effect=AssertionError("trace ran"))
        with mock.patch.object(R.tracecover, "trace_block", boom):
            fresh = R.Workspace.load(rd, d).map_data(d, with_advice=False)
        self.assertNotIn("trace", fresh)
        self.assertEqual(0, boom.call_count)
        changed = json.loads(written)
        changed["trace"] = {"coverage": {"code_files": 99}}
        self.assertEqual(R._strip_generated(written),
                         R._strip_generated(json.dumps(changed, indent=2, ensure_ascii=False)))

    def test_a_bad_design_rule_is_reported_and_hits_are_capped(self):  # verifies: REQ-MAP-1144#CASE-7
        d = _repo(self)
        _write(os.path.join(d, "src", "a.cpp"),
               "void f() {\n" + "  throw 1;\n" * 60 + "}\n")
        old = R.config.DESIGN_RULES
        R.config.DESIGN_RULES = [{"id": "no-pattern"},
                                 {"id": "no-exceptions", "pattern": r"\bthrow\b"}]
        self.addCleanup(setattr, R.config, "DESIGN_RULES", old)
        rules, problems = R.tracecover._rules(R.tracecover._code_files(d, None))
        self.assertEqual(1, len(problems))
        self.assertIn("DESIGN_RULES[0]", problems[0])
        self.assertEqual(["no-exceptions"], [r["id"] for r in rules])
        self.assertEqual(60, rules[0]["count"])
        self.assertEqual(50, len(rules[0]["hits"]))

    def test_a_design_rule_reads_a_large_file_to_its_end(self):
        d = _repo(self)
        _write(os.path.join(d, "src", "big.py"), "x = 1\n" * 50000 + "eval(x)\n")
        old = R.config.DESIGN_RULES
        self.addCleanup(setattr, R.config, "DESIGN_RULES", old)
        R.config.DESIGN_RULES = [{"id": "no-eval", "pattern": r"\beval\b"}]
        rules, _problems = R.tracecover._rules(R.tracecover._code_files(d, None))
        self.assertEqual([{"file": "src/big.py", "line": 50001}], rules[0]["hits"])

    def test_design_rule_extensions_of_a_wrong_type_never_stop_sync(self):
        d = _repo(self)
        for name in ("a.cpp", "b.hpp"):
            _write(os.path.join(d, "src", name), "void f() { throw 1; }\n")
        rule = {"id": "no-exceptions", "pattern": r"\bthrow\b"}
        old = R.config.DESIGN_RULES
        self.addCleanup(setattr, R.config, "DESIGN_RULES", old)
        # one string is one extension, not its letters (`p` would match b.hpp too)
        R.config.DESIGN_RULES = [dict(rule, exts=".cpp"), dict(rule, exts=5), dict(rule, exts=[5])]
        rules, problems = R.tracecover._rules(R.tracecover._code_files(d, None))
        self.assertEqual([["src/a.cpp"]], [[h["file"] for h in r["hits"]] for r in rules])
        self.assertEqual(2, len(problems))



class CppTestsThatCannotFail(unittest.TestCase):  # tested-by: REQ-TESTGAPS-1147
    """GoogleTest, Catch2, CppUTest and Unity tests that cannot fail."""
    TAG = "// " + "verif" + "ies: "  # spelled apart so this file's scan sees no tag

    def _read(self, src, fp="t_test.cpp"):
        from reqmap_engine.vacuouscpp import cpp_vacuous
        tags = [(i, c) for i, line in enumerate(src.split("\n"), 1)
                for c in re.findall(r"ies: (\S+#CASE-\d+)", line)]
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, fp), src)
            found = cpp_vacuous(d, fp, tags)
        return [(v["test"], v["kind"], v["line"]) for v in found]

    def test_a_test_with_no_assertion_is_named(self):  # verifies: REQ-TESTGAPS-1147#CASE-1
        src = ("#include <gtest/gtest.h>\n"
               + self.TAG + "REQ-A-001#CASE-1\n"
               "TEST(Suite, Runs) {\n  run(1);\n}\n")
        self.assertEqual([("TEST(Suite, Runs)", "no assertion", 3)], self._read(src))

    def test_a_constant_or_a_self_comparison_is_named(self):  # verifies: REQ-TESTGAPS-1147#CASE-2
        src = ("TEST(S, Const) {  " + self.TAG + "REQ-A-001#CASE-1\n  EXPECT_TRUE(true);\n}\n"
               "TEST_F(F, Same) {  " + self.TAG + "REQ-A-001#CASE-2\n"
               "  EXPECT_EQ(f(1), f(1));\n}\n"
               "TEST(S, Real) {  " + self.TAG + "REQ-A-001#CASE-3\n  EXPECT_EQ(f(1), 3);\n}\n")
        self.assertEqual([("TEST(S, Const)", "constant assertion", 1),
                          ("TEST_F(F, Same)", "compares a value with itself", 4)],
                         self._read(src))

    def test_a_disabled_test_is_named(self):  # verifies: REQ-TESTGAPS-1147#CASE-6
        def case(n):
            return "  " + self.TAG + "REQ-A-001#CASE-{}\n".format(n)
        src = ("TEST(S, DISABLED_Runs) {" + case(1) + "  EXPECT_EQ(f(1), 3);\n}\n"
               "IGNORE_TEST(G, Runs) {" + case(2) + "  EXPECT_EQ(f(1), 3);\n}\n"
               "TEST(S, First) {" + case(3) + "  GTEST_SKIP() << \"later\";\n"
               "  EXPECT_EQ(f(1), 3);\n}\n"
               "TEST(S, Sometimes) {" + case(4) + "  if (f(0)) {\n    GTEST_SKIP();\n  }\n"
               "  EXPECT_EQ(f(1), 3);\n}\n")
        self.assertEqual([("TEST(S, DISABLED_Runs)", "skipped", 1),
                          ("IGNORE_TEST(G, Runs)", "skipped", 4),
                          ("TEST(S, First)", "skipped", 7)], self._read(src))

    def test_a_helper_or_a_string_does_not_mislead_it(self):  # verifies: REQ-TESTGAPS-1147#CASE-3
        src = ("static void expect_three(int x) { EXPECT_EQ(x, 3); }\n"
               "TEST(S, Helper) { expect_three(f()); }  " + self.TAG + "REQ-A-001#CASE-1\n"
               "TEST(S, Lib) { check_frame(f()); }  " + self.TAG + "REQ-A-001#CASE-2\n"
               "TEST(S, Str) {  " + self.TAG + "REQ-A-001#CASE-3\n"
               "  EXPECT_STREQ(name(), \"a(b\");\n}\n"
               "void helper_main(void) { run(); }  " + self.TAG + "REQ-A-001#CASE-4\n")
        self.assertEqual([], self._read(src))

    def test_what_is_written_in_a_string_is_no_assertion(self):  # verifies: REQ-TESTGAPS-1147#CASE-3
        src = ("TEST(S, Comma) {  " + self.TAG + "REQ-A-001#CASE-1\n"
               "  EXPECT_STREQ(\",\", x());\n}\n"
               "TEST(S, Named) {  " + self.TAG + "REQ-A-001#CASE-2\n"
               "  log(\"EXPECT_EQ(f(), 2)\");\n}\n")
        self.assertEqual([("TEST(S, Named)", "no assertion", 4)], self._read(src))

    def test_two_values_that_may_differ_are_compared(self):
        # NOT_EQUAL on two calls can fail, and so can two strings a blank apart
        for body in ("TEST_ASSERT_NOT_EQUAL(next(), next());", "LONGS_EQUAL(1, f());",
                     "TEST_ASSERT_EQUAL(f(\"a b\"), f(\"ab\"));"):
            src = "void test_x(void) {  " + self.TAG + "REQ-A-001#CASE-1\n  " + body + "\n}\n"
            self.assertEqual([], self._read(src), body)

    def test_a_call_to_another_test_that_asserts_counts(self):
        src = ("void test_base(int x) { TEST_ASSERT_EQUAL(1, f(x)); }\n"
               "void test_two(void) { test_base(2); }  " + self.TAG + "REQ-A-001#CASE-1\n")
        self.assertEqual([], self._read(src))

    def test_every_constant_and_test_macro_is_read(self):  # verifies: REQ-TESTGAPS-1147#CASE-2
        for head in ("TEST_P(S, A)", "TYPED_TEST(S, A)", "TEST_CASE(\"a\")", "SCENARIO(\"a\")"):
            for call in ("REQUIRE(true)", "CHECK(1)", "ASSERT_TRUE(nullptr)", "CHECK_EQUAL(a, a)"):
                src = head + " {  " + self.TAG + "REQ-A-001#CASE-1\n  " + call + ";\n}\n"
                self.assertEqual([head], [t for t, _k, _l in self._read(src)], head + call)

    def test_a_unity_test_reaches_the_worklist(self):  # verifies: REQ-TESTGAPS-1147#CASE-4
        src = ("#include \"unity.h\"\n"
               "void test_x(void) {  " + self.TAG + "REQ-A-001#CASE-1\n"
               "  TEST_ASSERT_EQUAL(f(), f());\n}\n")
        with tempfile.TemporaryDirectory() as d:
            rd = os.path.join(d, "requirements")
            _write(os.path.join(rd, "REQ-A-001.md"),
                   _spec("REQ-A-001", ["A works."]))
            _write(os.path.join(d, "test_a.c"), src)
            ws = R.Workspace.load(rd, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_next(ws)
        self.assertIn("Tests that cannot fail (1)", buf.getvalue())
        self.assertIn("test_a.c:2   void test_x(void)   compares a value with itself",
                      buf.getvalue())

    def test_unbalanced_braces_are_skipped(self):  # verifies: REQ-TESTGAPS-1147#CASE-5
        src = "TEST(S, Broken) {  " + self.TAG + "REQ-A-001#CASE-1\n  run(1);\n"
        self.assertEqual([], self._read(src))


class DigitSeparators(unittest.TestCase):  # tested-by: REQ-MEMBERDRIFT-1140
    def test_a_digit_separator_does_not_hide_a_definition(self):  # verifies: REQ-MEMBERDRIFT-1140#CASE-2
        text = "int a() { return 1'000; }\n\nint b() {\n  return '}';\n}\n"
        self.assertEqual([s[3] for s in c_def_spans_text(text) or []], ["a", "b"])

    def test_a_character_literal_after_a_keyword_is_still_masked(self):
        # verifies: REQ-MEMBERDRIFT-1140#CASE-2
        text = "int a() {\n  return'{';\n}\n\nint b() { return 0xFF'FF + u8'}'; }\n"
        self.assertEqual([s[3] for s in c_def_spans_text(text) or []], ["a", "b"])

    def _names(self, text):
        return [s[3] for s in c_def_spans_text(text) or []]

    def test_a_name_keeps_its_qualification(self):
        for want, text in (
                (["A::operator==", "B::operator=="],
                 "bool A::operator==(const X& o) const { return 1; }\n"
                 "bool B::operator==(const X& o) const { return 1; }\n"),
                (["Outer::A", "Outer::B"],
                 "struct Outer::A { int x; };\nstruct Outer::B : Base { int x; };\n"),
                (["A<P<int,int>>::bar", "B::bar", "X<int>"],
                 "int A<P<int, int>>::bar() { return 1; }\nint B::bar() { return 1; }\n"
                 "template <> struct X<int> { int a; };\n")):
            self.assertEqual(want, self._names(text))

    def test_every_operator_is_a_definition_of_its_own(self):
        text = ("int F::operator()(int a) const { return 1; }\n"
                "int F::operator()(double a) const { return 1; }\n"
                "bool operator<(const A& a, const A& b) { return 1; }\n"
                "std::ostream& operator<<(std::ostream& o, const A& a) { return o; }\n"
                "A& A::operator=(const A& a) { return a; }\n")
        self.assertEqual(["F::operator()(int a)", "F::operator()(double a)", "operator<",
                          "operator<<", "A::operator="], self._names(text))

    def test_a_specifier_with_parentheses_is_not_the_name(self):
        text = ("struct alignas(16) A { int x; };\nstruct alignas(16) B { int x; };\n"
                "__declspec(dllexport) int f(int a) { return a; }\n"
                "__attribute__((constructor)) static void init(void) { }\n"
                "struct [[nodiscard]] Q { int a; };\n"
                "decltype(auto) g(int a) { return a; }\n")
        self.assertEqual(["A", "B", "f", "init", "Q", "g"], self._names(text))

    def test_a_comment_after_a_macro_or_with_a_hash_line_moves_no_span(self):
        for text in ("#define MAX 10 /* the limit\n  for (x) don't { cases */\n"
                     "int f() { return 1; }\n",
                     "/* title\n# one */\nint x;\nint f() { return 1; }\n",
                     "#define M(a) { /* one \\\n two */ \\\n a }\nint f() { return 1; }\n"):
            self.assertEqual(["f"], self._names(text), text)

    def test_the_lead_block_is_the_comments_and_only_the_comments(self):
        for lead, first, text in (
                (1, 4, "/* a tag\n   more text\n*/\nvoid f() { }\n"),
                (2, 2, "#define LIMIT 5 /* a tag */\nvoid f() { }\n"),
                (2, 2, "int q; /* a tag */\nvoid f() { }\n"),
                (3, 3, "// a tag\n\nvoid f() { }\n")):
            self.assertEqual([(lead, first, first, "f")], c_def_spans_text(text), text)

    def test_extern_c_is_read_through_and_a_union_is_a_definition(self):
        text = "extern \"C\" {\nint f() { return 1; }\nunion U { int a; };\n}\nenum E { A };\n"
        self.assertEqual(["f", "U", "E"], self._names(text))

    def test_one_brace_too_many_or_too_few_gives_no_span(self):
        for text in ("int f() { }\n}\n", "namespace a {\nint f() { }\n"):
            self.assertIsNone(c_def_spans_text(text), text)

    def test_a_bom_hides_no_definition_and_moves_no_span(self):
        self.assertEqual([(1, 2, 2, "S")],
                         c_def_spans_text("\ufeff// text\nstruct S { int a; };\n"))
        self.assertEqual([(1, 2, 2, "f")],
                         c_def_spans_text("\ufeff// text\nint f() { return 1; }\n"))


class SpecValueComments(unittest.TestCase):  # tested-by: REQ-RULES-1143 @unit
    def _values(self, name, text):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, name), text)
            return [float(v) for v, _f, _l, _lit in R.specvalues.code_values(d, {name}, "LIM")]

    def test_a_js_or_ts_comment_is_not_a_definition(self):  # verifies: REQ-RULES-1143#CASE-3
        for name in ("c.js", "c.ts"):
            text = ("// was: const LIM = 90;\n/* LIM = 80;\n   LIM = 70; */\n"
                    "const u = 'http://x'; const LIM = 60; // LIM = 50\n")
            self.assertEqual(self._values(name, text), [60.0], name)

    def test_every_kind_of_definition_is_read(self):  # verifies: REQ-RULES-1143#CASE-2
        for text in ("#define LIM 0x3C\n", "const int LIM = 60;\n", "constexpr long LIM{60L};\n",
                     "enum { A, LIM = 60 };\n"):
            self.assertEqual(self._values("c.h", text), [60.0], text)

    def test_only_a_live_requirement_s_own_code_is_compared(self):
        # verifies: REQ-RULES-1143#CASE-3
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "own.h"), "#define LIM 60\n")
            _write(os.path.join(d, "test_own.h"), "#define LIM 5\n")
            members = {"CFG-001": [("implements", "own.h", 1), ("tested-by", "test_own.h", 1)]}

            def found(clause, status="confirmed"):
                req = R.Requirement(meta={"id": "CFG-001", "status": status}, path="x", block=0,
                                    body="## Description\n- {}\n".format(clause))
                ctx = mock.Mock(reqs={"CFG-001": req}, full_members=members, code_root=d)
                return [msg for _rid, msg in R.specvalues._spec_value_rule(ctx)]
            self.assertEqual([], found("`LIM` is 60."))         # not the test's own 5
            self.assertIn("own.h:1 defines 60", found("`LIM` is 61.")[0])
            self.assertEqual([], found("`LIM` is 61.", "deprecated"))

    def test_a_utf16_source_is_read_like_any_other(self):  # verifies: REQ-RULES-1143#CASE-1
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "c.mqh"), "w", encoding="utf-16", newline="\r\n") as f:
                f.write("// limits\n#define LIM 60\n")
            self.assertEqual([(60, "c.mqh", 2, "60")],
                             R.specvalues.code_values(d, {"c.mqh"}, "LIM"))

    def test_a_claim_may_carry_a_c_suffix(self):  # verifies: REQ-RULES-1143#CASE-2
        body = "## Description\n- `LIM` is 60UL, `MASK` = 0x10u; `SCALE` (2.5f), `T_MS` is 5ms.\n"
        self.assertEqual([("LIM", 60), ("MASK", 16), ("SCALE", 2.5)],
                         [(n, v) for n, v, _lit in R.specvalues.spec_claims(body)])

    def test_a_python_floor_division_is_not_the_value(self):  # verifies: REQ-RULES-1143#CASE-3
        self.assertEqual(self._values("c.py", "LIM = 60 // 2\n"), [])
        self.assertEqual(self._values("c.py", "LIM = 60  # // 2\n"), [60.0])

if __name__ == "__main__":
    unittest.main()
