"""A repository's own trace convention (ADR-0077): `TRACE_TAGS`,
`TEST_FILE_PATTERNS` and `REQUIREMENT_SOURCES` in `_config.json`.

Part of the `test_reqmap` suite — run it through the aggregator
(`python scripts/test_reqmap.py`), or on its own with
`python -m unittest test_reqmap_customtrace`.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reqmap as R
from test_reqmap_common import _write

ENGINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reqmap.py")
FORM = r"\\trace\{([A-Z0-9_]+)\}"          # reads `\trace{AB_CD12}`
TEXT_SOURCE = {"glob": "modules/*/reqs/**/*.txt", "format": "text",
               "start": r"^([A-Z][A-Z0-9_]+):"}
HTML_SOURCE = {"glob": "specs/*.html", "format": "html",
               "start": r"^\s*([A-Z][A-Z0-9_]+)\s"}


def _run(cwd, *args):
    return subprocess.run(
        [sys.executable, "-X", "utf8", ENGINE, *args], cwd=cwd,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        universal_newlines=True, encoding="utf-8", timeout=120)


def _tmp(test):
    d = tempfile.mkdtemp()
    test.addCleanup(shutil.rmtree, d, True)
    return d


def _repo(test, config=None):
    """A repository written only in the invented `\\trace{ID}` convention:
    requirements as text in two module folders and as an HTML table, code,
    a `*Test.cpp` test, and one tag to an id nobody defines."""
    d = _tmp(test)
    os.makedirs(os.path.join(d, "requirements"))
    cfg = {"TRACE_TAGS": [{"pattern": FORM, "role": "auto"}],
           "TEST_FILE_PATTERNS": ["**/*Test.cpp"],
           "REQUIREMENT_SOURCES": [TEXT_SOURCE, HTML_SOURCE]}
    cfg.update(config or {})
    _write(os.path.join(d, "requirements", "_config.json"), json.dumps(cfg))
    _write(os.path.join(d, "modules", "brake", "reqs", "brake.txt"),
           "AB_CD12: The light turns on above 5 percent. It turns off when "
           "released.\n\nAB_CD13: A reading outside 0 to 100 turns it on.\n")
    _write(os.path.join(d, "modules", "door", "reqs", "sub", "door.txt"),
           "AB_DL01: The doors lock above 15 km/h.\n")
    _write(os.path.join(d, "specs", "spec.html"),
           "<html><body><table>\n<tr><td>AB_HT01</td><td>The horn sounds while "
           "the button is pressed.</td></tr>\n</table></body></html>\n")
    _write(os.path.join(d, "src", "brake.cpp"),
           "/// \\trace{AB_CD12}\nbool on(float p) { return p > 5.0f; }\n"
           "/// \\trace{AB_ZZ99}\nvoid stray() {}\n")
    _write(os.path.join(d, "src", "BrakeTests", "BrakeLightTest.cpp"),
           "/// \\trace{AB_CD12}\nTEST(BrakeLight, On) { EXPECT_TRUE(on(20.0f)); }\n")
    return d


def _patched(**values):
    return mock.patch.multiple(R.config, **values)


class CustomTags(unittest.TestCase):  # tested-by: REQ-CUSTOMTRACE-1110 @unit
    def test_a_configured_form_is_a_member(self):
        # verifies: REQ-CUSTOMTRACE-1110#CASE-1
        d = _tmp(self)
        fp = os.path.join(d, "src", "a.cpp")
        _write(fp, "/// \\trace{AB_CD12}\nint x;\n")
        with _patched(TRACE_TAGS=[{"pattern": FORM, "role": "implements"}]):
            self.assertEqual([["implements", "AB_CD12", 1]], R.tags._scan_file_tags(fp))

    def test_auto_follows_the_file(self):
        # verifies: REQ-CUSTOMTRACE-1110#CASE-2
        d = _tmp(self)
        code = os.path.join(d, "src", "a.cpp")
        test = os.path.join(d, "src", "ATest.cpp")
        for fp in (code, test):
            _write(fp, "/// \\trace{AB_CD12}\n")
        with _patched(TRACE_TAGS=[{"pattern": FORM, "role": "auto"}],
                      TEST_FILE_PATTERNS=["**/*Test.cpp"]):
            self.assertEqual("implements", R.tags._scan_file_tags(code)[0][0])
            self.assertEqual("tested-by", R.tags._scan_file_tags(test)[0][0])

    def test_auto_does_not_depend_on_where_the_repo_is_cloned(self):
        # verifies: REQ-CUSTOMTRACE-1110#CASE-2
        d = _tmp(self)
        fp = os.path.join(d, "tests", "clone", "src", "a.cpp")
        _write(fp, "/// \\trace{AB_CD12}\n")
        with _patched(TRACE_TAGS=[{"pattern": FORM, "role": "auto"}]):
            self.assertEqual("implements", R.tags._scan_file_tags(
                fp, rel="src/a.cpp")[0][0])

    def test_a_configured_tag_to_no_requirement_is_dangling(self):
        # verifies: REQ-CUSTOMTRACE-1110#CASE-3
        out = _run(_repo(self), "gate").stdout
        self.assertIn("RM001", out)
        self.assertIn("AB_ZZ99", out)

    def test_a_bad_form_is_skipped(self):
        # verifies: REQ-CUSTOMTRACE-1110#CASE-4
        kept, problems = R.customtrace.validate_tags(
            [{"pattern": "trace", "role": "implements"},
             {"pattern": FORM, "role": "owns"}])
        self.assertEqual([], kept)
        self.assertEqual(2, len(problems))
        d = _tmp(self)
        fp = os.path.join(d, "a.py")
        _write(fp, "# " + "impl" + "ements: REQ-A-001\n")
        with _patched(TRACE_TAGS=kept):
            self.assertEqual("REQ-A-001", R.tags._scan_file_tags(fp)[0][1])


class TestFileGlobs(unittest.TestCase):  # tested-by: REQ-CUSTOMTRACE-1112 @unit
    def test_a_glob_makes_a_test_file(self):
        # verifies: REQ-CUSTOMTRACE-1112#CASE-1
        with _patched(TEST_FILE_PATTERNS=["**/*Test.cpp"]):
            self.assertTrue(R.tags._is_test_path("src/BrakeLightTest.cpp"))
            self.assertTrue(R.tags._is_test_path(
                os.path.join(os.sep, "repo", "src", "BrakeLightTest.cpp")))
            self.assertTrue(R.tags._is_test_path("BrakeLightTest.cpp"))   # at the root

    def test_the_convention_still_holds(self):
        # verifies: REQ-CUSTOMTRACE-1112#CASE-2
        with _patched(TEST_FILE_PATTERNS=["**/*Test.cpp"]):
            self.assertTrue(R.tags._is_test_path("tests/brake_light.cpp"))

    def test_without_the_glob_it_is_code(self):
        # verifies: REQ-CUSTOMTRACE-1112#CASE-3
        with _patched(TEST_FILE_PATTERNS=[]):
            self.assertFalse(R.tags._is_test_path("src/BrakeLightTest.cpp"))


class RequirementSources(unittest.TestCase):  # tested-by: REQ-CUSTOMTRACE-1113 @unit
    def _load(self, d, *sources):
        kept, problems = R.customtrace.validate_sources(list(sources))
        self.assertEqual([], problems)
        reqs = R.parse.RequirementIndex()
        with _patched(REQUIREMENT_SOURCES=kept):
            R.customtrace.load_sources(reqs, d)
        return reqs

    def test_text_in_two_module_folders_is_read(self):
        # verifies: REQ-CUSTOMTRACE-1113#CASE-1
        reqs = self._load(_repo(self), TEXT_SOURCE)
        self.assertEqual({"AB_CD12", "AB_CD13", "AB_DL01"}, set(reqs))
        self.assertTrue(reqs["AB_DL01"]["path"].endswith(
            os.path.join("door", "reqs", "sub", "door.txt")))
        clauses = R.sections._from_any(R.text._bullets, reqs["AB_CD12"]["body"],
                                       R.sections.CONTRACT_LABELS)
        self.assertEqual(2, len(clauses))

    def test_an_html_table_row_is_one_requirement(self):
        # verifies: REQ-CUSTOMTRACE-1113#CASE-2
        reqs = self._load(_repo(self), HTML_SOURCE)
        self.assertEqual(["AB_HT01"], list(reqs))
        self.assertIn("The horn sounds while the button is pressed.",
                      reqs["AB_HT01"]["body"])

    def test_a_row_over_several_lines_is_still_one_requirement(self):
        # verifies: REQ-CUSTOMTRACE-1113#CASE-2
        row = "<table><tr>\n<td>{0}AB_HT01{1}</td>\n<td>{0}LED turns on.{1}</td>\n</tr></table>"
        for opened, closed in (("", ""), ("<p>", "</p>")):
            text = R.customtrace.html_to_text(row.format(opened, closed))
            self.assertIn("AB_HT01 LED turns on.", text.splitlines())

    def test_a_commented_out_requirement_is_not_read(self):
        # tested-by: REQ-CUSTOMTRACE-1113 @unit
        self.assertNotIn("AB_2", R.customtrace.html_to_text("<!-- <p>AB_2: old.</p> --><p>x</p>"))

    def test_a_text_requirement_is_not_held_to_the_markdown_format(self):
        # verifies: REQ-CUSTOMTRACE-1113#CASE-3
        out = _run(_repo(self), "gate", "--full").stdout
        for absent in ("missing-section", "RM014", "RM011"):
            self.assertNotIn(absent, out)
        audit = _run(_repo(self), "gate", "--audit").stdout
        for absent in ("missing-section", "RM014", "RM011"):
            self.assertNotIn(absent, audit)
        self.assertIn("readability: 4 non-draft requirement(s) linted · 0 error(s) · "
                      "0 warning(s)", out)

    def test_a_source_that_matches_nothing_is_named(self):
        # verifies: REQ-CUSTOMTRACE-1113#CASE-4
        d = _repo(self, {"REQUIREMENT_SOURCES": [dict(TEXT_SOURCE, glob="nowhere/**/*.txt")]})
        out = _run(d, "gate").stdout
        self.assertIn("INPUT:requirements", out)
        self.assertIn("nowhere/**/*.txt", out)

    def test_an_id_two_sources_hold_is_named(self):
        # verifies: REQ-CUSTOMTRACE-1113#CASE-4
        out = _run(_repo(self, {"REQUIREMENT_SOURCES": [
            TEXT_SOURCE, dict(TEXT_SOURCE, glob="modules/brake/**/*.txt")]}), "gate")
        self.assertEqual(1, out.returncode, out.stdout + out.stderr)
        named = [ln for ln in out.stdout.splitlines() if "INPUT:requirements" in ln]
        self.assertTrue([ln for ln in named if "duplicate" in ln and "AB_CD12" in ln], named)

    def test_status_and_owner_reach_every_requirement(self):
        # verifies: REQ-CUSTOMTRACE-1113#CASE-7
        src = dict(TEXT_SOURCE, status="draft", owner="supplier")
        d = _repo(self, {"REQUIREMENT_SOURCES": [src]})
        reqs = self._load(d, src)
        self.assertEqual(3, len(reqs))
        self.assertEqual({("draft", "supplier")},
                         {(r["meta"]["status"], r["meta"]["owner"]) for r in reqs.values()})
        for rid in reqs:
            asked = json.loads(_run(d, "clarify", rid, "--json").stdout)
            self.assertNotIn("error", asked)
            self.assertEqual([], [q["rule"] for r in asked["requirements"]
                                  for q in r["questions"] if "case" in q["rule"]])

    def test_generated_files_stay_put_and_a_source_is_not_untagged(self):
        # verifies: REQ-CUSTOMTRACE-1113#CASE-5
        d = _repo(self)
        _run(d, "sync")
        self.assertTrue(os.path.isfile(os.path.join(d, "requirements", "_reqlock.json")))
        for folder in ("modules", "specs"):
            for _root, _dirs, files in os.walk(os.path.join(d, folder)):
                self.assertFalse([f for f in files if f.startswith("_")])
        risk = _run(d, "gate", "--risk", "--all").stdout
        untagged = risk.split("Untagged files", 1)[1] if "Untagged files" in risk else ""
        self.assertNotIn("specs/spec.html", untagged)

    def test_a_source_outside_a_test_folder_is_not_untagged(self):
        # verifies: REQ-CUSTOMTRACE-1113#CASE-5
        d = _tmp(self)
        page = "<p>AB_HT0{}: The horn sounds.</p>\n"
        _write(os.path.join(d, "mods", "a.html"), page.format(1))
        _write(os.path.join(d, "mods", "deep", "b.html"), page.format(2))
        src = dict(HTML_SOURCE, glob="mods/**/*.html")
        self._load(d, src)
        with _patched(REQUIREMENT_SOURCES=[src]):
            for rel in ("mods/a.html", "mods/deep/b.html"):
                self.assertTrue(R.customtrace.is_source_path(os.path.join(d, rel)), rel)
            self.assertFalse(R.customtrace.is_source_path(os.path.join(d, "mods", "c.html")))


    def test_init_neither_drafts_nor_tags_a_source(self):
        d = _tmp(self)
        text = "AB_HT01: The horn sounds.\n"
        for folder in ("mods", "specs"):
            _write(os.path.join(d, folder, "rules.md"), text)
            src = {"glob": folder + "/*.md", "format": "text", "start": "^([A-Z0-9_]+):"}
            _write(os.path.join(d, "requirements", "_config.json"),
                   json.dumps({"REQUIREMENT_SOURCES": [src]}))
            _write(os.path.join(d, ".reqmapignore"), "")
            out = _run(d, "init").stdout
            self.assertNotIn(folder + "/rules.md", out)
            with open(os.path.join(d, folder, "rules.md"), encoding="utf-8") as f:
                self.assertEqual(text, f.read())
            with open(os.path.join(d, "requirements", "_reqlock.json"), encoding="utf-8") as f:
                self.assertIn("AB_HT01", f.read())
            shutil.rmtree(os.path.join(d, folder))


class SourcesOutsideTheCodeFolder(unittest.TestCase):  # tested-by: REQ-CUSTOMTRACE-1137 @unit
    """A source's glob reads from the code folder, as it always has, or, with
    `root: repo`, from the repository that holds it; never both silently."""

    def _load(self, code_root, *sources):
        kept, problems = R.customtrace.validate_sources(list(sources))
        reqs = R.parse.RequirementIndex()
        with _patched(REQUIREMENT_SOURCES=kept):
            R.customtrace.load_sources(reqs, code_root)
        return reqs, problems

    def test_a_glob_reads_from_the_code_folder_as_before(self):
        # verifies: REQ-CUSTOMTRACE-1137#CASE-1
        d = _repo(self)
        here, _ = self._load(d, TEXT_SOURCE)
        sub, _ = self._load(os.path.join(d, "src"),
                            dict(TEXT_SOURCE, glob="../" + TEXT_SOURCE["glob"]))
        self.assertEqual({"AB_CD12", "AB_CD13", "AB_DL01"}, set(here))
        self.assertEqual(set(here), set(sub))

    def test_root_repo_reads_from_the_repository(self):
        # verifies: REQ-CUSTOMTRACE-1137#CASE-2
        d = _repo(self)
        os.makedirs(os.path.join(d, ".git"))
        reqs, problems = self._load(os.path.join(d, "src"), dict(TEXT_SOURCE, root="repo"))
        self.assertEqual([], problems)
        self.assertEqual({"AB_CD12", "AB_CD13", "AB_DL01"}, set(reqs))

    def test_no_repository_above_is_named(self):
        # verifies: REQ-CUSTOMTRACE-1137#CASE-3
        reqs, _ = self._load(os.path.join(_repo(self), "src"), dict(TEXT_SOURCE, root="repo"))
        self.assertEqual([], list(reqs))
        self.assertTrue(any("no repository" in p for p in reqs.problems))

    def test_an_unknown_root_is_refused(self):
        # verifies: REQ-CUSTOMTRACE-1137#CASE-4
        kept, problems = R.customtrace.validate_sources([dict(TEXT_SOURCE, root="up")])
        self.assertEqual([], kept)
        self.assertTrue(any("root must be one of code, repo" in p for p in problems))

    def test_a_glob_the_repository_would_match_is_pointed_at_root_repo(self):
        # verifies: REQ-CUSTOMTRACE-1137#CASE-5
        d = _repo(self)
        os.makedirs(os.path.join(d, ".git"))
        reqs, _ = self._load(os.path.join(d, "src"), TEXT_SOURCE)
        self.assertEqual([], list(reqs))                 # not chosen silently
        self.assertTrue(any("root: repo" in p for p in reqs.problems), reqs.problems)


CSV_FIELDS = {"id": "Key", "title": "Name", "contract": "Text", "cases": "Check",
              "status": "State", "depends_on": "Needs",
              "structural": {"field": "Kind", "values": ["Heading"]}}
CSV_TEXT = ("﻿Key;Name;Text;Check;State;Needs;Kind\n"
            "PAY-001;Refunds;A refund goes to the card. A larger one is refused.;"
            "an over-refund is refused;confirmed;PAY-000;Req\n"
            "PAY-000;Payments;;;;;Heading\n"
            ";No id;Text.;;;;Req\n"
            "PAY-002;;Over 10000 EUR needs a second approval.;;Draft;PAY-001, PAY-000;Req\n")


class RowSources(unittest.TestCase):  # tested-by: REQ-CUSTOMTRACE-1138 @unit
    """Requirements kept as CSV rows or a JSON list, read through a field map."""

    def _load(self, d, source):
        kept, problems = R.customtrace.validate_sources([source])
        self.assertEqual([], problems)
        reqs = R.parse.RequirementIndex()
        with _patched(REQUIREMENT_SOURCES=kept):
            R.customtrace.load_sources(reqs, d)
        return reqs

    def _csv(self):
        d = _tmp(self)
        _write(os.path.join(d, "specs", "reqs.csv"), CSV_TEXT)
        return d, {"glob": "specs/*.csv", "format": "csv", "delimiter": ";",
                   "fields": CSV_FIELDS}

    def test_a_field_map_of_the_wrong_type_is_refused(self):
        # tested-by: REQ-CUSTOMTRACE-1138 @unit
        _d, src = self._csv()
        for bad in ({"list_separator": ""}, {"list_separator": 5}, {"items": ["a"]},
                    {"fields": dict(CSV_FIELDS, id=["ID"])}):
            kept, problems = R.customtrace.validate_sources([dict(src, **bad)])
            self.assertEqual(([], 1), (kept, len(problems)), bad)

    def test_each_csv_row_is_a_requirement(self):
        # verifies: REQ-CUSTOMTRACE-1138#CASE-1
        d, src = self._csv()
        reqs = self._load(d, src)
        self.assertEqual({"PAY-000", "PAY-001", "PAY-002"}, set(reqs))   # the BOM is gone
        body = reqs["PAY-001"]["body"]
        self.assertTrue(body.startswith("# Refunds\n"))
        self.assertIn("- A larger one is refused.", body)
        self.assertIn("CASE-1 — an over-refund is refused", body)
        self.assertEqual(["PAY-000"], reqs["PAY-001"]["meta"]["depends_on"])
        self.assertEqual(["PAY-001", "PAY-000"], reqs["PAY-002"]["meta"]["depends_on"])
        self.assertEqual("draft", reqs["PAY-002"]["meta"]["status"])
        self.assertTrue(reqs["PAY-002"]["body"].startswith("# Over 10000 EUR"))

    def test_a_row_with_no_id_is_a_problem_and_the_rest_are_read(self):
        # verifies: REQ-CUSTOMTRACE-1138#CASE-2
        d, src = self._csv()
        reqs = self._load(d, src)
        self.assertEqual(3, len(reqs))
        self.assertTrue(any("row 3 has no id" in p for p in reqs.problems), reqs.problems)

    def test_a_structural_row_is_exempt_and_too_many_are_named(self):
        # verifies: REQ-CUSTOMTRACE-1138#CASE-3
        d, src = self._csv()
        reqs = self._load(d, src)
        self.assertEqual("aggregate", reqs["PAY-000"]["meta"]["layer"])
        self.assertEqual("feature", reqs["PAY-001"]["meta"]["layer"])
        self.assertFalse(any("structural" in p for p in reqs.problems))
        _write(os.path.join(d, "specs", "reqs.csv"),
               "Key;Kind\nH-1;Heading\nH-2;Heading\nR-1;Req\n")
        reqs = self._load(d, dict(src, fields={"id": "Key", "structural": CSV_FIELDS["structural"]}))
        self.assertTrue(any("2 of 3 rows are structural" in p for p in reqs.problems))

    def test_a_json_list_under_a_key_is_read(self):
        # verifies: REQ-CUSTOMTRACE-1138#CASE-4
        d = _tmp(self)
        _write(os.path.join(d, "specs", "reqs.json"), json.dumps({"requirements": [
            {"id": "PAY-010", "text": ["One.", "Two."], "parents": ["PAY-000"]}]}))
        reqs = self._load(d, {"glob": "specs/*.json", "format": "json", "items": "requirements",
                              "fields": {"id": "id", "contract": "text", "satisfies": "parents"}})
        self.assertEqual(["PAY-010"], list(reqs))
        self.assertIn("- Two.", reqs["PAY-010"]["body"])
        self.assertTrue(reqs["PAY-010"]["body"].startswith("# One.\n"), reqs["PAY-010"]["body"])
        self.assertEqual(["PAY-000"], reqs["PAY-010"]["meta"]["satisfies"])

    def test_a_field_map_without_an_id_is_refused(self):
        # verifies: REQ-CUSTOMTRACE-1138#CASE-5
        for fields in ({}, {"title": "Name"}, {"id": "Key", "colour": "C"}):
            kept, problems = R.customtrace.validate_sources(
                [{"glob": "x.csv", "format": "csv", "fields": fields}])
            self.assertEqual([], kept, fields)
            self.assertEqual(1, len(problems), fields)

    def test_the_gate_reads_a_csv_corpus(self):
        # verifies: REQ-CUSTOMTRACE-1138#CASE-6
        d, src = self._csv()
        os.makedirs(os.path.join(d, "requirements"))
        _write(os.path.join(d, "requirements", "_config.json"),
               json.dumps({"REQUIREMENT_SOURCES": [src]}))
        _write(os.path.join(d, "pay.py"), "# impl" "ements: PAY-001\ndef refund():\n    pass\n")
        out = _run(d, "gate").stdout
        self.assertNotIn("RM006 PAY-000", out)      # structural: no code expected
        self.assertNotIn("RM006 PAY-001", out)      # tagged
        self.assertNotIn("RM001", out)


class CustomTraceRepo(unittest.TestCase):  # tested-by: ARCH-CUSTOMTRACE-077 @integration
    def test_a_repository_in_its_own_convention_is_read(self):
        # verifies: ARCH-CUSTOMTRACE-077#CASE-1
        d = _repo(self)
        show = json.loads(_run(d, "gate", "--show", "AB_CD12", "--json").stdout)
        roles = {(m["role"], m["file"].replace("\\", "/")) for m in show["members"]}
        self.assertEqual({("implements", "src/brake.cpp"),
                          ("tested-by", "src/BrakeTests/BrakeLightTest.cpp")}, roles)
        self.assertIn("AB_ZZ99", _run(d, "gate").stdout)

    def test_no_config_no_change(self):
        # verifies: ARCH-CUSTOMTRACE-077#CASE-2
        d = _tmp(self)
        _write(os.path.join(d, "requirements", "REQ-A-001.md"),
               "---\nid: REQ-A-001\nstatus: draft\nlayer: feature\n---\n\n# T\n\n"
               "## Description\n- It holds.\n")
        probe = ("import sys, runpy; sys.argv = ['reqmap.py', 'sync']; "
                 "sys.path.insert(0, {!r});\n"
                 "try:\n    runpy.run_path({!r}, run_name='__main__')\n"
                 "except SystemExit:\n    pass\n"
                 "print('LOADED' if 'reqmap_engine.customtrace' in sys.modules "
                 "else 'NOT LOADED')").format(os.path.dirname(ENGINE), ENGINE)
        done = subprocess.run([sys.executable, "-X", "utf8", "-c", probe], cwd=d,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              universal_newlines=True, encoding="utf-8", timeout=120)
        self.assertIn("NOT LOADED", done.stdout, done.stderr)
        self.assertEqual(0, _run(d, "gate", "--full").returncode)

    def test_a_bad_entry_is_named_and_skipped(self):
        # verifies: ARCH-CUSTOMTRACE-077#CASE-3
        d = _repo(self, {"TRACE_TAGS": [{"pattern": "trace", "role": "auto"},
                                        {"pattern": FORM, "role": "auto"}]})
        out = _run(d, "gate").stdout
        self.assertIn("INPUT:config", out)
        self.assertIn("AB_ZZ99", out)              # the good entry still applies
        self.assertEqual(1, _run(d, "gate", "--strict").returncode)


class SourceWrites(unittest.TestCase):  # tested-by: REQ-CUSTOMTRACE-1113 @unit
    def test_prose_above_an_md_source_shifts_no_write(self):
        # verifies: REQ-CUSTOMTRACE-1113#CASE-6
        d = _tmp(self)
        block = ("---\nid: {}\nstatus: confirmed\nlayer: feature\n---\n\n# T\n\n"
                 "## Description\n- `gate` writes.\n\n")
        _write(os.path.join(d, "requirements", "_config.json"), json.dumps(
            {"REQUIREMENT_SOURCES": [{"glob": "docs/spec.md", "format": "md"}]}))
        spec = os.path.join(d, "docs", "spec.md")
        _write(spec, "# Spec\n\nProse.\n\n" + "".join(
            block.format(i) for i in ("AB-A-001", "AB-B-001", "AB-C-001")))
        _write(os.path.join(d, "a.py"), "".join("# {}: AB-{}-001\n".format("implements", x)
                                                for x in "ABC"))
        self.assertEqual(0, _run(d, "sync").returncode)
        with open(spec, encoding="utf-8") as f:
            head, tail = f.read().split("id: AB-B-001")
        tail = tail.replace("`gate` writes.", "`gate` reads.", 1)
        _write(spec, head + "id: AB-B-001" + tail)
        _run(d, "sync")
        with open(spec, encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(head + "id: AB-B-001" + tail.replace("confirmed", "draft", 1), text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
