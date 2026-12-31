# tested-by: ARCH-OPENPAGE-083
"""`sync --open`: who may ask the served page's engine, and what it writes."""
import contextlib
import http.client
import importlib.util
import io
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

from reqmap_engine import answers, openpage
from reqmap_engine.evidence import text_hash
from reqmap_engine.parse import load_requirements
from reqmap_engine.text import _verify_bullets

RID = "REQ-X-001"
TEXT = ("---\nid: REQ-X-001\nstatus: draft\nlayer: feature\nowner: t\n---\n\n# Thing\n\n"
        "## Description\n> Why.\n\nEvery bullet below is binding.\n- `pay` charges once.\n")


class _Repo(unittest.TestCase):
    def setUp(self):
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        self.dir = os.path.join(held.name, "requirements")
        os.mkdir(self.dir)
        self.path = os.path.join(self.dir, RID + ".md")
        self.write(TEXT.replace("\n", "\r\n"))
        self.shown = text_hash(load_requirements(self.dir)[RID]["body"])

    def write(self, text):
        with open(self.path, "wb") as f:
            f.write(text.encode("utf-8"))

    def read(self):
        with open(self.path, "rb") as f:
            return f.read().decode("utf-8")


class MovesTheStatus(_Repo):  # tested-by: REQ-OPENPAGE-1192 @unit
    def test_there_and_back(self):
        # verifies: REQ-OPENPAGE-1192#CASE-1
        before = self.read()
        self.assertEqual(openpage.move_status(
            self.dir, RID, self.shown, "draft", "confirmed"), "")
        self.assertEqual(self.read(), before.replace("status: draft", "status: confirmed"))
        self.assertEqual(openpage.move_status(
            self.dir, RID, self.shown, "confirmed", "draft"), "")
        self.assertEqual(self.read(), before)

    def test_blank_lines_above_a_module_file_stay(self):
        self.write("\n\n" + TEXT + "\n" + TEXT.replace(RID, "REQ-X-002"))
        before = self.read()
        for rid in (RID, "REQ-X-002"):
            self.assertEqual(openpage.move_status(
                self.dir, rid, self.shown, "draft", "confirmed"), "")
        self.assertEqual(self.read(), before.replace("status: draft", "status: confirmed"))

    def test_a_text_that_moved_on_is_left_alone(self):
        # verifies: REQ-OPENPAGE-1192#CASE-2
        self.write(TEXT.replace("once", "twice"))
        why = openpage.move_status(self.dir, RID, self.shown, "draft", "confirmed")
        self.assertIn("text changed", why)
        self.assertEqual(self.read(), TEXT.replace("once", "twice"))

    def test_other_statuses_and_unknown_ids_are_refused(self):
        # verifies: REQ-OPENPAGE-1192#CASE-3
        before = self.read()
        self.assertTrue(openpage.move_status(self.dir, RID, self.shown, "draft", "deprecated"))
        self.assertTrue(openpage.move_status(self.dir, "REQ-NO-1", "x", "draft", "confirmed"))
        self.assertTrue(openpage.move_status(self.dir, RID, self.shown, "confirmed", "draft") == "")
        self.assertEqual(self.read(), before)


ASKED = ("\n## Verify intent\n\n- **Who pays?**\n  a) the buyer\n  b) the shop\n\n"
         "- Is 30 right,\n  or 50?\n- Old one?\n  *Answer (2026-01-02):* yes\n\n## Notes\n- n\n")


class Answers(_Repo):  # tested-by: REQ-OPENPAGE-1194 @unit
    def setUp(self):
        super().setUp()
        other = TEXT.replace("REQ-X-001", "REQ-X-002") + ASKED
        self.write((TEXT + "\n" + other).replace("\n", "\r\n"))

    def second(self):
        return load_requirements(self.dir)["REQ-X-002"]

    def test_where_each_question_stands(self):
        # tested-by: REQ-EVIDENCE-1195  # verifies: REQ-EVIDENCE-1195#CASE-1
        rows = answers.ask_rows(self.second()["body"])
        self.assertEqual([r["lines"] for r in rows], [
            ["- **Who pays?**", "  a) the buyer", "  b) the shop"],
            ["- Is 30 right,", "  or 50?"]])
        self.assertEqual([r["q"] for r in rows], _verify_bullets(self.second()["body"]))
        self.assertEqual(answers.ask_rows(TEXT), [])

    def test_a_question_says_where_its_recommendation_comes_from(self):
        # verifies: REQ-EVIDENCE-1195#CASE-2
        ask = ("\n## Verify intent\n\n- **Who pays?**\n  a) the buyer *(recommended)*\n"
               "  b) the shop\n  *{}:* the desk rules\n")
        source = lambda label: answers.ask_rows(ask.format(label))[0]["source"]
        self.assertEqual(source("Recommendation source"), "the desk rules")
        self.assertEqual(source("Sursa"), "")
        with mock.patch.object(answers.cfg, "LINT_QUESTION_SOURCE_LABELS", ["Sursa"]):
            self.assertEqual(source("Sursa"), "the desk rules")

    def test_written_and_taken_back(self):
        # verifies: REQ-OPENPAGE-1194#CASE-1
        before = self.read()
        lines = answers.ask_rows(self.second()["body"])[0]["lines"]
        line, why = answers.write_answer(self.second(), lines, "b) the shop\n<!-- x --> now")
        self.assertEqual(why, "")
        self.assertRegex(line, r"^  \*Answer \(\d{4}-\d\d-\d\d\):\* b\) the shop x now <!-- reqm")
        self.assertEqual(self.read(), before.replace(
            "  b) the shop\r\n", "  b) the shop\r\n" + line + "\r\n"))
        self.assertEqual(_verify_bullets(self.second()["body"]), ["Is 30 right, or 50?"])
        self.assertIn("already", answers.write_answer(self.second(), lines, "again")[1])
        self.assertEqual(answers.write_answer(self.second(), lines, line=line), (line, ""))
        self.assertEqual(self.read(), before)

    def test_the_file_survives_an_answer_no_file_can_hold(self):
        before = self.read()
        with self.assertRaises(ValueError):
            answers.write_answer(self.second(), ["- Is 30 right,", "  or 50?"], "a \ud83d b")
        self.assertEqual(self.read(), before)

    def test_taken_back_from_the_end_of_a_file_with_no_line_break(self):
        self.write((TEXT + "\n## Verify intent\n\n- Who pays?").replace("\n", "\r\n"))
        before = self.read()
        held = load_requirements(self.dir)[RID]
        line = answers.write_answer(held, ["- Who pays?"], "b")[0]
        self.assertNotEqual(self.read(), before)
        self.assertEqual(answers.write_answer(held, ["- Who pays?"], line=line)[1], "")
        self.assertEqual(self.read(), before)

    def test_an_option_in_a_list_is_not_the_question(self):  # tested-by: REQ-ANSWERS-1196
        self.write(TEXT + "\n## Verify intent\n\n- Old?\n- Who pays?\n  - a) buyer\n  - b) shop\n"
                   "  *Answer (2026-01-02):* b) " + answers.APPLY + "\n")
        self.assertEqual([row[2] for row in answers.waiting_answers(
            load_requirements(self.dir))], ["Who pays?"])

    def test_a_question_that_changed_gets_no_answer(self):
        # verifies: REQ-OPENPAGE-1194#CASE-2
        lines = answers.ask_rows(self.second()["body"])[0]["lines"]
        self.write(self.read().replace("Who pays", "Who paid"))
        before = self.read()
        self.assertIn("question", answers.write_answer(self.second(), lines, "b")[1])
        self.assertIn("empty", answers.write_answer(
            self.second(), ["- Is 30 right,", "  or 50?"], " <!-- --> ")[1])
        self.assertTrue(answers.write_answer(self.second(), [], "b")[1])
        self.assertTrue(answers.write_answer(
            self.second(), ["- Old one?"], line="  *Answer (2026-01-02):* yes")[1])
        self.assertEqual(self.read(), before)

    def test_a_repository_on_another_drive(self):  # tested-by: REQ-ANSWERS-1196
        from reqmap_engine import evidence
        reqs = load_requirements(self.dir)
        with mock.patch("os.path.relpath", side_effect=ValueError("path is on mount 'C:'")):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                answers.print_waiting(reqs)
            rows = evidence.evidence_block(self.dir, reqs, {}, {})
        self.assertIn("requirements/" + RID + ".md", out.getvalue())
        self.assertTrue(rows[RID]["file"].endswith("requirements/" + RID + ".md"))

    def test_only_an_answer_that_waits_is_listed(self):
        # tested-by: REQ-ANSWERS-1196  # verifies: REQ-ANSWERS-1196#CASE-1
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            answers.print_waiting(load_requirements(self.dir))
        self.assertNotIn("answers", out.getvalue())
        answers.write_answer(self.second(), ["- Is 30 right,", "  or 50?"], "50")
        self.assertEqual([(rid, q, a) for rid, _p, q, a in answers.waiting_answers(
            load_requirements(self.dir))], [("REQ-X-002", "Is 30 right,", "50")])
        with contextlib.redirect_stdout(out):
            answers.print_waiting(load_requirements(self.dir))
        self.assertIn("> 50", out.getvalue())


OLD = ("\n## Verify intent\n\n- **Who pays?**\n  a) the buyer\n  b) the shop\n"
       "  *Default:* stays a).\n- Is 30 right?\n- Observed at `a.py:1`: `x` swallows.\n")


class SortsOldQuestions(_Repo):  # tested-by: REQ-ANSWERS-1199 @unit
    HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks",
                        "session_start.py")

    def hook(self, at):
        got = subprocess.run([sys.executable, "-X", "utf8", self.HOOK], capture_output=True,
                             encoding="utf-8", env=dict(os.environ, CLAUDE_PROJECT_DIR=at))
        self.assertEqual((got.returncode, got.stderr), (0, ""))
        return got.stdout

    def test_only_a_question_without_its_default_is_listed(self):
        # verifies: REQ-ANSWERS-1199#CASE-1
        gone = TEXT.replace(RID, "REQ-X-002").replace("status: draft", "status: deprecated")
        self.write(TEXT + OLD + "\n" + gone + OLD)
        reqs = load_requirements(self.dir)
        self.assertEqual([(rid, q) for rid, _p, q in answers.unsorted_questions(reqs)],
                         [(RID, "Is 30 right?")])
        with mock.patch.object(answers.cfg, "LINT_QUESTION_DEFAULT_LABELS", []):
            self.assertEqual(answers.unsorted_questions(reqs), [])

    @unittest.skipUnless(os.path.exists(HOOK), "the bundled copy carries no hooks")
    def test_a_session_starts_with_what_waits(self):
        # tested-by: REQ-ANSWERS-1200 @integration  # verifies: REQ-ANSWERS-1200#CASE-1
        self.write(TEXT + OLD + "- Old?\n  *Answer (2026-01-02):* yes " + answers.APPLY + "\n")
        before = sorted(os.listdir(self.dir)), self.read()
        said = self.hook(self.dir)
        self.assertIn("1 answer(s)", said)
        self.assertIn("1 question(s)", said)
        self.assertIn(RID, said)
        self.assertEqual((sorted(os.listdir(self.dir)), self.read()), before)

    @unittest.skipUnless(os.path.exists(HOOK), "the bundled copy carries no hooks")
    def test_silent_when_nothing_waits(self):  # verifies: REQ-ANSWERS-1200#CASE-2
        self.write(TEXT + OLD.replace("- Is 30 right?\n", ""))
        self.assertEqual(self.hook(self.dir), "")
        with tempfile.TemporaryDirectory() as empty:
            self.assertEqual(self.hook(empty), "")


@unittest.skipUnless(os.path.exists(SortsOldQuestions.HOOK), "the bundled copy carries no hooks")
class TheSessionNote(_Repo):  # tested-by: REQ-ANSWERS-1200 @unit
    """The hook's text, from its own function."""

    def setUp(self):
        super().setUp()
        # loading the hook changes both: they go back after the test
        for name, value in (("path", list(sys.path)), ("dont_write_bytecode", True)):
            held = mock.patch.object(sys, name, value)
            held.start()
            self.addCleanup(held.stop)
        spec = importlib.util.spec_from_file_location("session_start", SortsOldQuestions.HOOK)
        self.hook = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.hook)

    def test_it_names_what_waits_and_how_much_to_do(self):
        # verifies: REQ-ANSWERS-1200#CASE-1
        self.write(TEXT + OLD)
        said = self.hook.note(self.dir)
        self.assertIn("1 question(s)", said)
        self.assertNotIn("answer(s)", said)
        for part in (RID, "First do what the user asks", "at most 10 questions",
                     "Leave the changes uncommitted", "end with the table"):
            self.assertIn(part, said)

    def test_a_long_list_names_ten_and_counts_the_rest(self):
        # verifies: REQ-ANSWERS-1200#CASE-1
        rows = [("R-{}".format(n), "q") for n in range(12)]
        self.assertTrue(self.hook._ids(rows).endswith("R-9 and 2 more"))
        self.assertEqual("R-0, R-1", self.hook._ids(rows[:2] + rows[:1]))

    def test_nothing_waiting_is_no_text(self):
        # verifies: REQ-ANSWERS-1200#CASE-2
        self.assertEqual("", self.hook.note(self.dir))


class FindsTheRepository(unittest.TestCase):  # tested-by: REQ-OPENPAGE-1193 @unit
    def setUp(self):
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        self.top = os.path.realpath(held.name)
        subprocess.check_call(["git", "init", "-q", self.top])

    def corpus(self, where, member):
        d = os.path.join(self.top, where)
        os.makedirs(d)
        for name, text in (("_reqlock.json", "{}"), ("_memberlock.json", json.dumps(
                {"members": {"REQ-X-001": {member + "#f": "0"}}}))):
            with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                f.write(text)
        code = os.path.join(self.top, member)
        os.makedirs(os.path.dirname(code), exist_ok=True)
        with open(code, "w", encoding="utf-8") as f:
            f.write("")
        subprocess.check_call(["git", "-C", self.top, "add", "-A"])
        return os.path.normpath(d)

    def test_from_a_folder_deep_inside(self):
        # verifies: REQ-OPENPAGE-1193#CASE-1
        reqs = self.corpus("requirements", "src/deep/a.py")
        # the last is `--reqs` with a full path, given from any folder
        for start in ("src/deep", ".", "requirements"):
            self.assertEqual(openpage.find_repo(os.path.join(self.top, start)),
                             (reqs, self.top), start)

    def test_requirements_in_a_folder_with_code_around_it(self):
        # verifies: REQ-OPENPAGE-1193#CASE-2
        reqs = self.corpus("tool/requirements", "tool/a.py")
        for start in (".", "tool"):
            self.assertEqual(openpage.find_repo(os.path.join(self.top, start)),
                             (reqs, self.top), start)

    def test_two_are_named_and_neither_is_taken(self):
        # verifies: REQ-OPENPAGE-1193#CASE-3
        a = self.corpus("a/requirements", "a/x.py")
        b = self.corpus("b/requirements", "b/x.py")
        reqs, why = openpage.find_repo(self.top)
        self.assertIsNone(reqs)
        self.assertIn(a, why)
        self.assertIn(b, why)
        # verifies: REQ-OPENPAGE-1193#CASE-4
        with open(os.path.join(self.top, ".reqmapignore"), "w", encoding="utf-8") as f:
            f.write("# an example\nb/**\n")
        self.assertEqual(openpage.find_repo(self.top), (a, self.top))
        self.assertEqual(openpage.find_repo(os.path.join(self.top, "b"))[0], b)

    def test_a_damaged_member_lock_names_no_code_folder(self):
        reqs = self.corpus("requirements", "a.py")
        for text in ("[]", "3", '{"members": {"A": null}}', '{"members": {"A": 3}}'):
            with open(os.path.join(reqs, "_memberlock.json"), "w", encoding="utf-8") as f:
                f.write(text)
            self.assertEqual(openpage.find_repo(self.top), (reqs, self.top), text)

    def test_a_first_run_has_no_lock_yet(self):
        reqs = self.corpus("requirements", "a.py")
        subprocess.check_call(["git", "-C", self.top, "rm", "-qf", "requirements/_reqlock.json"])
        with open(os.path.join(reqs, RID + ".md"), "w", encoding="utf-8") as f:
            f.write(TEXT)
        self.assertEqual(openpage.find_repo(self.top), (reqs, self.top))

    def test_none_says_so(self):
        reqs, why = openpage.find_repo(self.top)
        self.assertIsNone(reqs)
        self.assertIn("no requirements", why)


class Serves(_Repo):  # tested-by: REQ-OPENPAGE-1191 @integration
    def setUp(self):
        super().setUp()
        self.page = os.path.join(self.dir, "_map.html")
        with open(self.page, "w", encoding="utf-8") as f:
            f.write("<html><head></head><body>map</body></html>")
        self.server = openpage.PageServer(self.dir, os.path.dirname(self.dir), 0)
        thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join, 5)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def ask(self, method, path, body=None, **headers):
        c = http.client.HTTPConnection("127.0.0.1", self.server.server_address[1], timeout=10)
        self.addCleanup(c.close)
        with contextlib.redirect_stdout(io.StringIO()):
            c.request(method, path, json.dumps(body) if body else None, headers)
            r = c.getresponse()
            return r.status, r.read().decode("utf-8")

    def yes(self, **headers):
        return self.ask("POST", "/status", {
            "from": "draft", "to": "confirmed",
            "items": [{"id": RID, "hash": self.shown}]}, **headers)

    def answers(self, *items):
        code, out = self.ask("POST", "/answer", {"items": items},
                             **{"X-Reqmap-Token": self.server.token})
        return code, json.loads(out)["items"]

    def test_the_page_carries_the_token_and_the_file_does_not(self):
        # verifies: REQ-OPENPAGE-1191#CASE-1
        code, html = self.ask("GET", "/")
        self.assertEqual(code, 200)
        self.assertIn(self.server.token, html)
        with open(self.page, encoding="utf-8") as f:
            self.assertNotIn(self.server.token, f.read())
        self.assertEqual(self.ask("GET", "/REQ-X-001.md")[0], 404)
        self.assertEqual(self.server.server_address[0], "127.0.0.1")

    def test_a_yes_from_the_page_reaches_the_file(self):
        # verifies: ARCH-OPENPAGE-083#CASE-1
        code, out = self.yes(**{"X-Reqmap-Token": self.server.token})
        self.assertEqual((code, json.loads(out)["written"]), (200, [RID]))
        self.assertIn("status: confirmed", self.read())
        self.assertEqual(self.server.pending, {RID})

    def test_an_answer_reaches_the_file_and_the_text_stays_known(self):
        # tested-by: REQ-OPENPAGE-1194
        self.write(TEXT + ASKED)
        r = load_requirements(self.dir)[RID]
        asked = {"id": RID, "lines": ["- Is 30 right,", "  or 50?"], "text": "50",
                 "hash": text_hash(r["body"])}
        code, out = self.answers(asked)
        self.assertEqual(code, 200)
        out = out[0]
        self.assertIn(out["line"] + "\n", self.read())
        self.assertEqual(openpage.move_status(
            self.dir, RID, out["hash"], "draft", "confirmed"), "")
        stale = self.answers(dict(asked, line=out["line"], text=None, hash="old"))[1][0]
        self.assertEqual(stale["hash"], "old")
        self.assertEqual(self.read(), (TEXT + ASKED).replace("status: draft", "status: confirmed"))
        self.assertIn("why", self.answers(dict(asked, id="REQ-NO-1"))[1][0])

    def test_one_refused_answer_stops_none_of_the_others(self):
        # verifies: REQ-OPENPAGE-1194#CASE-3
        self.write(TEXT + ASKED)
        known = text_hash(load_requirements(self.dir)[RID]["body"])
        pays = {"id": RID, "lines": ["- **Who pays?**", "  a) the buyer", "  b) the shop"],
                "text": "a) the buyer", "hash": known}
        right = {"id": RID, "lines": ["- Is 30 right,", "  or 50?"], "text": "50", "hash": known}
        with mock.patch.object(openpage, "load_requirements", wraps=load_requirements) as read:
            out = self.answers(pays, dict(pays, text="b"), dict(right, text="\ud83d"), right)[1]
        self.assertEqual(read.call_count, 2)        # whatever the number of answers
        self.assertEqual(["why" in one for one in out], [False, True, True, False])
        body = load_requirements(self.dir)[RID]["body"]
        self.assertEqual(_verify_bullets(body), [])
        self.assertEqual({out[0]["hash"], out[3]["hash"]}, {text_hash(body)})

    def test_another_page_is_refused(self):
        # verifies: REQ-OPENPAGE-1191#CASE-2
        before = self.read()
        self.assertEqual(self.yes()[0], 403)
        self.assertEqual(self.yes(**{"X-Reqmap-Token": "\u00e9"})[0], 403)
        self.assertEqual(self.yes(**{"X-Reqmap-Token": self.server.token,
                                     "Host": "evil.example:80"})[0], 403)
        self.assertEqual(self.ask("GET", "/", Host="evil.example")[0], 404)
        self.assertEqual(self.read(), before)

    def test_a_connection_that_says_nothing_holds_nobody_up(self):
        # a browser opens one ahead of time and may never use it
        with socket.create_connection(self.server.server_address[:2]):
            time.sleep(0.2)
            self.assertEqual(self.ask("GET", "/")[0], 200)

    def test_a_refusal_reaches_a_sender_that_is_still_sending(self):
        # closed with the body unread, the connection is reset and the answer lost
        for path, size, code in (("/status", 300000, b"403"), ("/none", 40000, b"404")):
            with socket.create_connection(self.server.server_address[:2], timeout=10) as s:
                s.sendall("POST {} HTTP/1.1\r\nHost: {}\r\nX-Reqmap-Token: {}\r\n"
                          "Content-Length: {}\r\n\r\n".format(
                              path, self.server.names[0], self.server.token, size).encode())
                time.sleep(0.2)
                for _ in range(size // 10000):
                    s.sendall(b"x" * 10000)
                self.assertIn(code, s.recv(100).split(b"\r\n")[0])

    def test_a_malformed_request_gets_an_answer(self):
        self.assertEqual(self.yes(**{"X-Reqmap-Token": self.server.token,
                                     "Content-Length": "abc"})[0], 403)
        self.assertEqual(self.yes(**{"Content-Length": "-1"})[0], 403)
        os.remove(self.page)
        self.assertEqual(self.ask("GET", "/")[0], 404)


class OpensAndStops(_Repo):  # tested-by: REQ-OPENPAGE-1191 @unit
    def run_until_ctrl_c(self, pending):
        """The address it opened, and how often it rebuilt the map."""
        with open(os.path.join(self.dir, "_map.html"), "w", encoding="utf-8") as f:
            f.write("<html><head></head></html>")

        def stop(server, *_a, **_k):
            server.pending.update(pending)
            raise KeyboardInterrupt
        shown = []
        with mock.patch.object(openpage.PageServer, "serve_forever", stop), \
                mock.patch.object(openpage.PageServer, "rebuild") as rebuild, \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(openpage.open_page(self.dir, self.dir, shown.append), 0)
        return shown, rebuild.call_count

    def test_the_map_is_rebuilt_only_after_a_change(self):
        self.assertEqual(self.run_until_ctrl_c([])[1], 0)
        self.assertEqual(self.run_until_ctrl_c([RID])[1], 1)

    def test_a_taken_port_gives_the_next_one(self):
        first = openpage.PageServer(self.dir, self.dir, 0)
        self.addCleanup(first.server_close)
        taken = first.server_address[1]
        with mock.patch.object(openpage, "PORT", taken):
            shown = self.run_until_ctrl_c([])[0]
        port = int(shown[0].rsplit(":", 1)[1].strip("/"))
        self.assertTrue(taken < port < taken + openpage.PORTS, shown)

    def test_no_page_is_an_error(self):
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(openpage.open_page(self.dir, self.dir, self.fail), 1)
        self.assertIn("no page", err.getvalue())


if __name__ == "__main__":
    unittest.main()
