"""What a branch changed: the review list, new functions, the verdict's counts.

Part of the `test_reqmap` suite — run it through the aggregator
(`python scripts/test_reqmap.py`), or on its own with
`python -m unittest test_reqmap_since`.
"""
import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reqmap as R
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
        _run(self.d, "sync", "--accept-drift", "read")
        self.commit()

    def code(self, body):
        self.put("pay.py", IMPL + "PAY-A-001\ndef refund(c, a):\n" + body
                 + "\n\n" + IMPL + "PAY-B-001\ndef charge(c):\n    return c\n")

    def test_an_accepted_change_is_still_listed(self):  # verifies: REQ-MEMBERDRIFT-1172#CASE-1
        r = _run(self.d, "gate", "--strict", "--since", "main")
        self.assertEqual(0, r.returncode, r.stdout)
        self.assertIn("  PAY-A-001  pay.py#refund\n", r.stdout)
        self.assertNotIn("  PAY-B-001  ", r.stdout)  # verifies: REQ-MEMBERDRIFT-1172#CASE-2

    def test_no_baseline_at_the_ref(self):  # verifies: REQ-MEMBERDRIFT-1172#CASE-3
        r = _run(self.d, "gate", "--since", "empty")
        self.assertEqual(0, r.returncode, r.stdout)
        self.assertIn("No member baseline at empty", r.stdout)


class KeptCode(_Repo):
    # tested-by: REQ-MEMBERDRIFT-880 @unit  # tested-by: REQ-DRIFT-1227 @unit
    # tested-by: REQ-DRIFT-988 @unit
    """`sync` keeps the baseline of changed code until it is accepted (ADR-0130)."""

    def setUp(self):
        super().setUp()
        for rid, func in (("PAY-A-001", "refund"), ("PAY-B-001", "charge")):
            self.spec(rid, "confirmed", func)
        self.code(1)
        self.assertEqual(0, self.sync().returncode)

    def code(self, n, m=None):
        self.put("pay.py", IMPL + "PAY-A-001\ndef refund():\n    return {}\n\n\n".format(n)
                 + IMPL + "PAY-B-001\ndef charge():\n    return {}\n".format(m or n))

    def sync(self, *flags):
        return _run(self.d, "sync", *flags)

    def drifted(self):
        """(exit code, ids RM019 names) of `gate --strict`."""
        r = _run(self.d, "gate", "--strict")
        return r.returncode, [line.split()[2].rstrip(":") for line in r.stdout.splitlines()
                              if " RM019 " in line]

    def files(self):
        out = {}
        for base, _dirs, names in os.walk(os.path.join(self.d, "requirements")):
            for name in names:
                with open(os.path.join(base, name), "rb") as f:
                    out[name] = f.read()
        return out

    def log(self):
        return R.load_driftlog(os.path.join(self.d, "requirements"))

    def test_sync_keeps_it(self):  # verifies: REQ-MEMBERDRIFT-880#CASE-5
        self.code(2, 1)
        for _ in range(2):
            r = self.sync()
            self.assertEqual(0, r.returncode, r.stdout)
            self.assertIn("baseline kept: PAY-A-001 (pay.py#refund)", r.stdout)
            self.assertNotIn("PAY-B-001 (", r.stdout)
        self.assertEqual((1, ["PAY-A-001"]), self.drifted())

    def test_sync_passes_where_drift_is_an_error(self):
        self.put("requirements/_config.json", '{"DRIFT_SEVERITY": "error"}')
        self.code(2, 1)
        self.assertEqual(0, self.sync().returncode)
        self.assertEqual(1, _run(self.d, "gate").returncode)

    def test_accepting_clears_it(self):  # verifies: REQ-MEMBERDRIFT-880#CASE-6
        self.code(2)
        self.sync()
        r = self.sync("--accept-drift", "read again")
        self.assertIn("accepted changed code: PAY-A-001 (pay.py#refund)", r.stdout)
        self.assertEqual((0, []), self.drifted())

    def test_code_put_back_is_not_drift(self):  # verifies: REQ-MEMBERDRIFT-880#CASE-7
        self.code(2)
        self.sync()
        self.code(1)
        self.assertEqual((0, []), self.drifted())

    def test_an_exempt_requirement_keeps_nothing(self):
        path = os.path.join(self.d, "requirements", "PAY-A-001.md")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        self.put("requirements/PAY-A-001.md",
                 text.replace("owner: me\n", "owner: me\ngate_exempt: [RM019]\n"))
        self.code(2, 1)
        self.assertNotIn("baseline kept", self.sync().stdout)

    def test_the_reason_joins_the_contracts_own(self):  # verifies: REQ-DRIFT-988#CASE-6
        self.spec("PAY-A-001", "confirmed", "refund_all")
        self.sync("--accept-drift", "renamed")
        contract = self.log()["PAY-A-001"]
        self.code(2, 1)
        self.sync("--accept-drift", "same limit, clearer name")
        entry = self.log()["PAY-A-001"]
        self.assertEqual("renamed", entry["reason"])
        self.assertEqual(contract["hash"], entry["hash"])
        self.assertEqual(["pay.py#refund"], list(entry["code"]))
        got = entry["code"]["pay.py#refund"]
        self.assertEqual("same limit, clearer name", got["reason"])
        lock = R.load_memberlock(os.path.join(self.d, "requirements"))
        self.assertEqual(lock["PAY-A-001"]["pay.py#refund"], got["hash"])

    def test_only_the_named_code_is_accepted(self):  # verifies: REQ-DRIFT-1227#CASE-1
        self.code(2)
        r = self.sync("--accept-drift", "read", "--only", "PAY-A-001")
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertEqual((1, ["PAY-B-001"]), self.drifted())
        self.assertNotIn("PAY-B-001", self.log())
        self.sync("--accept-drift", "read", "--only", "PAY-A-001, PAY-B-001")
        self.assertEqual((0, []), self.drifted())

    def test_only_the_named_contract_is_accepted(self):  # verifies: REQ-DRIFT-1227#CASE-2
        self.spec("PAY-A-001", "confirmed", "refund_all")
        self.spec("PAY-B-001", "confirmed", "charge_all")
        self.sync("--accept-drift", "read", "--only", "PAY-A-001")
        reqs = R.load_requirements(os.path.join(self.d, "requirements"))
        self.assertEqual(["confirmed", "draft"],
                         [reqs[r]["meta"]["status"] for r in ("PAY-A-001", "PAY-B-001")])

    def test_a_wrong_call_writes_nothing(self):  # verifies: REQ-DRIFT-1227#CASE-3
        self.code(2)
        before = self.files()
        for flags, why in ((("--only", "PAY-A-001"), "--only needs --accept-drift"),
                           (("--accept-drift", "read", "--only", "NOPE-X-001"),
                            "no requirement with id NOPE-X-001"),
                           (("--accept-drift", "read", "--only", ","),
                            "--only needs a requirement id")):
            r = self.sync(*flags)
            self.assertEqual(2, r.returncode)
            self.assertIn(why, r.stderr)
        self.assertEqual(before, self.files())


class ProofGaps(_Repo):  # tested-by: REQ-RULES-1228 @unit
    """RM039: a confirmed requirement loses its proof after the first `sync` (ADR-0131)."""
    TESTED, CASE = "# " + "tested-" + "by: ", "# " + "verif" + "ies: "
    GOOD = "    assert refund(5, 6) is None\n"

    def setUp(self):
        super().setUp()
        self.spec("PAY-A-001", "confirmed")
        self.put("pay.py", IMPL + "PAY-A-001\ndef refund(c, a):\n    return None\n")

    def proof(self, body=GOOD, above="", more=""):
        self.put("test_pay.py", "import pytest\nfrom pay import refund\n\n\n" + self.TESTED
                 + "PAY-A-001\n" + self.CASE + "PAY-A-001#CASE-1\n" + above
                 + "def test_refund():\n" + body + more)

    def sync(self):
        r = _run(self.d, "sync")
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        return r.stdout

    def found(self, *flags):
        r = _run(self.d, "gate", *(flags or ("--strict",)))
        return r.returncode, [line for line in r.stdout.splitlines() if " RM039 " in line]

    def test_a_test_that_goes_missing(self):  # verifies: REQ-RULES-1228#CASE-1
        self.proof()
        self.sync()
        self.assertEqual((0, []), self.found())
        os.remove(os.path.join(self.d, "test_pay.py"))
        self.sync()
        self.sync()
        rc, lines = self.found()
        self.assertEqual(1, rc)
        self.assertIn("1 confirmed requirement(s) have no test: PAY-A-001", lines[0])
        self.assertEqual(0, self.found("--no-map-check")[0])   # a warning without --strict
        self.proof()
        self.sync()
        self.assertEqual((0, []), self.found())

    def test_an_old_gap_is_silent_until_it_closes(self):  # verifies: REQ-RULES-1228#CASE-2
        self.sync()
        self.sync()
        self.assertEqual((0, []), self.found())
        self.proof()                                       # verifies: REQ-RULES-1228#CASE-3
        self.sync()
        os.remove(os.path.join(self.d, "test_pay.py"))
        self.assertIn("PAY-A-001", self.found()[1][0])

    def test_a_test_that_stops_checking(self):  # verifies: REQ-RULES-1228#CASE-4
        self.proof()
        self.sync()
        for kind, body, above in (("no assertion", "    refund(5, 6)\n", ""),
                                  ("constant assertion", "    assert True\n", ""),
                                  ("skipped", self.GOOD, "@pytest.mark.skip\n")):
            self.proof(body, above)
            self.sync()
            rc, lines = self.found()
            line = 8 if above else 7
            self.assertEqual((1, ["ERROR RM039 PAY-A-001: no test of CASE-1 can fail: "
                                  "test_pay.py:{} test_refund ({})".format(line, kind)]),
                             (rc, lines))

    def test_another_test_that_can_fail_is_enough(self):  # verifies: REQ-RULES-1228#CASE-5
        self.proof()
        self.sync()
        other = "\n\n" + self.CASE + "PAY-A-001#CASE-1\ndef test_other():\n"
        self.proof("    pass\n", more=other + self.GOOD)
        self.assertEqual((0, []), self.found())
        self.proof("    pass\n", more=other + "    pass\n")
        self.assertEqual(1, len(self.found()[1]))

    def test_many_are_one_line(self):  # verifies: REQ-RULES-1228#CASE-6
        self.proof()
        self.sync()
        for n in range(1, 8):
            self.spec("PAY-N-00{}".format(n), "confirmed")
            self.put("n{}.py".format(n), IMPL + "PAY-N-00{}\nX = 1\n".format(n))
        _rc, lines = self.found()
        self.assertEqual(1, len(lines))
        self.assertIn("7 confirmed", lines[0])
        self.assertEqual(5, lines[0].count("PAY-N-"))

    def test_an_exemption_and_a_record_it_cannot_read(self):  # verifies: REQ-RULES-1228#CASE-7
        self.proof()
        self.sync()
        self.put("requirements/PAY-B-001.md", SPEC.format("PAY-B-001", "confirmed", "x").replace(
            "owner: me\n", "owner: me\ntest_exempt: read by a person\n"))
        self.put("b.py", IMPL + "PAY-B-001\nX = 1\n")
        self.sync()
        self.assertEqual([], self.found()[1])
        self.put("requirements/_prooflock.json", "<<<<<<< ours\n")
        self.sync()
        self.assertIn("_prooflock.json is not readable JSON", self.found()[1][0])
        with open(os.path.join(self.d, "requirements", "_prooflock.json"), encoding="utf-8") as f:
            self.assertEqual("<<<<<<< ours\n", f.read())


class SharedCode(_Repo):  # tested-by: REQ-MEMBERDRIFT-1172 @unit
    """`opened` and `closed` have two owners each, `ready` has one."""
    TAGS = IMPL + "PAY-A-001\n" + IMPL + "PAY-B-001\n"

    def setUp(self):
        super().setUp()
        self.git("init", "-q", "-b", "main")
        for rid in ("PAY-A-001", "PAY-B-001", "PAY-C-001"):
            self.spec(rid, "confirmed", "opened")
        self.code()
        self.assertEqual(0, _run(self.d, "sync").returncode)
        self.commit()
        self.git("checkout", "-qb", "work")

    def code(self, op=">=", name="opened", tags=TAGS):
        self.put("delay.py", tags + "def " + name + "(ms):\n    return ms " + op + " 100\n\n\n"
                 + self.TAGS + "def closed(ms):\n    return ms < 5\n\n\n"
                 + IMPL + "PAY-C-001\ndef ready():\n    return 1\n")

    def review(self, *flags):
        r = _run(self.d, "gate", "--no-map-check", "--since", "main", *flags)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        return r.stdout

    def test_one_row_with_every_id_after_a_sync(self):  # verifies: REQ-MEMBERDRIFT-1172#CASE-4
        self.code(">")
        self.assertIn("  delay.py#opened  PAY-A-001, PAY-B-001\n", self.review())   # uncommitted
        _run(self.d, "sync")
        self.commit()
        out = self.review("--strict")
        self.assertNotIn("Read again", out)
        self.assertIn("REVIEW: 1 place(s)", out)
        self.assertEqual(1, out.count("delay.py#opened"))
        self.assertNotIn("delay.py#closed", out)  # verifies: REQ-MEMBERDRIFT-1172#CASE-5

    def test_only_a_comment_above_changed(self):
        self.code(tags="# why\n" + self.TAGS)
        self.assertNotIn("REVIEW", self.review())

    def test_a_renamed_function(self):  # verifies: REQ-MEMBERDRIFT-1172#CASE-6
        self.code(name="is_open")
        self.assertIn("  delay.py#opened  PAY-A-001, PAY-B-001  (removed, renamed or no longer "
                      "tagged)\n", self.review())

    def test_the_last_tag_and_the_file_removed(self):
        self.code(tags="")
        self.assertIn("  delay.py#opened  PAY-A-001, PAY-B-001  (removed", self.review("--no-lint"))
        self.put("other.py", self.TAGS + IMPL + "PAY-C-001\ndef kept():\n    return 1\n")
        os.remove(os.path.join(self.d, "delay.py"))
        out = self.review("--no-lint")
        self.assertIn("REVIEW: 2 place(s)", out)
        self.assertNotIn("other.py", out.split("REVIEW")[1])

    def test_one_owner_left_still_names_both(self):
        self.code(">", tags=IMPL + "PAY-A-001\n")
        self.assertIn("  delay.py#opened  PAY-A-001, PAY-B-001\n", self.review())

    def test_a_shared_file_comes_last_and_says_so(self):
        self.git("checkout", "-q", "main")
        self.put("a.js", self.TAGS.replace("#", "//") + "let x = 1\n")
        self.commit()
        self.git("checkout", "-qB", "work")
        self.put("a.js", self.TAGS.replace("#", "//") + "let x = 2\n")
        self.code(">")
        self.assertIn("  delay.py#opened  PAY-A-001, PAY-B-001\n"
                      "  a.js (whole file)  PAY-A-001, PAY-B-001\n", self.review())

    def test_no_baseline_is_needed(self):
        self.git("checkout", "-q", "main")
        self.git("rm", "-q", "requirements/_memberlock.json")
        self.commit()
        self.git("checkout", "-qB", "work")
        self.code(">")
        out = self.review()
        self.assertIn("No member baseline at main", out)
        self.assertIn("  delay.py#opened  PAY-A-001, PAY-B-001\n", out)

    def test_an_earlier_version_git_cannot_read(self):  # verifies: REQ-MEMBERDRIFT-1172#CASE-7
        self.code(">")
        ws = R.Workspace.load(os.path.join(self.d, "requirements"), self.d)
        out = io.StringIO()
        with mock.patch.object(R.since, "_blob_bytes", return_value={}), redirect_stdout(out):
            R.since._print_shared(ws, "main")
        self.assertIn("  delay.py#opened  PAY-A-001, PAY-B-001  (git cannot read the earlier "
                      "version)\n", out.getvalue())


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
