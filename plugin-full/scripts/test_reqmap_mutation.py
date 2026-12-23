"""`ask --mutation ID`: report-only, requirement-linked mutation testing
(ADR-0100).

Part of the `test_reqmap` suite — run it through the aggregator
(`python scripts/test_reqmap.py`), or on its own with
`python -m unittest test_reqmap_mutation`. Every test builds a throwaway git
repository; the mutants run in a copy of it, never in it.
"""
import hashlib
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
from reqmap_engine import mutation as M
from test_reqmap_common import _spec, _write, tag, tb_tag, v_tag

ENGINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reqmap.py")
RID = "REQ-A-001"
ADD = tag(RID) + "\ndef add(a, b):\n    return a + b\n"
COUNTDOWN = (tag(RID) + "\ndef countdown(n):\n    while n > 0:\n"
             "        n = n - 1\n    return n\n")


def _test_file(call, body):
    """A unittest module whose one test is traced to RID twice: by the class's
    `tested-by` tag and by a `verifies` tag inside the method."""
    return ("import unittest\nfrom calc import {call}\n\n\n"
            "class Calc(unittest.TestCase):  {tb}\n"
            "    def test_it(self):\n        {vt}\n        {body}\n"
            ).format(call=call, tb=tb_tag(RID), vt=v_tag(RID, "CASE-1"),
                     body=body)


def _repo(test, calc, tests, extra=None):
    """A git work tree holding one requirement, its code and its test, every
    file added to the index (what `ls-files` lists)."""
    d = tempfile.mkdtemp()
    test.addCleanup(shutil.rmtree, d, True)
    _write(os.path.join(d, "requirements", RID + ".md"),
           _spec(RID, ["`add` adds."], status="draft"))
    _write(os.path.join(d, "calc.py"), calc)
    _write(os.path.join(d, "test_calc.py"), tests)
    for name, text in (extra or {}).items():
        _write(os.path.join(d, name), text)
    for args in (("init", "-q"), ("add", ".")):
        subprocess.run(["git", *args], cwd=d, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return d


def _report(d, **kw):
    ws = R.Workspace.load(os.path.join(d, "requirements"), d)
    return M.mutation_report(ws, RID, **kw)


def _snapshot(d):
    """sha256 of every file, and every directory's listing, under `d`."""
    out = {}
    for root, dirs, files in os.walk(d):
        rel = os.path.relpath(root, d)
        out["dir:" + rel] = (sorted(dirs), sorted(files))
        for name in files:
            with open(os.path.join(root, name), "rb") as f:
                out[os.path.join(rel, name)] = hashlib.sha256(f.read()).hexdigest()
    return out


# tested-by: ARCH-MUTATION-080 @integration
class Mutation(unittest.TestCase):  # tested-by: REQ-MUTATION-1160 @integration
    def test_a_strong_test_kills_every_mutant(self):
        # verifies: REQ-MUTATION-1160#CASE-1
        d = _repo(self, ADD, _test_file(
            "add", "self.assertEqual(5, add(2, 3))\n"
                   "        self.assertEqual(-1, add(2, -3))"))
        rec = _report(d)
        self.assertIsNone(rec["guard"], rec)
        self.assertEqual(["Calc.test_it"],
                         [t.split(".", 1)[1] for t in rec["tests"]])
        self.assertEqual((2, 2, 2, 0, 0), (rec["generated"], rec["ran"],
                                           rec["killed"], rec["survived"],
                                           rec["timeout"]))
        self.assertEqual(1.0, rec["score"])

    def test_a_weak_test_names_its_survivors(self):
        # verifies: REQ-MUTATION-1160#CASE-2
        d = _repo(self, ADD, _test_file(
            "add", "assert add(2, 3) is not None"))
        rec = _report(d)
        self.assertIsNone(rec["guard"], rec)
        self.assertGreaterEqual(rec["survived"], 1)
        self.assertIn({"file": "calc.py", "line": 3,
                       "operator": "plus-minus-swap"}, rec["survivors"])
        self.assertEqual(1, rec["killed"])          # `return None` is noticed
        self.assertEqual(0.5, rec["score"])

    def test_a_member_not_in_git_is_skipped(self):
        # verifies: REQ-MUTATION-1160#CASE-6
        d = _repo(self, ADD, _test_file("add", "assert add(2, 3) == 5"))
        _write(os.path.join(d, "new.py"), ADD.replace("add", "other"))
        rec = _report(d)
        self.assertIsNone(rec["guard"], rec)
        self.assertEqual(["new.py"], [s["file"] for s in rec["skipped"]])
        self.assertNotIn("new.py", [m["file"] for m in rec["mutants"]])
        os.makedirs(os.path.join(d, "more"))
        _write(os.path.join(d, "more", "test_more.py"),
               _test_file("add", "assert add(2, 3) == 5"))
        self.assertIn("baseline", _report(d)["guard"])

    def test_the_working_tree_is_left_as_it_was(self):
        # verifies: REQ-MUTATION-1160#CASE-3
        # verifies: ARCH-MUTATION-080#CASE-1
        # verifies: ARCH-MUTATION-080#CASE-2
        d = _repo(self, ADD, _test_file("add", "assert add(2, 3) is not None"))
        before = _snapshot(d)
        r = subprocess.run(
            [sys.executable, "-X", "utf8", ENGINE, "ask", "--mutation", RID,
             "--json", "--root", d], cwd=d, capture_output=True, text=True,
            encoding="utf-8", timeout=300)
        self.assertEqual(0, r.returncode, r.stderr)
        rec = json.loads(r.stdout)
        self.assertEqual(2, rec["ran"], rec)
        self.assertEqual(before, _snapshot(d))
        self.assertEqual([], [root for root, _d, _f in os.walk(d)
                              if "__pycache__" in root])
        text = subprocess.run(
            [sys.executable, "-X", "utf8", ENGINE, "ask", "--mutation", RID,
             "--root", d], cwd=d, capture_output=True, text=True,
            encoding="utf-8", timeout=300)
        self.assertEqual(0, text.returncode)
        self.assertIn("calc.py:3:plus-minus-swap", text.stdout)
        self.assertEqual(before, _snapshot(d))

    def test_a_red_baseline_refuses_to_score(self):
        # verifies: REQ-MUTATION-1160#CASE-4
        d = _repo(self, ADD, _test_file("add", "self.assertEqual(6, add(2, 3))"))
        rec = _report(d)
        self.assertTrue(rec["guard"].startswith("baseline"), rec["guard"])
        self.assertEqual((2, 0, 0, 0), (rec["generated"], rec["ran"],
                                        rec["killed"], rec["survived"]))
        self.assertEqual({"not run"}, {m["outcome"] for m in rec["mutants"]})
        self.assertIsNone(rec["score"])

    def test_tests_that_do_not_load_the_module_refuse_to_score(self):
        # verifies: REQ-MUTATION-1160#CASE-7
        d = _repo(self, ADD, _test_file("add", "self.assertTrue(True)").replace(
            "from calc import add\n",
            "try:\n    from calc import add\nexcept RuntimeError:\n    add = None\n"))
        rec = _report(d)
        self.assertTrue(rec["guard"].startswith("canary"), rec["guard"])
        self.assertIn("calc.py", rec["guard"])
        self.assertEqual((2, 0), (rec["generated"], rec["ran"]))
        self.assertEqual({"not run"}, {m["outcome"] for m in rec["mutants"]})

    def test_a_hanging_mutant_is_a_timeout_not_a_kill(self):
        # verifies: REQ-MUTATION-1160#CASE-5
        d = _repo(self, COUNTDOWN, _test_file(
            "countdown", "self.assertEqual(0, countdown(3))"))
        with mock.patch.object(M, "_TIMEOUT_PAD", 1):
            rec = _report(d)
        self.assertIsNone(rec["guard"], rec)
        outcome = {(m["line"], m["operator"]): m["outcome"]
                   for m in rec["mutants"]}
        self.assertEqual("timeout", outcome[(4, "plus-minus-swap")])
        self.assertEqual((1, 4, 0), (rec["timeout"], rec["killed"],
                                     rec["survived"]))
        self.assertEqual(1.0, rec["score"])

    def test_what_cannot_be_read_is_listed_not_scored(self):
        d = _repo(self, tag(RID) + "\nX = 1\n",
                  "from calc import X\n\n\ndef test_x():  " + v_tag(RID, "CASE-1")
                  + "\n    assert X == 1\n")
        rec = _report(d, max_mutants=5)
        self.assertEqual("file-level tag", rec["skipped"][0]["reason"])
        self.assertIn("pytest-style", rec["not_runnable"][0]["reason"])
        self.assertEqual("no runnable traced test", rec["guard"])
        self.assertEqual(0, rec["ran"])

    def test_the_flag_belongs_to_ask_and_is_lazy(self):
        # tested-by: REQ-MUTATION-1160 @unit
        flags = {p["flag"] for p in R.COMMANDS["ask"]["params"]}
        self.assertLessEqual({"--mutation", "--max"}, flags)
        self.assertIn("mutation", R._LAZY_MODULES)


if __name__ == "__main__":
    unittest.main(verbosity=2)
