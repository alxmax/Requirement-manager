# tested-by: ARCH-DIAGRAM-084
"""A requirement's diagram: what the page may save, and what the map shows."""
import contextlib
import http.client
import io
import json
import os
import threading
import unittest
from unittest import mock

import reqmap
from reqmap_engine import diagrams, openpage
from reqmap_engine.evidence import text_hash
from reqmap_engine.parse import load_requirements
from reqmap_engine.sections import binding_hash
from test_reqmap_openpage import RID, TEXT, _Repo

SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9" width="9" height="9">'
       '<metadata>{"v":1,"boxes":[]}</metadata><style>text{fill:#222}</style>'
       '<g class="box"><rect x="1" y="1" width="5" height="5"/><text x="2" y="2">A</text></g></svg>')


class _Drawn(_Repo):
    def setUp(self):
        super().setUp()
        self.svg = os.path.join(self.dir, "diagrams", RID + ".svg")

    def save(self, svg=SVG, was="", rid=RID, text=None):
        return diagrams.save(self.dir, {
            "id": rid, "svg": svg, "was": was, "text": text or self.shown})

    def held(self):
        if not os.path.exists(self.svg):
            return b""
        with open(self.svg, "rb") as f:
            return f.read()

    def shown_now(self):
        return diagrams.read_all(self.dir, load_requirements(self.dir))


class SavesOneFile(_Drawn):  # tested-by: REQ-DIAGRAM-1209 @unit
    def test_one_file_named_after_the_requirement(self):
        # verifies: REQ-DIAGRAM-1209#CASE-1
        before = self.read()
        rule = binding_hash(load_requirements(self.dir)[RID]["body"])
        first = self.save()
        self.assertEqual(os.listdir(os.path.dirname(self.svg)), [RID + ".svg"])
        self.assertEqual(self.read(), before)
        self.assertEqual(binding_hash(load_requirements(self.dir)[RID]["body"]), rule)
        data = self.held()
        self.assertEqual(self.save(was=first["hash"]), first)
        self.assertEqual(self.held(), data)

    def test_the_code_rung_has_none(self):
        # verifies: REQ-DIAGRAM-1209#CASE-2
        for level, may in (("code", False), ("architecture", True), ("system", True)):
            self.write(TEXT.replace("layer:", "level: {}\nlayer:".format(level)))
            self.assertEqual("why" not in self.save(), may, level)
            if may:
                os.remove(self.svg)

    def test_an_empty_drawing_takes_the_file_away(self):
        # verifies: REQ-DIAGRAM-1209#CASE-3
        was = self.save()["hash"]
        self.assertEqual(self.save("", was), {"hash": ""})
        self.assertEqual(self.held(), b"")
        self.assertEqual(self.save(""), {"hash": ""})

    def test_an_id_that_is_no_file_name(self):
        # verifies: REQ-DIAGRAM-1210#CASE-3
        for rid in ("../X", "a/b", "..", "C:x"):
            self.write(TEXT.replace(RID, rid))
            self.assertIn("why", self.save(rid=rid), rid)
        self.assertIn("why", self.save(rid="REQ-NO-1"))
        self.assertFalse(os.path.exists(os.path.dirname(self.svg)))


class RefusesASave(_Drawn):  # tested-by: REQ-DIAGRAM-1210 @unit
    def test_what_could_run_or_load(self):
        # verifies: REQ-DIAGRAM-1210#CASE-1
        put = {
            "script": SVG.replace("</svg>", "<script>1</script></svg>"),
            "handler": SVG.replace("<rect", '<rect onload="1"'),
            "root handler": SVG.replace("<svg", '<svg onload="1"'),
            "link": SVG.replace("<rect", '<rect href="http://x"'),
            "xlink": SVG.replace("<g", '<g xmlns:l="http://www.w3.org/1999/xlink" l:href="x"'),
            "foreign": SVG.replace("</svg>", "<foreignObject/></svg>"),
            "html": SVG.replace("</svg>", '<b xmlns="http://www.w3.org/1999/xhtml"/></svg>'),
            "nested": SVG.replace("</svg>", "<svg/></svg>"),
            "url": SVG.replace("fill:#222", "fill:url(http://x)"),
            "import": SVG.replace("text{", "@import 'x';text{"),
            "escaped": SVG.replace("fill:#222", "fill:u\\72l(x)"),
            "paint": SVG.replace("<rect", '<rect fill="url(http://x)"'),
            "entity": '<!DOCTYPE svg [<!ENTITY a "b">]>' + SVG,
            "sheet": '<?xml-stylesheet href="x"?>' + SVG,
            "broken": SVG[:-4], "no svg": "<p/>",
        }
        for name, svg in put.items():
            self.assertIn("why", self.save(svg), name)
        self.assertEqual(self.held(), b"")
        self.assertNotIn("why", self.save())

    def test_a_file_or_a_text_that_moved_on(self):
        # verifies: REQ-DIAGRAM-1210#CASE-2
        first = self.save()["hash"]
        second = self.save(SVG.replace(">A<", ">B<"), first)["hash"]
        data = self.held()
        self.assertIn("file changed", self.save(SVG.replace(">A<", ">C<"), first)["why"])
        self.assertIn("file changed", self.save()["why"])
        self.write(TEXT.replace("once", "twice"))
        self.assertIn("text changed", self.save(was=second)["why"])
        self.assertEqual(self.held(), data)
        self.assertEqual(os.listdir(os.path.dirname(self.svg)), [RID + ".svg"])


class OverTheServer(_Drawn):  # tested-by: REQ-DIAGRAM-1210
    def setUp(self):
        super().setUp()
        with open(os.path.join(self.dir, "_map.html"), "w", encoding="utf-8") as f:
            f.write("<html><head></head></html>")
        self.server = openpage.PageServer(self.dir, self.dir, 0)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        quiet = contextlib.redirect_stdout(io.StringIO())
        quiet.__enter__()
        self.addCleanup(quiet.__exit__, None, None, None)

    def ask(self, method, path, body=None, token=None):
        link = http.client.HTTPConnection(*self.server.server_address[:2], timeout=10)
        self.addCleanup(link.close)
        link.request(method, path, json.dumps(body) if body else None,
                     {"X-Reqmap-Token": token} if token else {})
        res = link.getresponse()
        return res.status, res.read().decode("utf-8")

    def test_saved_and_served_again(self):
        # verifies: REQ-DIAGRAM-1210#CASE-4  # verifies: ARCH-DIAGRAM-084#CASE-1
        asked = {"id": RID, "svg": SVG, "was": "", "text": self.shown}
        self.assertEqual(self.ask("POST", "/diagram", asked)[0], 403)
        self.assertEqual(self.held(), b"")
        code, out = self.ask("POST", "/diagram", asked, self.server.token)
        self.assertEqual(code, 200)
        self.assertEqual(self.server.pending, {RID})
        page = self.ask("GET", "/")[1]
        self.assertIn(json.loads(out)["hash"], page)
        self.assertNotIn("<metadata>", page)
        self.assertIn("\\u003cmetadata>", page)
        self.assertEqual(self.ask("POST", "/diagram", {"id": RID}, self.server.token)[0], 400)


class TheMapShowsIt(_Drawn):  # tested-by: REQ-DIAGRAM-1211 @unit
    def test_old_once_the_text_moved_on(self):
        # verifies: REQ-DIAGRAM-1211#CASE-2
        self.save()
        self.assertIs(self.shown_now()[0][RID]["old"], False)
        self.write(TEXT.replace("once", "twice"))
        self.assertIs(self.shown_now()[0][RID]["old"], True)
        was = self.shown_now()[0][RID]["hash"]
        self.shown = text_hash(load_requirements(self.dir)[RID]["body"])
        self.save(was=was)
        self.assertIs(self.shown_now()[0][RID]["old"], False)

    def test_a_drawing_from_elsewhere_and_one_without_a_requirement(self):
        # verifies: REQ-DIAGRAM-1211#CASE-3
        self.save()
        folder = os.path.dirname(self.svg)
        for name, data in ((RID + ".svg", b"<svg>other</svg>"), ("GONE-1.svg", b"<svg/>"),
                           ("notes.txt", b"x")):
            with open(os.path.join(folder, name), "wb") as f:
                f.write(data)
        got, problems = self.shown_now()
        self.assertEqual((list(got), got[RID]["old"]), ([RID], False))
        self.assertEqual(problems, ["diagrams/GONE-1.svg: no requirement has this id"])
        with mock.patch.object(diagrams, "MAX_SHOWN", 3):
            self.assertIn("larger", self.shown_now()[1][1])

    def test_only_the_page_carries_it_and_the_verdict_stays(self):
        # verifies: REQ-DIAGRAM-1211#CASE-1
        def run(*args):
            out = io.StringIO()
            with mock.patch("sys.argv", ["reqmap.py", *args, "--reqs", self.dir,
                                         "--code", os.path.dirname(self.dir)]), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                rc = reqmap.main()
            return rc, out.getvalue()

        def file(name):
            with open(os.path.join(self.dir, name), encoding="utf-8") as f:
                return f.read()
        run("sync")
        # the clock is no part of the comparison
        maps, verdict = file("_map.json"), run("gate", "--full")
        self.save()
        with open(os.path.join(os.path.dirname(self.svg), "GONE-1.svg"), "wb") as f:
            f.write(b"<svg/>")
        said = run("sync")[1]
        self.assertIn("note: diagrams/GONE-1.svg", said)
        self.assertEqual(file("_map.json"), maps)
        self.assertEqual(run("gate", "--full"), verdict)
        self.assertIn('"diagrams"', file("_map.html"))
        self.assertIn("status: draft", self.read())


if __name__ == "__main__":
    unittest.main()
