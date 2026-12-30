"""The design review skill (`skills/design-review/`): what each check reports, which
files it reads, and that the engine and its gate know nothing of it.

    python -X utf8 -m unittest test_reqmap_design -v
"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(HERE, "..", "skills", "design-review", "scripts")
sys.path.insert(0, HERE)
sys.path.insert(0, SKILL)
import reqmap as R  # noqa: E402
import brace_side  # noqa: E402
import design_review  # noqa: E402
import shapes  # noqa: E402
import thresholds  # noqa: E402
from test_reqmap_common import _write  # noqa: E402


def _script(folder, *args):
    return subprocess.run(
        [sys.executable, "-X", "utf8", os.path.join(SKILL, "design_review.py"), folder, *args],
        capture_output=True, encoding="utf-8", timeout=120)


class Design(unittest.TestCase):  # tested-by: ARCH-DESIGN-061  # tested-by: REQ-DESIGN-950  # tested-by: REQ-DESIGN-951  # tested-by: REQ-DESIGN-952  # tested-by: REQ-DESIGN-953  # tested-by: REQ-DESIGN-955
    """The design review skill: candidates against the four pillars plus two
    writing rules, never the gate (ADR-0126)."""

    def _kinds(self, src):
        return [f["kind"] for f in design_review._design_file("m.py", src) if f["pillar"] != "standards"]

    def _set(self, **kw):
        for k, v in kw.items():
            self.addCleanup(setattr, thresholds, k, getattr(thresholds, k))
            setattr(thresholds, k, v)

    _CASE1 = ("COUNT = 0\n"
              "def bump():\n    global COUNT\n    COUNT += 1\n"
              "def wide(a, b, c, d, e, f, g, h):\n    return a\n"
              "class K:\n    def seven(self, a, b, c, d, e, f, g):\n        return a\n")

    def test_global_state_and_long_parameter_list(self):  # verifies: REQ-DESIGN-950#CASE-1
        f = design_review._design_file("m.py", self._CASE1)
        glob = [x for x in f if x["kind"] == "global-state"]
        self.assertEqual(len(glob), 1)
        self.assertIn("COUNT", glob[0]["detail"])
        self.assertEqual([x["name"] for x in f if x["kind"] == "long-parameter-list"],
                         ["wide"])

    def test_every_candidate_is_a_full_record(self):  # verifies: REQ-DESIGN-950#CASE-5
        f = design_review._design_file("m.py", self._CASE1)
        self.assertTrue(f)
        for x in f:
            self.assertEqual(sorted(x), ["advice", "detail", "file", "kind", "line",
                                         "name", "pillar"])
            self.assertEqual(x["advice"], shapes._DESIGN_ADVICE[x["kind"]])
            self.assertEqual(x["file"], "m.py")

    def test_data_clump_needs_three_carriers(self):  # verifies: REQ-DESIGN-950#CASE-2
        two = "def f(host, port, user): pass\ndef g(host, port, user): pass\n"
        self.assertNotIn("data-clump", self._kinds(two))
        three = two + "def h(host, port, user, x): pass\n"
        f = [x for x in design_review._design_file("m.py", three) if x["kind"] == "data-clump"]
        self.assertEqual(len(f), 1)
        self.assertIn("host, port, user", f[0]["detail"])
        self.assertEqual(f[0]["pillar"], "encapsulation")
        self.assertEqual((f[0]["name"], f[0]["line"]), ("f", 1))

    def test_long_function_and_deep_nesting(self):  # verifies: REQ-DESIGN-950#CASE-3
        for lines, longer in ((80, False), (81, True)):
            src = "def big():\n" + "    x = 1\n" * (lines - 1)
            self.assertEqual(longer, "long-function" in self._kinds(src), lines)
        deep = ("def deep(a):\n    if a:\n        for i in a:\n            while i:\n"
                "                with a:\n                    if i:\n"
                "                        try:\n                            pass\n"
                "                        finally:\n                            pass\n")
        self.assertIn("deep-nesting", self._kinds(deep))
        self.assertNotIn("deep-nesting", self._kinds("def ok(a):\n    if a:\n        return 1\n"))

    def test_prefix_family(self):  # verifies: REQ-DESIGN-950#CASE-4
        src = "".join("def _scan_{}(): pass\n".format(i) for i in range(6))
        f = [x for x in design_review._design_file("m.py", src) if x["kind"] == "prefix-family"]
        self.assertEqual([(x["name"], x["pillar"]) for x in f], [("scan", "abstraction")])

    def test_shared_methods_and_duplicate_method(self):  # verifies: REQ-DESIGN-951#CASE-1
        src = ("class A:\n    def __init__(self): pass\n"
               "    def load(self): return 1\n    def save(self): return 2\n"
               "    def close(self): pass\n"
               "class B:\n    def __init__(self): pass\n"
               "    def load(self): return 3\n    def save(self): return 2\n"
               "    def close(self): pass\n")
        f = design_review._design_file("m.py", src)
        shared = [x for x in f if x["kind"] == "shared-methods"]
        self.assertEqual(len(shared), 1)
        self.assertIn("share 3 method names", shared[0]["detail"])
        self.assertNotIn("__init__", shared[0]["detail"])
        dup = [x for x in f if x["kind"] == "duplicate-method"]
        self.assertEqual(sorted(x["name"] for x in dup), ["B.close", "B.save"])
        self.assertEqual({x["pillar"] for x in dup}, {"inheritance"})
        self.assertEqual({x["line"] for x in dup}, {6})

    def test_related_classes_are_not_reported(self):  # verifies: REQ-DESIGN-951#CASE-2
        methods = ("    def load(self): pass\n    def save(self): pass\n"
                   "    def close(self): pass\n")
        src = "class Base:\n    pass\nclass A(Base):\n" + methods + "class B(Base):\n" + methods
        self.assertNotIn("shared-methods", self._kinds(src))
        derived = "class A:\n" + methods + "class B(A):\n" + methods
        self.assertNotIn("shared-methods", self._kinds(derived))
        self.assertIn("shared-methods", self._kinds(derived.replace("B(A)", "B")))

    def test_isinstance_chain_and_type_switch(self):  # verifies: REQ-DESIGN-951#CASE-3
        src = ("def f(x, kind):\n"
               "    if isinstance(x, int):\n        pass\n"
               "    elif isinstance(x, str):\n        pass\n"
               "    elif isinstance(x, list):\n        pass\n"
               "    if kind == 'a':\n        pass\n    elif kind == 'b':\n        pass\n"
               "    elif kind == 'c':\n        pass\n    elif kind == 'd':\n        pass\n")
        f = [x for x in design_review._design_file("m.py", src) if x["pillar"] != "standards"]
        self.assertEqual([x["kind"] for x in f], ["isinstance-chain", "type-switch"])
        self.assertEqual([x["name"] for x in f], ["x", "kind"])
        self.assertTrue(all(x["pillar"] == "polymorphism" for x in f))
        four = ("def g(x):\n" + "".join(
            "    {} isinstance(x, {}):\n        pass\n".format(kw, t)
            for kw, t in (("if", "int"), ("elif", "str"), ("elif", "list"),
                          ("elif", "dict"))))
        self.assertEqual(self._kinds(four), ["isinstance-chain"])

    def test_short_chains_are_silent(self):  # verifies: REQ-DESIGN-951#CASE-4
        src = ("def f(x, kind):\n    if isinstance(x, int):\n        pass\n"
               "    elif isinstance(x, str):\n        pass\n"
               "    if kind == 'a':\n        pass\n    elif kind == 'b':\n        pass\n"
               "    elif kind == 'c':\n        pass\n")
        self.assertEqual(self._kinds(src), [])

    def test_report_groups_by_pillar_and_exits_zero(self):  # verifies: REQ-DESIGN-952#CASE-1  # verifies: ARCH-DESIGN-061#CASE-1
        src = "COUNT = 0\ndef bump():\n    global COUNT\n    COUNT += 1\n"
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "m.py"), src)
            _write(os.path.join(d, "tests", "test_m.py"), src)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = design_review.review(d)
            out = buf.getvalue()
            buf = io.StringIO()
            with redirect_stdout(buf):
                design_review.review(d, as_json=True)
            data = json.loads(buf.getvalue())
        self.assertEqual(code, 0)
        self.assertIn("Encapsulation (1)", out)
        self.assertIn("m.py:2  global-state", out)
        self.assertIn("  -> " + shapes._DESIGN_ADVICE["global-state"], out)
        self.assertNotIn("test_m.py", out)
        self.assertIn("Advisory only", out)
        self.assertEqual([(x["file"], x["kind"], x["line"]) for x in data["findings"]],
                         [("m.py", "global-state", 2)])

    def test_json_output_and_clean_tree(self):  # verifies: REQ-DESIGN-952#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "m.py"), "def ok():\n    return 1\n")
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = design_review.review(d, as_json=True)
            data = json.loads(buf.getvalue())
            self.assertEqual((code, data["files"], data["findings"]), (0, 1, []))
            buf = io.StringIO()
            with redirect_stdout(buf):
                design_review.review(d)
            self.assertIn("No design candidates in 1 source file(s)", buf.getvalue())

    def test_syntax_error_is_left_out_and_is_named(self):  # verifies: REQ-DESIGN-952#CASE-3
        self.assertIsNone(design_review._design_file("m.py", "def (:\n" + "x" * 200 + "\n"))
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "ok.py"), "def go():\n    return 1\n")
            _write(os.path.join(d, "bad.py"), "def (:\n    pass\n")
            buf = io.StringIO()
            with redirect_stdout(buf):
                design_review.review(d, as_json=True)
            data = json.loads(buf.getvalue())
            self.assertEqual((data["files"], data["unparsed"], data["findings"]),
                             (1, ["bad.py"], []))
            buf = io.StringIO()
            with redirect_stdout(buf):
                design_review.review(d)
            self.assertIn("did not parse as Python and are left out: bad.py",
                          buf.getvalue())
            os.remove(os.path.join(d, "bad.py"))
            self.assertEqual([], design_review._design_findings(d)[2])

    def test_thresholds_are_configurable(self):  # verifies: REQ-DESIGN-952#CASE-4  # verifies: ARCH-DESIGN-061#CASE-2
        # tested-by: REQ-DESIGN-952 @unit
        self._set(DESIGN_PARAMS_MAX=thresholds.DESIGN_PARAMS_MAX)
        src = "def f(a, b, c): pass\n"
        self.assertEqual(self._kinds(src), [])
        thresholds.apply({"DESIGN_PARAMS_MAX": 2})
        self.assertIn("long-parameter-list", self._kinds(src))
        self.assertEqual(12, len(thresholds.NAMES))

    def test_ignored_and_non_logic_files_are_not_read(self):  # verifies: REQ-DESIGN-1225#CASE-1
        wide = "x" * 200 + "\n"
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "ok.py"), "def go():\n    return 1\n")
            _write(os.path.join(d, "skip.py"), "def bump():\n    global C\n    C = 1\n")
            _write(os.path.join(d, ".reqmapignore"), "skip.py\n")
            _write(os.path.join(d, "site.css"), wide)
            _write(os.path.join(d, "notes.md"), wide)
            buf = io.StringIO()
            with redirect_stdout(buf):
                design_review.review(d, as_json=True)
            data = json.loads(buf.getvalue())
        self.assertEqual((data["files"], data["findings"]), (1, []))

    def test_file_length_and_line_width(self):  # verifies: REQ-DESIGN-953#CASE-1
        src = ("".join("x{} = 1\n".format(i) for i in range(750))
               + "y = '" + "z" * 120 + "'\n")
        f = {x["kind"]: x for x in design_review._design_file("m.py", src)}
        self.assertIn("file-too-long", f)
        self.assertEqual(f["line-too-long"]["line"], 751)
        self.assertIn("1 line(s) wider than 120", f["line-too-long"]["detail"])
        self.assertEqual({x["pillar"] for x in f.values()}, {"standards"})

    def test_the_defaults_are_750_lines_and_120_columns(self):  # verifies: REQ-DESIGN-953#CASE-2
        self.assertEqual((thresholds.DESIGN_FILE_MAX_LINES, thresholds.DESIGN_FILE_SPLIT_LINES,
                          thresholds.DESIGN_LINE_MAX), (750, 1000, 120))
        ok = "".join("x = '{}'\n".format("y" * 114) for _ in range(750))
        self.assertEqual(design_review._design_file("m.py", ok), [])

    def test_past_the_split_limit_the_file_is_told_to_split(self):  # verifies: REQ-DESIGN-953#CASE-5
        def kinds(n):
            src = "".join("x{} = 1\n".format(i) for i in range(n))
            return [(x["kind"], x["detail"]) for x in design_review._design_file("m.py", src)]
        self.assertEqual(kinds(1001), [("file-must-split", "1001 lines (over 1000)")])
        self.assertEqual(kinds(1000), [("file-too-long", "1000 lines (over 750)")])

    def test_the_writing_rules_are_configurable(self):  # verifies: REQ-DESIGN-953#CASE-3
        self._set(DESIGN_FILE_MAX_LINES=500, DESIGN_LINE_MAX=120)
        src = "x = '" + "y" * 130 + "'\n"
        self.assertEqual([f["kind"] for f in design_review._design_file("m.py", src)],
                         ["line-too-long"])
        thresholds.apply({"DESIGN_LINE_MAX": 160})
        self.assertEqual(design_review._design_file("m.py", src), [])

    def test_standards_print_last(self):  # verifies: REQ-DESIGN-953#CASE-4
        src = ("COUNT = 0\ndef bump():\n    global COUNT\n"
               "    COUNT += 1  # " + "c" * 120 + "\n")
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "m.py"), src)
            buf = io.StringIO()
            with redirect_stdout(buf):
                design_review.review(d)
            out = buf.getvalue()
        self.assertLess(out.index("Encapsulation (1)"), out.index("Standards (1)"))

    def test_javascript_functions_classes_and_switch(self):  # verifies: REQ-DESIGN-955#CASE-1  # verifies: ARCH-DESIGN-061#CASE-4
        src = (
            "// comment with { brace and 'quote\n"
            "function wide(a, b, c, d, e, f, g, h) { return a; }\n"
            "const arrow = (x, y) => { return x + y; };\n"
            "class Store { load() { return 1; } save() { return 2; } close() { } }\n"
            "class Cache { load() { return 3; } save() { return 2; } close() { } }\n"
            "function pick(kind, v) {\n"
            "  switch (kind) { case 'a': return 1; case 'b': return 2;\n"
            "    case 'c': return 3; case 'd': return 4; }\n"
            "  if (v instanceof Foo) { } else if (v instanceof Bar) { }\n"
            "  else if (v instanceof Baz) { }\n"
            "}\n")
        f = design_review._design_file("m.js", src)
        kinds = {x["kind"] for x in f}
        for k in ("long-parameter-list", "shared-methods", "duplicate-method",
                  "type-switch", "isinstance-chain"):
            self.assertIn(k, kinds)
        self.assertEqual([x["name"] for x in f if x["kind"] == "type-switch"], ["kind"])
        self.assertEqual([x["name"] for x in f if x["kind"] == "isinstance-chain"], ["v"])
        self.assertIn("Cache.save",
                      [x["name"] for x in f if x["kind"] == "duplicate-method"])

    def test_cpp_long_function_and_dynamic_cast_chain(self):  # verifies: REQ-DESIGN-955#CASE-2
        body = "".join("    x += {};\n".format(i) for i in range(90))
        src = ("#include <x>\n"
               "int compute(const std::string& name, int n) {\n" + body
               + "    return x;\n}\n"
               "void handle(Shape* s) {\n"
               "    if (dynamic_cast<Circle*>(s)) { }\n"
               "    else if (dynamic_cast<Square*>(s)) { }\n"
               "    else if (dynamic_cast<Tri*>(s)) { }\n}\n")
        f = design_review._design_file("shapes.cpp", src)
        self.assertEqual([x["name"] for x in f if x["kind"] == "long-function"], ["compute"])
        self.assertIn("isinstance-chain", [x["kind"] for x in f])

    def test_masking_hides_braces_in_strings_and_comments(self):  # verifies: REQ-DESIGN-955#CASE-3
        src = ('function f() { const s = "{{{"; /* } */ return s; } // {\n'
               "function g() { return 1; }\n")
        f = design_review._design_file("m.js", src)
        self.assertEqual([x for x in f if x["kind"] in ("long-function", "deep-nesting")], [])
        masked = brace_side._design_mask(src)
        self.assertNotIn('"{{{"', masked)
        self.assertEqual(masked.count("\n"), src.count("\n"))
        text = ("let a = '{'; // { line\n"
                "/* { block } */ let t = `{\n}`;\n"
                "f();\n")
        masked = brace_side._design_mask(text)
        self.assertEqual(len(masked), len(text))
        self.assertEqual(masked.count("\n"), text.count("\n"))
        self.assertEqual((masked.count("{"), masked.count("}")), (0, 0))
        self.assertIn("f();", masked)

    def test_other_languages_get_standards_only(self):  # verifies: REQ-DESIGN-955#CASE-4
        src = "def a\n  1\nend\n" + "x = '" + "y" * 120 + "'\n"
        self.assertEqual([x["kind"] for x in design_review._design_file("m.rb", src)], ["line-too-long"])
        self.assertEqual(design_review._design_file("m.rb", "def a\n  1\nend\n"), [])

    def test_brace_nesting_bases_and_control_keywords(self):  # verifies: REQ-DESIGN-955#CASE-5
        methods = " load() { return 1; } save() { return 2; } close() { } }\n"
        src = ("function deep(a) {\n"
               "  if (a) { for (;;) { while (a) { if (a) { if (a) { if (a) { a(); } } } } } }\n"
               "}\n"
               "if (ready) { go(); }\n"
               "class A {" + methods + "class B extends A {" + methods)
        f = design_review._design_file("m.js", src)
        self.assertEqual([x["name"] for x in f if x["kind"] == "deep-nesting"], ["deep"])
        self.assertNotIn("if", [x["name"] for x in brace_side._brace_fns(brace_side._design_mask(src))])
        self.assertNotIn("shared-methods", [x["kind"] for x in f])
        unrelated = src.replace("class B extends A", "class B")
        self.assertIn("shared-methods", [x["kind"] for x in design_review._design_file("m.js", unrelated)])

    def test_brace_type_and_equality_test_forms(self):  # verifies: REQ-DESIGN-955#CASE-6
        def chain(test):
            return ("  if ({}) {{ }}\n".format(test.format(1))
                    + "".join("  else if ({}) {{ }}\n".format(test.format(i))
                              for i in range(2, 4)))
        js = ("function f(v) {\n" + chain("typeof v === 't{}'") + "}\n"
              "function g(w) {\n" + chain("w instanceof T{}") + "}\n"
              "function h(n) {\n" + chain("n == {}") + "  else if (n == 4) { }\n}\n")
        cs = "void k(object o) {\n" + chain("o is T{}") + "}\n"
        f = design_review._design_file("m.js", js) + design_review._design_file("m.cs", cs)
        self.assertEqual(sorted(x["name"] for x in f if x["kind"] == "isinstance-chain"),
                         ["o", "v", "w"])
        self.assertEqual([x["name"] for x in f if x["kind"] == "type-switch"], ["n"])

    def test_the_script_runs_and_no_gate_rule_does(self):  # verifies: ARCH-DESIGN-061#CASE-3
        self.assertFalse(any("design" in (r.fn.__name__ or "") for r in R.GATE_RULES))
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "m.py"), "def bump():\n    global C\n    C = 1\n")
            out = _script(d)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("global-state", out.stdout)

    def test_the_requirement_names_every_pillar(self):
        """REQ-DESIGN-952's print-order clause enumerates the pillars; a pillar
        added without editing it would go stale with no DRIFT."""
        here = os.path.dirname(os.path.abspath(__file__))
        doc = os.path.join(here, "..", "requirements", "ARCH-DESIGN-061.md")
        with open(doc, encoding="utf-8") as f:
            clause = [ln for ln in f.read().splitlines()
                      if "prints one block per group in the order" in ln]
        self.assertEqual(len(clause), 1)
        named = [p for p in shapes.DESIGN_PILLARS if p in clause[0]]
        self.assertEqual(named, list(shapes.DESIGN_PILLARS))




class DesignRegressions(unittest.TestCase):  # tested-by: REQ-DESIGN-955 @unit
    def test_a_lifetime_and_a_digit_separator_open_no_literal(self):
        import brace_side as D
        rust = "fn a<'a>(x: &'a str) -> i32 {\n  let c = 'x';\n  1\n}\n"
        self.assertEqual(["a"], [f["name"] for f in
                                 D._brace_fns(D._design_mask(rust, rust=True))])
        cpp = "int a() {\n  return 1'000 + b(); }\nint b() {\n  return 2; }\n"
        self.assertEqual(["a", "b"], [f["name"] for f in
                                      D._brace_fns(D._design_mask(cpp))])
        self.assertNotIn("{", D._design_mask("x = '{ a'; y = 'b {'"))

    def test_a_long_list_without_spaces_is_read_in_linear_time(self):
        import brace_side as D
        import time
        start = time.perf_counter()
        D._brace_fns("x = [" + ",".join("id%d" % i for i in range(12000)) + "]\n")
        self.assertLess(time.perf_counter() - start, 3)

    def test_a_python_file_with_a_byte_order_mark_is_read(self):
        # tested-by: REQ-DESIGN-952 @integration
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "requirements"))
            with open(os.path.join(d, "a.py"), "wb") as f:
                f.write(b"\xef\xbb\xbfdef f():\n    return 1\n")
            out = _script(d)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertNotIn("did not parse", out.stdout)

    def test_two_recursive_methods_that_differ_are_two_bodies(self):
        import brace_side as D
        src = ("class A {\n  int go(int n) { if (n) { x(); } return go(1); }\n}\n"
               "class B {\n  int go(int n) { if (n) { y(); } return go(1); }\n}\n")
        masked = D._design_mask(src)
        a, b = D._brace_classes(src, masked, D._brace_fns(masked))
        self.assertNotEqual(a["methods"]["go"], b["methods"]["go"])


class DesignSkill(unittest.TestCase):  # tested-by: REQ-DESIGN-952 @integration  # tested-by: REQ-DESIGN-1225
    """The parts the engine used to lend: the config file, the walk, the refusals."""

    _WIDE = "def f(a, b, c):\n    return a\n"

    def test_a_limit_is_read_from_the_config_file(self):  # verifies: REQ-DESIGN-952#CASE-5
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "m.py"), self._WIDE)
            config = os.path.join(d, "requirements", "_config.json")
            for text, found, said in (('{"DESIGN_PARAMS_MAX": 2}', 1, ""),
                                      ('{"DESIGN_PARAMS_MAX": "2"}', 0, "DESIGN_PARAMS_MAX"),
                                      ("{broken", 0, "")):
                _write(config, text)
                out = _script(d, "--json")
                self.assertEqual(0, out.returncode, out.stderr)
                self.assertEqual(found, len(json.loads(out.stdout)["findings"]), text)
                self.assertIn(said, out.stderr)

    def test_a_copied_engine_and_dependencies_are_not_read(self):  # verifies: REQ-DESIGN-1225#CASE-2
        with tempfile.TemporaryDirectory() as d:
            for rel in ("m.py", "tools/reqmap.py", "tools/reqmap_engine/x.py",
                        "node_modules/a/b.js"):
                _write(os.path.join(d, *rel.split("/")), "x = 1\n")
            self.assertEqual(1, json.loads(_script(d, "--json").stdout)["files"])

    def test_a_missing_folder_is_refused(self):  # verifies: REQ-DESIGN-952#CASE-6
        out = _script(os.path.join(HERE, "no-such-folder"))
        self.assertEqual(2, out.returncode)
        self.assertIn("no such folder", out.stderr)

    def test_the_script_runs_away_from_the_engine(self):  # verifies: REQ-DESIGN-1225#CASE-3
        with tempfile.TemporaryDirectory() as d:
            alone = os.path.join(d, "skill")
            shutil.copytree(SKILL, alone, ignore=shutil.ignore_patterns("__pycache__"))
            _write(os.path.join(d, "code", "m.py"), "def bump():\n    global C\n    C = 1\n")
            out = subprocess.run(
                [sys.executable, "-I", "-X", "utf8", "-c",
                 "import sys; sys.path.insert(0, sys.argv[1]); import design_review as d; "
                 "sys.exit(d.main([sys.argv[2]]))", alone, os.path.join(d, "code")],
                capture_output=True, encoding="utf-8", timeout=120)
        self.assertEqual(0, out.returncode, out.stderr)
        self.assertIn("global-state", out.stdout)


if __name__ == "__main__":
    unittest.main()
