# tested-by: ARCH-EVIDENCE-081
"""`sync --evidence`: code excerpts, test names, the last confirmed revision."""
import json
import os
import tempfile
import unittest
from unittest import mock

from reqmap_engine import revisions
from reqmap_engine.evidence import evidence_block, gate_stops, text_hash
from reqmap_engine.revisions import requirement_history
from test_reqmap_revisions import (
    ENGINE, REL, RID, _block, _commit, _page_data, _repo, _run,
)

BODY = {RID: {"path": "requirements/X.md", "body": "- `pay` charges once."}}


def _build(files, hits=(), cover=None):
    with tempfile.TemporaryDirectory() as d:
        for name, text in files.items():
            with open(os.path.join(d, name), "w", encoding="utf-8") as fh:
                fh.write(text)
        reqs = {RID: dict(BODY[RID], path=os.path.join(d, "requirements", "X.md"))}
        members = {RID: [("implements", p, ln) for p, ln in hits]}
        return evidence_block(d, reqs, members, {RID: cover or {}})[RID]


class Excerpts(unittest.TestCase):  # tested-by: REQ-EVIDENCE-1179 @unit
    TWO = ("def refund(x):\n    y = x\n    return -y\n\n\n{}def pay(x):\n"
           '    """Charge."""\n    y = x  # once\n    return y\n')

    def test_a_tag_on_a_function_gives_that_function(self):
        # verifies: REQ-EVIDENCE-1179#CASE-1
        got = _build({"a.py": self.TWO.format("# implements: X\n")}, [("a.py", 6)])["code"]
        self.assertEqual([c["name"] for c in got], ["pay"])
        self.assertEqual(got[0]["loc"], "a.py:7")
        self.assertNotIn("Charge", got[0]["text"])

    def test_a_tag_on_the_file_gives_what_the_text_names(self):
        # verifies: REQ-EVIDENCE-1179#CASE-2
        got = _build({"a.py": "# implements: X\n" + self.TWO.format("")}, [("a.py", 1)])["code"]
        # the tag sits right above `refund`, so a blank line parts them
        blank = _build({"a.py": "# implements: X\nimport os\n\n" + self.TWO.format("")},
                       [("a.py", 1)])["code"]
        self.assertEqual([c["name"] for c in got], ["refund"])
        self.assertEqual([c["name"] for c in blank], ["pay"])

    def test_a_one_line_function_is_the_whole_excerpt(self):
        # verifies: REQ-EVIDENCE-1179#CASE-1
        for text, name in (("def one(): return 1\n\ndef two():\n    return 2\n", "one"),
                           ("const one = (x) => x;\nrun(one);\nlast();\n", "one")):
            got = _build({"a.py": "# implements: X\n" + text}, [("a.py", 1)])["code"]
            self.assertEqual([(name, text.split("\n")[0])],
                             [(c["name"], c["text"]) for c in got])

    def test_a_long_function_is_cut_and_says_so(self):
        # verifies: REQ-EVIDENCE-1179#CASE-3
        text = "def pay():\n" + "".join("    a{0} = {0}\n".format(i) for i in range(79))
        got = _build({"a.py": "# implements: X\n" + text}, [("a.py", 1)])["code"][0]
        self.assertEqual((len(got["text"].split("\n")), got["more"]), (60, 20))

    def test_comments_are_left_out_and_four_excerpts_are_the_most(self):
        # tested-by: REQ-EVIDENCE-1179 @unit
        text = "".join("# implements: X\ndef f{0}():\n    # why\n    return {0}\n\n\n".format(i)
                       for i in range(6))
        got = _build({"a.py": text}, [("a.py", 1 + 6 * i) for i in range(6)])["code"]
        self.assertEqual(["f0", "f1", "f2", "f3"], [c["name"] for c in got])
        self.assertEqual("def f0():\n    return 0", got[0]["text"])

    def _named(self, text, files):
        """Excerpts for a requirement that says `text`, each file tagged on line 1."""
        with mock.patch.dict(BODY, {RID: dict(BODY[RID], body=text)}):
            return _build(files, [(name, 1) for name in files])["code"]

    def test_every_definition_the_text_names_is_given_and_no_other(self):
        # tested-by: REQ-EVIDENCE-1179 @unit
        text = "# implements: X\nRATE = 2\n\n" + self.TWO.format("def audit():\n    pass\n\n\n")
        got = self._named("- `pay` undoes `refund`, for the audit.", {"a.py": text})
        self.assertEqual([("pay", "a.py:13"), ("refund", "a.py:4")],
                         sorted((c["name"], c["loc"]) for c in got))

    def test_a_text_that_names_none_gives_the_beginning_of_the_file(self):
        # tested-by: REQ-EVIDENCE-1179 @unit
        code = ["RATE{0} = {0}".format(i) for i in range(68)] + ["def pay():", "    return 1"]
        text = '# implements: X\n"""About.\n\nMore.\n"""\n# why\n' + "\n".join(code) + "\n"
        for said in ("- To pay is final.", "- `charge` is final."):
            got = self._named(said, {"a.py": text})
            self.assertEqual([("a.py:1", "\n".join(code[:60]), 10)],
                             [(c["loc"], c["text"], c["more"]) for c in got])

    def test_only_the_code_of_the_definition_is_left(self):
        # tested-by: REQ-EVIDENCE-1179 @unit
        two = self.TWO.replace("Charge.", "Charge.\n\n    Once.\n    ").replace("  # once", "")
        two = two.replace("    return y", "    # why\n    return y")
        got = _build({"a.py": two.format("# implements: X\n")}, [("a.py", 6)])["code"]
        self.assertEqual(["def pay(x):\n    y = x\n    return y"], [c["text"] for c in got])
        js = "// implements: X\nfunction pay(x) {\n  // why\n  /* how */\n  return x;\n}\n"
        got = _build({"a.js": js}, [("a.js", 1)])["code"]
        self.assertEqual(["function pay(x) {\n  return x;\n}"], [c["text"] for c in got])

    def test_sixty_lines_are_whole_and_one_more_is_cut(self):
        # tested-by: REQ-EVIDENCE-1179 @unit
        for size, more in ((59, 0), (60, 0), (61, 1)):
            code = ["def pay():"] + ["    a{0} = {0}".format(i) for i in range(size - 1)]
            text = "# implements: X\n" + "\n".join(code) + "\n"
            got = _build({"a.py": text}, [("a.py", 1)])["code"]
            self.assertEqual([("\n".join(code[:60]), more)],
                             [(c["text"], c["more"]) for c in got])

    def test_a_string_or_a_star_in_the_code_is_not_left_out(self):
        # tested-by: REQ-EVIDENCE-1179 @unit
        for body in ('    q = [\n        """SELECT 1""",\n        2]\n    return q',
                     '    q = {"a":\n         """SELECT 1"""}\n    return q',
                     '    q = """\n    SELECT 1\n    """\n    return q',
                     "    return [\n        *x,\n        2]"):
            code = "def pay(x):\n" + body
            got = _build({"a.py": "# implements: X\n" + code + "\n"}, [("a.py", 1)])["code"]
            self.assertEqual([(code, 0)], [(c["text"], c["more"]) for c in got])
        code = "void pay(int *p) {\n  *p = 1;\n}"
        got = _build({"a.c": "// implements: X\n" + code + "\n"}, [("a.c", 1)])["code"]
        self.assertEqual([code], [c["text"] for c in got])

    def test_docstrings_and_block_comments_are_still_left_out(self):
        # tested-by: REQ-EVIDENCE-1179 @unit
        py = ('# implements: X\ndef pay(\n        x):  # note\n    # why\n\n    """Charge.\n\n'
              '    Once.\n    """\n    return x\n')
        got = _build({"a.py": py}, [("a.py", 1)])["code"]
        self.assertEqual(["def pay(\n        x):  # note\n\n    return x"],
                         [c["text"] for c in got])
        py = '# implements: X\nOPEN = "("\n\ndef pay(x):\n    """Charge."""\n    return x\n'
        got = self._named("- Nothing here.", {"a.py": py})
        self.assertEqual(['OPEN = "("\n\ndef pay(x):\n    return x'], [c["text"] for c in got])
        js = ("// implements: X\nfunction pay(x) {\n  /* why\n   * how\n     when\n   */\n"
              "  return x;\n}\n")
        got = _build({"a.js": js}, [("a.js", 1)])["code"]
        self.assertEqual(["function pay(x) {\n  return x;\n}"], [c["text"] for c in got])
        js = "/**\n * implements: X\n * About.\n */\nlet a = 1;\nlet b = 2;\n"
        got = _build({"a.js": js}, [("a.js", 2)])["code"]
        self.assertEqual(["let a = 1;\nlet b = 2;"], [c["text"] for c in got])

    def test_a_file_with_one_line_of_code_gives_that_line(self):
        # tested-by: REQ-EVIDENCE-1179 @unit
        got = _build({"a.py": "# implements: X\nRATE = 2\n"}, [("a.py", 1)])["code"]
        self.assertEqual(["RATE = 2"], [c["text"] for c in got])
        self.assertEqual([], _build({"a.py": "# implements: X\n"}, [("a.py", 1)])["code"])

    def test_a_short_name_is_found_too(self):
        # tested-by: REQ-EVIDENCE-1179 @unit
        text = ("# implements: X\n\nimport os\n\ndef go():\n    return 1\n\n\n"
                "def f():\n    return 2\n\n\ndef pay():\n    return 3\n")
        got = self._named("- `go` comes before `f(x)`.", {"a.py": text})
        self.assertEqual(["go", "f"], [c["name"] for c in got])

    def test_a_missing_file_gives_nothing(self):
        # verifies: REQ-EVIDENCE-1179#CASE-4
        self.assertEqual(_build({}, [("gone.py", 3)])["code"], [])


class CaseTests(unittest.TestCase):  # tested-by: REQ-EVIDENCE-1180 @unit
    def test_a_python_test_is_named(self):
        # verifies: REQ-EVIDENCE-1180#CASE-1
        text = "class T:\n    def test_pays_once(self):\n        # tag\n        pass\n"
        got = _build({"t.py": text}, cover={"CASE-1": [("t.py", 3)]})["tests"]
        self.assertEqual(got, {"CASE-1": [{"name": "test_pays_once", "loc": "t.py:3"}]})

    def test_a_javascript_test_is_named(self):
        # verifies: REQ-EVIDENCE-1180#CASE-2
        text = "// tag\ntest(\"pays once\", () => {\n});\n"
        got = _build({"t.mjs": text}, cover={"CASE-1": [("t.mjs", 1)]})["tests"]
        self.assertEqual(got["CASE-1"][0]["name"], "pays once")
        for between, name in ((6, "far"), (7, "")):     # the 8 lines from the tag on
            text = "// tag\n" + "run();\n" * between + "test('far', () => {});\n"
            got = _build({"t.mjs": text}, cover={"CASE-1": [("t.mjs", 1)]})["tests"]
            self.assertEqual(name, got["CASE-1"][0]["name"], between)

    def test_a_decorator_over_several_lines_is_passed(self):
        # verifies: REQ-EVIDENCE-1180#CASE-3
        text = ("def _rows(log):\n    return log\n\n\n# tag\n@mark(\"x\", [\n"
                "    make(code=1),\n    make(code=0),\n], ids=[\"a\"])\n"
                "def test_fails(x):\n    assert x\n")
        got = _build({"t.py": text}, cover={"CASE-1": [("t.py", 5)]})["tests"]
        self.assertEqual(got["CASE-1"][0]["name"], "test_fails")


class TheTextItWasBuiltFrom(unittest.TestCase):  # tested-by: REQ-EVIDENCE-1189 @unit
    def test_line_endings_do_not_move_it_and_a_word_does(self):
        # verifies: REQ-EVIDENCE-1189#CASE-1
        self.assertEqual(text_hash("\n# A\n\n- one\n"), text_hash("# A\r\n\r\n- one\r\n"))
        self.assertNotEqual(text_hash("# A\n\n- one\n"), text_hash("# A\n\n- two\n"))
        self.assertEqual(text_hash("# A\n\n- one\n"), "5ab384f0c0a5f6ae")   # pinned: the page ports it


class LastConfirmed(unittest.TestCase):  # tested-by: REQ-EVIDENCE-1181 @integration
    def _history(self, *versions):
        d = _repo(self)
        for text, status in versions:
            block = _block(RID, text)
            path = _commit(d, REL, block.replace("status: confirmed", "status: " + status)
                           .replace("status: draft", "status: " + status))
        return requirement_history(path, RID)

    def test_edited_after_it_was_confirmed(self):
        # verifies: REQ-EVIDENCE-1181#CASE-1
        got = self._history(("A.", "confirmed"), ("B.", "draft"))
        self.assertEqual((len(got["revisions"]), got["confirmed"]["rev"]), (2, 1))

    def test_confirmed_later_without_a_change(self):
        # verifies: REQ-EVIDENCE-1181#CASE-2
        got = self._history(("A.", "draft"), ("A.", "confirmed"))
        self.assertEqual((len(got["revisions"]), got["confirmed"]["rev"]), (1, 1))
        self.assertNotEqual(got["confirmed"]["commit"], got["revisions"][0]["commit"])

    def test_never_confirmed(self):
        # verifies: REQ-EVIDENCE-1181#CASE-3
        self.assertIsNone(self._history(("A.", "draft"))["confirmed"])


class LastConfirmedInIsolation(unittest.TestCase):  # tested-by: REQ-EVIDENCE-1181 @unit
    """The same answer from commits held in memory, without git."""

    def _confirmed(self, *versions):
        """`versions`, oldest first, as (text, status), on days 1, 2, 3..."""
        commits = [("c" + str(n), "2026-12-0" + str(n), "s", "X.md")
                   for n in range(1, len(versions) + 1)]
        block = "---\nid: {}\nstatus: {}\n---\n\n# X\n\n## Description\n- {}\n"
        texts = {"c{}:X.md".format(n): block.format(RID, status, text)
                 for n, (text, status) in enumerate(versions, 1)}
        with mock.patch.object(revisions, "_deleted_beside", return_value=[]):
            return revisions._history_in("top", commits, texts, RID, None)["confirmed"]

    def test_the_newest_confirmed_text_is_named_with_its_commit(self):
        # verifies: REQ-EVIDENCE-1181#CASE-1
        self.assertEqual({"rev": 2, "date": "2026-12-02", "commit": "c2"}, self._confirmed(
            ("A.", "confirmed"), ("B.", "confirmed"), ("C.", "draft")))

    def test_a_later_yes_to_the_same_text_has_its_own_date(self):
        # verifies: REQ-EVIDENCE-1181#CASE-2
        self.assertEqual({"rev": 1, "date": "2026-12-02", "commit": "c2"}, self._confirmed(
            ("A.", "draft"), ("A.", "confirmed"), ("A.", "confirmed")))

    def test_drafts_alone_name_none(self):
        # verifies: REQ-EVIDENCE-1181#CASE-3
        self.assertIsNone(self._confirmed(("A.", "draft"), ("B.", "draft")))


class WhatTheGateWouldRefuse(unittest.TestCase):  # tested-by: REQ-REVIEWUI-1204 @unit
    def _req(self, cases, **meta):
        body = ("# T\n\n## Description\n> Why.\n\nEvery bullet below is binding.\n- `pay` charges"
                " once.\n\n## Cases\n" + "".join(
                    "CASE-{} - c\n  Given  a\n  When   b\n  Then   c\n\n".format(n + 1)
                    for n in range(cases)))
        return {"meta": dict({"id": RID, "status": "draft"}, **meta), "body": body}

    def test_a_draft_with_no_code(self):
        # verifies: REQ-REVIEWUI-1204#CASE-1
        self.assertEqual(gate_stops(RID, self._req(3), []), ["No code points to it."])
        self.assertEqual(gate_stops(RID, self._req(3), [("a.py", 1)]), [])
        for free in ({"layer": "need"}, {"gate_exempt": ["RM006"]}, {"status": "confirmed"}):
            self.assertEqual(gate_stops(RID, self._req(3, **free), []), [], free)

    def test_a_draft_with_too_many_cases(self):
        # verifies: REQ-REVIEWUI-1204#CASE-2
        why = gate_stops(RID, self._req(8), [("a.py", 1)])
        self.assertEqual(len(why), 1)
        self.assertIn("8 AC (> 7)", why[0])
        self.assertEqual(gate_stops(RID, self._req(7), [("a.py", 1)]), [])
        self.assertEqual(gate_stops(
            RID, self._req(8, lint_exempt=["ac-count-high"]), [("a.py", 1)]), [])

    def test_an_empty_draft(self):  # tested-by: REQ-REVIEWUI-1206 @unit
        # verifies: REQ-REVIEWUI-1206#CASE-1
        r = self._req(0)
        r["body"] = r["body"].replace("- `pay` charges once.\n", "")
        why = gate_stops(RID, r, [("a.py", 1)])
        self.assertEqual(why, ["'## Description' section present but has no clauses",
                               "'## Cases' section present but has no criteria"])
        page = os.path.join(os.path.dirname(ENGINE), "..", "..", "app", "src", "next", "confirmFile.js")
        if os.path.exists(page):         # the page has plain words for exactly these texts
            with open(page, encoding="utf-8") as f:
                words = f.read()
            self.assertTrue(all('"{}":'.format(x) in words for x in why))
        r["meta"]["lint_exempt"] = ["empty-section"]
        self.assertEqual(gate_stops(RID, r, [("a.py", 1)]), [])

    def test_the_page_is_told(self):  # tested-by: REQ-REVIEWUI-1204
        with tempfile.TemporaryDirectory() as d:
            r = dict(self._req(3), path=os.path.join(d, "X.md"))
            got = evidence_block(d, {RID: r}, {}, {}, source=False)[RID]
            self.assertEqual(got["stops"], ["No code points to it."])
            tagged = {RID: [("implements", "a.py", 1)]}
            self.assertNotIn("stops", evidence_block(d, {RID: r}, tagged, {}, False)[RID])


@unittest.skipUnless(os.path.exists(os.path.join(
    os.path.dirname(ENGINE), "_map_viewer.html")), "no vendored viewer")
class ThePage(unittest.TestCase):  # tested-by: REQ-EVIDENCE-1178
    def _synced(self, *flags):
        d = _repo(self)
        _commit(d, REL, _block(RID, "`pay` charges once."))
        _commit(d, "a.py", "# implements: {}\ndef pay(x):\n    y = x\n    return y\n".format(RID))
        _commit(d, "test_a.py", "# tested-by: {0}\ndef test_pays_once():\n"
                "    # verifies: {0}#CASE-1\n    assert True\n".format(RID))
        _run(d, "sync", *flags)
        with open(os.path.join(d, "requirements", "_map.json"), encoding="utf-8") as fh:
            return _page_data(d), json.load(fh)

    def test_asked_for_it_lands_in_the_page_only(self):
        # verifies: ARCH-EVIDENCE-081#CASE-1  # verifies: REQ-EVIDENCE-1178#CASE-1
        page, committed = self._synced("--evidence")
        got = page["evidence"][RID]
        self.assertIn("return y", got["code"][0]["text"])
        self.assertEqual(got["tests"]["CASE-1"][0]["name"], "test_pays_once")
        self.assertIn(RID, page["revisions"])
        self.assertFalse({"evidence", "revisions"} & set(committed))

    def test_a_plain_sync_carries_no_source(self):
        # verifies: REQ-EVIDENCE-1178#CASE-2
        page, committed = self._synced()
        self.assertEqual(set(page["evidence"][RID]), {"file", "hash"})
        self.assertNotIn("return y", json.dumps(page["evidence"]))
        self.assertNotIn("revisions", page)
        self.assertFalse({"evidence", "engine_place"} & set(committed))

    def test_the_engine_is_placed_only_inside_the_repository(self):
        # tested-by: REQ-REVIEWUI-1203
        from reqmap_engine import ENGINE_DIR, evidence
        top = os.path.dirname(ENGINE_DIR)
        reqs = os.path.join(top, "requirements")
        name = os.path.basename(ENGINE_DIR)
        self.assertEqual(evidence.engine_place(reqs, top), {
            "reqs": "../{}/reqmap.py".format(name), "root": "{}/reqmap.py".format(name)})
        self.assertIsNone(evidence.engine_place(reqs, reqs))


class ProofRevision(unittest.TestCase):  # tested-by: REQ-PROOF-1230 @integration
    def test_only_clean_evidence_pages_get_a_revision(self):
        # verifies: REQ-PROOF-1230#CASE-1
        from test_reqmap_revisions import _git
        d = _repo(self)
        _commit(d, REL, _block(RID, "A."))
        _git(d, "remote", "add", "origin", "https://github.com/example/sample.git")

        def sync(*flags):
            run = _run(d, "sync", *flags)
            self.assertEqual(run.returncode, 0, run.stderr or run.stdout)
            return _page_data(d)

        with mock.patch.dict(os.environ):
            os.environ.pop("REQMAP_REPO", None)
            sync()
            _commit(d, ".gitignore", "requirements/_map.html\n")
            page = sync("--evidence")
            self.assertEqual(page.get("evidence_commit"), _git(d, "rev-parse", "HEAD").strip())
            self.assertEqual(page.get("evidence_forge"), "https://github.com/example/sample")
            with open(os.path.join(d, "requirements", "_map.json"), encoding="utf-8") as f:
                self.assertNotIn("evidence_commit", json.load(f))
            self.assertNotIn("evidence_commit", sync())
            path = os.path.join(d, "untracked.py")
            with open(path, "w", encoding="utf-8") as f:
                f.write("VALUE = 1\n")
            self.assertNotIn("evidence_commit", sync("--evidence"))
            os.remove(path)
            sync()  # refresh the map which counted the untracked code
            self.assertFalse(_git(d, "status", "--porcelain").strip())
            # An empty setting can disappear at the Windows process boundary.
            with mock.patch.dict(os.environ, {"REQMAP_REPO": "public/mirror"}):
                page = sync("--evidence")
                self.assertEqual(page["repo"], "public/mirror")
                self.assertNotIn("evidence_commit", page)
                self.assertNotIn("evidence_forge", page)

    def test_suppressed_repo_never_exports_the_revision(self):
        # Exercise the empty value in process on every platform.
        data = {}
        with mock.patch.dict(os.environ, {"REQMAP_REPO": ""}), \
                mock.patch.object(revisions, "corpus_history", return_value={}), \
                mock.patch.object(revisions, "_git") as git:
            revisions.attach_revisions(data, {}, ".", True)
        git.assert_not_called()
        self.assertNotIn("evidence_commit", data)
        self.assertNotIn("evidence_forge", data)



if __name__ == "__main__":
    unittest.main()
