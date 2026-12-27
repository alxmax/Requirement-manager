"""Regression tests for scripts/check_retired_verbs.py — the stale-instruction gate.

Stdlib unittest, run from the repo root:
    python -X utf8 scripts/test_check_retired_verbs.py

Every case here is a defect the guard shipped with and that a 2026-09-08 audit
found by measurement, not by review: the
guard matched verbs but not flags, required a delimiter it did not always get,
read the flags of whatever command happened to follow on the same line, and knew
only English for "this verb is gone".
"""
# tested-by: REQ-SELFGATE-1011 @unit  # tested-by: ARCH-SELFGATE-039 @unit
import io
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_retired_verbs as C

LIVE = {"gate", "ask", "sync", "init", "new", "clarify"}
FLAGS = {"--code", "--root", "--risk", "--i18n", "--attach", "--strict", "--search", "--top"}


def scan(line, live=None, flags=None):
    """The guard's verdict on one line, as a sorted list of (kind, name)."""
    return sorted(C.scan_line(line, live or LIVE, FLAGS if flags is None else flags))


class LiveSurface(unittest.TestCase):
    """`live_flags` reads the parser, which is what actually accepts a flag."""

    def test_reads_the_parser_including_a_digit_and_a_global(self):  # verifies: REQ-SELFGATE-1011#CASE-1
        flags = C.live_flags()
        # A flag may carry digits; a name-shaped class that forgets them
        # silently reports a live flag as retired.
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "plugin-full", "scripts"))
            with open(os.path.join(d, "plugin-full", "scripts", "reqmap.py"), "w",
                      encoding="utf-8") as f:
                f.write('ap.add_argument("--l10n")\n')
            self.assertEqual({"--l10n"}, C.live_flags(d))
        # COMMANDS omits the shared workspace flags on purpose, so a check built
        # on the registry alone would accuse four flags that work.
        for shared in ("--code", "--root", "--reqs", "--cache"):
            self.assertIn(shared, flags)

    def test_unreadable_engine_fails_open(self):  # verifies: REQ-SELFGATE-1011#CASE-6
        """No engine to read means no flag verdict — never a blanket accusation."""
        self.assertEqual(C.live_flags(root=os.devnull), set())
        self.assertEqual(scan("`reqmap.py gate --nope`", flags=set()), [])


class ScannedFiles(unittest.TestCase):
    def test_app_and_docs_pages_are_read(self):  # verifies: REQ-SELFGATE-1011#CASE-2
        rels = {rel.replace(os.sep, "/") for rel, _path in C.candidate_files()}
        self.assertIn("app/README.md", rels)
        self.assertIn("docs/integrations.md", rels)
        self.assertFalse([r for r in rels if r.startswith("docs/adr/")])


class RetiredVerbs(unittest.TestCase):
    def test_bare_undelimited_invocation_is_caught(self):  # verifies: REQ-SELFGATE-1011#CASE-2
        """The line that slipped through: .githooks/pre-commit wrote its own repair
        hint as `(fix: reqmap.py map ...)`, with no backtick, quote or `python `
        in front of it, inside a file the guard already scanned."""
        line = "#   3. map staleness (fix: reqmap.py map --root plugin-full --code .)"
        self.assertEqual(scan(line), [("verb", "map")])

    def test_a_live_verb_is_not_a_finding(self):  # verifies: REQ-SELFGATE-1011#CASE-3
        self.assertEqual(scan("run `python scripts/reqmap.py gate --code ..`"), [])

    def test_a_word_that_is_not_a_retired_verb_is_ignored(self):  # verifies: REQ-SELFGATE-1011#CASE-3
        """Matching any word after `reqmap` would make every mention a finding."""
        self.assertEqual(scan("reqmap.py links code to requirements"), [])

    def test_a_flag_in_prose_is_not_a_call(self):  # verifies: REQ-SELFGATE-1011#CASE-3
        """No backtick, quote or `python` before the call: a mention, not an instruction."""
        self.assertEqual(scan("the old reqmap.py gate --nope flag was dropped"), [])


class RetiredFlags(unittest.TestCase):
    def test_a_flag_the_parser_does_not_accept_is_caught(self):  # verifies: REQ-SELFGATE-1011#CASE-2
        """The half that did not exist: `gate --show` reads as the LIVE verb `gate`,
        so a cull of mode flags passed the verb-only guard green."""
        self.assertEqual(scan("`python scripts/reqmap.py gate --show ARCH-X-001`"),
                         [("flag", "--show")])

    def test_flags_of_a_second_command_on_the_line_are_not_attributed(self):  # verifies: REQ-SELFGATE-1011#CASE-5
        """`npm test --workspace=apps/web` after a reqmap call is not reqmap's flag."""
        line = "- `python scripts/reqmap.py gate` trebuie sa treaca. `npm test --workspace=x` la fel."
        self.assertEqual(scan(line), [])

    def test_flags_after_a_shell_separator_are_not_attributed(self):  # verifies: REQ-SELFGATE-1011#CASE-5
        line = "`reqmap.py gate --code .. && ruff check --select E9,F reqmap.py`"
        self.assertEqual(scan(line), [])


    def test_flags_after_a_pipe_or_a_single_quote_are_not_attributed(self):
        # verifies: REQ-SELFGATE-1011#CASE-5
        self.assertEqual(scan("`python scripts/reqmap.py gate | grep --color RM018`"), [])
        self.assertEqual(scan("python -c 'reqmap.py gate' then npm test --workspace=x"), [])
        self.assertEqual(scan("`python reqmap.py gate --nope | grep --color x`"),
                         [("flag", "--nope")])


class RemovalNotes(unittest.TestCase):
    """A line saying a name is GONE is the opposite of an instruction to type it."""

    def test_english(self):  # verifies: REQ-SELFGATE-1011#CASE-4
        self.assertEqual(scan("`reqmap.py map` no longer exists — use `sync`"), [])

    def test_romanian(self):  # verifies: REQ-SELFGATE-1011#CASE-4
        """The only consumer repo writes its docs in Romanian, so its removal note
        read as the very instruction it retracts."""
        self.assertEqual(scan("comanda `reqmap.py map` nu mai exista, e in `sync`"), [])


class ThisRepo(unittest.TestCase):
    def test_no_instruction_in_this_repo_names_a_retired_name(self):  # verifies: REQ-SELFGATE-1011#CASE-2
        buf = io.StringIO()
        argv, sys.stdout = sys.argv, buf
        try:
            rc = C.main([])
        finally:
            sys.stdout, sys.argv = sys.__stdout__, argv
        self.assertEqual(rc, 0, buf.getvalue())

    def test_a_missing_extra_root_is_an_error_not_a_pass(self):  # verifies: REQ-SELFGATE-1011#CASE-6
        buf = io.StringIO()
        stderr, sys.stderr = sys.stderr, buf
        try:
            self.assertEqual(C.main([os.path.join(os.sep, "no", "such", "root")]), 2)
        finally:
            sys.stderr = stderr

    def test_an_extra_root_is_read_against_this_engine(self):
        # verifies: REQ-SELFGATE-1011#CASE-2  # verifies: REQ-SELFGATE-1011#CASE-7
        line = "run `python scripts/reqmap.py map` then `python scripts/reqmap.py gate --nope`"
        with tempfile.TemporaryDirectory() as d:
            consumer = os.path.join(d, "consumer")
            os.makedirs(os.path.join(consumer, "scripts"))
            with io.open(os.path.join(consumer, "CLAUDE.md"), "w", encoding="utf-8") as f:
                f.write("# notes\n" + line + "\n")
            # A vendored engine that still has both names; THIS engine decides.
            with io.open(os.path.join(consumer, "scripts", "reqmap.py"), "w",
                         encoding="utf-8") as f:
                f.write('COMMANDS = {\n    "map": {},\n}\n'
                        'p.add_argument("--nope")\n# `python scripts/reqmap.py map`\n')
            buf = io.StringIO()
            stdout, sys.stdout = sys.stdout, buf
            try:
                rc = C.main([consumer])
            finally:
                sys.stdout = stdout
        out = buf.getvalue()
        self.assertEqual(rc, 1, out)
        self.assertIn("consumer/CLAUDE.md:2  verb `map`  " + line, out)
        self.assertIn("consumer/CLAUDE.md:2  flag `--nope`  " + line, out)
        self.assertNotIn("consumer/scripts/reqmap.py", out)



class MovedFlags(unittest.TestCase):
    """ADR-0044: a flag that still parses but belongs to another verb now. The flat
    parser accepts `gate --search`, so only a verb-scoped table can call it stale."""

    def test_a_moved_flag_under_its_old_verb_is_caught(self):  # verifies: REQ-SELFGATE-1011#CASE-2
        self.assertEqual(scan("`python scripts/reqmap.py gate --search x --top 3`"),
                         [("moved", "gate --search -> ask"), ("moved", "gate --top -> ask")])

    def test_the_same_flag_under_its_new_verb_is_not(self):  # verifies: REQ-SELFGATE-1011#CASE-2
        self.assertEqual(scan("`python scripts/reqmap.py ask --search x --top 3`"), [])
        self.assertEqual(scan("`python scripts/reqmap.py gate --risk --strict`"), [])


if __name__ == "__main__":
    unittest.main()
