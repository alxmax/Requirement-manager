"""One regression test per bug closed on 2026-12-23, by module.

Part of the `test_reqmap` suite — run it through the aggregator
(`python scripts/test_reqmap.py`), or on its own with
`python -m unittest test_reqmap_regressions`.
"""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reqmap as R
from reqmap_engine import config as cfg
from test_reqmap_common import _spec, _write, tag, v_tag


class _Dir(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d, True)

    def at(self, *parts):
        return os.path.join(self.d, *parts)

    def git(self, *args):
        return subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",
             "-c", "core.autocrlf=false", *args], cwd=self.d, check=True,
            capture_output=True)


class ScanRegressions(_Dir):  # tested-by: REQ-SCAN-909, REQ-SCAN-1136 @unit
    def test_a_scan_of_the_plugin_folder_keeps_the_source_engine(self):
        _write(self.at("plugin-full", ".claude-plugin", "plugin.json"), "{}")
        _write(self.at("app", "src", "lib", "data.js"), "")
        plugin = self.at("plugin-full")
        _write(os.path.join(plugin, "scripts", "reqmap.py"), "x = 1\n")
        _write(os.path.join(plugin, "scripts", "reqmap_engine", "a.py"), "x = 1\n")
        rels = [rel for _, rel in R.scan._walk_files(plugin)]
        self.assertIn("scripts/reqmap_engine/a.py", rels)

    def test_an_ignore_pattern_is_case_sensitive_everywhere(self):
        _write(self.at(".reqmapignore"), "Build/**\nDocs/a.py\n")
        _write(self.at("build", "a.py"), "")
        _write(self.at("docs", "a.py"), "")
        rels = [rel for _, rel in R.scan._walk_files(self.d)]
        self.assertIn("build/a.py", rels)
        self.assertIn("docs/a.py", rels)

    def test_an_ignore_file_in_any_windows_encoding_keeps_its_patterns(self):
        # Notepad writes a byte order mark, PowerShell 5's `>` writes UTF-16.
        _write(self.at("gen", "a.py"), "")
        _write(self.at("src", "b.py"), "")
        for encoding in ("utf-8", "utf-8-sig", "utf-16"):
            with open(self.at(".reqmapignore"), "w", encoding=encoding, newline="\r\n") as f:
                f.write("gen/**\n# a comment\n\n")
            self.assertEqual(["gen/**"], R.load_ignore(self.d), encoding)
            rels = [rel for _, rel in R.scan._walk_code(self.d)]
            self.assertEqual(["src/b.py"], rels, encoding)

    def test_ignoring_only_the_engine_package_does_not_bring_its_cli_back(self):
        # verifies: REQ-SCAN-1136#CASE-2
        for name in ("reqmap.py", "_map_viewer.html", "own.py"):
            _write(self.at("scripts", name), tag("AB-CD-001") + "\n")
        _write(self.at("scripts", "reqmap_engine", "a.py"), tag("AB-CD-001") + "\n")
        _write(self.at(".reqmapignore"), "scripts/reqmap_engine/**\n")
        self.assertEqual({"AB-CD-001": [("implements", "scripts/own.py", 1)]},
                         R.scan_members(self.d))

    def test_a_cache_entry_of_the_wrong_type_is_read_again(self):
        # verifies: REQ-SCANCACHE-911#CASE-5  # tested-by: REQ-SCANCACHE-911 @unit
        _write(self.at("a.py"), tag("AB-CD-001") + "\n")
        reqs = self.at("requirements")
        for entry in (5, [1], "x", None):
            _write(os.path.join(reqs, "_scancache.json"), json.dumps({"a.py": entry}))
            self.assertEqual({"AB-CD-001": [("implements", "a.py", 1)]},
                             R.scan_members(self.d, reqs, cache=True), entry)

    def test_a_cached_file_is_reused_only_when_time_and_size_both_match(self):
        # verifies: REQ-SCANCACHE-911#CASE-2  # tested-by: REQ-SCANCACHE-911 @unit
        path, reqs = self.at("a.py"), self.at("requirements")
        os.makedirs(reqs)

        def scan(cap, when):
            _write(path, tag(cap) + "\n")
            os.utime(path, ns=(when, when))
            return list(R.scan_members(self.d, reqs, cache=True))
        self.assertEqual(["AB-CD-001"], scan("AB-CD-001", 10**18))
        self.assertEqual(["AB-CD-002"], scan("AB-CD-002", 2 * 10**18))    # same size
        self.assertEqual(["AB-CD-0003"], scan("AB-CD-0003", 2 * 10**18))  # same time

    def test_a_cache_that_cannot_be_written_changes_nothing(self):
        # tested-by: REQ-SCANCACHE-911 @unit
        _write(self.at("a.py"), tag("AB-CD-001") + "\n")
        reqs = self.at("requirements")
        os.makedirs(os.path.join(reqs, "_scancache.json"))      # a directory of that name
        self.assertEqual(R.scan_members(self.d, reqs), R.scan_members(self.d, reqs, cache=True))

    def test_a_file_that_cannot_be_opened_is_skipped_by_the_whole_scan(self):
        # verifies: REQ-SCAN-909#CASE-6  # verifies: ARCH-SCAN-002#CASE-5
        _write(self.at("a.py"), tag("AB-CD-001") + "\n")
        _write(self.at("b.py"), tag("AB-CD-002") + "\n")
        real = open

        def deny(path, *args, **kwargs):
            if str(path).endswith("a.py"):
                raise PermissionError(13, "denied")
            return real(path, *args, **kwargs)
        with mock.patch("builtins.open", deny):
            members, _ac, _lv = R.scan_all(self.d)
        self.assertEqual(["AB-CD-002"], list(members))

    def test_the_requirements_folder_named_by_a_dot_is_not_scanned(self):
        # verifies: REQ-SCAN-909#CASE-3
        _write(self.at("requirements", "x.py"), tag("AB-CD-001") + "\n")
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.at("requirements"))
        self.assertEqual({}, R.scan_members("..", "."))

    def _tags(self, name, text):
        _write(self.at(name), text)
        return [[cap, line] for _role, cap, line in R._scan_file_tags(self.at(name))]

    def test_only_a_bare_fence_closes_and_a_tab_opens_none(self):
        # verifies: REQ-SCAN-992#CASE-4  # tested-by: REQ-SCAN-992 @unit
        html = "<!-- %s -->\n"
        one, two = html % tag("AB-CD-001")[2:], html % tag("AB-CD-002")[2:]
        self.assertEqual([["AB-CD-002", 5]],
                         self._tags("a.md", "```\n```python\n" + one + "```\n" + two))
        self.assertEqual([["AB-CD-002", 3]], self._tags("b.md", "\t```\n\t" + one + two))

    def test_a_tag_on_a_later_line_of_a_js_comment_counts(self):  # verifies: REQ-SCAN-992#CASE-6
        text = "/* first\n   it's here, " + tag("AB-CD-001")[2:] + "\n */ const s = '"
        self.assertEqual([["AB-CD-001", 2]],
                         self._tags("a.js", text + tag("AB-CD-002")[2:] + "';\n"))

    def test_an_ignored_cli_covers_the_package_by_itself(self):  # verifies: REQ-SCAN-909#CASE-5
        # With the CLI on disk REQ-SCAN-1136 hides the package whatever this rule does.
        _write(self.at("scripts", "reqmap_engine", "a.py"), tag("AB-CD-001") + "\n")
        _write(self.at(".reqmapignore"), "scripts/reqmap.py\n")
        self.assertEqual({}, R.scan_members(self.d))

    def test_a_bom_hides_neither_a_definition_nor_an_empty_test(self):
        # tested-by: REQ-MEMBERDRIFT-982 @unit
        from reqmap_engine import memberspans, vacuoustests
        _write(self.at("a.py"), "def f():\n    return 1\n", "utf-8-sig")
        self.assertEqual([(1, 1, 2, "f")],
                         memberspans._py_def_spans(self.at("a.py")))
        _write(self.at("test_a.py"), "def test_f():  %s\n    pass\n"
               % v_tag("REQ-A-001", "CASE-1"), "utf-8-sig")
        found = vacuoustests.vacuous_tests(
            self.d, {"REQ-A-001": {"CASE-1": [("test_a.py", 1)]}})
        self.assertEqual(["test_f"], [f["test"] for f in found])

    def test_a_source_glob_works_under_a_folder_with_brackets(self):
        # tested-by: REQ-CUSTOMTRACE-1113 @unit
        from reqmap_engine import customtrace
        _write(self.at("a[1]", "reqs", "x.txt"), "A_1: does it.\n")
        self.assertEqual(1, len(customtrace._matching(self.at("a[1]"), "reqs/*.txt")))


class GitRegressions(_Dir):  # tested-by: REQ-REVISION-1157, REQ-CHECK-830 @unit
    def test_history_reads_a_file_with_a_non_ascii_name(self):
        self.git("init", "-q")
        _write(self.at("requirements", "Cerință.md"), _spec("REQ-A-001", ["`f` runs."]))
        self.git("add", ".")
        self.git("commit", "-qm", "one")
        from reqmap_engine import revisions
        rows = revisions._commits(self.d, "requirements/Cerință.md")
        self.assertEqual(["requirements/Cerință.md"], [r[3] for r in rows])

    @unittest.skipUnless(os.path.normcase("A") == "a", "case-insensitive paths only")
    def test_a_committed_lock_is_tracked_in_any_spelling_of_the_folder(self):
        self.git("init", "-q")
        _write(self.at("Requirements", "_reqlock.json"), "{}")
        self.assertEqual(1, len(R.locks.untracked_locks(self.at("requirements"))))
        self.git("add", ".")
        self.assertEqual([], R.locks.untracked_locks(self.at("requirements")))


class DesignRegressions(unittest.TestCase):  # tested-by: REQ-DESIGN-955 @unit
    def test_a_lifetime_and_a_digit_separator_open_no_literal(self):
        from reqmap_engine import design_brace as D
        rust = "fn a<'a>(x: &'a str) -> i32 {\n  let c = 'x';\n  1\n}\n"
        self.assertEqual(["a"], [f["name"] for f in
                                 D._brace_fns(D._design_mask(rust, rust=True))])
        cpp = "int a() {\n  return 1'000 + b(); }\nint b() {\n  return 2; }\n"
        self.assertEqual(["a", "b"], [f["name"] for f in
                                      D._brace_fns(D._design_mask(cpp))])
        self.assertNotIn("{", D._design_mask("x = '{ a'; y = 'b {'"))

    def test_a_long_list_without_spaces_is_read_in_linear_time(self):
        from reqmap_engine import design_brace as D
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
            out = subprocess.run([sys.executable, "-X", "utf8", R.__file__, "ask", "--design"],
                                 cwd=d, capture_output=True, encoding="utf-8", timeout=120)
        self.assertNotIn("did not parse", out.stdout)

    def test_two_recursive_methods_that_differ_are_two_bodies(self):
        from reqmap_engine import design_brace as D
        src = ("class A {\n  int go(int n) { if (n) { x(); } return go(1); }\n}\n"
               "class B {\n  int go(int n) { if (n) { y(); } return go(1); }\n}\n")
        masked = D._design_mask(src)
        a, b = D._brace_classes(src, masked, D._brace_fns(masked))
        self.assertNotEqual(a["methods"]["go"], b["methods"]["go"])


class DraftRegressions(unittest.TestCase):  # tested-by: REQ-EXTRACT-1099, REQ-EXTRACT-1142 @unit
    def test_the_other_branch_of_a_conditional_build_is_not_dead(self):
        from reqmap_engine.csignals import c_signals
        body = "int f(void) {\n#ifdef A\n  return 1;\n%s  return 3;\n%s}\n"
        self.assertEqual([], c_signals(body % ("#else\n", "#endif\n")))
        self.assertEqual([(4, "dead")], c_signals(body % ("", "#endif\n")))

    def test_a_form_feed_moves_no_line_number(self):
        from reqmap_engine.draftquestions import draft_questions
        src = "x = 1\n\f\ny = 2  # TO" + "DO: later\n"
        asks, _, _ = draft_questions("a.py", src)
        self.assertIn("`a.py:3`: `y = 2", asks[0])


class ParseRegressions(_Dir):  # tested-by: REQ-PARSE-891, REQ-MODULEFILE-056 @unit
    def test_a_quoted_list_item_keeps_its_comma_and_loses_its_quotes(self):
        meta, _ = R.parse_frontmatter(
            "---\ntags: [\"a, b\", 'c', d's, e]\n---\n")
        self.assertEqual(["a, b", "c", "d's", "e"], meta["tags"])

    def test_a_bracket_inside_a_quoted_item_ends_no_list(self):
        for text, want in (('["a [x]", b]  # c]', ["a [x]", "b"]),
                           ("[d's, b] # it's [x]", ["d's", "b"]),
                           ("['a]', b", ["a]", "b"])):
            meta, _ = R.parse_frontmatter("---\ntags: " + text + "\n---\n")
            self.assertEqual(want, meta["tags"], text)

    def test_a_comment_or_a_blank_line_loses_no_list_item(self):
        for text in (":  # upstream\n  - A-1\n  - B-2", ":\n  # why\n  - A-1\n  - B-2",
                     ":\n  - A-1\n\n  # and\n  - B-2"):
            meta, _ = R.parse_frontmatter(
                "---\ndepends_on" + text + "\nowner: x\n---\n")
            self.assertEqual((["A-1", "B-2"], "x"),
                             (meta["depends_on"], meta["owner"]), text)

    def test_a_list_in_a_one_word_field_is_named_not_crashed_on(self):
        for key in ("status", "layer", "level", "form", "priority", "milestone", "area"):
            text = _spec("REQ-A-001", ["`f` runs."])
            text = re.sub(r"(?m)^%s:.*\n" % key, "", text)
            _write(self.at("requirements", "REQ-A-001.md"), text.replace(
                "id: REQ-A-001\n", "id: REQ-A-001\n%s: [bus, x]\n" % key, 1))
            ws = R.Workspace.load(self.at("requirements"), self.d)
            self.assertEqual("[bus, x]", ws.reqs["REQ-A-001"]["meta"][key])
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_check(ws, False)
                self.assertEqual(0, R.cmd_next(ws))
                R.cmd_show(ws, "REQ-A-001")
            if key in ("status", "layer", "level", "form"):
                self.assertIn("invalid %s '[bus, x]'" % key, buf.getvalue())

    def test_a_blank_first_line_hides_no_requirement(self):
        text = _spec("REQ-A-001", ["`f` runs."]).replace("id: REQ-A-001\n", "")
        for tail in ("", "\n" + _spec("REQ-A-002", ["`g` runs."])):
            _write(self.at("REQ-A-001.md"), "\n\n" + text + tail)
            self.assertIn("REQ-A-001", R.load_requirements(self.d))

    def test_a_status_after_a_blank_first_line_is_written(self):
        # tested-by: REQ-PROMOTE-894 @unit
        _write(self.at("REQ-A-001.md"), "\n" + _spec("REQ-A-001", ["`f` runs."]))
        r = R.load_requirements(self.d)["REQ-A-001"]
        self.assertTrue(R._write_frontmatter_status(r, "draft"))
        self.assertEqual("draft", R.load_requirements(self.d)["REQ-A-001"]["meta"]["status"])

    def test_a_text_source_is_named_from_the_code_root(self):
        # tested-by: REQ-CUSTOMTRACE-1113 @unit
        from reqmap_engine import customtrace
        from reqmap_engine.parse import RequirementIndex
        _write(self.at("reqs", "x.txt"), "A_1: does it.\n")
        src = {"glob": "reqs/*.txt", "format": "text", "start": r"^([A-Z]_\d):",
               "status": "confirmed", "owner": "external"}
        with mock.patch.object(cfg, "REQUIREMENT_SOURCES", [src]):
            reqs = customtrace.load_sources(RequirementIndex(), self.d)
        self.assertEqual("reqs/x.txt", R.text._req_file(reqs, "A_1"))


class LintRegressions(unittest.TestCase):
    ATOMIC = ("# T\n\n> The relay replies {}.\n\nScenario: it runs\n"
              "  Given a tag\n  When it runs\n  Then {}\n")

    def test_the_atomic_statement_is_linted(self):  # tested-by: REQ-LINT-864 @unit
        def checks(word):
            return [f["check"] for f in R.lintprose._terms_lint(
                self.ATOMIC.format(word, "it exits 0"))]
        self.assertEqual(["vague-term"], checks("quickly"))
        self.assertEqual([], checks("in 5 ms"))

    def test_the_atomic_scenario_answers_the_failure_question(self):
        # tested-by: REQ-CLARIFY-956 @unit
        def rules(then):
            r = {"meta": {}, "body": self.ATOMIC.format("in 5 ms", then)}
            return [q["rule"] for q in R._clarify_questions("REQ-A-001", r)]
        self.assertNotIn("no-failure-case", rules("an invalid tag is refused"))
        self.assertIn("no-failure-case", rules("it exits 0"))

    def test_a_deferring_option_is_named(self):  # tested-by: REQ-LINTCHECKS-1089 @unit
        with mock.patch.object(cfg, "LINT_QUESTION_DEFER_WORDS", ["later"]):
            found = R.lintquestions._question_checks(
                "", "Which one?", ["a) decide later", "b) now", "c) ask later"], {})
        details = [f["detail"] for f in found if f["check"] == "option-defers-decision"]
        self.assertEqual(2, len(details))
        self.assertIn("option a)", details[0])
        self.assertIn("option c)", details[1])


class ClarifyRegressions(unittest.TestCase):  # tested-by: REQ-CLARIFY-956, REQ-CLARIFY-957 @unit
    def _qs(self, clause, *cases):
        body = _spec("REQ-A-001", [clause], cases).split("---\n", 2)[2]
        return R._clarify_questions("REQ-A-001", {"meta": {}, "body": body})

    def test_an_unknown_id_is_json_when_json_is_asked(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = R.cmd_clarify({}, "NOPE-1", as_json=True)
        rec = json.loads(buf.getvalue())
        self.assertEqual((1, [], "NOPE-1"), (rc, rec["requirements"], rec["id"]))
        self.assertIn("no requirement", rec["error"])

    def test_a_negated_failure_is_no_failure_case(self):
        def asked(then):
            return "no-failure-case" in [q["rule"] for q in self._qs(
                "`f` runs.", "CASE-1 — c\n  Given x\n  When y\n  Then " + then)]
        self.assertTrue(asked("it reports no errors and no conflicts"))
        self.assertFalse(asked("it reports an error"))

    def test_lint_and_clarify_read_the_same_vague_words(self):
        self.assertEqual({"various"},
                         set(R.lintprose.LINT_VAGUE_TERMS) - set(cfg.CLARIFY_HEDGES))

    def test_a_case_with_no_steps_is_asked_about(self):  # verifies: REQ-CLARIFY-956#CASE-4
        q, = [q for q in self._qs("`f` runs.", "CASE-1 — it works")
              if q["rule"] == "case-without-steps"]
        self.assertEqual("advisory", q["severity"])
        self.assertIn("CASE-1", q["question"])

    def test_a_threshold_is_asked_only_of_a_quantity(self):
        def ask(word):
            return next(q["question"] for q in self._qs("`f` works {} on x.".format(word))
                        if q["rule"] == "vague-term")
        self.assertIn("threshold", ask("quickly"))
        self.assertIn("cover", ask("and/or"))
        self.assertIn("check", ask("gracefully"))


class RuleRegressions(_Dir):  # tested-by: REQ-RULES-947, REQ-ROADMAP-907, REQ-ROADMAP-998 @unit
    def _corpus(self):
        """One requirement per link-sync error, and one exempt from its own."""
        reqs = self.at("requirements")
        extra = {"AB-CD-001": "", "AB-CD-002": "depends_on: [AB-CD-404]\n",
                 "AB-CD-003": "gate_exempt: [RM006]\n"}
        for rid, line in extra.items():
            _write(os.path.join(reqs, rid + ".md"), _spec(rid, ["`gate` runs."], extra=line))
        bad = _spec("AB-CD-004", ["`gate` runs."])
        _write(os.path.join(reqs, "AB-CD-004.md"), re.sub(r"layer: \w+", "layer: nope", bad))
        _write(self.at("a.py"), tag("AB-CD-002") + "\n" + tag("AB-CD-004") + "\n"
               + tag("AB-CD-405") + "\n")
        return R.Workspace.load(reqs, self.d)

    def test_health_counts_every_link_sync_error_the_gate_prints(self):
        # verifies: REQ-RULES-947#CASE-4  # verifies: ARCH-RULES-059#CASE-2
        ws = self._corpus()
        errors, _warns = R.run_gate_rules(R.GateContext(ws))
        self.assertEqual(["RM001", "RM002", "RM003", "RM006"],
                         sorted(e["rule"] for e in errors))
        self.assertEqual(sorted(map(str, errors)),
                         sorted(R._link_sync_errors(ws.reqs, ws.members)))

    def test_strict_spares_a_broken_test_link_of_a_draft(self):
        # verifies: REQ-RULES-947#CASE-3
        reqs = self.at("requirements")
        for rid, status in (("AB-CD-001", "confirmed"), ("AB-CD-002", "draft")):
            _write(os.path.join(reqs, rid + ".md"), re.sub(
                r"status: \w+", "status: " + status, _spec(rid, ["`gate` runs."])))
        _write(self.at("test_a.py"), "x = 1  # %s: AB-CD-001, AB-CD-002\n" % "tested-by")
        ctx = R.GateContext(R.Workspace.load(reqs, self.d))
        errors, warns = R.run_gate_rules(ctx, strict=True)
        self.assertEqual((["AB-CD-001"], ["AB-CD-002"]), tuple(
            [f["rid"] for f in found if f["rule"] == "RM012"] for found in (errors, warns)))

    def test_no_roadmap_signal_moves_the_score_or_the_exit_code(self):
        # verifies: REQ-ROADMAP-907#CASE-3  # verifies: REQ-ROADMAP-998#CASE-3
        reqs = self.at("requirements")
        _write(os.path.join(reqs, "AB-CD-001.md"),
               _spec("AB-CD-001", ["`gate` runs."], extra="milestone: v2.13\n"))
        _write(self.at("a.py"), tag("AB-CD-001") + "\n")

        def run(command, **kwargs):
            out = io.StringIO()
            with redirect_stdout(out):
                code = command(R.Workspace.load(reqs, self.d), **kwargs)
            return code, out.getvalue()
        before, audit = run(R.cmd_health, as_json=True), run(R.cmd_audit)
        _write(self.at("TODO.md"), "## v2.8\n- [ ] a\n\n## Deferred\n- [ ] b\n")
        _write(self.at("ROADMAP.md"), "## Now\n- [ ] a | req: AB-CD-404\n\n## Later\n- [ ] b\n")
        after, audited = run(R.cmd_health, as_json=True), run(R.cmd_audit)
        old, new = json.loads(before[1]), json.loads(after[1])
        self.assertEqual({"todo": "v2.8", "requirements": "v2.13"}, new["roadmap_behind"])
        self.assertIn("score", old)
        self.assertEqual((before[0], old["score"]), (after[0], new["score"]))
        self.assertIn("points at nothing", audited[1])
        self.assertEqual(audit[0], audited[0])


class MapRegressions(_Dir):  # tested-by: REQ-ROADMAP-998, REQ-MAPDIAGRAMS-874 @unit
    def test_a_heading_that_hides_items_is_named(self):  # verifies: REQ-ROADMAP-998#CASE-2
        _write(self.at("ROADMAP.md"), "## Someday\n- [ ] one\n\n## Notes\ntext\n")
        self.assertEqual([], R.mapdata._read_roadmap(self.d))
        line, = R.mapdata._roadmap_plan_problems(self.d, {})
        self.assertIn("`## Someday`", line)
        self.assertIn("1 item", line)

    def test_an_item_key_ends_where_the_next_one_starts(self):
        # verifies: REQ-ROADMAP-998#CASE-4
        items = R.mapdata._parse_roadmap_from_text(
            "## Later\n- [ ] a | unpark: when `x|y` lands | req: AB-CD-001\n"
            "- [ ] b | unpark: | req: AB-CD-001\n- [ ] c | req: AB-CD-001 | unpark: now\n")
        self.assertEqual(["when `x|y` lands", None, "now"], [i["unpark"] for i in items])
        self.assertEqual(["b"], [i["name"] for i in
                                 R.mapdata._roadmap_plan_gaps(items, {"AB-CD-001": {}})[1]])

    def test_an_item_may_name_an_id_with_a_dot(self):  # verifies: REQ-ROADMAP-998#CASE-3
        items = R.mapdata._parse_roadmap_from_text(
            "## Now\n- [ ] a | req: SR-1.2\n- [ ] b | req: AB-CD-001.\n")
        self.assertEqual(["SR-1.2", "AB-CD-001"], [i["req"] for i in items])

    def _roadmap(self, todo, milestone):
        _write(self.at("TODO.md"), todo)
        signals = R.mapdata._roadmap_signals(self.d)
        reqs = {"A": {"meta": {"milestone": milestone}}}
        return signals, R.mapdata._roadmap_behind(reqs, signals)

    def test_a_missing_patch_is_zero_in_a_milestone(self):
        # verifies: REQ-ROADMAP-907#CASE-4  # verifies: REQ-ROADMAP-983#CASE-3
        # tested-by: REQ-ROADMAP-907, REQ-ROADMAP-983 @unit
        for todo, milestone in (("v2.10", "v2.10.0"), ("v2.10.0", "v2.10"), ("v3", "v3.0.0")):
            _s, (behind, _new, unmapped) = self._roadmap("## %s\n- [x] a\n" % todo, milestone)
            self.assertEqual((False, False), (behind, unmapped), (todo, milestone))
        _s, (behind, _new, _u) = self._roadmap("## v2.10\n- [x] a\n", "v2.10.1")
        self.assertTrue(behind)

    def test_a_placeholder_is_not_a_version_heading(self):  # verifies: REQ-ROADMAP-907#CASE-6
        text = "## v2.16: now\n- [ ] a\n\n## v2.x ideas\n- [ ] b\n"
        signals, _b = self._roadmap(text, "v2.16")
        self.assertEqual(["v2.x ideas"], signals["unversioned_headings"])
        self.assertEqual(["v2.16", "v2.16"],
                         [t["milestone"] for t in R._parse_todos_from_text(text)])

    def test_a_tag_alone_makes_a_planned_version_stale(self):
        # verifies: REQ-PLANSTALE-1013#CASE-5  # tested-by: REQ-PLANSTALE-1013 @integration
        reqs = self.at("requirements")
        _write(os.path.join(reqs, "_planning.json"),
               '{"milestones": {"v1.2": {"due": "2026-01-01"}}}')
        self.git("init", "-q")
        self.git("commit", "-q", "--allow-empty", "-m", "x")
        self.git("tag", "v1.2.0")
        self.git("tag", "v9.0.0-rc1")                           # not a version, so no baseline
        want = {"baseline": "v1.2.0", "source": "git tag", "milestones": ["v1.2"]}
        out = io.StringIO()
        with redirect_stdout(out):
            R.cmd_health(R.Workspace.load(reqs, self.d), True)
        self.assertEqual(want, json.loads(out.getvalue()).get("plan_shipped"))

    def test_the_plan_s_advice_reaches_the_summary_sync_prints(self):
        # verifies: REQ-UNPLANNED-1024#CASE-1  # verifies: REQ-PLANINPUT-1086#CASE-5
        # tested-by: REQ-UNPLANNED-1024 @unit
        reqs = self.at("requirements")
        _write(os.path.join(reqs, "_planning.json"), '{"bars": [], "owner": "me"}')
        _write(self.at("ROADMAP.md"), "## Now\n- [ ] ship it\n\n## Later\n- [x] done one\n")
        out = io.StringIO()
        with redirect_stdout(out):
            R.audittail._audit_summary({}, {}, reqs, self.d)
        self.assertIn("1 Now/Next ROADMAP item(s) have no bar", out.getvalue())
        self.assertIn("key 'owner' is read by nothing", out.getvalue())
        self.assertNotIn("carry no `unpark:`", out.getvalue())      # a done item is not parked

    def test_a_lane_is_free_when_the_plan_lists_none(self):
        # verifies: REQ-PLANINPUT-1086#CASE-4  # tested-by: REQ-PLANINPUT-1086 @unit
        from reqmap_engine import planschema
        _write(self.at("_planning.json"),
               '{"bars": [{"title": "a", "start": "2026-01-01", "lane": "Engine"}]}')
        self.assertEqual([], planschema.plan_input_problems(self.d))

    def test_the_page_names_its_branch_and_another_branch_keeps_the_map_fresh(self):
        # verifies: REQ-PLANBRANCH-1011#CASE-2  # verifies: REQ-PLANBRANCH-1011#CASE-3
        # tested-by: REQ-PLANBRANCH-1011 @integration
        reqs = self.at("requirements")
        _write(os.path.join(reqs, "AB-CD-001.md"), _spec("AB-CD-001", ["`gate` runs."]))
        _write(self.at("a.py"), tag("AB-CD-001") + "\n")

        def page_branch():      # what `_map.html` embeds
            data = R.Workspace.load(reqs, self.d).map_data(self.d)
            return json.loads(R.mapjson._build_json_text(data, stamped=True)).get("branch")

        def run_map(**kwargs):
            with redirect_stdout(io.StringIO()):
                return R.cmd_map(R.Workspace.load(reqs, self.d), self.d, **kwargs)
        self.assertIsNone(page_branch())                        # no git at all
        self.git("init", "-q")
        self.git("checkout", "-q", "-b", "one")
        self.git("commit", "-q", "--allow-empty", "-m", "x")
        self.assertEqual("one", page_branch())
        run_map()
        self.git("checkout", "-q", "-b", "two")
        self.assertEqual("two", page_branch())
        self.assertEqual(0, run_map(check=True))
        self.git("checkout", "-q", "--detach")
        self.assertIsNone(page_branch())

    def test_the_markdown_map_carries_no_date(self):
        text = R.mapmd._build_md_text({"nodes": [], "edges": []})
        self.assertNotIn("generated:", text)

    def test_a_title_holds_no_mermaid_entity(self):
        self.assertEqual("a #35;quot; b #35;35; #1", R.mapmd._mlabel("a #quot; b #35; #1"))


class McpRegressions(unittest.TestCase):  # tested-by: REQ-MCPRESOURCES-1030, REQ-MCPPROTOCOL-1027, REQ-MCPTOOLS-1028 @unit
    def test_a_resource_id_is_never_an_option(self):
        calls = []
        server = {"allow_writes": False, "workspace": [],
                  "run": lambda argv, ws: calls.append(argv) or (0, "{}")}
        with self.assertRaises(LookupError):
            R.mcp.read_resource("reqmap://requirement/--audit", server)
        self.assertEqual([], calls)

    def test_a_deeply_nested_line_is_a_parse_error(self):
        args = mock.Mock(root=".", reqs=None, code=None, cache=False, allow_writes=False)
        out = io.BytesIO()
        ping = b'{"jsonrpc": "2.0", "id": 2, "method": "ping"}\n'
        R.mcp.serve(args, stdin=[b"[" * 200000 + b"\n", ping], stdout=out)
        first, second = [json.loads(x) for x in out.getvalue().splitlines()]
        self.assertEqual(-32700, first["error"]["code"])
        self.assertEqual({}, second["result"])

    def test_an_unreadable_number_or_a_lone_surrogate_does_not_end_the_server(self):
        args = mock.Mock(root=".", reqs=None, code=None, cache=False, allow_writes=False)
        out = io.BytesIO()
        limit = getattr(sys, "get_int_max_str_digits", int)()   # 0: this Python reads any
        lines = [b'{"jsonrpc": "2.0", "id": 1, "method": "\\ud800"}\n',
                 b'{"jsonrpc": "2.0", "id": ' + b"1" * (limit + 1) + b', "method": "x"}\n',
                 b'{"jsonrpc": "2.0", "id": 2, "method": "ping"}\n']
        R.mcp.serve(args, stdin=lines, stdout=out)
        replies = [json.loads(x) for x in out.getvalue().splitlines()]
        self.assertEqual([-32601, -32700 if limit else -32601],
                         [r["error"]["code"] for r in replies[:2]])
        self.assertEqual({}, replies[2]["result"])

    def test_dupes_offers_no_argument_that_does_nothing(self):
        tool = next(t for t in R.mcp.MCP_TOOLS if t["name"] == "reqmap_dupes")
        self.assertEqual(["threshold"], [p["name"] for p in tool["params"]])


class PlanningRegressions(_Dir):  # tested-by: REQ-PLANADVANCE-1020, REQ-RELEASECMD-1018 @unit
    def _plan(self, raw):
        _write(self.at("_planning.json"), json.dumps(raw))

    def _apply(self):
        from reqmap_engine import release
        release.apply_release({"files": [], "target": "v1.1.0",
                               "changelog": "## v1.1.0 — 2026-01-02\n\n**x.**\n"},
                              self.d, self.d)
        with open(self.at("_planning.json"), encoding="utf-8") as f:
            return json.load(f)

    def test_every_spelling_of_the_released_version_leaves_the_plan(self):
        self._plan({"milestones": {"v1.1": {"label": "a"}, "v1.1.0": {"label": "b"},
                                   "v1.2": {"label": "c"}}, "bars": None})
        self.assertEqual({"v1.2"}, set(self._apply()["milestones"]))

    def test_the_changelog_keeps_its_line_endings(self):
        self._plan({})
        with open(self.at("CHANGELOG.md"), "wb") as f:
            f.write(b"# Changelog\r\n\r\n## v1.0.0\r\n")
        self._apply()
        with open(self.at("CHANGELOG.md"), "rb") as f:
            raw = f.read()
        self.assertIn(b"v1.1.0", raw)
        self.assertEqual(raw.count(b"\n"), raw.count(b"\r\n"))

    def test_a_wrong_typed_container_or_a_repeated_lane_is_named(self):
        # tested-by: REQ-PLANINPUT-1086 @unit
        # verifies: REQ-PLANINPUT-1086#CASE-7
        from reqmap_engine import planschema, targets
        for raw, word in (({"lanes": 5}, "`lanes`"), ({"bars": True}, "`bars`"),
                          ({"bars": None}, "`bars`"),
                          ({"lanes": ["A", "B", "A"]}, "'A' is listed twice")):
            self._plan(raw)
            line, = planschema.plan_input_problems(self.d)
            self.assertIn(word, line)
        self.assertEqual(["A", "B"], targets.load_targets(self.d)["lanes"])

    def test_a_dotted_path_resolves_like_a_plain_one(self):
        # tested-by: REQ-PLANDRIFT-1002 @unit
        from reqmap_engine import plandrift
        known = {"src/app/a.py"}
        for cited in ("./app/a.py", "../app/a.py", ".\\app\\a.py"):
            self.assertEqual("src/app/a.py", plandrift._resolves(cited, known), cited)
        self.assertIsNone(plandrift._resolves("./other/a.py", known))


if __name__ == "__main__":
    unittest.main()
