"""A requirement's contract revisions, read from git (ADR-0098): what counts as
one, and what the history says where git cannot answer.

Part of the `test_reqmap` suite — run it through the aggregator
(`python scripts/test_reqmap.py`), or on its own with
`python -m unittest test_reqmap_revisions`.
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
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reqmap_engine import revisions  # noqa: E402
from reqmap_engine.revisions import _blob_texts, requirement_history

ENGINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reqmap.py")
RID = "REQ-X-001"
_ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
            GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")


def _block(rid, clause, intent="Why it exists.", case="it holds"):
    return ("---\nid: {}\nstatus: draft\nlayer: feature\nowner: t\n---\n\n"
            "# Thing\n\n## Description\n> {}\n\nEvery bullet below is binding.\n"
            "- {}\n\n## Cases\nCASE-1 — {}\n  Given  a\n  When   b\n  Then   c\n"
            ).format(rid, intent, clause, case)


def _git(d, *args):
    return subprocess.run(["git", *args], cwd=d, env=_ENV, check=True,
                          capture_output=True, text=True,
                          encoding="utf-8").stdout


def _repo(test):
    d = tempfile.mkdtemp()
    test.addCleanup(shutil.rmtree, d, True)
    _git(d, "init", "-q", "-b", "main")
    return d


def _commit(d, rel, text, msg="edit"):
    path = os.path.join(d, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    _git(d, "add", "-A")
    _git(d, "commit", "-q", "-m", msg)
    return path


def _run(cwd, *args):
    return subprocess.run([sys.executable, "-X", "utf8", ENGINE, *args],
                          cwd=cwd, capture_output=True, text=True,
                          encoding="utf-8", timeout=120)


REL = "requirements/{}.md".format(RID)


class ARevisionIsAContractChange(unittest.TestCase):  # tested-by: REQ-REVISION-1157 @integration  # tested-by: ARCH-SHOW-015 @integration

    def test_an_edit_outside_the_contract_is_not_a_revision(self):
        # verifies: REQ-REVISION-1157#CASE-1
        d = _repo(self)
        _commit(d, REL, _block(RID, "`f` returns 1."))
        _commit(d, REL, _block(RID, "`f` returns 1.", intent="A better why."))
        path = _commit(d, REL, _block(RID, "`f` returns 1.", intent="A better why.")
                       + "\n" + _block("REQ-X-002", "`g` returns 2."))
        hist = requirement_history(path, RID)
        self.assertTrue(hist["available"])
        self.assertEqual(len(hist["revisions"]), 1)
        self.assertEqual(hist["commits"], 3)

    def test_a_contract_that_returns_to_an_earlier_wording_counts_again(self):
        # verifies: REQ-REVISION-1157#CASE-2
        d = _repo(self)
        for clause, intent in (("A.", "w"), ("A.", "w2"), ("B.", "w2"), ("A.", "w2")):
            path = _commit(d, REL, _block(RID, clause, intent=intent))
        self.assertEqual(len(requirement_history(path, RID)["revisions"]), 3)

    def test_a_revision_names_the_clause_it_changed(self):
        # verifies: REQ-REVISION-1157#CASE-3
        d = _repo(self)
        _commit(d, REL, _block(RID, "`f` returns 1."))
        path = _commit(d, REL, _block(RID, "`f` returns 2."))
        r2 = requirement_history(path, RID)["revisions"][1]
        self.assertEqual(r2["removed"], ["`f` returns 1."])
        self.assertEqual(r2["added"], ["`f` returns 2."])

    def test_a_moved_file_keeps_its_earlier_revisions(self):
        # verifies: REQ-REVISION-1157#CASE-4
        d = _repo(self)
        _commit(d, REL, _block(RID, "`f` returns 1."))
        _commit(d, REL, _block(RID, "`f` returns 2."))
        os.makedirs(os.path.join(d, "pkg"))
        _git(d, "mv", "requirements", "pkg/requirements")
        _git(d, "commit", "-q", "-m", "move")
        hist = requirement_history(os.path.join(d, "pkg", REL), RID)
        self.assertEqual(len(hist["revisions"]), 2)
        self.assertIsNone(hist["trail_end"])

    @unittest.skipUnless(os.name == "nt", "8.3 short names are a Windows path form")
    def test_a_short_windows_path_finds_the_same_history(self):
        # A Windows runner's temp dir is RUNNER~1: git keeps the long name.
        import ctypes
        d = _repo(self)
        _commit(d, REL, _block(RID, "`f` returns 1."))
        path = _commit(d, REL, _block(RID, "`f` returns 2."))
        buf = ctypes.create_unicode_buffer(1024)
        ctypes.windll.kernel32.GetShortPathNameW(path, buf, 1024)
        self.assertEqual(len(requirement_history(buf.value, RID)["revisions"]), 2)

    def test_reading_the_history_writes_nothing(self):
        # verifies: REQ-REVISION-1157#CASE-5
        d = _repo(self)
        _commit(d, REL, _block(RID, "`f` returns 1."))
        _commit(d, "a.py", "# implements: {}\nx = 1\n".format(RID))
        _run(d, "sync")   # writes the lock and the map; its verdict is not this test's
        self.assertTrue(os.path.exists(os.path.join(d, "requirements", "_reqlock.json")))
        _git(d, "add", "-A")
        _git(d, "commit", "-q", "-m", "baseline")
        before = _git(d, "status", "--porcelain")
        out = _run(d, "gate", "--show", RID, "--history")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(_git(d, "status", "--porcelain"), before)


class TheHistorySaysWhereGitCannotAnswer(unittest.TestCase):  # tested-by: REQ-REVISION-1158 @integration

    def test_a_shallow_clone_is_named_not_numbered(self):
        # verifies: REQ-REVISION-1158#CASE-1
        d = _repo(self)
        _commit(d, REL, _block(RID, "`f` returns 1."))
        _commit(d, REL, _block(RID, "`f` returns 2."))
        c = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, c, True)
        url = "file:///" + d.replace("\\", "/").lstrip("/")
        _git(c, "clone", "-q", "--depth", "1", url, "s")
        out = _run(os.path.join(c, "s"), "gate", "--show", RID, "--history")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("History: unavailable (shallow clone)", out.stdout)
        self.assertNotIn(" r1 ", out.stdout)

    def test_an_id_renamed_inside_its_file_ends_the_trail_visibly(self):
        # verifies: REQ-REVISION-1158#CASE-2
        d = _repo(self)
        rel = "requirements/X.md"
        _commit(d, rel, _block(RID, "`f` returns 1."))
        sha = _git(d, "rev-parse", "--short", "HEAD").strip()
        _commit(d, rel, _block("ARCH-X-001", "`f` returns 1."), "rename")
        new = _git(d, "rev-parse", "--short", "HEAD").strip()
        out = _run(d, "gate", "--show", "ARCH-X-001", "--history").stdout
        self.assertIn("trail ends at {}: ARCH-X-001 is not in this file "
                      "before it".format(new), out)
        self.assertIn(RID, out.split("trail ends at")[1])
        self.assertNotEqual(sha, new)

    def test_a_file_born_beside_deleted_ones_names_them(self):
        # verifies: REQ-REVISION-1158#CASE-3
        d = _repo(self)
        _commit(d, "requirements/REQ-Y-002.md", _block("REQ-Y-002", "old words."))
        _commit(d, "requirements/REQ-Z-007.md", _block("REQ-Z-007", "z."))
        os.remove(os.path.join(d, "requirements", "REQ-Y-002.md"))
        os.remove(os.path.join(d, "requirements", "REQ-Z-007.md"))
        text = _block("ARCH-Y-002", "Entirely different obligations " * 8,
                      intent="Another reason entirely, " * 6)
        _commit(d, "requirements/ARCH-Y-002.md", text, "fold")
        out = _run(d, "gate", "--show", "ARCH-Y-002", "--history").stdout
        self.assertIn("the file was created here; deleted in the same commit: "
                      "REQ-Y-002, REQ-Z-007", out)

    def test_a_merge_is_one_revision_under_its_pull_request_title(self):
        # verifies: REQ-REVISION-1157#CASE-3
        d = _repo(self)
        path = _commit(d, REL, _block(RID, "A."))
        _git(d, "checkout", "-q", "-b", "side")
        _commit(d, REL, _block(RID, "B."))
        _commit(d, REL, _block(RID, "C."))
        _git(d, "checkout", "-q", "main")
        _git(d, "merge", "-q", "--no-ff", "side", "-m", "Merge pull request #3 from x/side",
             "-m", "Say C instead")
        revs = requirement_history(path, RID)["revisions"]
        self.assertEqual(["edit", "Say C instead"], [r["subject"] for r in revs])
        self.assertEqual((["A."], ["C."]), (revs[1]["removed"], revs[1]["added"]))

    def test_a_requirement_read_from_a_source_file_has_no_history_here(self):
        # tested-by: REQ-REVISION-1158 @integration
        d = _repo(self)
        _commit(d, "requirements/_config.json", json.dumps({"REQUIREMENT_SOURCES": [
            {"glob": "reqs/*.txt", "format": "text", "start": "^([A-Z]+_[0-9]+):"}]}))
        for text in ("SR_1: does it.\n", "SR_1: does it twice.\n"):
            _commit(d, "reqs/x.txt", text)
        out = _run(d, "gate", "--show", "SR_1", "--history")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("History: unavailable (kept in a source file, not in requirements/)",
                      out.stdout)

    def test_an_uncommitted_contract_edit_is_reported(self):
        # verifies: REQ-REVISION-1158#CASE-4
        d = _repo(self)
        path = _commit(d, REL, _block(RID, "`f` returns 1."))
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(_block(RID, "`f` returns 3."))
        out = _run(d, "gate", "--show", RID, "--history").stdout
        self.assertIn("working tree: the contract differs from r1 (uncommitted)", out)

    def test_the_json_form_carries_the_history_and_keeps_the_exit_code(self):
        # verifies: REQ-REVISION-1158#CASE-5
        d = _repo(self)
        _commit(d, REL, _block(RID, "`f` returns 1."))
        out = _run(d, "gate", "--show", RID, "--history", "--json")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(len(json.loads(out.stdout)["history"]["revisions"]), 1)
        bad = _run(d, "gate", "--show", "NOPE-000", "--history", "--json")
        self.assertEqual(bad.returncode, 1)
        self.assertIn("error", json.loads(bad.stdout))


def _history(rid, *texts, current=None, deleted=""):
    """The history of `rid` over one file's texts, oldest first, with no
    repository: `deleted` stands for git's answer about the first commit."""
    commits = [("c{}".format(i), "2026-01-0{}".format(i), "edit {}".format(i), REL)
               for i in range(1, len(texts) + 1)]
    blobs = {"{}:{}".format(c[0], REL): t for c, t in zip(commits, texts)}
    with mock.patch.object(revisions, "_git", return_value=deleted):
        return revisions._history_in("top", commits, blobs, rid, current)


class RevisionsFromTexts(unittest.TestCase):  # tested-by: REQ-REVISION-1157 @unit

    def test_a_unit_is_a_clause_a_label_or_a_case_with_its_continuation(self):
        body = ("## Description\n> why, not a unit\n\n- first clause\n  goes on\n"
                "**Limits**\n- second\n\n## Cases\nCASE-1 — it holds\n  Given  a\n\n"
                "## Context\n- not a clause\n")
        self.assertEqual(revisions.contract_units(body), [
            "first clause goes on", "**Limits**", "second", "CASE-1 — it holds Given  a"])

    def test_only_a_contract_change_is_a_revision(self):
        # verifies: REQ-REVISION-1157#CASE-1
        one = _block(RID, "A.")
        hist = _history(RID, one, _block(RID, "A.", intent="A better why."),
                        one + "\n" + _block("REQ-X-002", "B."))
        self.assertEqual((len(hist["revisions"]), hist["commits"]), (1, 3))

    def test_an_earlier_wording_that_returns_is_a_new_revision(self):
        # verifies: REQ-REVISION-1157#CASE-2  # verifies: REQ-REVISION-1157#CASE-3
        revs = _history(RID, *(_block(RID, c) for c in ("A.", "A.", "B.", "A.")))["revisions"]
        self.assertEqual([(r["rev"], r["commit"]) for r in revs],
                         [(1, "c1"), (2, "c3"), (3, "c4")])
        self.assertEqual((revs[1]["removed"], revs[1]["added"]), (["A."], ["B."]))


class TrailEndsFromTexts(unittest.TestCase):  # tested-by: REQ-REVISION-1158 @unit

    def _printed(self, hist, rid):
        out = io.StringIO()
        with redirect_stdout(out):
            revisions.print_history(hist, rid)
        return out.getvalue()

    def test_an_unavailable_history_numbers_no_revision(self):
        # verifies: REQ-REVISION-1158#CASE-1
        out = self._printed(revisions._unavailable("shallow clone"), RID)
        self.assertEqual(out.strip(), "History: unavailable (shallow clone)")

    def test_an_id_that_appears_late_ends_the_trail_there(self):
        # verifies: REQ-REVISION-1158#CASE-2
        hist = _history("ARCH-X-001", _block(RID, "A."), _block("ARCH-X-001", "A."))
        self.assertEqual(hist["trail_end"], {
            "commit": "c2", "file_created": False, "gone_in_same_commit": [RID]})
        self.assertIn("trail ends at c2: ARCH-X-001 is not in this file before it; "
                      "deleted in the same commit: " + RID,
                      self._printed(hist, "ARCH-X-001"))

    def test_files_deleted_at_birth_are_named_same_number_first(self):
        # verifies: REQ-REVISION-1158#CASE-3
        hist = _history(RID, _block(RID, "A."), deleted=(
            "D\trequirements/OLD-A-009.md\nA\t{}\nD\trequirements/OLD-Z-001.md\n".format(REL)))
        self.assertTrue(hist["trail_end"]["file_created"])
        self.assertEqual(hist["trail_end"]["gone_in_same_commit"], ["OLD-Z-001", "OLD-A-009"])

    def test_only_requirement_files_beside_it_are_named(self):
        # verifies: REQ-REVISION-1158#CASE-3
        gone = ("_map.md", "logo.png", "notes.txt", "bugs/REQ-B-001.md", "REQ-A-009.md")
        hist = _history(RID, _block(RID, "A."),
                        deleted="".join("D\trequirements/" + g + "\n" for g in gone))
        self.assertEqual(hist["trail_end"]["gone_in_same_commit"], ["REQ-A-009"])
        self.assertIsNone(_history(RID, _block(RID, "A."),
                                   deleted="D\trequirements/logo.png\n")["trail_end"])

    def test_an_uncommitted_edit_is_said_and_newest_comes_first(self):
        # verifies: REQ-REVISION-1158#CASE-4
        edited = _block(RID, "C.").split("---\n", 2)[2]
        hist = _history(RID, _block(RID, "A."), _block(RID, "B."), current=edited)
        out = self._printed(hist, RID)
        self.assertIn("the contract differs from r2 (uncommitted)", out)
        self.assertIn("  r2   2026-01-02  c2  edit 2  [draft]\n        - A.\n        + B.\n", out)
        self.assertLess(out.index("  r2 "), out.index("  r1 "))


class BlobTextsWithSpaces(unittest.TestCase):  # tested-by: REQ-REVISION-1159 @unit
    def test_a_missing_object_whose_path_has_a_space_is_skipped(self):
        # verifies: REQ-REVISION-1159#CASE-3
        d = _repo(self)
        _commit(d, "a b.md", "hello\n")
        got = _blob_texts(
            d, ["HEAD:a b.md", "HEAD:gone x.md", "HEAD:a b.md"])
        self.assertEqual({"HEAD:a b.md": "hello\n"}, got)


def _page_data(d):
    """The data `_map.html` carries, parsed back out of the page."""
    with open(os.path.join(d, "requirements", "_map.html"), encoding="utf-8") as fh:
        page = fh.read()
    start = page.index("window.__REQMAP_DATA__=") + len("window.__REQMAP_DATA__=")
    blob = page[start:page.index(";</script>", start)]
    return json.loads(blob.replace("<\\/", "</").replace("<\\!--", "<!--")
                      .replace("-\\->", "-->"))


class TheMapShowsTheHistoryWhenAsked(unittest.TestCase):  # tested-by: REQ-REVISION-1159 @integration

    def _synced(self, *flags):
        d = _repo(self)
        _commit(d, REL, _block(RID, "`f` returns 1."))
        _commit(d, REL, _block(RID, "`f` returns 2."))
        _commit(d, "a.py", "# implements: {}\nx = 1\n".format(RID))
        _run(d, "sync", *flags)
        return d

    @unittest.skipUnless(os.path.exists(os.path.join(
        os.path.dirname(ENGINE), "_map_viewer.html")), "no vendored viewer")
    def test_the_history_lands_in_the_page_not_the_committed_map(self):
        # verifies: REQ-REVISION-1159#CASE-1
        d = self._synced("--history")
        revs = _page_data(d)["revisions"]
        self.assertEqual(len(revs[RID]["revisions"]), 2)
        with open(os.path.join(d, "requirements", "_map.json"), encoding="utf-8") as fh:
            self.assertNotIn("revisions", json.load(fh))

    @unittest.skipUnless(os.path.exists(os.path.join(
        os.path.dirname(ENGINE), "_map_viewer.html")), "no vendored viewer")
    def test_a_plain_sync_reads_no_history(self):
        # verifies: REQ-REVISION-1159#CASE-2
        self.assertNotIn("revisions", _page_data(self._synced()))

    def test_the_corpus_history_equals_each_ids_own(self):
        # verifies: REQ-REVISION-1159#CASE-3
        from reqmap_engine.revisions import corpus_history
        d = _repo(self)
        two = lambda a, b: _block(RID, a) + "\n" + _block("REQ-X-002", b)
        _commit(d, REL, two("A.", "B."))
        _commit(d, REL, two("A2.", "B."))
        path = _commit(d, REL, two("A2.", "B2."))
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        from reqmap_engine.revisions import _blocks
        bodies = {rid: body for rid, (_m, body) in _blocks(text).items()}
        reqs = {rid: {"path": path, "body": body} for rid, body in bodies.items()}
        got = corpus_history(reqs)
        for rid, body in bodies.items():
            self.assertEqual(got[rid], requirement_history(path, rid, body))
        self.assertEqual(len(got[RID]["revisions"]), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
