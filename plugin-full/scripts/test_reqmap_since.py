"""What a branch changed: the review list, new functions, the verdict's counts.

Part of the `test_reqmap` suite — run it through the aggregator
(`python scripts/test_reqmap.py`), or on its own with
`python -m unittest test_reqmap_since`.
"""
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_reqmap_refusals import _run

IMPL = "# " + "implements: "
SPEC = ("---\nid: {0}\nstatus: {1}\nlayer: feature\nowner: me\n---\n\n# {0}\n\n"
        "## Description\n- `{2}` refuses an amount over the charge.\n\n"
        "## Cases\nCASE-1 — too much\n  Given  a charge of 5\n"
        "  When   6 is asked for\n  Then   it is refused\n")


class _Repo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name

    def put(self, rel, text):
        path = os.path.join(self.d, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)

    def spec(self, rid, status, func="refund"):
        self.put("requirements/{}.md".format(rid), SPEC.format(rid, status, func))

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t",
                        "-c", "core.autocrlf=false", *args], cwd=self.d,
                       check=True, capture_output=True)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "x")


class VerdictCounts(_Repo):  # tested-by: REQ-CMDREGISTRY-1174 @unit
    def last_line(self):
        r = _run(self.d, "gate", "--no-map-check")
        return r.returncode, r.stdout.strip().splitlines()[-1]

    def test_drafts_are_counted(self):  # verifies: REQ-CMDREGISTRY-1174#CASE-1
        self.spec("PAY-A-001", "draft")
        self.spec("PAY-B-001", "draft")
        rc, line = self.last_line()
        self.assertEqual(0, rc)
        self.assertIn("PASS", line)
        self.assertIn("0 confirmed, 2 draft", line)

    def test_a_failing_gate_counts_too(self):  # verifies: REQ-CMDREGISTRY-1174#CASE-2
        self.spec("PAY-A-001", "confirmed")
        rc, line = self.last_line()
        self.assertEqual(1, rc)
        self.assertIn("FAIL", line)
        self.assertIn("1 confirmed, 0 draft", line)


class CodeChanged(_Repo):  # tested-by: REQ-MEMBERDRIFT-1172 @unit
    def setUp(self):
        super().setUp()
        self.git("init", "-q", "-b", "main")
        self.put("README.txt", "x\n")
        self.commit()
        self.git("tag", "empty")
        self.spec("PAY-A-001", "confirmed")
        self.spec("PAY-B-001", "confirmed", "charge")
        self.code("    if a > c:\n        raise ValueError\n    return c - a\n")
        self.assertEqual(0, _run(self.d, "sync").returncode)
        self.commit()
        self.git("checkout", "-qb", "work")
        self.code("    return c - a\n")
        _run(self.d, "sync")
        _run(self.d, "sync")
        self.commit()

    def code(self, body):
        self.put("pay.py", IMPL + "PAY-A-001\ndef refund(c, a):\n" + body
                 + "\n\n" + IMPL + "PAY-B-001\ndef charge(c):\n    return c\n")

    def test_two_syncs_hide_nothing(self):  # verifies: REQ-MEMBERDRIFT-1172#CASE-1
        r = _run(self.d, "gate", "--strict", "--since", "main")
        self.assertEqual(0, r.returncode, r.stdout)
        self.assertIn("  PAY-A-001  pay.py#refund\n", r.stdout)
        self.assertNotIn("  PAY-B-001  ", r.stdout)  # verifies: REQ-MEMBERDRIFT-1172#CASE-2

    def test_no_baseline_at_the_ref(self):  # verifies: REQ-MEMBERDRIFT-1172#CASE-3
        r = _run(self.d, "gate", "--since", "empty")
        self.assertEqual(0, r.returncode, r.stdout)
        self.assertIn("No member baseline at empty", r.stdout)


class SharedCode(_Repo):  # tested-by: REQ-MEMBERDRIFT-1172 @unit
    def test_shared_code_is_named_when_nothing_else_changed(self):  # verifies: REQ-MEMBERDRIFT-1172#CASE-4
        """The baseline holds `ready` alone, so the first list is empty."""
        def code(op):
            self.put("delay.py", IMPL + "PAY-A-001\n" + IMPL + "PAY-B-001\ndef opened(ms):\n"
                     "    return ms " + op + " 100\n\n\n"
                     + IMPL + "PAY-C-001\ndef ready():\n    return 1\n")
        self.git("init", "-q", "-b", "main")
        for rid in ("PAY-A-001", "PAY-B-001", "PAY-C-001"):
            self.spec(rid, "confirmed", "opened")
        code(">=")
        self.assertEqual(0, _run(self.d, "sync").returncode)
        self.commit()
        self.assertNotIn("Read by hand", _run(self.d, "gate", "--since", "main").stdout)
        self.git("checkout", "-qb", "work")
        code(">")
        self.assertIn("Read by hand", _run(self.d, "gate", "--since", "main").stdout)
        _run(self.d, "sync")
        self.commit()
        r = _run(self.d, "gate", "--since", "main")
        self.assertEqual(0, r.returncode, r.stdout)
        self.assertNotIn("Read again", r.stdout)
        self.assertIn("Read by hand: 1 place(s)", r.stdout)
        self.assertIn("  delay.py#opened  PAY-A-001, PAY-B-001\n", r.stdout)


class CodeChangedList(_Repo):
    """Which requirements the review list holds, in which order, and how many."""

    def _change(self, edit):
        """Baseline twelve requirements, three of them special, and `edit` the code."""
        self.git("init", "-q", "-b", "main")
        ids = ["PAY-{}-001".format(chr(65 + n)) for n in range(12)]
        code = {}
        for rid in ids:
            self.spec(rid, "draft" if rid == "PAY-L-001" else "confirmed", rid[4].lower())
            code[rid] = "{}{}\ndef {}():\n    return 1\n\n\n".format(IMPL, rid, rid[4].lower())
        code["PAY-K-001"] += "{}PAY-K-001\ndef k2():\n    return 1\n".format(IMPL)
        self.put("pay.py", "".join(code.values()))
        self.assertEqual(0, _run(self.d, "sync").returncode)
        self.commit()
        self.put("pay.py", edit("".join(code.values())))
        return _run(self.d, "gate", "--since", "HEAD")

    def test_ten_are_listed_most_changed_first_and_the_rest_counted(self):
        out = self._change(lambda src: src.replace("return 1", "return 2")).stdout
        self.assertIn("the code of 11 confirmed requirement(s) changed since HEAD", out)
        rows = [line.split() for line in out.split("Read again")[1].splitlines()[1:]]
        self.assertEqual(["PAY-K-001", "pay.py#k,", "pay.py#k2"], rows[0])
        self.assertEqual(["PAY-{}-001".format(c) for c in "ABCDEFGHI"], [r[0] for r in rows[1:10]])
        self.assertEqual(["...", "1", "more"], rows[10])
        self.assertNotIn("PAY-L-001", out.split("Read again")[1])   # a draft
        data = _run(self.d, "gate", "--since", "HEAD", "--json")
        self.assertNotIn("Read again", data.stdout)

    def test_a_removed_member_is_listed(self):
        out = self._change(lambda src: src.replace("def c():\n    return 1\n", "")).stdout
        self.assertIn("  PAY-C-001  pay.py#c\n", out)


class NewFunctions(_Repo):  # tested-by: REQ-COVERAGE-1173 @unit
    def setUp(self):
        super().setUp()
        self.git("init", "-q", "-b", "main")
        self.spec("PAY-A-001", "confirmed")
        self.old = (IMPL + 'PAY-A-001\n"""Pay."""\n\n\ndef refund(c):\n    return c\n'
                    "\n\ndef older(c):\n    return c\n")
        self.put("pay.py", self.old)
        self.commit()

    def report(self):
        return _run(self.d, "gate", "--risk", "--untagged", "--since", "HEAD")

    def test_only_the_added_function_is_listed(self):  # verifies: REQ-COVERAGE-1173#CASE-1
        self.put("pay.py", self.old + "\n\ndef cancel(c):\n    return c\n")
        r = self.report()
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn("\n2 public Python function(s)", r.stdout)
        self.assertIn("New since HEAD: 1\n  pay.py#cancel\n", r.stdout)

    def test_mentioned_tagged_and_private_stay_out(self):  # verifies: REQ-COVERAGE-1173#CASE-2
        self.spec("PAY-B-001", "draft", "named")
        self.put("pay.py", self.old + "\n\ndef named(c):\n    return c\n\n\n"
                 "def tagged(c):\n    " + IMPL + "PAY-A-001\n    return c\n\n\n"
                 "def _helper(c):\n    return c\n")
        self.assertIn("New since HEAD: 0\n", self.report().stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
