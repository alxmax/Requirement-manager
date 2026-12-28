"""The life of a known bug after it is listed (ADR-0082): written in the file's
own shape, closed by hand or by a commit, kept in the register."""
import argparse
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reqmap_engine import bugclose as C
from reqmap_engine import bugs as B
from test_reqmap_bugs import ENGINE, _bug_file, _bytes, _map, _repo, _run
from test_reqmap_common import _write

SHAPES = os.path.join(os.path.dirname(ENGINE), "..", "..", "app", "scripts",
                      "smoke", "bugshape.fixture.json")
HEAD = ("| ID | Bug | Priority | Date | Where | Why it matters | Source |\n"
        "|---|---|---|---|---|---|---|\n")
OPEN = "# Bugs — Billing\n\n" + HEAD + (
    "| B1 | Refund is applied twice | P1 | 2026-10-01 |  |  |  |\n"
    "| B2 | Wrong total | P3 |  |  |  |  |\n")


def _git(d, *args):
    done = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
         "-c", "commit.gpgsign=false", "-c", "core.hooksPath="] + list(args),
        cwd=d, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        universal_newlines=True, encoding="utf-8", timeout=60)
    assert done.returncode == 0, done.stderr
    return done.stdout.strip()


def _commit(d, message):
    _git(d, "add", "-A")
    _git(d, "commit", "--allow-empty", "-m", message)
    return _git(d, "rev-parse", "--short", "HEAD")


def _gitrepo(test):
    d = _repo(test)
    _bug_file(d, "Billing.md", OPEN)
    _write(os.path.join(d, "VERSION"), "1.2.3\n")
    _git(d, "init", "-q")
    _commit(d, "start")
    return d


def _register(d):
    return C.parse_fixed(_bytes(os.path.join(
        d, "requirements", "bugs", "_fixed.md")).decode("utf-8"))


def _listed(d):
    out = _run(d, "ask", "--bugs", "--json")
    return [b["id"] for b in json.loads(out.stdout)["bugs"]]


class OwnShape(unittest.TestCase):  # tested-by: REQ-BUGS-1126 @integration
    def test_a_numbered_file_with_its_own_columns(self):
        # verifies: REQ-BUGS-1126#CASE-1
        d = _repo(self)
        _write(os.path.join(d, "requirements", "_config.json"), json.dumps(
            {"BUG_COLUMNS": {"title": ["Titlu"], "prio": ["Prioritate"]}}))
        _bug_file(d, "04_Billing.md", "# Known — Billing\n\n## P2\n\n"
                  "| ID | Titlu | Prioritate |\n|---|---|---|\n| B36 | a | P2 |\n")
        self.assertEqual(0, _run(d, "sync", "--bug", "x", "--module", "Billing",
                                 "--prio", "P2").returncode)
        folder = os.path.join(d, "requirements", "bugs")
        self.assertEqual(["04_Billing.md"], os.listdir(folder))
        self.assertIn(b"| B37 | x | P2 |", _bytes(
            os.path.join(folder, "04_Billing.md")))

    def test_a_new_module_takes_the_next_number(self):
        # verifies: REQ-BUGS-1126#CASE-2
        d = _repo(self)
        _bug_file(d, "04_Billing.md", OPEN)
        self.assertEqual(0, _run(d, "sync", "--bug", "x", "--module",
                                 "Ledger").returncode)
        self.assertTrue(os.path.isfile(os.path.join(
            d, "requirements", "bugs", "05_Ledger.md")))

    def test_no_section_for_the_priority_joins_the_first_table(self):
        # tested-by: REQ-BUGS-1126 @unit
        # verifies: REQ-BUGS-1126#CASE-3
        table = "| ID | Bug | Priority |\n|---|---|---|\n"
        text = ("# Bugs — M\n\n## P0-P1\n\n" + table + "| B1 | a | P1 |\n\n"
                "## P2\n\n" + table + "| B2 | b | P2 |\n")
        out = B.append_bug(text, {"module": "M", "title": "c", "prio": "P4"})[0]
        self.assertLess(out.index("| B3 | c | P4 |"), out.index("## P2"))
        # a section the skip pattern matches is passed over, even for its priority
        fmt = {"columns": B.cfg.BUG_COLUMNS, "skip": "(?i)fixed"}
        skipped = ("# Bugs - M\n\n## Open\n\n" + table + "| B1 | a | P1 |\n\n"
                   "## P2 fixed\n\n" + table + "| B2 | b | P2 |\n")
        out = B.append_bug(skipped, {"module": "M", "title": "c", "prio": "P2"},
                           0, fmt)[0]
        self.assertLess(out.index("| B3 | c | P2 |"), out.index("## P2 fixed"))

    def test_a_likely_duplicate_needs_force(self):
        # verifies: REQ-BUGS-1126#CASE-4
        d = _repo(self)
        _bug_file(d, "Billing.md", OPEN)
        path = os.path.join(d, "requirements", "bugs", "Billing.md")
        before = _bytes(path)
        args = ("sync", "--bug", "Refund applied twice", "--module", "Billing")
        got = _run(d, *args)
        self.assertEqual(2, got.returncode)
        self.assertIn("B1", got.stdout)
        self.assertEqual(before, _bytes(path))
        self.assertEqual(0, _run(d, *(args + ("--force",))).returncode)
        self.assertIn(b"| B3 | Refund applied twice", _bytes(path))

    def test_a_likely_duplicate_in_another_module_warns(self):
        # verifies: REQ-BUGS-1126#CASE-6
        d = _repo(self)
        _bug_file(d, "Billing.md", OPEN.replace(
            "| P3 |  |  |", "| P3 |  | src/pay.py:10 |"))
        _bug_file(d, "Payments.md", "# Bugs — Payments\n\n" + HEAD)
        path = os.path.join(d, "requirements", "bugs", "Payments.md")
        got = _run(d, "sync", "--bug", "Refund applied twice", "--module", "Payments")
        self.assertEqual(0, got.returncode)
        self.assertIn("warning: Billing.md B1", got.stdout)
        got = _run(d, "sync", "--bug", "Totals drift", "--module", "Payments",
                   "--where", "src/pay.py:10")
        self.assertEqual(0, got.returncode)
        self.assertIn("warning: Billing.md B2", got.stdout)
        self.assertNotIn("B1", got.stdout.split("added")[0])
        text = _bytes(path)
        self.assertIn(b"Refund applied twice", text)
        self.assertIn(b"Totals drift", text)

    def test_the_engine_and_the_viewer_agree(self):
        # tested-by: REQ-BUGS-1126 @unit
        # verifies: REQ-BUGS-1126#CASE-5
        with open(SHAPES, encoding="utf-8") as f:
            cases = json.load(f)
        for case in cases:
            files = [tuple(pair) for pair in case["files"]]
            self.assertEqual(case["chosen"], B.bug_file(files, case["module"]))
            text = dict(files).get(case["chosen"], "")
            self.assertEqual(
                (case["expected"], case["ref"]),
                B.append_bug(text, case["bug"], case["floor"], case["format"]))
        # the register is never a file a row may go to
        d = _repo(self)
        _bug_file(d, "Billing.md", OPEN)
        _bug_file(d, "_fixed.md", "# Fixed\n")
        self.assertEqual(["Billing.md"], [n for n, _t in B._folder_files(
            os.path.join(d, "requirements", "bugs"))])
        # the map carries a repository's own format, and nothing for the default
        self.assertEqual({}, B.format_block())
        with mock.patch.object(B.cfg, "BUG_SKIP_SECTIONS", "(?i)fixed"):
            self.assertEqual("(?i)fixed", B.format_block()["skip"])


class AuditedEdges(unittest.TestCase):  # tested-by: REQ-BUGS-1118 @integration
    def test_a_unicode_line_break_loses_no_row(self):
        # verifies: REQ-BUGS-1118#CASE-5
        d = _repo(self)
        _bug_file(d, "Billing.md", OPEN.replace("Wrong total", "Wrong\u2028total"))
        self.assertEqual(["Billing:B1", "Billing:B2"], _listed(d))

    def test_a_byte_order_mark_hides_no_heading(self):
        # verifies: REQ-BUGS-1118#CASE-6
        d = _repo(self)
        _bug_file(d, "04_Billing.md", "\ufeff" + OPEN)
        out = json.loads(_run(d, "ask", "--bugs", "--json").stdout)
        self.assertEqual("Billing", out["bugs"][0]["module"])

    def test_one_id_in_two_files_is_named(self):
        # verifies: REQ-BUGS-1118#CASE-7
        d = _repo(self)
        for folder in ("a", "b"):
            _write(os.path.join(d, folder, "Own.md"), OPEN)
        _write(os.path.join(d, "requirements", "_config.json"),
               json.dumps({"BUG_SOURCES": ["*/Own.md"]}))
        out = json.loads(_run(d, "ask", "--bugs", "--json").stdout)
        self.assertTrue(any("is also in" in p for p in out["problems"]))

    def test_an_unreadable_file_is_exit_2(self):
        # verifies: REQ-BUGS-1149#CASE-3  # tested-by: REQ-BUGS-1149 @integration
        d = _repo(self)
        path = os.path.join(d, "requirements", "bugs", "Billing.md")
        _write(path, "x")
        with open(path, "wb") as f:
            f.write(b"\xff\xfe")
        self.assertEqual(2, _run(d, "sync", "--bug", "x", "--module",
                                 "Billing").returncode)
        self.assertEqual(b"\xff\xfe", _bytes(path))


class FixByHand(unittest.TestCase):  # tested-by: REQ-BUGS-1127 @integration
    def test_a_fix_moves_the_row(self):
        # verifies: REQ-BUGS-1127#CASE-1
        d = _gitrepo(self)
        head = _git(d, "rev-parse", "--short", "HEAD")
        self.assertEqual(0, _run(d, "sync", "--fix", "Billing B1").returncode)
        self.assertEqual(["Billing:B2"], _listed(d))
        row = _register(d)[0]
        self.assertEqual(("Billing:B1", "Refund is applied twice", "Billing",
                          "P1", "2026-10-01", "1.2.3", head),
                         (row["id"], row["title"], row["module"], row["prio"],
                          row["date"], row["version"], row["commit"]))
        self.assertRegex(row["fixed"], r"^\d{4}-\d{2}-\d{2}$")

    def test_the_version_and_commit_fall_back(self):
        # verifies: REQ-BUGS-1127#CASE-1
        d = _gitrepo(self)
        self.assertEqual(0, _run(d, "sync", "--fix", "Billing:B1", "--version",
                                 "9.9.9", "--commit", "abc1234").returncode)
        row = _register(d)[0]
        self.assertEqual(("9.9.9", "abc1234"), (row["version"], row["commit"]))
        bare = _repo(self)
        _bug_file(bare, "Billing.md", OPEN)
        self.assertEqual(0, _run(bare, "sync", "--fix", "Billing B2").returncode)
        row = _register(bare)[0]
        self.assertEqual(("—", "—"), (row["version"], row["commit"]))

    def test_a_number_is_never_given_twice(self):
        # verifies: REQ-BUGS-1127#CASE-2
        d = _gitrepo(self)
        _run(d, "sync", "--fix", "Billing:B2")
        out = _run(d, "sync", "--bug", "Other", "--module", "Billing")
        self.assertIn("bug B3 added", out.stdout)

    def test_a_dismissal(self):
        # verifies: REQ-BUGS-1127#CASE-3
        d = _gitrepo(self)
        self.assertEqual(0, _run(d, "sync", "--fix", "Billing:B1", "--note",
                                 "works as designed").returncode)
        row = _register(d)[0]
        self.assertEqual(("not a bug", "—", "works as designed"),
                         (row["version"], row["commit"], row["note"]))

    def test_refused_closes_write_nothing(self):
        # verifies: REQ-BUGS-1150#CASE-1  # tested-by: REQ-BUGS-1150 @integration
        d = _gitrepo(self)
        _write(os.path.join(d, "known.md"), "# Bugs — Own\n\n" + HEAD
               + "| B1 | Theirs | P2 |  |  |  |  |\n")
        _write(os.path.join(d, "requirements", "_config.json"),
               json.dumps({"BUG_SOURCES": ["known.md"]}))
        _run(d, "sync", "--fix", "Billing:B2")
        folder = os.path.join(d, "requirements", "bugs")
        paths = [os.path.join(folder, n) for n in os.listdir(folder)]
        paths.append(os.path.join(d, "known.md"))
        before = [_bytes(p) for p in paths]
        for target in ("Billing:B9", "Billing:B2", "known:B1"):
            self.assertEqual(2, _run(d, "sync", "--fix", target).returncode)
        self.assertEqual(before, [_bytes(p) for p in paths])

    def test_a_stray_carriage_return_closes_the_right_row(self):
        # verifies: REQ-BUGS-1150#CASE-2
        d = _gitrepo(self)
        path = os.path.join(d, "requirements", "bugs", "Billing.md")
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(OPEN.replace("# Bugs — Billing\n",
                                 "# Bugs — Billing\nnote\rmore\n"))
        self.assertEqual(0, _run(d, "sync", "--fix", "Billing:B2").returncode)
        self.assertEqual(["Billing:B1"], _listed(d))
        self.assertEqual("Billing:B2", _register(d)[0]["id"])

    def test_a_row_that_moved_is_refused(self):
        # tested-by: REQ-BUGS-1150 @unit
        # verifies: REQ-BUGS-1150#CASE-2
        with self.assertRaises(ValueError):
            C.close_bug(OPEN, "", {"ref": "B9", "line": 5, "file": "f"}, {})

    def test_a_broken_register_is_not_overwritten(self):
        # verifies: REQ-BUGS-1150#CASE-3
        d = _gitrepo(self)
        path = os.path.join(d, "requirements", "bugs", "_fixed.md")
        with open(path, "wb") as f:
            f.write(b"caf\xe9\n")
        self.assertEqual(2, _run(d, "sync", "--fix", "Billing:B1").returncode)
        self.assertEqual(b"caf\xe9\n", _bytes(path))
        self.assertEqual(["Billing:B1", "Billing:B2"], _listed(d))

    def test_a_declared_folder_does_not_read_the_register(self):
        # verifies: REQ-BUGS-1127#CASE-5
        d = _gitrepo(self)
        _run(d, "sync", "--fix", "Billing:B1")
        _write(os.path.join(d, "requirements", "_config.json"),
               json.dumps({"BUG_SOURCES": ["requirements/bugs/*.md"]}))
        self.assertEqual(["Billing:B2"], _listed(d))

    def test_an_id_spelled_with_a_space_after_the_colon(self):
        # tested-by: REQ-BUGS-1127 @unit
        # verifies: REQ-BUGS-1127#CASE-1
        self.assertEqual("Billing:B1", C.bug_id("Billing: B1"))

    def test_a_dotted_date_reaches_the_map_as_iso(self):
        # tested-by: REQ-BUGS-1127 @unit
        # verifies: REQ-BUGS-1129#CASE-1
        d = _repo(self)
        _bug_file(d, "_fixed.md", "| ID | Bug | Found | Fixed |\n|---|---|---|---|\n"
                  "| M:B1 | a | 01.10.2026 | 15.10.2026 |\n")
        row = C.fixed_block(os.path.join(d, "requirements"))[0]
        self.assertEqual(("2026-10-01", "2026-10-15"), (row["date"], row["fixed"]))

    def test_a_repositorys_own_register(self):
        # verifies: REQ-BUGS-1127#CASE-4
        d = _gitrepo(self)
        _write(os.path.join(d, "requirements", "_config.json"), json.dumps(
            {"BUG_REGISTER": "istoric.md", "BUG_REGISTER_COLUMNS": {
                "title": ["Titlu"], "fixed": ["Rezolvat"]}}))
        _bug_file(d, "istoric.md", "# Istoric\n\n| ID | Titlu | Rezolvat |\n"
                  "|---|---|---|\n")
        self.assertEqual(0, _run(d, "sync", "--fix", "Billing:B1").returncode)
        text = _bytes(os.path.join(d, "requirements", "bugs",
                                   "istoric.md")).decode("utf-8")
        self.assertIn("| Billing:B1 | Refund is applied twice | 20", text)
        self.assertEqual(["Billing:B2"], _listed(d))


class FixUnlistedOrDuplicate(unittest.TestCase):
    # tested-by: REQ-BUGS-1156 @integration
    def test_a_fix_that_was_never_listed(self):
        # verifies: REQ-BUGS-1156#CASE-1
        d = _gitrepo(self)
        module = os.path.join(d, "requirements", "bugs", "Billing.md")
        before = _bytes(module)
        self.assertEqual(0, _run(d, "sync", "--fix", "Refund rounds down", "--new",
                                 "--module", "Billing", "--prio", "P1",
                                 "--date", "2026-10-03").returncode)
        row = _register(d)[0]
        self.assertEqual(("Billing:B3", "Refund rounds down", "P1", "2026-10-03",
                          "1.2.3", "fixed before it was listed"),
                         (row["id"], row["title"], row["prio"], row["date"],
                          row["version"], row["note"]))
        self.assertEqual(before, _bytes(module))
        _run(d, "sync", "--fix", "Second", "--new", "--module", "Billing")
        self.assertEqual("Billing:B4", _register(d)[1]["id"])
        self.assertIn("bug B5 added", _run(d, "sync", "--bug", "Next", "--module",
                                           "Billing").stdout)

    def test_the_found_day_is_the_commits(self):
        # verifies: REQ-BUGS-1156#CASE-2
        d = _gitrepo(self)
        env = dict(os.environ, GIT_COMMITTER_DATE="2026-09-14T10:00:00",
                   GIT_AUTHOR_DATE="2026-09-14T10:00:00")
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
                        "-c", "commit.gpgsign=false", "-c", "core.hooksPath=",
                        "commit", "--allow-empty", "-q", "-m", "old fix"],
                       cwd=d, env=env, check=True, timeout=60)
        sha = _git(d, "rev-parse", "--short", "HEAD")
        _run(d, "sync", "--fix", "Old", "--new", "--module", "Billing",
             "--commit", sha)
        row = _register(d)[0]
        self.assertEqual(("2026-09-14", sha), (row["date"], row["commit"]))
        _run(d, "sync", "--fix", "Today", "--new", "--module", "Billing")
        self.assertEqual(_register(d)[1]["fixed"], _register(d)[1]["date"])

    def test_a_duplicate_is_closed_and_named(self):
        # verifies: REQ-BUGS-1156#CASE-3
        d = _gitrepo(self)
        self.assertEqual(0, _run(d, "sync", "--fix", "Billing:B2",
                                 "--duplicate-of", "Billing B1").returncode)
        row = _register(d)[0]
        self.assertEqual(("duplicate", "—", "duplicate of Billing:B1"),
                         (row["version"], row["commit"], row["note"]))
        out = _run(d, "ask", "--bugs").stdout
        self.assertIn("closed as its duplicate: Billing:B2", out)
        self.assertEqual({"Billing:B1": ["Billing:B2"]},
                         C.duplicates_of(os.path.join(d, "requirements")))

    def test_a_duplicate_in_a_module_with_a_space(self):
        # verifies: REQ-BUGS-1156#CASE-3
        d = _gitrepo(self)
        folder = os.path.join(d, "requirements", "bugs")
        os.rename(os.path.join(folder, "Billing.md"), os.path.join(folder, "Pay API.md"))
        self.assertEqual(0, _run(d, "sync", "--fix", "Pay API:B2",
                                 "--duplicate-of", "Pay API:B1").returncode)
        self.assertEqual({"Pay API:B1": ["Pay API:B2"]},
                         C.duplicates_of(os.path.join(d, "requirements")))

    def test_refusals_write_nothing(self):
        # verifies: REQ-BUGS-1156#CASE-5
        d = _gitrepo(self)
        module = os.path.join(d, "requirements", "bugs", "Billing.md")
        before = _bytes(module)
        for args in (("Billing:B2", "--duplicate-of", "Billing:B9"),
                     ("Billing:B2", "--duplicate-of", "Billing:B2"),
                     ("T", "--new", "--module", "Billing", "--duplicate-of",
                      "Billing:B1"),
                     ("T", "--new"),
                     ("T", "--new", "--module", "Billing", "--prio", "high")):
            self.assertEqual(2, _run(d, "sync", "--fix", *args).returncode, args)
        self.assertEqual(before, _bytes(module))
        self.assertFalse(os.path.exists(os.path.join(
            d, "requirements", "bugs", "_fixed.md")))


class FixByCommit(unittest.TestCase):  # tested-by: REQ-BUGS-1128 @integration
    def test_a_commit_closes_a_bug(self):
        # verifies: REQ-BUGS-1128#CASE-1
        d = _gitrepo(self)
        sha = _commit(d, "Stop the double refund\n\nFixes-bug: Billing B1\n")
        date = _git(d, "log", "-1", "--format=%cs")
        self.assertEqual(0, _run(d, "sync").returncode)
        row = _register(d)[0]
        self.assertEqual(("Billing:B1", sha, date),
                         (row["id"], row["commit"], row["fixed"]))
        self.assertEqual(["Billing:B2"], _listed(d))

    def test_a_trailer_leaves_a_declared_source_alone(self):
        # tested-by: REQ-BUGS-1128 @integration
        d = _gitrepo(self)
        _write(os.path.join(d, "requirements", "_config.json"),
               json.dumps({"BUG_SOURCES": ["notes/*.md"]}))
        src = os.path.join(d, "notes", "Stock.md")
        _write(src, "# Bugs — Stock\n\n| ID | Bug | Priority |\n|---|---|---|\n"
                    "| B1 | Lost | P1 |\n")
        before = _bytes(src)
        self.assertIn("Lost", _run(d, "ask", "--bugs").stdout)
        _commit(d, "Fix\n\nFixes-bug: Stock:B1\n")
        _run(d, "sync")
        self.assertEqual(before, _bytes(src))

    def test_a_second_sync_changes_nothing(self):
        # verifies: REQ-BUGS-1128#CASE-2
        d = _gitrepo(self)
        _commit(d, "Fix\n\nFixes-bug: Billing:B1\n")
        _run(d, "sync")
        folder = os.path.join(d, "requirements", "bugs")
        names = sorted(os.listdir(folder))
        before = [_bytes(os.path.join(folder, n)) for n in names]
        self.assertEqual(0, _run(d, "sync").returncode)
        self.assertEqual(before, [_bytes(os.path.join(folder, n)) for n in names])
        self.assertEqual(1, len(_register(d)))

    def test_the_version_at_that_commit(self):
        # verifies: REQ-BUGS-1128#CASE-3
        d = _gitrepo(self)
        _commit(d, "Fix\n\nFixes-bug: Billing:B1\n")
        _write(os.path.join(d, "VERSION"), "2.0.0\n")
        _commit(d, "Release")
        _run(d, "sync")
        self.assertEqual("1.2.3", _register(d)[0]["version"])

    def test_a_trailer_that_names_nothing(self):
        # verifies: REQ-BUGS-1128#CASE-4
        d = _gitrepo(self)
        sha = _commit(d, "Fix\n\nFixes-bug: Billing:B99\n")
        got = _run(d, "sync")
        self.assertEqual(0, got.returncode)
        self.assertIn("commit {} names Billing:B99".format(sha), got.stdout)
        self.assertNotIn("B99", _run(d, "gate", "--strict").stdout)

    def test_no_git(self):
        # verifies: REQ-BUGS-1128#CASE-5
        d = _repo(self)
        _bug_file(d, "Billing.md", OPEN)
        with mock.patch.object(C, "_git", return_value=None):
            self.assertEqual([], C.fix_trailers(d))
        path = os.path.join(d, "requirements", "bugs", "Billing.md")
        before = _bytes(path)
        self.assertEqual(0, _run(d, "sync").returncode)
        self.assertEqual(before, _bytes(path))

    def test_a_repositorys_own_trailer(self):
        # verifies: REQ-BUGS-1128#CASE-6
        d = _gitrepo(self)
        _write(os.path.join(d, "requirements", "_config.json"),
               json.dumps({"BUG_FIX_TRAILERS": ["Rezolva"]}))
        _commit(d, "Fix\n\nrezolva: Billing:B2\n")
        _run(d, "sync")
        self.assertEqual("Billing:B2", _register(d)[0]["id"])


class FixedOnTheMap(unittest.TestCase):  # tested-by: REQ-BUGS-1129 @integration
    def test_the_register_reaches_the_map(self):
        # verifies: REQ-BUGS-1129#CASE-1
        d = _gitrepo(self)
        _commit(d, "Fix\n\nFixes-bug: Billing:B1\n")
        _run(d, "sync")
        data = _map(d)
        self.assertEqual(["Billing:B1"], [r["id"] for r in data["bugs_fixed"]])
        self.assertEqual(["Billing:B2"], [b["id"] for b in data["bugs"]])

    def test_an_estimated_priority_is_split(self):
        # verifies: REQ-BUGS-1129#CASE-1
        d = _repo(self)
        reqs = os.path.join(d, "requirements")
        _write(C._register_path(reqs),
               "| " + " | ".join(C.COLUMNS) + " |\n"
               + "|---" * len(C.COLUMNS) + "|\n"
               "| Billing:B1 | one | Billing | P4* | 2026-10-01 | 2026-10-02"
               " | v1 | abc1234 | — |\n"
               "| Billing:B2 | two | Billing | P1 | 2026-10-01 | 2026-10-03"
               " | v1 | abc1235 | — |\n")
        got = [(r["prio"], r.get("estimated", False))
               for r in C.fixed_block(reqs)]
        self.assertEqual([("P4", True), ("P1", False)], got)

    def test_an_empty_register_adds_no_key(self):
        # verifies: REQ-BUGS-1129#CASE-1
        d = _gitrepo(self)
        _run(d, "sync")
        self.assertNotIn("bugs_fixed", _map(d))

    def test_a_github_remote_links_the_commit(self):
        # verifies: REQ-BUGS-1129#CASE-2
        d = _gitrepo(self)
        _run(d, "sync", "--fix", "Billing:B1", "--commit", "abc1234")
        _git(d, "remote", "add", "origin", "https://github.com/o/r.git")
        _run(d, "sync")
        self.assertNotIn("forge", _map(d))
        page = _bytes(os.path.join(d, "requirements", "_map.html"))
        if os.path.isfile(os.path.join(os.path.dirname(ENGINE),
                                       "_map_viewer.html")):
            self.assertIn(b"https://github.com/o/r", page)
        self.assertEqual("https://github.com/o/r", C.forge_of(d))
        with mock.patch.object(C, "_git_remote_web_url",
                               return_value="https://gitlab.example/o/r"):
            self.assertEqual("", C.forge_of(d))


class ManyInOneRun(unittest.TestCase):  # tested-by: REQ-BUGS-1208 @integration
    def _from(self, d, rows, *flags):
        path = os.path.join(d, "rows.json")
        _write(path, rows if isinstance(rows, str) else json.dumps(rows))
        return _run(d, "sync", "--bugs-from", path, *flags)

    def test_rows_add_and_close(self):  # verifies: REQ-BUGS-1208#CASE-1
        d = _gitrepo(self)
        done = self._from(d, [
            {"bug": "Tax is missing", "module": "Billing", "prio": "P1*",
             "where": "pay.py:3", "why": "-5 per order"},
            {"bug": "Login loops", "module": "Accounts"},
            {"fix": "Billing B1", "commit": "abc1234", "version": "2.0.0"},
            {"fix": "Billing:B2", "duplicate-of": "Billing:B3"},
            {"fix": "Rounding", "new": True, "module": "Billing"}])
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        self.assertIn("5 of 5 rows written", done.stdout)
        self.assertEqual({"Billing:B3", "Accounts:B1"}, set(_listed(d)))
        rows = _register(d)
        self.assertEqual(["Billing:B1", "Billing:B2", "Billing:B4"],
                         [r["id"] for r in rows])
        self.assertEqual(("2.0.0", "abc1234"), (rows[0]["version"], rows[0]["commit"]))
        self.assertEqual("duplicate of Billing:B3", rows[1]["note"])
        text = _bytes(os.path.join(d, "requirements", "bugs", "Billing.md")).decode("utf-8")
        self.assertIn("| P1* |", text)
        self.assertIn("-5 per order", text)

    def test_a_refused_row_does_not_stop_the_rest(self):
        # verifies: REQ-BUGS-1208#CASE-2
        d = _gitrepo(self)
        rows = [{"fix": "Billing B9"}, {"bug": "Login loops", "module": "Accounts"},
                {"bug": "x", "module": "Accounts", "prio": "high"}]
        done = self._from(d, rows)
        self.assertEqual(2, done.returncode)
        self.assertIn("row 1: sync --fix: no open bug", done.stdout)
        self.assertIn("row 3: sync --bug: --prio is", done.stdout)
        self.assertIn("1 of 3 rows written", done.stdout)
        self.assertIn("Accounts:B1", _listed(d))
        again = self._from(d, rows)     # the same list twice adds nothing twice
        self.assertIn("0 of 3 rows written", again.stdout)
        self.assertEqual(1, _listed(d).count("Accounts:B1"))

    def test_a_list_of_another_shape_writes_nothing(self):
        # verifies: REQ-BUGS-1208#CASE-3
        d = _gitrepo(self)
        good = {"bug": "Login loops", "module": "Accounts"}
        for rows in ("{", "{}", "[1]", [good, {"module": "Accounts"}],
                     [good, {"bug": "a", "fix": "b"}], [good, dict(good, colour="red")],
                     [good, dict(good, prio=1)], [good, dict(good, force="no")],
                     [good, {"bugs-from": "rows.json", "fix": "Billing B1"}]):
            done = self._from(d, rows)
            self.assertEqual(2, done.returncode, rows)
            self.assertIn("nothing written", done.stdout, rows)
            self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(2, _run(d, "sync", "--bugs-from", "none.json").returncode)
        self.assertEqual(["Billing:B1", "Billing:B2"], _listed(d))
        self.assertEqual([], _register(d) if os.path.exists(os.path.join(
            d, "requirements", "bugs", "_fixed.md")) else [])

    def test_the_command_line_fills_a_row(self):  # verifies: REQ-BUGS-1208#CASE-4
        d = _gitrepo(self)
        done = self._from(d, [{"bug": "Login loops"},
                              {"bug": "Tax is missing", "module": "Billing"}],
                          "--module", "Accounts", "--prio", "P3")
        self.assertEqual(0, done.returncode, done.stdout)
        self.assertLessEqual({"Accounts:B1", "Billing:B3"}, set(_listed(d)))

    def test_the_repository_is_not_scanned(self):  # verifies: REQ-BUGS-1208#CASE-5
        import reqmap as R
        d = _gitrepo(self)
        _write(os.path.join(d, "rows.json"), '[{"bug": "c", "module": "C"}]')
        for call in (["--bug", "Login loops", "--module", "Accounts"],
                     ["--fix", "Billing B1"],
                     ["--bugs-from", os.path.join(d, "rows.json")]):
            argv = ["reqmap", "sync", "--root", d] + call
            with mock.patch.object(sys, "argv", argv), \
                    mock.patch.object(R.Workspace, "load") as load, \
                    redirect_stdout(io.StringIO()):
                self.assertEqual(0, R.main(), call)
            load.assert_not_called()


class ManyInIsolation(unittest.TestCase):  # tested-by: REQ-BUGS-1208 @unit
    """The rows of a list become calls, with the call itself stubbed."""

    def _from(self, rows, refuse=(), **flags):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "rows.json")
            _write(path, json.dumps(rows))
            calls, out = [], io.StringIO()

            def run(a):
                calls.append(a)
                return 2 if len(calls) in refuse else 0
            with redirect_stdout(out):
                rc = B.cmd_bugs_from(argparse.Namespace(bugs_from=path, **flags), run)
        return rc, calls, out.getvalue()

    def test_a_row_is_one_call_and_the_command_line_fills_it(self):
        # verifies: REQ-BUGS-1208#CASE-4
        rc, calls, _out = self._from(
            [{"bug": "a"}, {"fix": "Core:B1", "duplicate-of": "Core:B2", "module": "Core"}],
            module="Accounts")
        self.assertEqual(0, rc)
        self.assertEqual([("a", None, "Accounts"), (None, "Core:B1", "Core")],
                         [(c.mode_bug, c.mode_fix, c.module) for c in calls])
        self.assertEqual("Core:B2", calls[1].duplicate_of)
        self.assertEqual([None, None], [c.bugs_from for c in calls])

    def test_a_refused_row_is_counted_and_the_next_still_runs(self):
        # verifies: REQ-BUGS-1208#CASE-2
        rc, calls, out = self._from([{"bug": "a"}, {"bug": "b"}, {"bug": "c"}], refuse=(2,))
        self.assertEqual((2, 3), (rc, len(calls)))
        self.assertIn("2 of 3 rows written", out)

    def test_one_malformed_row_runs_none(self):
        # verifies: REQ-BUGS-1208#CASE-3
        for bad in ({"module": "x"}, {"bug": "a", "fix": "b"}, {"bug": "a", "colour": "red"}):
            rc, calls, out = self._from([{"bug": "good"}, bad])
            self.assertEqual((2, []), (rc, calls), bad)
            self.assertIn("nothing written: row 2", out)


class BugCloseInIsolation(unittest.TestCase):
    # tested-by: REQ-BUGS-1128 @unit  # tested-by: REQ-BUGS-1129 @unit
    # tested-by: REQ-BUGS-1156 @unit
    """Reading the trailers, the forge and the register, with git stubbed."""

    def test_a_register_row_names_what_it_duplicates(self):
        # verifies: REQ-BUGS-1156#CASE-3
        text = C.register_row("", {"id": "Core:B2", "title": "t", "fixed": "2026-10-06",
                                   "version": C.DUPLICATE, "commit": "—",
                                   "note": "duplicate of Core:B1 — same stack"})
        text = C.register_row(text, {"id": "Core:B3", "title": "u",
                                     "fixed": "2026-10-07", "version": "1.0",
                                     "note": "duplicate of Core:B1"})
        with mock.patch.object(C, "fixed_rows", return_value=C.parse_fixed(text)):
            self.assertEqual({"Core:B1": ["Core:B2"]}, C.duplicates_of("unused"))

    def test_a_trailer_is_read_whatever_its_case(self):
        log = ("a" * 40 + "\x1fabc1234\x1f2026-11-20\x1fFix it\n\nfixes-BUG: Billing:B1\n\x1e"
               + "b" * 40 + "\x1fdef5678\x1f2026-11-21\x1fNo trailer here\n\x1e")
        with mock.patch.object(C, "_git", return_value=log):
            self.assertEqual([("a" * 40, "abc1234", "2026-11-20", C.bug_id("Billing:B1"))],
                             C.fix_trailers("."))
        with mock.patch.object(C, "_git", return_value=None):
            self.assertEqual([], C.fix_trailers("."))

    def test_only_a_github_remote_is_a_forge(self):
        for url, forge in (("https://github.com/o/r/", "https://github.com/o/r"),
                           ("https://gitlab.example/o/r", ""), (None, "")):
            with mock.patch.object(C, "_git_remote_web_url", return_value=url):
                self.assertEqual(forge, C.forge_of("."), url)

    def test_an_empty_register_is_an_empty_block(self):
        d = _repo(self)
        self.assertEqual([], C.fixed_block(os.path.join(d, "requirements")))

if __name__ == "__main__":
    unittest.main()


class Safety(unittest.TestCase):  # tested-by: REQ-BUGS-1126 @integration
    def test_a_module_named_as_the_register_is_refused(self):
        # verifies: REQ-BUGS-1126#CASE-7
        for name, module in (("_fixed.md", "_fixed"), ("_fixed.md", "_FIXED"),
                             ("archive.md", "Archive")):
            d = _repo(self)
            _write(os.path.join(d, "requirements", "_config.json"),
                   json.dumps({"BUG_REGISTER": name}))
            path = _bug_file(d, name, "# Fixed bugs\n\nhistory\n")
            before = _bytes(path)
            done = _run(d, "sync", "--bug", "Boom", "--module", module)
            self.assertEqual(2, done.returncode, done.stdout)
            self.assertIn("register", done.stdout)
            self.assertEqual(before, _bytes(path))
            self.assertEqual([name], os.listdir(os.path.dirname(path)))

    def test_a_bug_is_not_numbered_past_an_unreadable_register(self):
        # tested-by: REQ-BUGS-1126 @integration
        d = _repo(self)
        path = _bug_file(d, "pay.md", "# Bugs — pay\n")
        with open(os.path.join(os.path.dirname(path), "_fixed.md"), "wb") as f:
            f.write(b"# Fixed\n\xff\n")
        before = _bytes(path)
        done = _run(d, "sync", "--bug", "Boom", "--module", "pay")
        self.assertEqual(2, done.returncode, done.stdout + done.stderr)
        self.assertEqual(before, _bytes(path))

    def test_a_skip_pattern_that_does_not_compile_skips_nothing(self):
        # tested-by: REQ-BUGS-1148 @integration
        d = _repo(self)
        _write(os.path.join(d, "requirements", "_config.json"),
               json.dumps({"BUG_SKIP_SECTIONS": "("}))
        done = _run(d, "sync", "--bug", "Boom", "--module", "pay")
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)

    def test_a_dotfile_is_not_a_module(self):
        # tested-by: REQ-BUGS-1126 @integration
        d = _repo(self)
        old = _bug_file(d, ".old.md", "# Bugs — Core\n")
        before = _bytes(old)
        self.assertEqual(0, _run(d, "sync", "--bug", "Boom", "--module", "Core").returncode)
        self.assertEqual(before, _bytes(old))
        self.assertIn("Boom", _run(d, "ask", "--bugs").stdout)

    def test_an_unlisted_file_is_never_overwritten(self):
        # verifies: REQ-BUGS-1126#CASE-7
        d = _repo(self)
        path = _bug_file(d, "pay.md", "history\n")
        before = _bytes(path)
        with mock.patch.object(B, "_folder_files", return_value=[]), \
                mock.patch("sys.stdout"):
            rc = B.cmd_bug_add(os.path.join(d, "requirements"), "Boom",
                               _args(module="pay"))
        self.assertEqual(2, rc)
        self.assertEqual(before, _bytes(path))

    def test_a_number_a_trailer_names_is_taken(self):
        # verifies: REQ-BUGS-1119#CASE-7
        d = _gitrepo(self)
        _commit(d, "drop by hand\n\nFixes-bug: Billing:B3")
        self.assertEqual(0, _run(d, "sync", "--bug", "New crash", "--module",
                                 "Billing", "--prio", "P0").returncode)
        _run(d, "sync")
        self.assertIn("Billing:B4", _listed(d))

    def test_a_table_without_trailing_pipes_or_indented(self):
        # verifies: REQ-BUGS-1116#CASE-7
        for pad in ("", "   "):
            d = _repo(self)
            path = _bug_file(d, "pay.md", "# Bugs — pay\n\n" + "".join(
                pad + line + "\n" for line in
                ("| ID | Bug | Priority", "|---|---|---", "| B1 | one | P1")))
            self.assertEqual(["pay:B1"], _listed(d))
            self.assertEqual(0, _run(d, "sync", "--bug", "Another thing",
                                     "--module", "pay").returncode)
            self.assertEqual(["pay:B1", "pay:B2"], _listed(d))
            self.assertEqual(1, _bytes(path).count(b"Priority"))

    def test_a_read_only_module_file_leaves_the_register_alone(self):
        # verifies: REQ-BUGS-1150#CASE-4
        d = _repo(self)
        path = _bug_file(d, "Billing.md", OPEN)

        def deny(name, mode="r", *args, **kwargs):
            if os.path.abspath(name) == path and set(mode) & set("wa+"):
                raise PermissionError(13, "Permission denied", name)
            return open(name, mode, *args, **kwargs)

        with mock.patch.object(C, "open", deny, create=True), \
                mock.patch("sys.stdout"):
            rc = C.cmd_bug_fix(d, os.path.join(d, "requirements"),
                               "Billing:B1", _args())
        self.assertEqual(2, rc)
        self.assertEqual(["Billing.md"], os.listdir(os.path.dirname(path)))

    def test_bom_and_crlf_survive_a_bug_and_a_fix(self):
        # verifies: REQ-BUGS-1119#CASE-2
        # verifies: REQ-BUGS-1127#CASE-7
        def crlf(text):
            return b"\xef\xbb\xbf" + text.replace("\n", "\r\n").encode("utf-8")

        d = _repo(self)
        path = _bug_file(d, "Billing.md", "")
        register = _bug_file(d, "_fixed.md", "")
        head = ("# Fixed bugs\n\n| ID | Bug | Fixed |\n|---|---|---|\n")
        for name, text in ((path, OPEN), (register, head)):
            with open(name, "wb") as f:
                f.write(crlf(text))
        self.assertEqual(0, _run(d, "sync", "--bug", "Another thing",
                                 "--module", "Billing").returncode)
        added = "| B3 | Another thing | P2 |"
        got = _bytes(path)
        self.assertTrue(got.startswith(crlf(OPEN) + added.encode()), got)
        self.assertEqual(got.count(b"\n"), got.count(b"\r\n"))
        for args in (("Billing:B1",), ("Never listed", "--new", "--module",
                                       "Billing")):
            self.assertEqual(0, _run(d, "sync", "--fix", *args).returncode)
            got = _bytes(register)
            self.assertTrue(got.startswith(crlf(head)), got)
            self.assertEqual(got.count(b"\n"), got.count(b"\r\n"))

    def test_an_id_with_a_space_closes_as_listed(self):
        # verifies: REQ-BUGS-1127#CASE-6
        d = _gitrepo(self)
        _bug_file(d, "pay.md", "# Bugs — pay\n\n" + HEAD
                  + "| BUG 12 | one | P1 |  |  |  |  |\n"
                  + "| BUG 13 | two | P1 |  |  |  |  |\n")
        self.assertEqual(0, _run(d, "sync", "--fix", "pay:BUG 12").returncode)
        again = _run(d, "sync", "--fix", "pay:BUG 12")
        self.assertIn("already in the register", again.stdout)
        _commit(d, "fix\n\nFixes-bug: pay:BUG 13")
        self.assertIn("closed by commit", _run(d, "sync").stdout)
        self.assertNotIn("INPUT:bugs", _run(d, "sync").stdout)
        self.assertEqual(["Billing:B1", "Billing:B2"], _listed(d))


def _args(**over):
    base = dict(module=None, prio=None, date=None, where=None, why=None,
                source=None, force=False, commit=None, bug_version=None,
                note=None, fix_new=False, duplicate_of=None)
    return argparse.Namespace(**dict(base, **over))
