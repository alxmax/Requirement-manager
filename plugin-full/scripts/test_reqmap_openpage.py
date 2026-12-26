# tested-by: ARCH-OPENPAGE-083
"""`sync --open`: who may ask the served page's engine, and what it writes."""
import contextlib
import http.client
import io
import json
import os
import tempfile
import threading
import unittest

from reqmap_engine import openpage
from reqmap_engine.evidence import text_hash
from reqmap_engine.parse import load_requirements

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

    def test_another_page_is_refused(self):
        # verifies: REQ-OPENPAGE-1191#CASE-2
        before = self.read()
        self.assertEqual(self.yes()[0], 403)
        self.assertEqual(self.yes(**{"X-Reqmap-Token": "\u00e9"})[0], 403)
        self.assertEqual(self.yes(**{"X-Reqmap-Token": self.server.token,
                                     "Host": "evil.example:80"})[0], 403)
        self.assertEqual(self.ask("GET", "/", Host="evil.example")[0], 404)
        self.assertEqual(self.read(), before)


if __name__ == "__main__":
    unittest.main()
