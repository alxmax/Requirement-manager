"""What the CLI says when it refuses a call, or had nothing to check.

Part of the `test_reqmap` suite — run it through the aggregator
(`python scripts/test_reqmap.py`), or on its own with
`python -m unittest test_reqmap_refusals`.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reqmap as R

ENGINE = os.path.join(os.path.dirname(os.path.abspath(R.__file__)), "reqmap.py")


def _run(cwd, *args):
    return subprocess.run(
        [sys.executable, "-X", "utf8", ENGINE, *args], cwd=cwd,
        capture_output=True, text=True, encoding="utf-8", timeout=120,
        env=dict(os.environ, CLAUDE_PROJECT_DIR=""))


class Refusals(unittest.TestCase):  # tested-by: REQ-CMDREGISTRY-1169 @unit
    def test_a_typo_gets_three_lines_and_the_nearest_name(self):  # verifies: REQ-CMDREGISTRY-1169#CASE-1
        with tempfile.TemporaryDirectory() as d:
            for args, near in ((("snyc",), "`reqmap.py sync`"),
                               (("gate", "--shwo", "X"), "`reqmap.py gate --show`"),
                               (("zzzzzz",), "`reqmap.py --help`")):
                r = _run(d, *args)
                self.assertEqual(r.returncode, 2, args)
                self.assertLessEqual(len(r.stderr.strip().splitlines()), 3, r.stderr)
                self.assertIn(near, r.stderr)

    def test_an_empty_check_is_not_a_pass(self):  # verifies: REQ-CMDREGISTRY-1169#CASE-2
        with tempfile.TemporaryDirectory() as d:
            for args in (("gate",), ("gate", "--full"), ("gate", "--reqs", "typo")):
                r = _run(d, *args)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn("nothing checked", r.stdout)
                self.assertNotIn("PASS", r.stdout)

    def test_a_corpus_elsewhere_is_named(self):  # verifies: REQ-CMDREGISTRY-1169#CASE-4
        with tempfile.TemporaryDirectory() as d:
            for i in range(10):
                with open(os.path.join(d, "m%d.py" % i), "w", encoding="utf-8") as f:
                    f.write("# implements: AREA-X-%03d\n" % i)
            r = _run(d, "gate")
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("Check the path", r.stdout.splitlines()[-1])
            os.makedirs(os.path.join(d, "pkg", "requirements"))
            for i in range(10):
                rid = "AREA-X-%03d" % i
                with open(os.path.join(d, "pkg", "requirements", rid + ".md"), "w",
                          encoding="utf-8") as f:
                    f.write("---\nid: " + rid + "\nstatus: draft\nlayer: feature\n---\n\n# X\n")
            r = _run(d, "gate")
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertEqual(r.stdout.count("RM001 dangling"), 3, r.stdout)
            self.assertIn("ERROR RM001 … and 7 more like these", r.stdout)
            last = r.stdout.splitlines()[-1]
            self.assertIn("no requirements at", last)
            self.assertIn("`gate --root pkg --code .`", last)
            r = _run(d, "gate", "--root", "pkg", "--code", ".")
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("gate: PASS", r.stdout)
            r = _run(d, "gate", "--json")
            found = json.loads(r.stdout)["findings"]
            self.assertEqual(sum(f["rule"] == "RM001" for f in found), 10)

    def _misplaced(self, d):
        """A tag at the root, its requirement under pkg/."""
        os.makedirs(os.path.join(d, "pkg", "requirements"))
        with open(os.path.join(d, "m.py"), "w", encoding="utf-8") as f:
            f.write("# implements: AREA-X-001\n")
        with open(os.path.join(d, "pkg", "requirements", "AREA-X-001.md"), "w",
                  encoding="utf-8") as f:
            f.write("---\nid: AREA-X-001\nstatus: draft\nlayer: feature\n---\n\n# X\n")

    def test_the_wrong_folder_gets_no_other_verdict(self):
        # verifies: REQ-CMDREGISTRY-1169#CASE-5
        with tempfile.TemporaryDirectory() as d:
            self._misplaced(d)
            os.makedirs(os.path.join(d, "docs"))
            with open(os.path.join(d, "docs", "architecture.html"), "w",
                      encoding="utf-8") as f:
                f.write("<body><!--##REQMAP:STATS##-->0<!--##/REQMAP:STATS##--></body>")
            r = _run(d, "gate", "--full")
            self.assertEqual(r.returncode, 1, r.stdout)
            for wrong in ("All clean", "map is", "committed map", "readability:"):
                self.assertNotIn(wrong, r.stdout)

    def test_sync_in_the_wrong_folder_writes_nothing(self):
        # verifies: REQ-CMDREGISTRY-1169#CASE-6
        with tempfile.TemporaryDirectory() as d:
            self._misplaced(d)
            before = sorted(os.listdir(d))
            r = _run(d, "sync")
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("`sync --root pkg --code .`", r.stderr)
            self.assertEqual(sorted(os.listdir(d)), before)
            r = _run(d, "sync", "--root", "pkg", "--code", ".")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_an_unreadable_corpus_is_not_called_dangling(self):
        # tested-by: REQ-CMDREGISTRY-1169 @integration
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "requirements"))
            with open(os.path.join(d, "requirements", "a.md"), "wb") as f:
                f.write(b"---\nid: A-X-001\n---\ncaf\xe9\n")
            r = _run(d, "gate")
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertNotIn("every tag dangles", r.stdout)
            self.assertIn("could be read", r.stdout.splitlines()[-1])
            before = sorted(os.listdir(os.path.join(d, "requirements")))
            _run(d, "--cache")          # the overview writes no file
            self.assertEqual(before, sorted(os.listdir(os.path.join(d, "requirements"))))

    def test_the_bug_register_stands_apart(self):  # verifies: REQ-CMDREGISTRY-1169#CASE-3
        rows = {line.split("`")[1]: line for line in
                R._generate_command_table().splitlines()[2:]}
        for verb in ("sync", "ask"):
            text = R.usage.verb_help(verb, True)
            own, bugs = text.split("Bug register (does NOT sync):")
            row_own, row_bugs = rows[verb].split("bug register (does NOT sync):")
            flags = [p["flag"] for p in R.COMMANDS[verb]["params"]]
            self.assertEqual(set(R.BUG_FLAGS[verb]) - set(flags), set())
            for flag in flags:
                apart = flag in R.BUG_FLAGS[verb]
                self.assertEqual("\n  " + flag in bugs, apart, flag)
                self.assertEqual("\n  " + flag + " " in own + " "
                                 or "\n  " + flag + "\n" in own, not apart, flag)
                self.assertEqual("`" + flag + "`" in row_bugs, apart, flag)
                self.assertEqual("`" + flag + "`" in row_own, not apart, flag)

    def test_the_demotion_advice_is_true(self):  # tested-by: REQ-PROMOTE-974 @unit
        """The old text said to re-run with --accept-drift, which did nothing
        once the lock had advanced."""
        line = R.demotion_summary(["AREA-E-001"])
        self.assertIn("by hand", line)
        self.assertNotIn("re-run", line)


if __name__ == "__main__":
    unittest.main(verbosity=2)
