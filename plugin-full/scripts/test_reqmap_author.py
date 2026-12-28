"""Writing requirements: `new`, `promote`, `init`, extraction and candidates, the
readability linter, `clarify`/`--decompose`, `retire` and the level retrofit.

Part of the `test_reqmap` suite — run it through the aggregator (`python
scripts/test_reqmap.py`), or on its own with `python -m unittest test_reqmap_author`."""
import ast
import contextlib
import errno
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reqmap as R


from test_reqmap_common import (  # noqa: F401  (fixtures used across the parts)
    _write, _ROLE, tag, gtag_html, _TB_ROLE, _VERIFY_ROLE,
    tb_tag, v_tag, REQ, _ac_body, _SPEC_TMPL, _spec, _req_with_verify,
    _in_two_processes)



class Extract(unittest.TestCase):  # tested-by: ARCH-EXTRACT-008  # tested-by: REQ-EXTRACT-849  # tested-by: REQ-EXTRACT-850
    def test_same_basename_different_dirs_no_collision(self):  # bug #10  # verifies: REQ-EXTRACT-850#CASE-5
        self.assertNotEqual(R._draft_id("src/utils.py"), R._draft_id("lib/utils.js"))
        self.assertEqual(R._draft_id("src/utils.py"), "DRAFT-SRC-UTILS")

    def test_empty_stem_fallback(self):  # bug #19
        self.assertEqual(R._draft_id("_.py"), "DRAFT-FILE")
        self.assertEqual(R._draft_id("世界.py"), "DRAFT-FILE")

    def test_extract_creates_distinct_drafts_and_makedirs(self):  # bugs #10/#11/#12  # verifies: REQ-EXTRACT-850#CASE-1  # verifies: REQ-EXTRACT-850#CASE-4  # verifies: ARCH-EXTRACT-008#CASE-1
        with tempfile.TemporaryDirectory() as d:
            code = os.path.join(d, "code")
            _write(os.path.join(code, "src", "utils.py"), "x = 1\n")
            _write(os.path.join(code, "lib", "utils.js"), "var x = 1;\n")
            out = os.path.join(d, "new", "reqs")  # does not exist yet
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_extract(R.Workspace({}, {}, out, code))
            made = sorted(n for n in os.listdir(out) if n.startswith("DRAFT-"))
            self.assertEqual(made, ["DRAFT-LIB-UTILS.md", "DRAFT-SRC-UTILS.md"])

    def test_extract_drafts_go_and_rust(self):  # bug: draft-narrow-extension-set  # verifies: REQ-EXTRACT-849#CASE-1
        # draft/init must cover the same code extensions the scanner does, not just 5
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "server.go"), "package main\n")
            _write(os.path.join(d, "lib.rs"), "fn main() {}\n")
            reqs_dir = os.path.join(d, "requirements")
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_extract(R.Workspace({}, {}, reqs_dir, d))
            made = sorted(n for n in os.listdir(reqs_dir) if n.startswith("DRAFT-"))
            self.assertIn("DRAFT-SERVER.md", made)
            self.assertIn("DRAFT-LIB.md", made)

    def test_extract_honors_reqmapignore(self):  # init surfaced: extract ignored .reqmapignore  # verifies: REQ-EXTRACT-849#CASE-3  # verifies: ARCH-EXTRACT-008#CASE-3
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "keep.py"), "x = 1\n")
            _write(os.path.join(d, "scripts", "reqmap.py"), "y = 2\n")
            _write(os.path.join(d, ".reqmapignore"), "scripts/reqmap.py\n")
            reqs_dir = os.path.join(d, "requirements")
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_extract(R.Workspace({}, {}, reqs_dir, d))
            made = sorted(n for n in os.listdir(reqs_dir) if n.startswith("DRAFT-"))
            self.assertEqual(made, ["DRAFT-KEEP.md"])   # the vendored engine is not drafted

    def test_drafted_contract_carries_the_binding_line_and_no_shall(self):  # verifies: REQ-EXTRACT-850#CASE-3
        with tempfile.TemporaryDirectory() as d:
            code_root = os.path.join(d, "src")
            os.makedirs(code_root)
            with open(os.path.join(code_root, "widget.py"), "w", encoding="utf-8") as f:
                f.write("def go():\n    return 1\n")
            reqs_dir = os.path.join(d, "requirements")
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_extract(R.Workspace({}, {}, reqs_dir, code_root))
            written = [p for p in os.listdir(reqs_dir) if p.endswith(".md")]
            # one code draft plus the two rungs above it since ADR-0030; the subject of
            # this test is the drafted CONTRACT, so read the code draft specifically
            drafts = [p for p in written if p.startswith("DRAFT-")]
            self.assertEqual(len(drafts), 1, written)
            with open(os.path.join(reqs_dir, drafts[0]), encoding="utf-8") as f:
                text = f.read()
            self.assertIn("Every bullet below is binding.", text)
            for p in written:
                with open(os.path.join(reqs_dir, p), encoding="utf-8") as f:
                    self.assertNotIn("shall", f.read().lower(), p)


class Template(unittest.TestCase):  # tested-by: REQ-NEWGONE-1034 @unit
    """ADR-0045 decision 2: `new` is gone and the template it stamped stays — it is
    the shape a person or an assistant follows when writing the file directly."""

    def test_template_uses_the_plain_present_voice(self):  # verifies: REQ-NEWGONE-1034#CASE-4
        t = R.REQUIREMENT_TEMPLATE
        self.assertIn("Every bullet below is binding.", t)
        # No CLAUSE may use a modal — but the guidance comment must stay free to name
        # 'shall' as the thing not to write, which is the clearest way to say it.
        # Comments are stripped whole: _prose_lint yields each line of a multi-line
        # comment separately, so filtering on a leading '<!--' would only drop the first.
        clauses = R._prose_lint(re.sub(r"<!--.*?-->", "", t, flags=re.DOTALL), "description")
        self.assertTrue(clauses)                       # guard: the section actually parsed
        for ln in clauses:
            self.assertNotIn("shall", ln.lower())
            self.assertNotIn("must", ln.lower())

    def test_template_contract_body_passes_its_own_linter(self):  # verifies: REQ-NEWGONE-1034#CASE-4
        # the shipped template must not be flagged by the checks it teaches
        req = {"meta": {"status": "confirmed"}, "body": R.REQUIREMENT_TEMPLATE.split("---\n", 2)[-1]}
        checks = {f["check"] for f in R.lint_requirement("AREA-NAME-001", req)}
        self.assertNotIn("anonymous-subject", checks)
        self.assertNotIn("statement-too-long", checks)
        self.assertNotIn("statement-size", checks)


class Candidates(unittest.TestCase):  # tested-by: ARCH-CANDIDATES-009  # tested-by: REQ-CANDIDATES-826  # tested-by: REQ-CANDIDATES-827
    def _plan(self, d):
        reqs_dir = os.path.join(d, "requirements")
        reqs = R.load_requirements(reqs_dir)
        members = R.scan_members(d, reqs_dir)
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.cmd_candidates(R.Workspace(reqs, members, reqs_dir, d))
        return json.loads(buf.getvalue())

    def test_writes_no_md_and_valid_json(self):  # verifies: REQ-CANDIDATES-826#CASE-1  # verifies: REQ-CANDIDATES-826#CASE-2  # verifies: ARCH-CANDIDATES-009#CASE-1
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "a.py"), '"""mod a."""\ndef f(x):\n    return x\n')
            plan = self._plan(d)
            self.assertIn("candidates", plan)
            self.assertEqual([n for n in os.listdir(d) if n.endswith(".md")], [])

    def test_respects_reqmapignore(self):  # verifies: REQ-CANDIDATES-826#CASE-3
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "keep.py"), "x = 1\n")
            _write(os.path.join(d, "skip.py"), "y = 2\n")
            _write(os.path.join(d, ".reqmapignore"), "skip.py\n")
            allfiles = [f for c in self._plan(d)["candidates"] for f in c["files"]]
            self.assertIn("keep.py", allfiles)
            self.assertNotIn("skip.py", allfiles)

    def test_derives_depends_on_from_imports(self):  # verifies: REQ-CANDIDATES-827#CASE-3  # verifies: ARCH-CANDIDATES-009#CASE-3
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "paths.py"), "ROOT = '.'\n")
            _write(os.path.join(d, "app.py"), "import paths\n")
            cands = self._plan(d)["candidates"]
            app = next(c for c in cands if "app.py" in c["files"])
            paths = next(c for c in cands if "paths.py" in c["files"])
            self.assertIn(paths["suggested_id"], app["depends_on"])

    def test_capmap_groups_files(self):  # verifies: REQ-CANDIDATES-827#CASE-6  # verifies: ARCH-CANDIDATES-009#CASE-4
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "a.py"), "x=1\n")
            _write(os.path.join(d, "b.py"), "y=2\n")
            _write(os.path.join(d, "requirements", "_capmap.json"),
                   json.dumps({"capabilities": [
                       {"id": "CORE-AB-001", "layer": "bus", "files": ["a.py", "b.py"]}]}))
            ab = [c for c in self._plan(d)["candidates"] if c["suggested_id"] == "CORE-AB-001"]
            self.assertEqual(len(ab), 1)
            self.assertEqual(sorted(ab[0]["files"]), ["a.py", "b.py"])
            self.assertEqual(ab[0]["suggested_layer"], "bus")

    def test_existing_req_for_tagged_file(self):  # verifies: REQ-CANDIDATES-827#CASE-5  # verifies: ARCH-CANDIDATES-009#CASE-5
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "m.py"), tag("CORE-FOO-001") + "\n")
            m = next(c for c in self._plan(d)["candidates"] if "m.py" in c["files"])
            self.assertEqual(m["existing_req"], "CORE-FOO-001")

    def test_unparseable_python_does_not_abort(self):  # one bad file != crash  # verifies: REQ-CANDIDATES-826#CASE-7
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "bad.py"), "def (:\n")     # SyntaxError
            _write(os.path.join(d, "good.py"), "z = 1\n")
            files = [f for c in self._plan(d)["candidates"] for f in c["files"]]
            self.assertIn("good.py", files)
            self.assertIn("bad.py", files)


class CapmapMalformed(unittest.TestCase):  # tested-by: ARCH-CANDIDATES-009
    def test_corrupt_json_returns_empty(self):  # bug: load-capmap-malformed-untested
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "_capmap.json"), "{ not json")
            self.assertEqual(R._load_capmap(d), [])

    def test_a_bom_is_read_and_bad_bytes_are_absent(self):
        good = json.dumps([{"id": "CORE-AB-001", "files": ["a.py"]}]).encode()
        for raw, want in ((b"\xef\xbb\xbf" + good, 1), (b'[{"id": "caf\xe9"}]', 0)):
            with tempfile.TemporaryDirectory() as d:
                with open(os.path.join(d, "_capmap.json"), "wb") as f:
                    f.write(raw)
                self.assertEqual(want, len(R._load_capmap(d)))

    def test_bare_list_shape_accepted(self):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "_capmap.json"),
                   json.dumps([{"id": "CORE-AB-001", "files": ["a.py", "b.py"]}]))
            out = R._load_capmap(d)
            self.assertEqual(len(out), 1)
            self.assertEqual(out[0]["id"], "CORE-AB-001")

    def test_entry_missing_files_is_skipped(self):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "_capmap.json"),
                   json.dumps({"capabilities": [{"id": "X-1"}, {"id": "Y-2", "files": ["a.py"]}]}))
            out = R._load_capmap(d)
            self.assertEqual([c["id"] for c in out], ["Y-2"])  # X-1 (no files) dropped


class CandidatesGrouping(unittest.TestCase):  # tested-by: ARCH-CANDIDATES-009  # tested-by: REQ-CANDIDATES-827
    def _plan(self, d):
        reqs_dir = os.path.join(d, "requirements")
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.cmd_candidates(R.Workspace(R.load_requirements(reqs_dir),
                                         R.scan_members(d, reqs_dir), reqs_dir, d))
        return json.loads(buf.getvalue())

    def test_high_fanin_module_inferred_bus(self):  # bug: candidates-bus-threshold-untested  # verifies: REQ-CANDIDATES-827#CASE-4  # verifies: ARCH-CANDIDATES-009#CASE-6
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "paths.py"), "ROOT = '.'\n")
            for i in range(R.BUS_FANIN_THRESHOLD):
                _write(os.path.join(d, "imp%d.py" % i), "import paths\n")
            plan = self._plan(d)
            paths = next(c for c in plan["candidates"] if "paths.py" in c["files"])
            self.assertGreaterEqual(paths["importer_count"], R.BUS_FANIN_THRESHOLD)
            self.assertEqual(paths["suggested_layer"], "bus")
            self.assertIn(paths["suggested_id"], plan["bus"])

    def test_candidates_honors_reqmapignore_in_requirements_dir(self):  # bug: collect-files-ignores-reqsdir-reqmapignore  # verifies: ARCH-CANDIDATES-009#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "keep.py"), "x = 1\n")
            _write(os.path.join(d, "skip.py"), "y = 2\n")
            # .reqmapignore lives in requirements/ (the documented home), not the scan root
            _write(os.path.join(d, "requirements", ".reqmapignore"), "skip.py\n")
            files = [f for c in self._plan(d)["candidates"] for f in c["files"]]
            self.assertIn("keep.py", files)
            self.assertNotIn("skip.py", files)   # candidates now matches scan/check

    def test_same_stem_files_mint_distinct_ids(self):  # bug: mint-cap-id-collision  # verifies: REQ-CANDIDATES-827#CASE-7
        """Two files sharing a slug (foo.py + foo.js) must mint distinct suggested
        ids, not collapse into one conflated candidate (#9)."""
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "parser.py"), "x = 1\n")
            _write(os.path.join(d, "parser.js"), "var y = 2;\n")
            cands = [c for c in self._plan(d)["candidates"]
                     if c["files"] in (["parser.py"], ["parser.js"])]
            self.assertEqual(len(cands), 2, "both same-stem files must be candidates")
            ids = [c["suggested_id"] for c in cands]
            self.assertEqual(len(set(ids)), 2,
                             "same-stem files must mint distinct ids; got " + str(ids))

    def test_minted_id_avoids_existing_requirement_id(self):  # bug: mint-cap-id-vs-reqs-collision
        """A minted candidate id must not duplicate an EXISTING requirement id
        (seed used_ids from reqs, not just the capmap groups)."""
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "requirements", "PARSER-001.md"),
                   "---\nid: PARSER-001\nstatus: confirmed\n---\n\n# Cap\n")
            _write(os.path.join(d, "parser.py"), "x = 1\n")  # untagged -> slug PARSER-001
            parser = next(c for c in self._plan(d)["candidates"]
                          if c["files"] == ["parser.py"])
            self.assertNotEqual(parser["suggested_id"], "PARSER-001",
                                "minted id must not collide with an existing requirement id")


class MdDiscovery(unittest.TestCase):  # tested-by: ARCH-CANDIDATES-009
    def _plan(self, d):
        reqs_dir = os.path.join(d, "requirements")
        reqs = R.load_requirements(reqs_dir)
        members = R.scan_members(d, reqs_dir)
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.cmd_candidates(R.Workspace(reqs, members, reqs_dir, d))
        return json.loads(buf.getvalue())

    def test_md_is_never_collected(self):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "a.py"), "x = 1\n")
            _write(os.path.join(d, "prompts", "voice.md"), "# Voice\n\n> a voice.\n")
            files = [f for c in self._plan(d)["candidates"] for f in c["files"]]
            self.assertNotIn("prompts/voice.md", files)

    def test_plan_has_coverage_summary_and_lineage_note(self):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "a.py"), "x = 1\n")
            plan = self._plan(d)
            self.assertEqual(plan["coverage_summary"]["total_candidates"], len(plan["candidates"]))
            self.assertIn("with_existing_req", plan["coverage_summary"])
            self.assertIn("lineage", plan["lineage_note"].lower())

    def test_tag_in_md_is_scanned_as_member(self):  # .md now in CODE_EXTS
        with tempfile.TemporaryDirectory() as d:
            md_tag = "<!-- {}: CONSILIUM-VOICE-001 -->".format(_ROLE)
            _write(os.path.join(d, "prompts", "generator.md"), "# Generator\n" + md_tag + "\n")
            members = R.scan_members(d, os.path.join(d, "requirements"))
            self.assertIn("CONSILIUM-VOICE-001", members)
            roles = [m[0] for m in members["CONSILIUM-VOICE-001"]]
            self.assertIn("implements", roles)

    def test_extra_code_exts_env_scans_custom_extension(self):  # REQMAP_EXTRA_CODE_EXTS
        # A repo can declare extra scannable extensions via the env var; a file with a
        # custom extension (leading dot in the env value optional) then has its capability
        # tag picked up. Reload the config module so its extension merge re-runs.
        import importlib
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "src", "widget.foo"),
                   "// {}: AREA-FEATURE-001\n".format(_ROLE))
            _write(os.path.join(d, "src", "helper.bar"),
                   "// {}: AREA-FEATURE-001\n".format(_ROLE))
            with mock.patch.dict(os.environ, {"REQMAP_EXTRA_CODE_EXTS": ".foo, bar"}):
                importlib.reload(R.config)
                try:
                    members = R.scan_members(d, os.path.join(d, "requirements"))
                finally:
                    importlib.reload(R.config)  # restore default CODE_EXTS for other tests
            self.assertIn("AREA-FEATURE-001", members)
            files = {os.path.basename(m[1]) for m in members["AREA-FEATURE-001"]}
            self.assertIn("widget.foo", files)   # leading-dot form
            self.assertIn("helper.bar", files)   # dot auto-prepended


class Promote(unittest.TestCase):  # tested-by: ARCH-PROMOTE-011  # tested-by: REQ-PROMOTE-894
    def _run(self, d, cap_id):
        # `confirm` is gone; what survives is the surgical status edit the demotion
        # now uses. The tests below are about THAT, and always were.
        reqs = R.load_requirements(d)
        r = reqs.get(cap_id)
        if not r:
            return 1, ""
        ok = R._write_frontmatter_status(r, "confirmed")
        return (0 if ok else 1), ""

    def test_promotes_baseline_with_implements(self):  # AC-1  # verifies: REQ-PROMOTE-894#CASE-3
        with tempfile.TemporaryDirectory() as d:
            body = REQ.format(id="AREA-A-001", status="baseline", layer="bus", extra="", title="A") + "\nbody line\n"
            _write(os.path.join(d, "AREA-A-001.md"), body)
            _write(os.path.join(d, "a.py"), tag("AREA-A-001") + "\n")
            code, out = self._run(d, "AREA-A-001")
            self.assertEqual(code, 0)
            after = open(os.path.join(d, "AREA-A-001.md"), encoding="utf-8").read()
            self.assertIn("status: confirmed", after)
            self.assertNotIn("status: baseline", after)
            self.assertIn("body line", after)            # body preserved

    def test_preserves_trailing_comment(self):  # AC-4  # verifies: REQ-PROMOTE-894#CASE-2
        new_text, n = R._set_frontmatter_status(
            "---\nid: X-1\nstatus: baseline   # was draft\nlayer: bus\n---\n\nbody\n", "confirmed")
        self.assertEqual(n, 1)
        self.assertIn("status: confirmed   # was draft", new_text)
        self.assertIn("\nbody\n", new_text)

    def test_no_frontmatter_is_noop(self):
        new_text, n = R._set_frontmatter_status("no frontmatter here", "confirmed")
        self.assertEqual(n, 0)
        self.assertEqual(new_text, "no frontmatter here")

    def test_a_frontmatter_that_never_closes_is_left_alone(self):
        # verifies: REQ-PROMOTE-894#CASE-6
        text = "---\nid: REQ-A-001\nstatus: draft\n\n# Title\n"
        self.assertEqual(R._set_frontmatter_status(text, "confirmed"), (text, 0))
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "REQ-A-001.md")
            _write(p, text)
            self.assertFalse(R.author._write_frontmatter_status({"path": p}, "confirmed"))
            self.assertEqual(_text(p), text)

    def test_promote_preserves_mixed_line_endings(self):  # bug: promote-mixed-eol-blanket-convert
        with tempfile.TemporaryDirectory() as d:
            raw = (b"---\r\nid: AREA-M-001\r\nstatus: baseline\nlayer: bus\r\n---\r\n\r\nbody line\n")
            p = os.path.join(d, "AREA-M-001.md")
            with open(p, "wb") as f:
                f.write(raw)
            _write(os.path.join(d, "m.py"), tag("AREA-M-001") + "\n")
            reqs = R.load_requirements(d)
            code = 0 if R._write_frontmatter_status(reqs["AREA-M-001"], "confirmed") else 1
            self.assertEqual(code, 0)
            with open(p, "rb") as f:
                after = f.read()
            # the originally bare-LF "status:" line must STAY bare-LF, not become CRLF
            self.assertIn(b"status: confirmed\n", after)
            self.assertNotIn(b"status: confirmed\r\n", after)
            # untouched CRLF lines must remain CRLF
            self.assertIn(b"id: AREA-M-001\r\n", after)
            self.assertIn(b"body line\n", after)


class Init(unittest.TestCase):  # tested-by: ARCH-INIT-012  # tested-by: REQ-INIT-860  # tested-by: REQ-INIT-861  # tested-by: REQ-PLANHORIZON-1010 @unit
    def _init(self, code_root, wipe=False):
        reqs_dir = os.path.join(code_root, "requirements")
        buf = io.StringIO()
        with redirect_stdout(buf), redirect_stderr(io.StringIO()):
            code = R.cmd_init(reqs_dir, code_root, wipe=wipe, apply_it=wipe)
        return code, buf.getvalue(), reqs_dir

    def _req_file(self, d, rid="CORE-FOO-001"):
        path = os.path.join(d, "requirements", rid + ".md")
        _write(path, "---\nid: {}\nstatus: confirmed\n---\n\n# Cap\n".format(rid))
        return path

    def test_seeds_the_plan_files_once(self):  # verifies: REQ-PLANHORIZON-1010#CASE-4
        # A plan file a repo does not have is a plan nobody writes — and a second `init`
        # that overwrote an edited one would be worse than never seeding it.
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "scripts", "app.py"), "def f(x):\n    return x\n")
            _code, _out, reqs_dir = self._init(d)
            roadmap = os.path.join(d, "ROADMAP.md")
            planning = os.path.join(reqs_dir, "_planning.json")
            self.assertTrue(os.path.exists(roadmap))
            self.assertTrue(os.path.exists(planning))
            seeded = json.loads(io.open(planning, encoding="utf-8").read())
            self.assertEqual(["Feature", "Fix", "Release"], seeded["lanes"])
            # no frozen end: the horizon is recomputed, so the calendar cannot go stale
            self.assertNotIn("until", seeded["cadence"])
            _write(roadmap, "# mine\n")
            _write(planning, '{"lanes": ["Only"]}')
            self._init(d)
            self.assertEqual("# mine\n", io.open(roadmap, encoding="utf-8").read())
            self.assertEqual(["Only"],
                             json.loads(io.open(planning, encoding="utf-8").read())["lanes"])

    def test_the_seeded_plan_is_not_drafted_as_a_capability(self):  # verifies: REQ-PLANHORIZON-1010#CASE-5
        # `init` seeds ROADMAP.md before the extraction pass, so without the ignore line
        # the extractor reads it as untagged prose and mints a requirement whose subject
        # is the plan file itself — then stamps a membership tag into the plan.
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "scripts", "app.py"), "def f(x):\n    return x\n")
            _code, _out, reqs_dir = self._init(d)
            body = io.open(os.path.join(d, "ROADMAP.md"), encoding="utf-8").read()
            self.assertNotIn("implements:", body)
            drafted = [f for f in os.listdir(reqs_dir) if f.endswith(".md")]
            self.assertFalse([f for f in drafted if "ROADMAP" in f.upper()],
                             "the plan file is not a capability")

    def test_the_rendered_map_is_gitignored_once(self):  # verifies: REQ-INIT-860#CASE-7
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "scripts", "app.py"), "def f(x):\n    return x\n")
            _write(os.path.join(d, ".gitignore"), "node_modules/")
            self._init(d)
            self._init(d)
            lines = io.open(os.path.join(d, ".gitignore"), encoding="utf-8").read().splitlines()
            self.assertEqual("node_modules/", lines[0])
            for name in ("_map.html", "_map.json", "_map.md"):
                self.assertEqual(1, lines.count("requirements/" + name), name)

    def test_a_map_git_already_tracks_is_not_ignored(self):  # verifies: REQ-MAPUNTRACKED-1175#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "scripts", "app.py"), "def f(x):\n    return x\n")
            for name in ("_map.json", "_map.md"):
                _write(os.path.join(d, "requirements", name), "{}\n")
            subprocess.run(["git", "init", "-q", d], check=True, capture_output=True)
            subprocess.run(["git", "-C", d, "add", "requirements"],
                           check=True, capture_output=True)
            self._init(d)
            lines = _text(d, ".gitignore").splitlines()
            self.assertIn("requirements/_map.html", lines)
            self.assertNotIn("requirements/_map.json", lines)
            self.assertNotIn("requirements/_map.md", lines)

    def test_a_new_repository_gates_with_no_map_in_git(self):  # verifies: REQ-MAPUNTRACKED-1175#CASE-1
        engine = os.path.join(os.path.dirname(os.path.abspath(R.__file__)), "reqmap.py")

        def run(cwd, *args):
            return subprocess.run(list(args), cwd=cwd, capture_output=True, text=True,
                                  encoding="utf-8", timeout=300)
        with tempfile.TemporaryDirectory() as d:
            one, two = os.path.join(d, "one"), os.path.join(d, "two")
            _write(os.path.join(one, "scripts", "app.py"), "def f(x):\n    return x\n")
            run(d, "git", "init", "-q", one)
            self._init(one)
            run(one, "git", "add", "-A")
            run(one, "git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "x")
            self.assertNotIn("_map.", run(one, "git", "ls-files").stdout)
            run(d, "git", "clone", "-q", one, two)
            done = run(two, sys.executable, "-X", "utf8", engine, "gate", "--full")
            self.assertEqual(0, done.returncode, done.stdout + done.stderr)
            self.assertIn("no committed map to check", done.stdout)

    def test_scaffolds_dir_ignore_lock_and_map(self):  # verifies: REQ-INIT-860#CASE-1  # verifies: REQ-INIT-860#CASE-3  # verifies: ARCH-INIT-012#CASE-1
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "scripts", "app.py"), "def f(x):\n    return x\n")
            code, out, reqs_dir = self._init(d)
            self.assertEqual(code, 0)
            self.assertTrue(os.path.isdir(reqs_dir))
            ignore = open(os.path.join(d, ".reqmapignore"), encoding="utf-8").read()
            self.assertIn("scripts/reqmap.py", ignore)
            self.assertTrue(os.path.exists(os.path.join(reqs_dir, "_map.json")))
            self.assertTrue(os.path.exists(os.path.join(reqs_dir, "_map.md")))
            self.assertTrue(os.path.exists(R.lock_path(reqs_dir)))

    def test_drafts_from_existing_code(self):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "app.py"), "x = 1\n")
            _, _, reqs_dir = self._init(d)
            drafts = [n for n in os.listdir(reqs_dir) if n.startswith("DRAFT-")]
            self.assertTrue(drafts)

    def test_selfhost_init_omits_engine_ignore(self):  # verifies: REQ-INIT-860#CASE-5  # verifies: ARCH-INIT-012#CASE-2
        # A self-hosting repo: scripts/reqmap.py carries a tag that resolves to an
        # existing requirement => init must NOT ignore the engine (else it orphans it).
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "requirements", "CORE-X-001.md"),
                   "---\nid: CORE-X-001\nstatus: confirmed\n---\n\n# Cap\n")
            _write(os.path.join(d, "scripts", "reqmap.py"),
                   tag("CORE-X-001") + "\nx = 1\n")
            self._init(d)
            ignore = open(os.path.join(d, ".reqmapignore"), encoding="utf-8").read()
            # No live (uncommented) glob ignoring the engine.
            globs = [ln.strip() for ln in ignore.splitlines()
                     if ln.strip() and not ln.strip().startswith("#")]
            self.assertNotIn("scripts/reqmap.py", globs)
            # And the engine is actually scanned as a member of the resolved requirement.
            members = R.scan_members(d, os.path.join(d, "requirements"))
            self.assertIn("CORE-X-001", members)

    def test_seed_ignores_agent_worktree_copies(self):
        # An isolated-subagent worktree holds a FULL second copy of the repo. Both the
        # older `.worktrees/` and Claude Code's `.claude/worktrees/` must be seeded.
        with tempfile.TemporaryDirectory() as d:
            self._init(d)
            ignore = open(os.path.join(d, ".reqmapignore"), encoding="utf-8").read()
            globs = [ln.strip() for ln in ignore.splitlines()
                     if ln.strip() and not ln.strip().startswith("#")]
            self.assertIn(".worktrees/**", globs)
            self.assertIn(".claude/worktrees/**", globs)

    def test_seeded_ignore_prunes_a_worktree_copy(self):  # verifies: REQ-INIT-860#CASE-4  # verifies: ARCH-INIT-012#CASE-7
        # The copy's tags would otherwise be counted a second time as members.
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "requirements", "CORE-X-001.md"),
                   "---\nid: CORE-X-001\nstatus: confirmed\n---\n\n# Cap\n")
            _write(os.path.join(d, "app.py"), tag("CORE-X-001") + "\n")
            self._init(d)
            for wt in (".worktrees", os.path.join(".claude", "worktrees")):
                _write(os.path.join(d, wt, "wt1", "app.py"), tag("CORE-X-001") + "\n")
            hits = R.scan_members(d, os.path.join(d, "requirements"))["CORE-X-001"]
            self.assertEqual([fp for _role, fp, _ln in hits], ["app.py"])


    def test_does_not_clobber_existing_reqmapignore(self):  # verifies: REQ-INIT-860#CASE-2  # verifies: REQ-INIT-861#CASE-5  # verifies: ARCH-INIT-012#CASE-3
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, ".reqmapignore"), "my-custom-glob/**\n")
            self._init(d)
            kept = open(os.path.join(d, ".reqmapignore"), encoding="utf-8").read()
            self.assertEqual(kept, "my-custom-glob/**\n")  # untouched

    def test_rerun_is_safe(self):  # verifies: REQ-INIT-861#CASE-4
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "app.py"), "x = 1\n")
            self._init(d)
            code, out, _ = self._init(d)   # second run
            self.assertEqual(code, 0)
            self.assertIn("Next: run `reqmap.py gate --risk`", out)

    def test_summary_points_at_next(self):  # verifies: REQ-INIT-861#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "app.py"), "x = 1\n")
            _, out, _ = self._init(d)
            self.assertIn("reqmap.py gate --risk", out)

    def test_empty_extraction_is_distinct(self):  # verifies: REQ-INIT-861#CASE-3  # verifies: ARCH-INIT-012#CASE-6
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "README.txt"), "not code\n")   # nothing extractable
            code, out, reqs_dir = self._init(d)
            self.assertEqual(code, 0)
            self.assertIn("no requirements were extracted", out)
            self.assertIn("requirements/AREA-NAME-NNN.md", out)
            self.assertNotIn("requirement(s) tracked", out)
            self.assertEqual([n for n in os.listdir(reqs_dir) if n.startswith("DRAFT-")], [])

    # --wipe tests
    def test_wipe_deletes_existing_requirements(self):
        with tempfile.TemporaryDirectory() as d:
            req_path = self._req_file(d)
            _write(os.path.join(d, "requirements", "_map.md"), "generated\n")
            _write(os.path.join(d, "app.py"), "def f(): pass\n")
            code, _, _ = self._init(d, wipe=True)
            self.assertEqual(code, 0)
            self.assertFalse(os.path.exists(req_path))       # authored requirement deleted
            self.assertTrue(os.path.exists(                  # generated file stays (or re-created)
                os.path.join(d, "requirements", "_map.md")))

    def test_wipe_strips_tags_from_source(self):
        with tempfile.TemporaryDirectory() as d:
            self._req_file(d)
            _write(os.path.join(d, "app.py"),
                   "def f():  " + tag("CORE-FOO-001") + "\n    pass\n")
            self._init(d, wipe=True)
            with open(os.path.join(d, "app.py"), encoding="utf-8") as f:
                content = f.read()
            # `init --wipe` wipes and then re-initialises, and extraction now links each
            # source to the draft it writes (REQ-INITTAG-1008). So the OLD tag is gone and
            # the only tag left is the fresh DRAFT id — never the requirement just deleted.
            self.assertNotIn("CORE-FOO-001", content)
            self.assertEqual(content.count(_ROLE + ":"), 1)
            self.assertIn("DRAFT-APP", content)
            self.assertIn("def f():", content)               # code line preserved

    def test_wipe_strips_tested_by_tag(self):
        with tempfile.TemporaryDirectory() as d:
            self._req_file(d)
            _write(os.path.join(d, "test_app.py"),
                   "class T:  " + tb_tag("CORE-FOO-001") + "\n    pass\n")
            self._init(d, wipe=True)
            with open(os.path.join(d, "test_app.py"), encoding="utf-8") as f:
                content = f.read()
            # the old link is gone, and drafting never tags a test file (ADR-0107)
            self.assertNotIn("CORE-FOO-001", content)
            self.assertNotIn(_TB_ROLE + ":", content)
            self.assertIn("class T:", content)

    def test_wipe_left_boundary_guard(self):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "app.py"),
                   "# re" + _ROLE + ": CORE-FOO-001\ndef f(): pass\n")
            self._init(d, wipe=True)
            content = open(os.path.join(d, "app.py"), encoding="utf-8").read()
            self.assertIn("re" + _ROLE + ":", content)      # NOT stripped

    def test_wipe_preserves_non_tag_comments(self):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "app.py"),
                   "# regular comment\ndef f(): pass\n")
            self._init(d, wipe=True)
            content = open(os.path.join(d, "app.py"), encoding="utf-8").read()
            self.assertIn("# regular comment", content)

    def test_no_wipe_preserves_requirements(self):  # verifies: REQ-INIT-861#CASE-5
        with tempfile.TemporaryDirectory() as d:
            req_path = self._req_file(d)
            self._init(d, wipe=False)
            self.assertTrue(os.path.exists(req_path))       # untouched without --wipe

    @staticmethod
    def _tree(d):
        """Every file under `d`, relative path -> bytes."""
        out = {}
        for root, _dirs, files in os.walk(d):
            for name in files:
                path = os.path.join(root, name)
                with open(path, "rb") as f:
                    out[os.path.relpath(path, d)] = f.read()
        return out

    def test_a_wipe_dry_run_writes_nothing(self):  # verifies: REQ-INIT-1161#CASE-1
        # tested-by: REQ-INIT-1161 @unit
        with tempfile.TemporaryDirectory() as d:
            self._req_file(d)
            _write(os.path.join(d, "app.py"),
                   "def f():  " + tag("CORE-FOO-001") + "\n    pass\n")
            before = self._tree(d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = R.cmd_init(os.path.join(d, "requirements"), d,
                                  wipe=True, dry_run=True)
            out = buf.getvalue()
            self.assertEqual(0, code)
            self.assertIn("would delete requirements/CORE-FOO-001.md", out)
            self.assertIn("would strip tags from app.py", out)
            self.assertIn("would delete 1 requirement file(s)", out)
            # no .reqmapignore, no plan files, no lock, no map, no stripped tag
            self.assertEqual(before, self._tree(d))

    def test_dry_run_needs_wipe(self):  # verifies: REQ-INIT-1161#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "app.py"), "def f(): pass\n")
            before = self._tree(d)
            for flag in ("dry_run", "apply_it"):
                with redirect_stdout(io.StringIO()):
                    code = R.cmd_init(os.path.join(d, "requirements"), d,
                                      **{flag: True})
                self.assertEqual(2, code, flag)
                self.assertEqual(before, self._tree(d))

    def test_a_failed_delete_stops_before_drafting(self):  # verifies: REQ-INIT-1161#CASE-3
        import reqmap_engine.init as init_mod
        with tempfile.TemporaryDirectory() as d:
            req_path = self._req_file(d)
            _write(os.path.join(d, "app.py"), "def f(): pass\n")
            with mock.patch.object(init_mod.os, "remove",
                                   side_effect=PermissionError("locked")):
                code, out, reqs_dir = self._init(d, wipe=True)
            self.assertEqual(1, code)
            self.assertIn("could not change requirements/CORE-FOO-001.md: locked",
                          out)
            self.assertIn("1 failed", out)
            self.assertTrue(os.path.exists(req_path))
            self.assertEqual([], [n for n in os.listdir(reqs_dir)
                                  if n.startswith("DRAFT-")])

    def test_a_dry_run_that_could_not_read_a_path_exits_1(self):
        import reqmap_engine.init as init_mod
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "app.py"), "def f(): pass\n")
            out = io.StringIO()
            with mock.patch.object(init_mod, "_visible_lines",
                                   side_effect=PermissionError("locked")), \
                    redirect_stdout(out):
                code = R.cmd_init(os.path.join(d, "requirements"), d,
                                  wipe=True, dry_run=True)
            self.assertEqual(1, code)
            self.assertIn("could not change app.py: locked", out.getvalue())

    @staticmethod
    def _cli(*argv):
        old, out, err = sys.argv, io.StringIO(), io.StringIO()
        sys.argv = ["reqmap"] + list(argv)
        try:
            with redirect_stdout(out), redirect_stderr(err):
                rc = R.main()
        finally:
            sys.argv = old
        return rc, out.getvalue(), err.getvalue()

    def test_wipe_apply_is_accepted_and_deletes(self):  # verifies: REQ-INIT-1161#CASE-4
        with tempfile.TemporaryDirectory() as d:
            req_path = self._req_file(d)
            _write(os.path.join(d, "app.py"), "def f(): pass\n")
            rc, _out, err = self._cli("init", "--wipe", "--apply", "--no-site",
                                      "--root", d, "--code", d)
            self.assertEqual(0, rc, err)
            self.assertFalse(os.path.exists(req_path))
            self.assertNotIn("--apply", err)

    def test_a_bare_wipe_only_previews(self):  # verifies: REQ-INIT-1161#CASE-5
        with tempfile.TemporaryDirectory() as d:
            self._req_file(d)
            _write(os.path.join(d, "app.py"), "def f(): pass\n")
            before = self._tree(d)
            rc, out, err = self._cli("init", "--wipe", "--no-site",
                                     "--root", d, "--code", d)
            self.assertEqual(1, rc, err)
            self.assertEqual(before, self._tree(d))
            self.assertIn("would delete requirements/CORE-FOO-001.md", out)
            self.assertIn("--apply", err)

    def test_dry_run_and_apply_together_are_refused(self):  # verifies: REQ-INIT-1161#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "app.py"), "def f(): pass\n")
            before = self._tree(d)
            with redirect_stdout(io.StringIO()):
                code = R.cmd_init(os.path.join(d, "requirements"), d, wipe=True,
                                  dry_run=True, apply_it=True)
            self.assertEqual(2, code)
            self.assertEqual(before, self._tree(d))

    @unittest.skipUnless(os.path.exists(R._viewer_template_path()), "viewer template not vendored")
    def test_completed_init_leaves_html_md_map_and_lock(self):  # verifies: ARCH-INIT-012#CASE-4
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "app.py"), "x = 1\n")
            code, _, reqs_dir = self._init(d)
            self.assertEqual(code, 0)
            for name in ("_map.html", "_map.md"):
                self.assertTrue(os.path.isfile(os.path.join(reqs_dir, name)), name)
            self.assertTrue(os.path.isfile(R.lock_path(reqs_dir)))
            rc, out, err = self._cli("gate", "--full", "--root", d, "--code", d)
            self.assertEqual(0, rc, out + err)
            self.assertIn("map is fresh", out)

    def test_drafts_and_summary_names_tracked_count_and_next_step(self):  # verifies: ARCH-INIT-012#CASE-5
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "app.py"), "def f(x):\n    return x\n")
            code, out, reqs_dir = self._init(d)
            self.assertEqual(code, 0)
            self.assertTrue([n for n in os.listdir(reqs_dir) if n.startswith("DRAFT-")])
            n = len(R.load_requirements(reqs_dir))
            self.assertIn("reqmap initialized — %d requirement(s) tracked" % n, out)
            self.assertIn("reqmap.py gate --risk", out.split("tracked", 1)[1])


class StripLineTag(unittest.TestCase):  # tested-by: ARCH-INIT-012
    """_strip_line_tag strips only a genuine tag comment, never prose/headings
    that merely mention the tagging convention (regression for the init --wipe
    data-loss bugs: prose/heading truncation and dangling bare markers)."""

    _CID = "AREA-NAME-001"

    def _line(self, prefix):
        return "{}{}: {}".format(prefix, _ROLE, self._CID)

    def test_wipe_keeps_code_around_comments_and_text_inside_strings(self):
        # verifies: REQ-INIT-1161#CASE-4
        with tempfile.TemporaryDirectory() as d:
            cases = {
                "a.cpp": ("int f() { /* implements: X-1 */ return 42; }",
                          "int f() {  return 42; }"),
                "b.html": ("<!-- implements: X-1 --><h1>Hello</h1>", "<h1>Hello</h1>"),
                "c.py": ('s = "# implements: X-1"  # implements: Y-1',
                         's = "# implements: X-1"'),
                "d.py": ('s = """start\n# implements: X-1"""  # implements: Y-1',
                         's = """start\n# implements: X-1"""'),
                "e.cpp": ("int/* implements: X-1 */x;", "int x;"),
                "f.cpp": ('const char *s = "// implements: X-1";',
                          'const char *s = "// implements: X-1";'),
            }
            for name, (source, _) in cases.items():
                _write(os.path.join(d, name), source + "\n")
            for preview in (True, False):
                with redirect_stdout(io.StringIO()):
                    self.assertEqual(R._wipe(os.path.join(d, "requirements"), d, preview), 0)
                for name, (source, expected) in cases.items():
                    with open(os.path.join(d, name), encoding="utf-8") as f:
                        self.assertEqual(f.read(), (source if preview else expected) + "\n", name)

    def test_wipe_strips_inner_comment_lines_and_paired_tags(self):
        # verifies: REQ-INIT-1161#CASE-6
        impl, test = tag("X-1").lstrip("# "), tb_tag("Y-2").lstrip("# ")
        cases = {
            "a.js": ("/**\n * {}\n */\nf();\n".format(impl), "/**\n *\n */\nf();\n"),
            "b.c": ("/*\n   {}\n*/\nint x;\n".format(impl), "/*\n*/\nint x;\n"),
            "c.html": ("<!--\n{}\n-->\n<p/>\n".format(impl), "<!--\n-->\n<p/>\n"),
            "d.py": ("# {} {}\nx = 1\n".format(impl, test), "x = 1\n"),
            "e.py": ("x = 1  # {}, {}\n".format(impl, test), "x = 1\n"),
            "f.js": ("/** {} */\nf();\n".format(impl), "f();\n"),
            "g.c": ("/*! {} */ int x;\n".format(impl), " int x;\n"),
            "h.rs": ("//! {}\nfn f() {{}}\n".format(impl), "fn f() {}\n"),
        }
        with tempfile.TemporaryDirectory() as d:
            for name, (source, _) in cases.items():
                _write(os.path.join(d, name), source)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(R._wipe(os.path.join(d, "requirements"), d), 0)
            for name, (_, expected) in cases.items():
                self.assertEqual(expected, _text(d, name), name)

    def test_wipe_strips_a_utf16_file_and_keeps_its_encoding(self):
        # verifies: REQ-INIT-1161#CASE-6
        for name, bom, codec in (("le.mq4", b"\xff\xfe", "utf-16-le"),
                                 ("be.mq4", b"\xfe\xff", "utf-16-be")):
            with tempfile.TemporaryDirectory() as d:
                path = os.path.join(d, name)
                with open(path, "wb") as f:
                    f.write(bom + ("int x; // " + tag("X-1").lstrip("# ")
                                   + "\r\nint y;\r\n").encode(codec))
                with mock.patch.object(R.cfg, "CODE_EXTS", (".mq4",)), \
                        redirect_stdout(io.StringIO()):
                    self.assertEqual(R._wipe(os.path.join(d, "requirements"), d), 0)
                with open(path, "rb") as f:
                    self.assertEqual(bom + "int x;\r\nint y;\r\n".encode(codec), f.read())

    def test_strips_trailing_code_comment(self):
        self.assertEqual(R._strip_line_tag(self._line("def f():  # ") + "\n"),
                         "def f():\n")

    def test_strips_pure_comment_line(self):
        self.assertEqual(R._strip_line_tag(self._line("# ") + "\n"), "\n")

    def test_strips_html_comment_line(self):
        self.assertEqual(R._strip_line_tag("<!-- {}: {} -->\n".format(_ROLE, self._CID)),
                         "\n")

    def test_preserves_prose_heading_mention(self):
        # a heading that documents the convention must survive --wipe intact
        line = "# How {}: {} tags work\n".format(_ROLE, self._CID)
        self.assertEqual(R._strip_line_tag(line), line)

    def test_preserves_prose_html_mention(self):
        line = "<!-- note --> tag {}: {} is required <!-- end -->\n".format(_ROLE, self._CID)
        self.assertEqual(R._strip_line_tag(line), line)

    def test_markdown_heading_tag_leaves_no_dangling_marker(self):
        # `## implements: X` is a pure tag heading — removed whole, never left as '#'
        out = R._strip_line_tag("## {}: {}\n".format(_ROLE, self._CID))
        self.assertEqual(out, "\n")
        self.assertNotIn("#", out)

    def test_banner_comment_removed_whole(self):
        self.assertEqual(R._strip_line_tag("//// {}: {}\n".format(_ROLE, self._CID)),
                         "\n")

    def test_no_tag_unchanged(self):
        self.assertEqual(R._strip_line_tag("def f(): pass\n"), "def f(): pass\n")


class ParseTodos(unittest.TestCase):  # tested-by: REQ-TODODETAIL-1096
    def test_indented_lines_become_detail(self):  # verifies: REQ-TODODETAIL-1096#CASE-1  # verifies: REQ-TODODETAIL-1096#CASE-3
        text = ("## v3.2.0\n"
                "- [ ] `P1` **Export drops a column** | lane: bug\n"
                "  The header row is written twice.\n"
                "    src/export.py:88\n"
                "- [ ] Next item\n"
                "Prose under no item.\n"
                "  not detail of anything\n")
        todos = R._parse_todos_from_text(text)
        self.assertEqual(todos[0]["name"], "`P1` **Export drops a column**")
        self.assertEqual(todos[0]["lane"], "bug")
        self.assertEqual(todos[0]["detail"],
                         "The header row is written twice.\n  src/export.py:88")
        self.assertNotIn("detail", todos[1])

    def test_a_bom_or_non_utf8_plan_is_still_read(self):
        # A cp1252 byte ended `sync` with a traceback; a BOM hid the first heading.
        with tempfile.TemporaryDirectory() as d:
            for prefix, item in ((b"\xef\xbb\xbf", b"plain"), (b"", b"caf\xe9")):
                for name, head in (("TODO.md", b"## v1.0\n"), ("ROADMAP.md", b"## Now\n")):
                    with open(os.path.join(d, name), "wb") as f:
                        f.write(prefix + head + b"- [ ] " + item + b"\n")
                self.assertEqual(1, len(R._parse_todos(d)), item)
                self.assertEqual(1, len(R._read_roadmap(d)), item)
                self.assertEqual("v1.0", R._roadmap_signals(d)["newest_milestone"], item)

    def test_pipe_inside_title_stays_in_the_name(self):  # verifies: REQ-TODODETAIL-1096#CASE-2
        todos = R._parse_todos_from_text(
            "## v3.2.0\n- [ ] Split on `a|b` in the parser\n"
            "- [ ] Escape `x|y` | lane: bug | req: REQ-X-001\n")
        self.assertEqual(todos[0]["name"], "Split on `a|b` in the parser")
        self.assertEqual(todos[0]["lane"], "feature")
        self.assertEqual(todos[1]["name"], "Escape `x|y`")
        self.assertEqual(todos[1]["lane"], "bug")

    def test_a_word_and_colon_after_a_pipe_is_metadata(self):  # verifies: REQ-TODODETAIL-1096#CASE-2
        # The documented edge: the rule is "starts with a word and a colon",
        # so `a|b: c` reads `b: c` as metadata and the name is cut at the pipe.
        todos = R._parse_todos_from_text("## v3.2.0\n- [ ] Split on a|b: c\n")
        self.assertEqual(todos[0]["name"], "Split on a")

    def test_only_the_lane_key_sets_the_lane(self):
        todos = R._parse_todos_from_text("## v3.2.0\n- [ ] Fly | airplane: jet\n")
        self.assertEqual("feature", todos[0]["lane"])

    def test_basic_items(self):
        text = (
            "# TODO\n\n"
            "## v1.14\n"
            "- [ ] Feature A | lane: feature\n"
            "- [x] Done item | lane: ops\n\n"
            "## v1.15\n"
            "- [ ] Feature B\n"
        )
        todos = R._parse_todos_from_text(text)
        self.assertEqual(len(todos), 3)
        self.assertEqual(todos[0], {"name": "Feature A",  "lane": "feature", "milestone": "v1.14", "done": False})
        self.assertEqual(todos[1], {"name": "Done item",  "lane": "ops",     "milestone": "v1.14", "done": True})
        self.assertEqual(todos[2], {"name": "Feature B",  "lane": "feature", "milestone": "v1.15", "done": False})

    def test_bug_lane_parses_and_legacy_lanes_still_do(self):
        todos = R._parse_todos_from_text("## v2.0\n- [ ] Crash on empty stdin | lane: bug\n"
                                         "- [ ] Old style | lane: ops\n- [ ] Bare item\n")
        self.assertEqual([t["lane"] for t in todos], ["bug", "ops", "feature"])

    def test_missing_file_returns_empty(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(R._parse_todos(d), [])

    def test_milestone_in_node(self):
        """_build_map_data emits milestone field on each node."""
        with tempfile.TemporaryDirectory() as tmp:
            req_dir = os.path.join(tmp, "requirements")
            os.makedirs(req_dir)
            _write(os.path.join(req_dir, "REQ-A-001.md"),
                   "---\nid: REQ-A-001\nstatus: confirmed\nlayer: feature\nmilestone: v1.14\n---\n\n# Title\n")
            reqs = R.load_requirements(req_dir)
            members = R.scan_members(tmp)
            data = R._build_map_data(reqs, members)
            node = next(n for n in data["nodes"] if n["id"] == "REQ-A-001")
            self.assertEqual(node["milestone"], "v1.14")

    def test_todos_in_json_text(self):
        """_build_json_text includes todos key."""
        data = {"nodes": [], "edges": [], "repo": None,
                "todos": [{"name": "X", "lane": "feature", "milestone": "v1.14", "done": False}]}
        payload = json.loads(R._build_json_text(data))
        self.assertEqual(payload["todos"][0]["name"], "X")

    def test_milestone_heading_with_annotation(self):
        """A milestone heading carrying a trailing annotation still registers and
        keeps its items (#10) — e.g. `## v2.8 (deferred — demand-gated)`."""
        text = ("## v2.8 (deferred — demand-gated)\n"
                "- [ ] MCP server | lane: feature\n")
        todos = R._parse_todos_from_text(text)
        self.assertEqual(len(todos), 1)
        self.assertEqual(todos[0]["milestone"], "v2.8")
        self.assertEqual(todos[0]["name"], "MCP server")


class Lint(unittest.TestCase):  # tested-by: ARCH-LINT-014  # tested-by: ARCH-LINTCHECKS-025  # tested-by: REQ-LINT-863  # tested-by: REQ-LINT-864  # tested-by: REQ-LINTCHECKS-865  # tested-by: REQ-LINTCHECKS-866  # tested-by: REQ-LINTCHECKS-868  # tested-by: REQ-LINTCHECKS-869
    CONTRACT = "## WHAT — Contract (normative)"
    ACCEPT = "## HOW — Acceptance (= tests)"

    def _lint(self, reqs, strict=False):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = R.cmd_lint(R.Workspace(reqs), strict)
        return code, buf.getvalue()

    def _req(self, status, body):
        return {"meta": {"status": status}, "body": body}

    def _body(self, contract="- ok.\n", acceptance="- ok.\n"):
        return "# T\n\n{}\n{}\n{}\n{}\n".format(self.CONTRACT, contract, self.ACCEPT, acceptance)

    def test_missing_acceptance_section_is_error(self):  # verifies: ARCH-LINT-014#CASE-1  # verifies: REQ-LINT-863#CASE-4  # verifies: REQ-LINT-863#CASE-5
        body = "# T\n\n{}\n- the contract.\n".format(self.CONTRACT)  # no acceptance heading
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", body))
        self.assertIn(("error", "missing-section"),
                      [(f["severity"], f["check"]) for f in fs])

    def test_over_scoped_fires_only_on_both_ceilings(self):  # composite cohesion signal  # verifies: REQ-LINTCHECKS-866#CASE-3
        big_contract = "".join("- clause {}.\n".format(i) for i in range(R.LINT_CONTRACT_MAX + 1))
        big_ac = "".join("- AC {}.\n".format(i) for i in range(R.LINT_AC_MAX + 1))
        small_ac = "".join("- AC {}.\n".format(i) for i in range(3))
        over = R.lint_requirement("REQ-BIG-001", self._req("confirmed", self._body(big_contract, big_ac)))
        self.assertIn("over-scoped", [f["check"] for f in over])             # both ceilings => fires
        one = R.lint_requirement("REQ-OK-001", self._req("confirmed", self._body(big_contract, small_ac)))
        self.assertNotIn("over-scoped", [f["check"] for f in one])           # only one ceiling => silent

    def test_over_scoped_counts_groups_not_clauses(self):  # verifies: REQ-LINTCHECKS-866#CASE-4
        # the atomic voice multiplies bullets without widening scope: a grouped contract
        # is measured by its groups, so splitting one clause into three stays silent
        big_ac = "".join("- AC {}.\n".format(i) for i in range(R.LINT_AC_MAX + 1))
        grouped = ""
        for g in range(3):                                   # 3 groups, well under the ceiling
            grouped += "**Group {}**\n".format(g)
            for c in range(R.LINT_CONTRACT_MAX):             # but 30 clauses in total
                grouped += "- `cmd` does thing {}-{}.\n".format(g, c)
        fs = R.lint_requirement("REQ-G-001", self._req("confirmed", self._body(grouped, big_ac)))
        self.assertNotIn("over-scoped", [f["check"] for f in fs])
        # an UNGROUPED contract still falls back to counting clauses, as it always did
        flat = "".join("- `cmd` does thing {}.\n".format(i) for i in range(R.LINT_CONTRACT_MAX + 1))
        flat_fs = R.lint_requirement("REQ-F-001", self._req("confirmed", self._body(flat, big_ac)))
        self.assertIn("over-scoped", [f["check"] for f in flat_fs])

    def test_empty_section_flags_contentless_heading(self):  # verifies: ARCH-LINT-014#CASE-3  # verifies: REQ-LINT-863#CASE-6
        empty = "# T\n\n{}\n{}\n".format(self.CONTRACT, self.ACCEPT)         # both headings, no content
        fs = R.lint_requirement("REQ-E-001", self._req("confirmed", empty))
        self.assertIn("empty-section", [f["check"] for f in fs])
        self.assertNotIn("empty-section",                                    # content present => silent
                         [f["check"] for f in R.lint_requirement("REQ-F-001", self._req("confirmed", self._body()))])

    def test_file_spread_warns_across_many_files(self):  # validates the positive branch via a synthetic multi-file fixture  # verifies: REQ-LINTCHECKS-866#CASE-5  # verifies: REQ-LINTCHECKS-866#CASE-6
        r = self._req("confirmed", self._body())
        spread = [("implements", "x/a.py", 1), ("implements", "y/b.py", 2), ("implements", "z/c.py", 3)]
        self.assertIn("file-spread", [f["check"] for f in R.lint_requirement("REQ-D-001", r, spread)])
        # three files in one directory are one place to read (ADR-0042)
        pkg = [("implements", "pkg/a.py", 1), ("implements", "pkg/b.py", 2), ("implements", "pkg/c.py", 3)]
        self.assertNotIn("file-spread", [f["check"] for f in R.lint_requirement("REQ-H-001", r, pkg)])
        two = spread[:2] + [("tested-by", "z/c.py", 3)]
        self.assertNotIn("file-spread", [f["check"] for f in R.lint_requirement("REQ-T-001", r, two)])
        # implements within a single file (tested-by files don't count) => silent in single-file repos
        one = [("implements", "a.py", 1), ("implements", "a.py", 9), ("tested-by", "t.py", 1)]
        self.assertNotIn("file-spread", [f["check"] for f in R.lint_requirement("REQ-E-001", r, one)])
        # no member data supplied => check is skipped
        self.assertNotIn("file-spread", [f["check"] for f in R.lint_requirement("REQ-G-001", r)])

    def test_draft_is_out_of_scope(self):  # verifies: ARCH-LINT-014#CASE-2  # verifies: REQ-LINT-863#CASE-3
        long_sent = " ".join(["word"] * 50) + "."
        reqs = {"DRAFT-X-001": self._req("draft", self._body(contract="- " + long_sent + "\n"))}
        code, out = self._lint(reqs)
        self.assertEqual(code, 0)
        self.assertNotIn("DRAFT-X-001", out)   # drafts are not linted

    def test_a_long_two_sentence_bullet_is_not_statement_too_long(self):
        # the dimension split: 24 words across two sentences used to fire. Word count is
        # `statement-size`'s job now, so this bullet is silent.
        stmt = "- It creates the folder. " + " ".join(["word"] * 20) + " now."
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", self._body(contract=stmt + "\n")))
        self.assertFalse(any(f["check"] == "statement-too-long" for f in fs))

    def test_statement_too_long_allows_three_sentences(self):
        # the authoring rule: a clause may hold two or three sentences.
        stmt = ("- `init` creates the folder. The folder holds the lock. "
                "The lock records one hash per requirement.")
        self.assertEqual(len(R._sentences(stmt[2:])), 3)
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", self._body(contract=stmt + "\n")))
        self.assertFalse(any(f["check"] == "statement-too-long" for f in fs))

    def test_statement_too_long_fires_on_a_fourth_sentence(self):  # verifies: REQ-LINTCHECKS-865#CASE-1  # verifies: ARCH-LINTCHECKS-025#CASE-1
        stmt = ("- `init` creates the folder. The folder holds the lock. "
                "The lock records one hash per requirement. The hash is the contract.")
        self.assertEqual(len(R._sentences(stmt[2:])), 4)
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", self._body(contract=stmt + "\n")))
        hits = [f for f in fs if f["check"] == "statement-too-long"]
        self.assertTrue(hits)
        self.assertEqual(hits[0]["severity"], "warn")
        self.assertIn("4 sentences", hits[0]["detail"])

    def test_stacked_conditions_warns(self):  # verifies: REQ-LINTCHECKS-865#CASE-2
        line = "- It shall do A and B and C and D."
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", self._body(contract=line + "\n")))
        self.assertTrue(any(f["check"] == "stacked-conditions" for f in fs))

    def _checks(self, **sections):
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", self._body(**sections)))
        return [f["check"] for f in fs]

    def test_the_criteria_and_scope_limits_are_the_documented_ones(self):
        many = lambda n: "".join("- The item {}.\n".format(i) for i in range(n))
        count = {"ac-count-low", "ac-count-high"}
        for n, want in ((2, {"ac-count-low"}), (3, set()), (7, set()), (8, {"ac-count-high"})):
            self.assertEqual(want, count & set(self._checks(acceptance=many(n))), n)
        self.assertNotIn("over-scoped", self._checks(contract=many(10), acceptance=many(8)))
        self.assertIn("over-scoped", self._checks(contract=many(11), acceptance=many(8)))

    def test_each_empty_section_is_named(self):
        for part, name in (("contract", "Description"), ("acceptance", "Cases")):
            fs = R.lint_requirement("REQ-X-001", self._req("confirmed", self._body(**{part: ""})))
            self.assertEqual([("warn", "'## {}'".format(name))], [
                (f["severity"], f["detail"].split(" section")[0])
                for f in fs if f["check"] == "empty-section"])

    def test_every_status_but_draft_is_linted(self):
        for status, linted in (("baseline", True), ("implemented", True), ("confirmed", True),
                               ("draft", False)):
            _, out = self._lint({"REQ-X-001": self._req(status, "# T\n")})
            self.assertEqual(linted, "REQ-X-001" in out, status)

    def test_strict_promotes_the_four_structural_warnings_only(self):
        found = {}
        for check in ("ac-count-high", "over-scoped", "atomic-story-overlong",
                      "atomic-bullet-then-mismatch", "vague-term"):
            fs = []
            finding = {"severity": "warn", "check": check, "detail": "x"}
            with mock.patch.object(R.lint, "lint_requirement", return_value=[finding]), \
                    redirect_stdout(io.StringIO()):
                code = R.cmd_lint(R.Workspace({"REQ-X-001": self._req("confirmed", "")}),
                                  strict=True, findings=fs)
            found[check] = (code, fs[0]["severity"])
        self.assertEqual((0, "warn"), found.pop("vague-term"))
        self.assertEqual({(1, "error")}, set(found.values()), found)

    def test_the_run_reads_where_the_members_are(self):
        members = {"REQ-X-001": [("implements", d + "/a.py", 1) for d in "xyz"]}
        out = io.StringIO()
        with redirect_stdout(out):
            R.cmd_lint(R.Workspace({"REQ-X-001": self._req("confirmed", self._body())}, members))
        self.assertIn("file-spread", out.getvalue())

    def test_a_story_may_say_must(self):
        body = ("# T\n\n> The user must see the total.\n\nScenario: it runs\n"
                "  Given a cart\n  When it opens\n  Then the total shows\n")
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", body))
        self.assertNotIn("redundant-modal", [f["check"] for f in fs])

    def test_a_code_span_that_wraps_is_still_code(self):
        prose = {"stacked-conditions", "vague-term", "redundant-modal"}
        inside = "- The tool runs `x and y and\n  z and robust and shall` each time.\n"
        self.assertEqual(set(), prose & set(self._checks(contract=inside)))
        between = "- The tool runs `x\n  y` and a robust `z` tool.\n"
        self.assertEqual({"vague-term"}, prose & set(self._checks(contract=between)))
        next_bullet = "- A stray ` mark.\n- The robust `z` tool.\n"
        self.assertEqual({"vague-term"}, prose & set(self._checks(contract=next_bullet)))

    def test_a_comment_opener_written_as_code_hides_no_clause(self):
        text = "- The scan reads `<!--` as an opener.\n- The robust tool runs.\n"
        self.assertIn("vague-term", self._checks(contract=text))
        self.assertNotIn("vague-term", self._checks(
            contract="- `f` runs. <!-- a `b`\n  robust -->\n"))

    def test_a_table_row_and_a_heading_are_not_prose(self):
        text = "- `f` runs.\n| a and b and c and robust |\n### a and b and c and robust\n"
        self.assertFalse({"stacked-conditions", "vague-term"} & set(self._checks(contract=text)))

    def test_two_joins_are_not_stacked(self):
        self.assertNotIn("stacked-conditions", self._checks(contract="- `f` runs A or B and C.\n"))
        self.assertIn("stacked-conditions", self._checks(contract="- `f` runs A or B and C or D.\n"))

    def test_stacked_conditions_fires_without_a_modal_keyword(self):  # verifies: REQ-LINTCHECKS-865#CASE-3
        self.assertIn("stacked-conditions", self._checks(
            acceptance="- the folder and the lock and the map and the summary exist.\n"))
        # plain present tense, no 'shall'/'must' anywhere: the check must still fire
        line = "- `init` creates the folder and the lock and the map and the summary."
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", self._body(contract=line + "\n")))
        self.assertTrue(any(f["check"] == "stacked-conditions" for f in fs))

    def test_anonymous_subject_warns_on_unnamed_it(self):  # verifies: REQ-LINT-863#CASE-4  # verifies: REQ-LINT-864#CASE-4  # verifies: REQ-LINTCHECKS-865#CASE-4
        fs = R.lint_requirement(
            "REQ-X-001", self._req("confirmed", self._body(contract="- It creates the folder.\n")))
        hits = [f for f in fs if f["check"] == "anonymous-subject"]
        self.assertTrue(hits)
        self.assertEqual(hits[0]["severity"], "warn")

    def test_anonymous_subject_silent_when_the_subject_is_named(self):
        fs = R.lint_requirement(
            "REQ-X-001", self._req("confirmed", self._body(contract="- `init` creates the folder.\n")))
        self.assertFalse(any(f["check"] == "anonymous-subject" for f in fs))

    def test_anonymous_subject_is_contract_only(self):  # verifies: REQ-LINTCHECKS-865#CASE-5
        # Acceptance prose legitimately says "it" in a Then clause; only the Contract is policed
        fs = R.lint_requirement(
            "REQ-X-001", self._req("confirmed", self._body(acceptance="- It returns an empty dict.\n")))
        self.assertFalse(any(f["check"] == "anonymous-subject" for f in fs))

    def test_abbreviations_and_code_spans_end_no_sentence(self):  # verifies: REQ-LINTCHECKS-865#CASE-6
        text = ("`init` writes one file, e.g. `_config.json`, i.e. the config, vs. a folder, "
                "cf. `seed`, etc. on the first run. Run `a. B. c. D.` once.")
        self.assertEqual(len(R._sentences(text)), 2)
        fs = R.lint_requirement(
            "REQ-X-001", self._req("confirmed", self._body(contract="- " + text + "\n")))
        self.assertFalse(any(f["check"] == "statement-too-long" for f in fs))

    def test_stacked_conditions_ignores_joins_inside_code_spans(self):  # verifies: REQ-LINTCHECKS-865#CASE-7
        line = "- `init` reads `a and b or c and d` and stops.\n"
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", self._body(contract=line)))
        self.assertFalse(any(f["check"] == "stacked-conditions" for f in fs))

    def test_anonymous_subject_ignores_a_word_starting_with_it(self):
        # 'Items' / 'Iterating' must not be read as the pronoun
        fs = R.lint_requirement(
            "REQ-X-001", self._req("confirmed", self._body(contract="- Items are sorted.\n")))
        self.assertFalse(any(f["check"] == "anonymous-subject" for f in fs))

    # These three probe `_prose_lint`'s fence and section handling, not any one check.
    # They used `long-sentence` as the probe until it was retired; `stacked-conditions`
    # reads the same source and fires deterministically on three and/or joins.
    PROBE = "a and b and c and d."

    def test_code_fence_line_not_flagged(self):  # verifies: ARCH-LINT-014#CASE-4
        accept = "```\n" + self.PROBE + "\n```\n"
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", self._body(acceptance=accept)))
        self.assertFalse(any(f["check"] == "stacked-conditions" for f in fs))

    def test_in_fence_heading_does_not_disable_linter(self):  # bug-hunt #10/#14
        # a '## ' comment INSIDE a fence must not be read as a heading and silently
        # disable the linter for the rest of the section
        accept = "```\n## not a heading\n```\n" + self.PROBE + "\n"
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", self._body(acceptance=accept)))
        self.assertTrue(any(f["check"] == "stacked-conditions" for f in fs))

    def test_lint_prose_first_section_only(self):  # bug-hunt #1  # verifies: REQ-LINT-864#CASE-1
        long_sent = " ".join(["word"] * 50) + "."
        body = ("# T\n\n## WHAT — Contract\n- short.\n\n"
                "## Notes — contract addendum\n- " + long_sent + "\n")
        self.assertEqual(R._prose_lint(body, "contract"), ["short."])

    def test_lint_prose_keeps_option_flag_hyphen(self):  # bug-hunt #13
        body = "## WHAT — Contract\n--strict makes it fail.\n"
        self.assertEqual(R._prose_lint(body, "contract"), ["--strict makes it fail."])

    def test_strict_zero_on_warnings_only(self):  # verifies: ARCH-LINT-014#CASE-5
        long_sent = " ".join(["word"] * 40) + "."
        reqs = {"REQ-X-001": self._req("confirmed", self._body(contract="- " + long_sent + "\n"))}
        code, out = self._lint(reqs, strict=True)
        self.assertEqual(code, 0)   # warnings never fail --strict
        self.assertIn("warn  ac-count-low", out)

    def test_strict_nonzero_on_missing_section(self):  # verifies: ARCH-LINT-014#CASE-6  # verifies: REQ-LINT-864#CASE-6
        body = "# T\n\n{}\n- the contract.\n".format(self.CONTRACT)  # no acceptance
        reqs = {"REQ-X-001": self._req("confirmed", body)}
        code, _ = self._lint(reqs, strict=True)
        self.assertEqual(code, 1)

    def test_atomic_bullet_then_mismatch_is_strict_promoted(self):
        # 3-bullet story, 1 Then: warn on plain lint, promoted to error under --strict —
        # STRICT_PROMOTE is the mechanism, not an unconditional error severity.
        body = ("# T\n\n> The refresh does three things:\n> - clears the cache\n"
                "> - reloads the index\n> - re-renders the view\n\n"
                "Scenario: a refresh clears the cache\n  Given  a stale cache\n"
                "  When   refresh runs\n  Then   the cache is cleared\n\n"
                "## Members in code (auto)\n")
        reqs = {"REQ-X-001": self._req("confirmed", body)}
        code, _ = self._lint(reqs, strict=False)
        self.assertEqual(code, 0)
        code, _ = self._lint(reqs, strict=True)
        self.assertEqual(code, 1)

    def test_statement_too_long_warns_on_multi_sentence_bullet(self):
        # four sentences in one bullet → a stacked statement (atomicity smell)
        stmt = "- It shall do the first thing. Then it waits. Then it retries. Then it acts."
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", self._body(contract=stmt + "\n")))
        hits = [f for f in fs if f["check"] == "statement-too-long"]
        self.assertTrue(hits)
        self.assertEqual(hits[0]["severity"], "warn")
        self.assertIn("sentences", hits[0]["detail"])

    def test_statement_too_long_silent_on_single_long_sentence(self):
        # sentence COUNT is the only dimension: one sentence is one sentence, however long.
        # Its length is `statement-size`'s business, at 150 words per clause.
        one = "- " + " ".join(["word"] * 40) + "."
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", self._body(contract=one + "\n")))
        self.assertFalse(any(f["check"] == "statement-too-long" for f in fs))

    def test_ac_count_low_warns(self):  # verifies: REQ-LINTCHECKS-866#CASE-1  # verifies: ARCH-LINTCHECKS-025#CASE-2
        body = self._body(contract="- ok.\n", acceptance="- only one AC.\n")
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", body))
        self.assertTrue(any(f["check"] == "ac-count-low" for f in fs))

    def test_ac_count_high_warns(self):  # verifies: REQ-LINTCHECKS-866#CASE-2
        accept = "".join("- AC number {}.\n".format(i) for i in range(8))  # 8 > 7
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", self._body(acceptance=accept)))
        self.assertTrue(any(f["check"] == "ac-count-high" for f in fs))

    def test_ac_count_clean_in_band(self):
        accept = "".join("- AC number {}.\n".format(i) for i in range(4))  # 4 in [3,7]
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", self._body(acceptance=accept)))
        self.assertFalse(any(f["check"].startswith("ac-count") for f in fs))

    def test_count_ac_handles_labeled_blocks(self):
        body = ("# T\n\n## HOW — Acceptance (= tests)\n"
                "AC-1\n  Given x\n  When y\n  Then z\n"
                "AC-2\n  Given a\n  When b\n  Then c\n")
        self.assertEqual(R._count_ac(body), 2)

    def test_vague_term_warns(self):  # verifies: REQ-LINTCHECKS-868#CASE-1  # verifies: REQ-LINTCHECKS-868#CASE-3  # verifies: ARCH-LINTCHECKS-025#CASE-4
        body = self._body(contract="- It shall be appropriate and user-friendly.\n")
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", body))
        vague = [f for f in fs if f["check"] == "vague-term"]
        self.assertEqual(len(vague), 2)            # 'appropriate' + 'user-friendly'
        twice = "- The appropriate log is user-friendly.\n- An Appropriate log.\n"
        self.assertEqual(2, self._checks(contract=twice).count("vague-term"))
        self.assertEqual(vague[0]["severity"], "warn")

    def test_vague_term_skips_code_spans(self):  # verifies: REQ-LINTCHECKS-868#CASE-2  # verifies: ARCH-LINTCHECKS-025#CASE-4
        # a backticked identifier that happens to contain a vague word is not flagged
        body = self._body(contract="- It shall return `fast_path` within the limit.\n")
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", body))
        self.assertFalse(any(f["check"] == "vague-term" for f in fs))

    def test_vague_term_silent_on_precise_bullet(self):
        body = self._body(contract="- It shall return HTTP 200 within 2 seconds.\n")
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", body))
        self.assertFalse(any(f["check"] == "vague-term" for f in fs))

    def test_redundant_modal_warns(self):  # verifies: REQ-LINTCHECKS-869#CASE-1  # verifies: REQ-LINTCHECKS-869#CASE-3  # verifies: ARCH-LINTCHECKS-025#CASE-5
        body = self._body(contract="- The system shall log the event and must retry once.\n")
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", body))
        modal = [f for f in fs if f["check"] == "redundant-modal"]
        self.assertEqual(len(modal), 2)          # 'shall' + 'must'
        twice = "- The log shall open and must close.\n- The log Shall stay.\n"
        self.assertEqual(2, self._checks(contract=twice).count("redundant-modal"))
        self.assertEqual(modal[0]["severity"], "warn")

    def test_redundant_modal_skips_code_spans(self):  # verifies: REQ-LINTCHECKS-869#CASE-2
        # a backticked identifier that happens to contain the word is not flagged
        body = self._body(contract="- `shall_retry` controls whether the job repeats.\n")
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", body))
        self.assertFalse(any(f["check"] == "redundant-modal" for f in fs))

    def test_redundant_modal_silent_on_present_tense(self):
        body = self._body(contract="- The system logs the event and retries once.\n")
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", body))
        self.assertFalse(any(f["check"] == "redundant-modal" for f in fs))

    # bug: vague-term/redundant-modal hardcoded the literal "contract" label instead of
    # iterating CONTRACT_LABELS, so both checks were dead code on any requirement using
    # the CURRENT `## Description` heading (self.CONTRACT/self.ACCEPT above are the
    # legacy spelling, which is why the tests above never caught this).
    def test_vague_term_fires_under_current_description_heading(self):
        body = ("# T\n\n## Description\n- It shall be appropriate and user-friendly.\n\n"
                "## Cases (= tests)\n- ok.\n")
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", body))
        vague = [f for f in fs if f["check"] == "vague-term"]
        self.assertEqual(len(vague), 2)            # 'appropriate' + 'user-friendly'

    def test_redundant_modal_fires_under_current_description_heading(self):
        body = ("# T\n\n## Description\n- The system shall log the event and must retry once.\n\n"
                "## Cases (= tests)\n- ok.\n")
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", body))
        modal = [f for f in fs if f["check"] == "redundant-modal"]
        self.assertEqual(len(modal), 2)            # 'shall' + 'must'


FAKE_CLAUDE = "/usr/bin/claude"   # a `claude` on PATH, so the subprocess mocks are reached


class Translate(unittest.TestCase):  # tested-by: ARCH-TRANSLATE-044  # tested-by: REQ-TRANSLATE-937  # tested-by: REQ-TRANSLATE-938
    RO_BODY = ("# Titlu în română\n\n"
               "> Aici explicăm de ce această cerință există și ce problemă rezolvă.\n\n"
               "## WHAT — Contract (normative)\n"
               "- Sistemul calculează suma `TOTAL` și afișează 2 zecimale.\n\n"
               "## HOW — Acceptance (= tests)\n"
               "- Given un total de 10\n  When se afișează\n  Then arată 10.00\n")
    EN_BODY = ("# English title\n\n"
               "> Here we explain why this requirement exists and what problem it solves.\n\n"
               "## WHAT — Contract (normative)\n"
               "- The system calculates the `TOTAL` sum and shows 2 decimals.\n\n"
               "## HOW — Acceptance (= tests)\n"
               "- Given a total of 10\n  When it is shown\n  Then it reads 10.00\n")

    def _req(self, body, lang=None, status="confirmed"):
        meta = {"status": status}
        if lang:
            meta["lang"] = lang
        return {"meta": meta, "body": body}

    def _tmp_reqs_dir(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        return d

    def test_translation_hash_changes_on_title_edit(self):  # verifies: ARCH-TRANSLATE-044#CASE-1  # verifies: REQ-TRANSLATE-937#CASE-2
        # binding_hash() (Contract+Acceptance only) would NOT change here — that is
        # exactly the gap this hash exists to close.
        body_a = self.RO_BODY
        body_b = self.RO_BODY.replace("Titlu în română", "Titlu modificat")
        h_a = R.translation_hash(body_a, R._title(body_a))
        h_b = R.translation_hash(body_b, R._title(body_b))
        self.assertNotEqual(h_a, h_b)
        # sanity: only the title changed, so binding_hash (Contract+Acceptance only)
        # stays THE SAME — proof that reusing it would have missed this edit.
        self.assertEqual(R.binding_hash(body_a), R.binding_hash(body_b))

    def test_map_never_invokes_claude(self):  # verifies: ARCH-TRANSLATE-044#CASE-2  # verifies: REQ-TRANSLATE-937#CASE-1  # verifies: REQ-TRANSLATE-938#CASE-1
        # `map`/`export` must stay fully deterministic and claude-free — they only
        # ever read an already-committed cache file.
        reqs_dir = self._tmp_reqs_dir()
        i18n_dir = os.path.join(reqs_dir, "_i18n")
        os.makedirs(i18n_dir)
        body = self.RO_BODY
        h = R.translation_hash(body, R._title(body))
        with open(os.path.join(i18n_dir, "en.json"), "w", encoding="utf-8") as f:
            json.dump({"REQ-A-001": {"hash": h, "title": "English title", "intent": "I",
                                      "contract": "C", "acceptance": "A"}}, f)
        reqs = {"REQ-A-001": self._req(body)}
        # `shutil` left the engine with the translate writer that used it to find the
        # CLI. Patching subprocess alone is now the whole assertion, and a stronger one:
        # nothing in the engine can start a process at all.
        with mock.patch.object(R.subprocess, "run", side_effect=AssertionError(
                "map must never shell out to claude")):
            data = R._build_map_data(reqs, {})
            R._attach_translations(data, reqs, reqs_dir)
        node = next(n for n in data["nodes"] if n["id"] == "REQ-A-001")
        self.assertEqual(node["i18n"]["en"]["title"], "English title")

    def test_stale_cache_entry_is_dropped_not_served(self):  # verifies: ARCH-TRANSLATE-044#CASE-3  # verifies: REQ-TRANSLATE-938#CASE-2
        reqs_dir = self._tmp_reqs_dir()
        i18n_dir = os.path.join(reqs_dir, "_i18n")
        os.makedirs(i18n_dir)
        with open(os.path.join(i18n_dir, "en.json"), "w", encoding="utf-8") as f:
            json.dump({"REQ-A-001": {"hash": "stale-hash-does-not-match", "title": "Old"}}, f)
        reqs = {"REQ-A-001": self._req(self.RO_BODY)}
        out = R._load_translations(reqs, reqs_dir)
        self.assertNotIn("REQ-A-001", out)

    def test_load_translations_malformed_cache_fails_open(self):  # verifies: REQ-TRANSLATE-938#CASE-3  # bug: load-translations-not-dict-guarded
        reqs_dir = self._tmp_reqs_dir()
        i18n_dir = os.path.join(reqs_dir, "_i18n")
        os.makedirs(i18n_dir)
        with open(os.path.join(i18n_dir, "en.json"), "w", encoding="utf-8") as f:
            json.dump([1, 2, 3], f)   # malformed: not a dict
        reqs = {"REQ-A-001": self._req(self.RO_BODY)}
        out = R._load_translations(reqs, reqs_dir)
        self.assertEqual(out, {})

    def test_an_edited_scenario_drops_an_atomic_translation(self):
        # verifies: REQ-TRANSLATE-938#CASE-2
        # The atomic form has no Description and no Cases heading, so the key
        # covered its title and story only: an edited Scenario kept the old text.
        body = ("# T\n\n> As a reader, I want x, so that y.\n\n"
                "Scenario: one\n  Given  a\n  When   b\n  Then   c\n")
        reqs_dir = self._tmp_reqs_dir()
        entry = {"hash": R.translation_hash(body, "T"), "title": "Titlu",
                 "acceptance": "Atunci c"}
        _write(os.path.join(reqs_dir, "_i18n", "ro.json"), json.dumps({"SYS-A-001": entry}))
        self.assertIn("SYS-A-001",
                      R._load_translations({"SYS-A-001": self._req(body)}, reqs_dir))
        edited = body.replace("Then   c", "Then   d")
        self.assertEqual({}, R._load_translations({"SYS-A-001": self._req(edited)}, reqs_dir))

    def test_a_cache_with_a_bom_is_read_and_a_too_deep_one_is_not(self):
        # verifies: REQ-TRANSLATE-938#CASE-3
        reqs_dir = self._tmp_reqs_dir()
        reqs = {"REQ-A-001": self._req(self.RO_BODY)}
        entry = {"hash": R.translation_hash(self.RO_BODY, R._title(self.RO_BODY)),
                 "title": "English title"}
        path = os.path.join(reqs_dir, "_i18n", "en.json")
        _write(path, "\ufeff" + json.dumps({"REQ-A-001": entry}))
        self.assertEqual("English title",
                         R._load_translations(reqs, reqs_dir)["REQ-A-001"]["en"]["title"])
        for bad in ("[" * 100000, json.dumps({"REQ-A-001": ["not", "an", "entry"]})):
            _write(path, bad)
            self.assertEqual({}, R._load_translations(reqs, reqs_dir))

    def test_translator_version_bump_invalidates_every_entry(self):  # verifies: REQ-TRANSLATE-937#CASE-3
        # The version is folded into the key, so ONE bump retires the whole cache;
        # without it each stale entry would have to be invalidated file by file.
        body = self.RO_BODY
        before = R.translation_hash(body, R._title(body))
        with mock.patch.object(R.i18n, "TRANSLATOR_VERSION", R.TRANSLATOR_VERSION + "-next"):
            after = R.translation_hash(body, R._title(body))
        self.assertNotEqual(before, after)


class LevelRetrofit(unittest.TestCase):  # tested-by: ARCH-LEVELRETROFIT-066  # tested-by: REQ-LEVELRETROFIT-985  # tested-by: REQ-LEVELRETROFIT-986  # tested-by: REQ-LEVELRETROFIT-987
    """`clarify --levels`: propose a V-model rung for a corpus that declares none."""

    HEAD = "---\nid: {id}\nstatus: confirmed\n{extra}layer: {layer}\nowner: Alex\n---\n\n# {id}\n\n"
    CASES = ("## Cases\nCASE-1 - a\n  Given x\n  When y\n  Then z\n\n"
             "CASE-2 - b\n  Given x\n  When y\n  Then z\n\n"
             "CASE-3 - c\n  Given x\n  When y\n  Then z\n")

    def _req(self, rid, layer="feature", extra="", cases=False, eol="\n"):
        body = self.HEAD.format(id=rid, layer=layer, extra=extra)
        body += "## Description\nEvery bullet below is binding.\n- {} does one thing.\n\n".format(rid)
        if cases:
            body += self.CASES
        return body.replace("\n", eol)

    def _repo(self, files, members=None, ac_cover=None):
        # newline='' on purpose: the CRLF case needs a genuinely CRLF file, and the
        # others a genuinely LF one. Python's default translation would erase both.
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        reqs_dir = os.path.join(d, "requirements")
        os.makedirs(reqs_dir, exist_ok=True)
        for name, text in files.items():
            with open(os.path.join(reqs_dir, name), "w", encoding="utf-8", newline="") as f:
                f.write(text)
        reqs = R.load_requirements(reqs_dir)
        return d, R.Workspace(reqs, members or {}, reqs_dir, d, ac_cover=ac_cover or {})

    def _run(self, ws, **kw):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = R.cmd_levels(ws, **kw)
        return rc, buf.getvalue()

    # ---- REQ-LEVELRETROFIT-985: which rung, and on what evidence ----------
    def test_layer_answers_the_rung_where_the_layer_already_said_so(self):  # verifies: ARCH-LEVELRETROFIT-066#CASE-1  # verifies: REQ-LEVELRETROFIT-985#CASE-1
        _d, ws = self._repo({
            "SYS-A-001.md": self._req("SYS-A-001", layer="need"),
            "AGG-B-002.md": self._req("AGG-B-002", layer="aggregate"),
        })
        got = R._propose_levels(ws.reqs, ws.members, ws.ac_cover)
        self.assertEqual(got["SYS-A-001"][0], "system")
        self.assertIn("need", got["SYS-A-001"][1])
        self.assertEqual(got["AGG-B-002"][0], "architecture")
        self.assertIn("aggregate", got["AGG-B-002"][1])

    def _grouped_req(self, rid):
        """A requirement whose Description carries two bold contract groups — the one
        shape the engine reads as a GROUP, hence `architecture` (ADR-0038)."""
        body = self.HEAD.format(id=rid, layer="feature", extra="")
        body += ("## Description\nEvery bullet below is binding.\n"
                 "**Polling**\n- It polls.\n**Sending**\n- It sends.\n\n") + self.CASES
        return body

    def test_a_group_is_architecture_everything_bound_to_code_is_code(self):  # verifies: REQ-LEVELRETROFIT-985#CASE-2
        # Same layer, same status: the shape decides. Under-specification (no cases) is
        # lint's finding and never moves a behaviour group up a rung.
        _d, ws = self._repo(
            {"REQ-G-000.md": self._grouped_req("REQ-G-000"),
             "REQ-A-001.md": self._req("REQ-A-001", cases=True),
             "REQ-B-002.md": self._req("REQ-B-002", cases=False)},
            members={"REQ-G-000": [("implements", "src/g.py", 1)],
                     "REQ-A-001": [("implements", "src/a.py", 1)],
                     "REQ-B-002": [("implements", "src/b.py", 1)]},
            ac_cover={"REQ-A-001": {"CASE-1": ["t"]}})
        got = R._propose_levels(ws.reqs, ws.members, ws.ac_cover)
        self.assertEqual(got["REQ-G-000"][0], "architecture")
        self.assertIn("`clarify REQ-G-000 --decompose --apply`", got["REQ-G-000"][1])
        self.assertEqual(got["REQ-A-001"][0], "code")
        self.assertIn("3 case(s), 1 linked to a test, 1 implementing member(s)", got["REQ-A-001"][1])
        self.assertEqual(got["REQ-B-002"][0], "code")
        self.assertIn("0 case(s)", got["REQ-B-002"][1])

    def test_one_group_is_code_and_an_over_scope_exemption_is_architecture(self):
        one = self._grouped_req("REQ-A-001").replace("**Sending**\n", "")
        files = {"REQ-A-001.md": one}
        for rid, waiver in (("REQ-B-002", "over-scoped"), ("REQ-C-003", "ac-count-high")):
            files[rid + ".md"] = self._req(rid, extra="lint_exempt: [%s]\n" % waiver)
        _d, ws = self._repo(files)
        got = R._propose_levels(ws.reqs, ws.members, ws.ac_cover)
        self.assertEqual([got[rid][0] for rid in sorted(got)],
                         ["code", "architecture", "architecture"])
        self.assertIn("over-scope exemption", got["REQ-B-002"][1])

    def test_a_declared_rung_is_never_overruled(self):  # verifies: ARCH-LEVELRETROFIT-066#CASE-3  # verifies: REQ-LEVELRETROFIT-985#CASE-3
        # Shape says `code`; the author said `architecture`. The author wins, and
        # the run reports that there is nothing to propose.
        _d, ws = self._repo(
            {"REQ-A-001.md": self._req("REQ-A-001", extra="level: architecture\n", cases=True)},
            members={"REQ-A-001": [("implements", "src/a.py", 1)]},
            ac_cover={"REQ-A-001": {"CASE-1": ["t"]}})
        self.assertEqual(R._propose_levels(ws.reqs, ws.members, ws.ac_cover), {})
        rc, out = self._run(ws)
        self.assertEqual(rc, 0)
        self.assertIn("already declare a `level:`", out)   # the rung itself is untouched

    # ---- REQ-LEVELRETROFIT-986: writing into somebody else's file ---------
    def test_a_crlf_file_comes_back_crlf(self):  # verifies: REQ-LEVELRETROFIT-986#CASE-1
        _d, ws = self._repo({"REQ-A-001.md": self._req("REQ-A-001", eol="\r\n")})
        rc, _out = self._run(ws, apply_it=True)
        self.assertEqual(rc, 0)
        raw = open(ws.reqs["REQ-A-001"]["path"], "rb").read()
        self.assertEqual(raw.count(b"\r\n"), raw.count(b"\n"))   # no bare LF survived
        self.assertIn(b"level_source: auto\r\n", raw)

    def test_one_block_of_a_module_file_and_only_one(self):  # verifies: REQ-LEVELRETROFIT-986#CASE-2
        mod = (self._req("REQ-A-001", layer="need")
               + "\n\n--------------------\n\n\n"
               + self._req("REQ-B-002", layer="aggregate"))
        _d, ws = self._repo({"REQ-A-001.md": mod})
        rc, _out = self._run(ws, apply_it=True)
        self.assertEqual(rc, 0)
        text = open(os.path.join(ws.reqs_dir, "REQ-A-001.md"), encoding="utf-8").read()
        self.assertIn("id: REQ-A-001\nstatus: confirmed\nlevel: system", text)
        self.assertIn("id: REQ-B-002\nstatus: confirmed\nlevel: architecture", text)
        self.assertEqual(text.count("level_source: auto"), 2)

    def test_the_block_not_addressed_keeps_its_bytes(self):  # verifies: REQ-LEVELRETROFIT-986#CASE-2
        first = self._req("REQ-A-001", eol="\r\n") + "\r\n--------------------\r\n\n"
        _d, ws = self._repo({"REQ-A-001.md": first + self._req("REQ-B-002")})
        R._apply_level(ws.reqs["REQ-B-002"], "code")
        with open(ws.reqs["REQ-B-002"]["path"], "rb") as f:
            raw = f.read().decode("utf-8")
        self.assertTrue(raw.startswith(first))      # mixed line endings included
        self.assertIn("id: REQ-B-002\nstatus: confirmed\nlevel: code\nlevel_source: auto\n",
                      raw[len(first):])

    def test_a_block_with_no_status_is_still_a_block_afterwards(self):
        # a block starts at `---` followed by `id:`; a key put between them hid it
        bare = self._req("REQ-B-002").replace("status: confirmed\n", "")
        _d, ws = self._repo({"REQ-A-001.md": self._req("REQ-A-001") + "\n" + bare})
        self._run(ws, apply_it=True)
        reread = R.load_requirements(ws.reqs_dir)
        self.assertEqual("code", reread["REQ-B-002"]["meta"]["level"])

    def test_a_block_that_already_carries_a_level_is_skipped_not_forced(self):  # verifies: REQ-LEVELRETROFIT-986#CASE-3
        _d, ws = self._repo({"REQ-A-001.md": self._req("REQ-A-001")})
        before = open(ws.reqs["REQ-A-001"]["path"], "rb").read()
        ok, msg = R._apply_level(ws.reqs["REQ-A-001"], "code")
        self.assertTrue(ok)
        ok2, msg2 = R._apply_level(ws.reqs["REQ-A-001"], "architecture")
        self.assertFalse(ok2)
        self.assertIn("no editable frontmatter", msg2)
        after = open(ws.reqs["REQ-A-001"]["path"], "rb").read()
        # written once, not twice: the second call found a `level:` and refused
        self.assertEqual(after.count(b"level: code"), 1)
        self.assertEqual(after.count(b"level_source: auto"), 1)
        self.assertNotIn(b"architecture", after)
        self.assertNotEqual(before, after)

    def test_a_file_with_no_whole_frontmatter_is_skipped(self):
        # verifies: REQ-LEVELRETROFIT-986#CASE-3
        for text in ("# Title\n\nstatus: draft\n---\nmore\n",      # none, and a later rule
                     "---\nid: REQ-A-001\nstatus: draft\n\n# Title\n"):    # never closed
            with tempfile.TemporaryDirectory() as d:
                p = os.path.join(d, "REQ-A-001.md")
                _write(p, text)
                ok, msg = R._apply_level({"path": p, "meta": {"id": "REQ-A-001"}}, "code")
                self.assertFalse(ok)
                self.assertIn("no editable frontmatter", msg)
                self.assertEqual(_text(p), text)

    # ---- REQ-LEVELRETROFIT-987: read-only, and honest about its limits ----
    def test_the_default_run_changes_nothing_on_disk(self):  # verifies: REQ-LEVELRETROFIT-987#CASE-1
        _d, ws = self._repo({"REQ-A-001.md": self._req("REQ-A-001")})
        path = ws.reqs["REQ-A-001"]["path"]
        before = open(path, "rb").read()
        rc, out = self._run(ws)
        self.assertEqual(rc, 0)
        self.assertEqual(open(path, "rb").read(), before)
        self.assertIn("Nothing written", out)
        self.assertIn("REQ-A-001", out)

    def test_apply_writes_family_placeholders_and_satisfies_edges(self):  # verifies: REQ-LEVELRETROFIT-987#CASE-2
        _d, ws = self._repo({
            "JS-A-001.md": self._req("JS-A-001"),
            "JS-B-002.md": self._req("JS-B-002"),
            "JS-C-003.md": self._req("JS-C-003"),
            "AI-C-003.md": self._req("AI-C-003", extra="satisfies: [SYS-OWN-001]\n"),
            "SYS-OWN-001.md": self._req("SYS-OWN-001", layer="need"),
            "MT4-D-004.md": self._req("MT4-D-004"),                      # a prefix of one: no family
            "DRAFT-E-005.md": self._req("DRAFT-E-005").replace("status: confirmed", "status: draft"),
        })
        rc, out = self._run(ws)            # read-only: the plan is printed, nothing written
        self.assertEqual(rc, 0)
        self.assertIn("ARCH-JS-001", out)
        self.assertIn("Nothing written", out)
        self.assertFalse(os.path.exists(os.path.join(ws.reqs_dir, "ARCH-JS-001.md")))
        rc, out = self._run(ws, apply_it=True)
        self.assertEqual(rc, 0)
        reread = R.load_requirements(ws.reqs_dir)
        cap = reread["ARCH-JS-001"]["meta"]
        self.assertEqual((cap["status"], cap["level"], cap["layer"], cap["level_source"]),
                         ("draft", "architecture", "feature", "auto"))
        self.assertEqual(cap["satisfies"], [R.SYS_PLACEHOLDER_ID])      # the apex, init's own hole
        self.assertEqual(reread[R.SYS_PLACEHOLDER_ID]["meta"]["layer"], "need")
        for rid in ("JS-A-001", "JS-B-002", "JS-C-003"):
            self.assertEqual(reread[rid]["meta"]["level"], "code")
            self.assertEqual(reread[rid]["meta"]["satisfies"], ["ARCH-JS-001"])
        self.assertEqual(reread["AI-C-003"]["meta"]["satisfies"], ["SYS-OWN-001"])   # kept as is
        self.assertNotIn("ARCH-AI-001", reread)                      # no edge needed: no hole minted
        self.assertNotIn("satisfies", reread["SYS-OWN-001"]["meta"])  # a need satisfies nothing
        # a prefix below LEVEL_FAMILY_MIN shares one placeholder instead of minting ARCH-MT4-001
        self.assertNotIn("ARCH-MT4-001", reread)
        self.assertEqual(reread["MT4-D-004"]["meta"]["satisfies"], [R.ARCH_SHARED_ID])
        # an auto-extracted draft stub is never given an edge, and DRAFT is not a family
        self.assertNotIn("satisfies", reread["DRAFT-E-005"]["meta"])
        self.assertNotIn("ARCH-DRAFT-001", reread)
        self.assertIn("`depends_on` is never read", out)

    def test_a_new_member_joins_its_familys_existing_capability(self):  # verifies: REQ-LEVELRETROFIT-987#CASE-5
        sat = "satisfies: [ARCH-JS-001]\n"
        files = {"JS-%s-00%d.md" % (c, i): self._req("JS-%s-00%d" % (c, i), extra=sat)
                 for i, c in enumerate("ABC", 1)}
        files["JS-D-004.md"] = self._req("JS-D-004")
        files["ARCH-JS-001.md"] = self._req("ARCH-JS-001", layer="aggregate")
        _d, ws = self._repo(files)
        self._run(ws, apply_it=True)
        reread = R.load_requirements(ws.reqs_dir)
        self.assertEqual(reread["JS-D-004"]["meta"]["satisfies"], ["ARCH-JS-001"])
        self.assertNotIn(R.ARCH_SHARED_ID, reread)

    def test_one_requirement_still_joins_its_familys_capability(self):  # verifies: REQ-LEVELRETROFIT-987#CASE-5
        # `clarify <ID> --levels` narrows what is written, not what the family is.
        sat = "satisfies: [ARCH-JS-001]\n"
        files = {"JS-%s-00%d.md" % (c, i): self._req("JS-%s-00%d" % (c, i), extra=sat)
                 for i, c in enumerate("ABC", 1)}
        files["JS-D-004.md"] = self._req("JS-D-004")
        files["JS-E-005.md"] = self._req("JS-E-005")
        files["ARCH-JS-001.md"] = self._req("ARCH-JS-001", extra="satisfies: [SYS-X-001]\n")
        _d, ws = self._repo(files)
        self._run(ws, apply_it=True, only="JS-D-004")
        reread = R.load_requirements(ws.reqs_dir)
        self.assertEqual(reread["JS-D-004"]["meta"]["satisfies"], ["ARCH-JS-001"])
        self.assertNotIn("satisfies", reread["JS-E-005"]["meta"])     # not asked for
        self.assertEqual(set(reread), set(ws.reqs))                   # no placeholder

    def test_a_capability_in_another_file_is_joined_not_written_again(self):
        # the id is what exists, not a file by its name: a second copy hid the author's
        sat = "satisfies: [%s]\n" % R.SYS_PLACEHOLDER_ID
        _d, ws = self._repo({
            "js.md": self._req("ARCH-JS-001", extra=sat + "level: architecture\n")
                     + "\n" + self._req("JS-A-001"),
            "needs.md": self._req(R.SYS_PLACEHOLDER_ID, layer="need"),
            "ARCH-X-001.md": self._req("ARCH-X-001", extra="level: architecture\n")})
        _rc, out = self._run(ws, apply_it=True)
        self.assertEqual(["ARCH-X-001.md", "js.md", "needs.md"], sorted(os.listdir(ws.reqs_dir)))
        self.assertIn("0 capability placeholder(s) and 0 system placeholder written", out)
        reread = R.load_requirements(ws.reqs_dir)
        self.assertEqual(["ARCH-JS-001"], reread["JS-A-001"]["meta"]["satisfies"])
        self.assertEqual("confirmed", reread["ARCH-JS-001"]["meta"]["status"])

    def test_init_does_not_write_an_apex_the_corpus_already_has(self):
        d, ws = self._repo({"needs.md": self._req(R.SYS_PLACEHOLDER_ID, layer="need")})
        _write(os.path.join(d, "src", "a.py"), "def a():\n    return 1\n")
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.cmd_extract(ws)
        self.assertNotIn(R.SYS_PLACEHOLDER_ID + ".md", os.listdir(ws.reqs_dir))
        self.assertIn("0 system placeholder", buf.getvalue())

    def test_the_plan_names_only_the_apex_edges_it_would_write(self):
        # eleven capabilities already under a need: the plan adds nothing to the apex
        files = {"SYS-X-001.md": self._req("SYS-X-001", layer="need", extra="level: system\n")}
        for i in range(11):
            arch, new = "ARCH-F%d-001" % i, "F%d-A-001" % i
            files[arch + ".md"] = self._req(
                arch, extra="level: architecture\nsatisfies: [SYS-X-001]\n")
            files[new + ".md"] = self._req(new)
        _d, ws = self._repo(files)
        _rc, out = self._run(ws)
        self.assertIn("exists \u2014 reused", out)
        self.assertNotIn(R.SYS_PLACEHOLDER_ID, out)
        self.assertNotIn("note:", out)

    def test_children_already_held_count_toward_the_band(self):
        # verifies: REQ-LEVELRETROFIT-987#CASE-4
        files = {"ARCH-JS-001.md": self._req(
            "ARCH-JS-001", extra="level: architecture\nsatisfies: [SYS-X-001]\n")}
        for i in range(30):
            rid = "JS-A-%03d" % i
            files[rid + ".md"] = self._req(rid, extra="level: code\nsatisfies: [ARCH-JS-001]\n")
        files["JS-B-031.md"] = self._req("JS-B-031")
        _d, ws = self._repo(files)
        _rc, out = self._run(ws)
        self.assertIn("(largest: ARCH-JS-001, 31)", out)

    def test_every_spelling_of_an_empty_key_is_filled(self):
        spellings = ("satisfies: [ ]", "satisfies: []  # none yet", "satisfies:  # none yet",
                     'satisfies: ""')
        files = {"JS-A-00%d.md" % i: self._req("JS-A-00%d" % i, extra=s + "\nlevel:  # which?\n")
                 for i, s in enumerate(spellings)}
        _d, ws = self._repo(files)
        self._run(ws, apply_it=True)
        reread = R.load_requirements(ws.reqs_dir)
        for i, spelling in enumerate(spellings):
            meta = reread["JS-A-00%d" % i]["meta"]
            self.assertEqual((["ARCH-JS-001"], "code"), (meta["satisfies"], meta["level"]), spelling)
        self.assertIn("nothing to propose", self._run(R.Workspace(reread, {}, ws.reqs_dir, _d))[1])

    def test_nothing_to_propose_does_not_vouch_for_the_links(self):
        _d, ws = self._repo({
            "SYS-X-001.md": self._req("SYS-X-001", layer="need", extra="level: system\n"),
            "JS-A-001.md": self._req("JS-A-001", extra="level: code\nsatisfies: [SYS-X-001]\n")})
        _rc, out = self._run(ws)
        self.assertIn("nothing to propose", out)
        self.assertNotIn("satisfies the rung above it", " ".join(out.split()))

    def test_an_empty_satisfies_is_filled(self):  # verifies: REQ-LEVELRETROFIT-987#CASE-2
        for empty in ("satisfies: []\n", "satisfies:\n"):
            _d, ws = self._repo({"JS-A-001.md": self._req("JS-A-001", extra=empty)})
            self._run(ws, apply_it=True)
            text = _text(ws.reqs_dir, "JS-A-001.md")
            self.assertEqual(1, text.count("satisfies:"), text)
            self.assertIn("satisfies: [%s]\n" % R.ARCH_SHARED_ID, text)

    def test_a_second_apply_writes_nothing_new(self):  # verifies: REQ-LEVELRETROFIT-987#CASE-2
        _d, ws = self._repo({"JS-A-001.md": self._req("JS-A-001")})
        self._run(ws, apply_it=True)
        def snap():
            return {n: open(os.path.join(ws.reqs_dir, n), "rb").read()
                    for n in sorted(os.listdir(ws.reqs_dir))}
        before = snap()
        self.assertIn(R.ARCH_SHARED_ID + ".md", before)      # one JS member: below the floor
        self.assertIn(R.SYS_PLACEHOLDER_ID + ".md", before)
        ws2 = R.Workspace(R.load_requirements(ws.reqs_dir), {}, ws.reqs_dir, _d, ac_cover={})
        _rc, out = self._run(ws2, apply_it=True)
        self.assertIn("nothing to propose", out)
        self.assertEqual(snap(), before)

    def test_a_grouped_requirement_is_told_which_command_builds_its_code_rung(self):  # verifies: REQ-LEVELRETROFIT-987#CASE-3
        _d, ws = self._repo({"REQ-G-000.md": self._grouped_req("REQ-G-000"),
                             "REQ-A-001.md": self._req("REQ-A-001")})
        _rc, out = self._run(ws)
        self.assertIn("architecture   REQ-G-000", out)
        self.assertIn("1 requirement(s) carry contract groups", out)
        self.assertIn("--decompose --apply", out)

    def test_a_placeholder_past_its_fan_out_band_is_named(self):  # verifies: REQ-LEVELRETROFIT-987#CASE-4
        _d, ws = self._repo({"JS-A-{:03d}.md".format(i): self._req("JS-A-{:03d}".format(i))
                             for i in range(31)})
        _rc, out = self._run(ws)
        self.assertIn("note: 1 `level: architecture` parent(s) hold more than 30 children "
                      "(largest: ARCH-JS-001, 31)", out)
        _d, ws = self._repo({"JS-A-{:03d}.md".format(i): self._req("JS-A-{:03d}".format(i))
                             for i in range(30)})
        _rc, out = self._run(ws)
        self.assertNotIn("note:", out)

    def test_apply_writes_the_rung_and_the_marker(self):  # verifies: ARCH-LEVELRETROFIT-066#CASE-2
        _d, ws = self._repo({
            "SYS-A-001.md": self._req("SYS-A-001", layer="need"),
            "REQ-B-002.md": self._req("REQ-B-002"),
        })
        rc, _out = self._run(ws, apply_it=True)
        self.assertEqual(rc, 0)
        reread = R.load_requirements(ws.reqs_dir)
        self.assertEqual(reread["SYS-A-001"]["meta"]["level"], "system")
        self.assertEqual(reread["REQ-B-002"]["meta"]["level"], "code")
        for r in reread.values():
            self.assertEqual(r["meta"].get("level_source"), "auto")


class LayerMismatchLint(unittest.TestCase):  # tested-by: ARCH-LINTCHECKS-025  # tested-by: REQ-LINTCHECKS-867
    """`bus` is defined by fan-in and nothing checked it: a requirement with 0
    dependents and 12 dependencies was labelled bus and read as a foundation."""

    def _req(self, layer, deps):
        return {"meta": {"layer": layer, "depends_on": deps},
                "body": _ac_body(acceptance="AC-1\n  Given a\n  Then b\nAC-2\n  Given c\n"
                                            "  Then d\nAC-3\n  Given e\n  Then f")}

    def _checks(self, findings):
        return [f["check"] for f in findings]

    def test_bus_with_no_dependents_and_many_deps_warns(self):  # verifies: REQ-LINTCHECKS-867#CASE-3
        fs = R.lint_requirement("A-ROOF-001", self._req("bus", ["A-1", "B-2", "C-3"]), None, 0)
        self.assertIn("layer-mismatch", self._checks(fs))

    def test_two_dependencies_are_under_the_floor(self):
        fs = R.lint_requirement("A-LEAF-001", self._req("bus", ["A-1", "B-2"]), None, 0)
        self.assertNotIn("layer-mismatch", self._checks(fs))

    def test_the_run_counts_who_depends_on_a_bus(self):
        reqs = {"A-ROOF-001": self._req("bus", ["B-X-1", "B-X-2", "B-X-3"]),
                "B-X-1": self._req("bus", ["B-X-2", "B-X-3", "A-X-9"])}
        for r in reqs.values():
            r["meta"]["status"] = "confirmed"
        found = []
        with redirect_stdout(io.StringIO()):
            R.cmd_lint(R.Workspace(reqs), findings=found)
        self.assertEqual(["A-ROOF-001"], [f["rid"] for f in found
                                          if f["rule"] == "LINT:layer-mismatch"])

    def test_bus_with_dependents_is_clean(self):
        fs = R.lint_requirement("A-BUS-001", self._req("bus", ["A-1", "B-2", "C-3"]), None, 4)
        self.assertNotIn("layer-mismatch", self._checks(fs))

    def test_aggregate_layer_is_not_flagged(self):
        fs = R.lint_requirement("A-AGG-001", self._req("aggregate", ["A-1", "B-2", "C-3"]), None, 0)
        self.assertNotIn("layer-mismatch", self._checks(fs))

    def test_skipped_when_fanin_unknown(self):  # verifies: REQ-LINTCHECKS-867#CASE-4
        fs = R.lint_requirement("A-ROOF-002", self._req("bus", ["A-1", "B-2", "C-3"]))
        self.assertNotIn("layer-mismatch", self._checks(fs))

    def test_aggregate_is_a_valid_layer(self):
        self.assertIn("aggregate", R.VALID_LAYER)


_QUESTION_CHECKS = {"question-too-long", "default-has-code", "context-repeats-question",
                    "recommendation-without-source", "option-defers-decision",
                    "question-no-audience"}
_QUESTION = ("- **Does the nightly export run before the archive job?**\n"
             "  a) Yes: nothing changes. *(recommended)*\n"
             "  b) No: the archive job moves after the export.\n"
             "  *Default:* stays a). A restore may miss signed files.\n"
             "  *Context:* Restores need both copies taken in the same order.\n"
             "  *Recommendation source:* the 2026-09-01 decision in the team notes.\n")
_AUDIENCE = "<!-- audience: client -->\n"


def _question_body(questions, marker=_AUDIENCE):
    return ("# T\n\n## Description\n> x\n\nEvery bullet below is binding.\n- A clause.\n\n"
            "## Cases\nCASE-1\n  Given a\n  When b\n  Then c\n\n"
            "## Verify intent\n" + marker + questions)


def _question_findings(questions, **kw):
    r = {"meta": {"status": "confirmed"}, "body": _question_body(questions, **kw)}
    return [f for f in R.lint_requirement("REQ-X-001", r) if f["check"] in _QUESTION_CHECKS]


class QuestionLint(unittest.TestCase):  # tested-by: ARCH-LINTCHECKS-025  # tested-by: REQ-LINTCHECKS-1089
    """A decision question in `## Verify intent` that the person answering would struggle to
    read: six warnings, on the decision form only."""

    def _checks(self, questions, **kw):
        return [f["check"] for f in _question_findings(questions, **kw)]

    def _swap(self, old, new, **kw):
        self.assertIn(old, _QUESTION)
        return self._checks(_QUESTION.replace(old, new), **kw)

    def test_the_clean_question_has_no_finding(self):
        self.assertEqual([], self._checks(_QUESTION))

    def test_a_long_question_warns(self):  # verifies: REQ-LINTCHECKS-1089#CASE-1
        short = "Does the nightly export run before the archive job?"
        two = "Does it run first? Say so."
        long16 = ("Does the nightly export of the signed files run before the archive job "
                  "starts each day?")
        self.assertEqual(["question-too-long"], self._swap(short, two))
        self.assertEqual(16, len(long16.split()))
        self.assertEqual(["question-too-long"], self._swap(short, long16))

    def test_a_default_naming_a_file_and_line_warns(self):  # verifies: REQ-LINTCHECKS-1089#CASE-2
        self.assertEqual(["default-has-code"], self._swap(
            "A restore may miss signed files.", "A restore may miss files; see `export.py:120`."))
        self.assertEqual([], self._swap("A restore may miss signed files.", "Runs at 03:15."))

    def test_a_context_that_restates_the_question_warns(self):  # verifies: REQ-LINTCHECKS-1089#CASE-3
        same = "The nightly export must run before the archive job each day."
        old = "Restores need both copies taken in the same order."
        self.assertEqual(["context-repeats-question"], self._swap(old, same))
        self.assertEqual(["context-repeats-question"], self._swap(old, "**Restores** need both."))

    def test_a_deferring_option_and_an_unsourced_recommendation_warn(self):  # verifies: REQ-LINTCHECKS-1089#CASE-4
        self.assertEqual(["option-defers-decision"], self._swap(
            "  *Default:*", "  c) The legal team decides.\n  *Default:*"))
        self.assertEqual(["recommendation-without-source"], self._swap(
            "  *Recommendation source:* the 2026-09-01 decision in the team notes.\n", ""))

    def test_an_empty_list_switches_its_check_off(self):
        bad = (_QUESTION.replace("A restore may miss signed files.", "See `export.py:120`.")
               .replace("Restores need", "**Restores** need")
               .replace("  *Recommendation source:* the 2026-09-01 decision in the team notes.\n",
                        "  c) The legal team decides.\n"))
        self.assertEqual(5, len(self._checks(bad, marker="")))
        for name, check in (("DEFAULT_LABELS", "default-has-code"),
                            ("CONTEXT_LABELS", "context-repeats-question"),
                            ("RECOMMENDED_MARKS", "recommendation-without-source"),
                            ("SOURCE_LABELS", "recommendation-without-source"),
                            ("DEFER_WORDS", "option-defers-decision"),
                            ("AUDIENCE_MARKERS", "question-no-audience")):
            with mock.patch.object(R.config, "LINT_QUESTION_" + name, []):
                got = self._checks(bad, marker="")
            self.assertEqual((4, False), (len(got), check in got), name)

    def test_one_missing_audience_marker_warns_once(self):  # verifies: REQ-LINTCHECKS-1089#CASE-5
        self.assertEqual(["question-no-audience"], self._checks(_QUESTION + _QUESTION, marker=""))
        self.assertEqual([], self._checks(_QUESTION + _QUESTION))
        # a plain old-style question is not a decision question: no marker, no finding
        self.assertEqual([], self._checks("- Is the retry count of 3 intended?\n", marker=""))

    def test_the_labels_and_markers_come_from_the_config(self):  # verifies: REQ-LINTCHECKS-1089#CASE-6
        names = ("LINT_QUESTION_DEFAULT_LABELS", "LINT_QUESTION_AUDIENCE_MARKERS")
        saved = {n: getattr(R.config, n) for n in names}
        self.addCleanup(lambda: [setattr(R.config, n, v) for n, v in saved.items()])
        R.config.apply_config({"LINT_QUESTION_DEFAULT_LABELS": ["Par d\u00e9faut"],
                               "LINT_QUESTION_AUDIENCE_MARKERS": ["lecteur"]}, out=io.StringIO())
        french = _QUESTION.replace("*Default:* stays a). A restore may miss signed files.",
                                   "*Par d\u00e9faut:* stays a). See export.py:120.")
        marker = "<!-- lecteur: client -->\n"
        self.assertEqual(["default-has-code"], self._checks(french, marker=marker))
        self.assertEqual(["question-no-audience"], self._checks(french.replace(
            "Par d\u00e9faut", "Par defaut"), marker=_AUDIENCE))

    def test_an_answered_question_is_silent_and_every_finding_is_a_warning(self):  # verifies: REQ-LINTCHECKS-1089#CASE-7
        two = _QUESTION.replace("Does the nightly export run before the archive job?",
                                "Does it run first? Say so.")
        self.assertEqual([], self._checks(two + "  *Answer (2026-10-01):* a)\n"))
        every = (two.replace("A restore may miss signed files.", "See `export.py:120`.")
                 + "  c) The legal team decides.\n")
        found = _question_findings(every, marker="")
        self.assertEqual(4, len(found))
        self.assertEqual({"warn"}, {f["severity"] for f in found})

    def test_strict_exits_zero_and_names_the_warning(self):  # verifies: ARCH-LINTCHECKS-025#CASE-6
        two = _QUESTION.replace("Does the nightly export run before the archive job?",
                                "Does it run first? Say so.")
        reqs = {"REQ-X-001": {"meta": {"status": "confirmed"},
                              "body": _question_body(two + "- Is the retry count of 3 intended?\n")}}
        out = io.StringIO()
        with redirect_stdout(out):
            code = R.cmd_lint(R.Workspace(reqs), strict=True)
        self.assertEqual(0, code)
        self.assertEqual(1, out.getvalue().count("question-too-long"))


class Review(unittest.TestCase):  # tested-by: ARCH-REVIEW-022  # tested-by: REQ-REVIEW-906
    BODY = ("---\nid: A-R-001\nstatus: confirmed\nlayer: feature\n---\n\n"
            "# Thing\n\n> WHY: it does the thing for a reason that matters to readers here.\n\n"
            "## WHAT — Contract\n- It shall do x.\n- It shall do y.\n\n"
            "## HOW — Acceptance\n- x happens.\n")

    def _seed(self, d):
        _write(os.path.join(d, "A-R-001.md"), self.BODY)
        _write(os.path.join(d, "a.py"), tag("A-R-001") + "\n")

    def _review(self, reqs, one=None):
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.cmd_review(reqs, one)
        return buf.getvalue()

    def test_unknown_id_fails_closed(self):  # bug: review-unknown-id-silent-empty-plan  # verifies: REQ-REVIEW-906#CASE-6
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = R.cmd_review(R.load_requirements(d), "TYPO-X-999")
            self.assertEqual(rc, 1, "an unknown single id must exit 1, not emit an empty plan")
            self.assertIn("no requirement with id", buf.getvalue())
            self.assertNotIn("{", buf.getvalue())       # no plan beside the error

    def test_plan_structure_and_coverage(self):  # verifies: REQ-REVIEW-906#CASE-2  # verifies: REQ-REVIEW-906#CASE-3  # verifies: ARCH-REVIEW-022#CASE-2
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            plan = json.loads(self._review(R.load_requirements(d)))
            self.assertEqual(plan["coverage_summary"], {"total_requirements": 1, "requirements_in_plan": 1})
            self.assertEqual([c["key"] for c in plan["categories"]],
                             ["untestable-contract", "why-restates-title", "acceptance-doesnt-cover-contract"])
            self.assertIn("suggested_rewrite", plan["finding_contract"])
            self.assertIn("a person reviews every rewrite, and no confidence value replaces "
                          "that", plan["finding_contract"])
            entry = plan["requirements"][0]
            self.assertEqual(entry["title"], "Thing")
            self.assertIn("for a reason that matters", entry["intent"])
            self.assertEqual(entry["contract"], ["It shall do x.", "It shall do y."])
            anchors = entry["anchors"]
            self.assertEqual(anchors["intent_words"], len(entry["intent"].split()))
            self.assertIs(anchors["intent_terse"], len(entry["intent"].split()) < 12)
            self.assertEqual(anchors["contract_clauses"], 2)
            self.assertTrue(anchors["more_contract_than_acceptance"])     # 2 contract > 1 AC

    def _entry(self, text):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "A-R-001.md"), text)
            return json.loads(self._review(R.load_requirements(d)))["requirements"][0]

    def test_acceptance_lists_every_case_the_count_counts(self):  # verifies: REQ-REVIEW-906#CASE-2
        lean = _spec("A-R-001", ["`x` does x."],
                     ("CASE-1 — x happens\n  Given a\n  When b\n  Then c",
                      "CASE-2 — y fails\n  Given d\n  When e\n  Then f"))
        atomic = ("---\nid: A-R-001\nstatus: draft\nlayer: feature\n---\n\n# T\n\n"
                  "> `x` does x.\n\nScenario: x happens\n  Given a\n  When b\n  Then c\n")
        for text, n in ((lean, 2), (self.BODY, 1), (atomic, 1)):
            e = self._entry(text)
            self.assertEqual(len(e["acceptance"]), n, e["acceptance"])
            self.assertEqual(e["anchors"]["acceptance_count"], n)
            self.assertFalse(any("— —" in a for a in e["acceptance"]), e["acceptance"])
        self.assertTrue(self._entry(lean)["acceptance"][0].startswith("CASE-1 — x happens Given"))
        self.assertIn("Scenario: x happens", self._entry(atomic)["acceptance"][0])

    def test_verify_intent_carries_only_open_questions(self):  # verifies: REQ-REVIEW-906#CASE-7
        text = (self.BODY + "\n## Verify intent\n- Is x enough?\n  *Answer (2026-10-01):* yes.\n"
                "- **Retry?**\n  a) Yes.\n  b) No.\n")
        self.assertEqual(self._entry(text)["verify_intent"], ["**Retry?**\na) Yes.\nb) No."])

    def test_a_delegated_clause_is_not_uncovered(self):  # verifies: REQ-REVIEW-906#CASE-7
        text = _spec("A-R-001", ["`x` does x. [[REQ-B-002]]", "`y` does y. [[REQ-B-003]]"])
        anchors = self._entry(text)["anchors"]
        self.assertEqual(anchors["contract_clauses"], 2)
        self.assertEqual(anchors["acceptance_count"], 1)
        self.assertFalse(anchors["more_contract_than_acceptance"])

    def test_review_is_byte_deterministic(self):  # verifies: REQ-REVIEW-906#CASE-1  # verifies: REQ-REVIEW-906#CASE-4  # verifies: ARCH-REVIEW-022#CASE-3
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            reqs = R.load_requirements(d)
            first, second = _in_two_processes(
                "import sys, reqmap as R; R.cmd_review(R.load_requirements(sys.argv[1]), None)", d)
            in_process = self._review(reqs)
        self.assertEqual(first, second)
        self.assertEqual(first, in_process)
        self.assertIn("A-R-001", first)

    def test_gate_ignores_ai_sidecar(self):  # DETERMINISM WALL — verifies: ARCH-REVIEW-022  # verifies: REQ-REVIEW-906#CASE-4  # verifies: REQ-REVIEW-906#CASE-5  # verifies: ARCH-REVIEW-022#CASE-4
        with tempfile.TemporaryDirectory() as d:
            rd = os.path.join(d, "requirements")
            _write(os.path.join(rd, "A-R-001.md"), self.BODY)
            _write(os.path.join(d, "a.py"), tag("A-R-001") + "\n")

            def gate():      # from disk each time, as the command line reads it
                buf = io.StringIO()
                with redirect_stdout(buf), redirect_stderr(io.StringIO()):
                    code = R.cmd_check(R.Workspace.load(rd, d), False)
                return code, buf.getvalue()

            before = gate()
            # text the loader or the scanner would trip on, were it to read the file
            _write(os.path.join(rd, "_ai_review.md"),
                   "---\nid: A-R-009\nstatus: confirmed\n---\n\n# AI - advisory\n\n"
                   + tag("NO-SUCH-001") + "\n")
            self.assertEqual(before, gate())   # check never reads the AI sidecar

    def test_review_all_or_one_writes_nothing_and_opens_no_connection(self):  # verifies: ARCH-REVIEW-022#CASE-1
        import socket
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            _write(os.path.join(d, "A-R-002.md"), self.BODY.replace("A-R-001", "A-R-002"))
            reqs = R.load_requirements(d)
            before = sorted(os.listdir(d))
            with mock.patch.object(socket, "socket", side_effect=AssertionError("network")), \
                 mock.patch.object(subprocess, "Popen", side_effect=AssertionError("subprocess")):
                every = json.loads(self._review(reqs))
                one = json.loads(self._review(reqs, "A-R-002"))
            self.assertEqual([r["id"] for r in every["requirements"]], ["A-R-001", "A-R-002"])
            self.assertEqual([r["id"] for r in one["requirements"]], ["A-R-002"])
            self.assertEqual(before, sorted(os.listdir(d)))


class PlanReach(unittest.TestCase):  # tested-by: ARCH-CANDIDATES-009  # tested-by: REQ-CANDIDATES-826  # tested-by: REQ-CANDIDATES-827
    def _plan(self, d):
        rd = os.path.join(d, "requirements")
        reqs = R.load_requirements(rd)
        members = R.scan_members(d, rd)
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.cmd_candidates(R.Workspace(reqs, members, rd, d))
        return json.loads(buf.getvalue())

    def test_unparsed_languages_are_candidates_and_tests_are_flagged(self):  # verifies: REQ-CANDIDATES-826#CASE-4  # verifies: REQ-CANDIDATES-826#CASE-5  # verifies: REQ-CANDIDATES-827#CASE-2  # verifies: ARCH-CANDIDATES-009#CASE-7
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "main.go"), "package main" + chr(10) + "func main() {}" + chr(10))
            _write(os.path.join(d, "zlib.h"), "int deflate(int x);" + chr(10))
            _write(os.path.join(d, "Dockerfile"), "FROM scratch" + chr(10))
            _write(os.path.join(d, "tests", "test_x.py"), "def test_a():" + chr(10) + "    pass" + chr(10))
            _write(os.path.join(d, "scripts", "smoke", "views.js"), "export function check() {}" + chr(10))
            _write(os.path.join(d, "lib.py"), '"""mod."""' + chr(10) + "def f(a):" + chr(10) + "    return a" + chr(10))
            plan = self._plan(d)
            by_file = {c["files"][0]: c for c in plan["candidates"]}
            for f in ("main.go", "zlib.h", "Dockerfile", "tests/test_x.py", "lib.py"):
                self.assertIn(f, by_file, f)
            self.assertEqual(by_file["main.go"]["signatures"], [])
            self.assertTrue(by_file["tests/test_x.py"]["is_test"])
            self.assertTrue(by_file["scripts/smoke/views.js"]["is_test"])
            self.assertFalse(by_file["lib.py"]["is_test"])
            self.assertTrue(any(x.endswith("def f(a)") for x in by_file["lib.py"]["signatures"]))

    def test_class_methods_are_signatures(self):  # verifies: REQ-CANDIDATES-826#CASE-6
        facts = R._py_facts("class Client:" + chr(10) + "    def get(self, url):" + chr(10) + "        pass" + chr(10)
                            + "    def _hidden(self):" + chr(10) + "        pass" + chr(10))
        self.assertIn("class Client", facts["signatures"])
        self.assertIn("def Client.get(url)", facts["signatures"])
        self.assertNotIn("def Client._hidden()", facts["signatures"])

    def test_is_test_path_conventions(self):
        for p in ("tests/x.py", "src/__tests__/a.ts", "pkg/foo_test.go", "web/app.spec.ts", "test_core.py"):
            self.assertTrue(R._is_test_path(p), p)
        for p in ("src/core.py", "lib/testing_utils_guide.md", "attest.py"):
            self.assertFalse(R._is_test_path(p), p)


class DraftQuestions(unittest.TestCase):  # tested-by: ARCH-EXTRACT-008  # tested-by: REQ-EXTRACT-1099
    """A code draft's Verify intent names the lines the scan found, not one sentence for all."""

    def _draft(self, name, src):
        with tempfile.TemporaryDirectory() as d:
            code = os.path.join(d, "code")
            _write(os.path.join(code, name), src)
            rd = os.path.join(d, "requirements")
            with redirect_stdout(io.StringIO()):
                R.cmd_extract(R.Workspace({}, {}, rd, code))
            made = [n for n in os.listdir(rd) if n.startswith("DRAFT-")]
            with open(os.path.join(rd, made[0]), encoding="utf-8") as f:
                text = f.read()
        verify = (text.split("## Verify intent") + [""])[1].split("\n## ")[0]
        return text, [ln for ln in verify.splitlines() if ln.startswith("- ")]

    def test_duplicate_keys_ask_at_the_overwrite(self):
        # tested-by: REQ-EXTRACT-1165 @integration
        # verifies: REQ-EXTRACT-1165#CASE-1
        _, asks = self._draft("config.py", 'cfg = {"ms": 10,\n       "ms": 20}\n')
        self.assertEqual(len(asks), 1)
        self.assertIn("config.py:2", asks[0])
        self.assertIn("Which value", asks[0])

    def test_dictionary_keys_are_compared_per_dict(self):
        # tested-by: REQ-EXTRACT-1165 @unit
        # verifies: REQ-EXTRACT-1165#CASE-2
        # verifies: REQ-EXTRACT-1165#CASE-3
        src = 'a = {"a": 0, "nested": {"a": 2}, **other, key: 3}\nb = {"a": 2}\n'
        self.assertFalse(R.draft_questions("cfg.py", src)[0])
        src = 'def f():\n    return {1: "A", True: "B"}\n'
        asks = R.draft_questions("cfg.py", src)[0]
        self.assertEqual(len(asks), 1)
        self.assertIn("overwrites", asks[0])

    def test_the_first_signal_is_asked_and_the_rest_are_notes(self):  # verifies: REQ-EXTRACT-1099#CASE-1
        src = ("def load(p):\n"
               "    # TODO: retry on 429\n"
               "    try:\n"
               "        return open(p).read()\n"
               "    except OSError:\n"
               "        return None\n"
               "def wait(n):\n"
               "    if n > 37:\n"
               "        return n\n"
               "        n += 1\n")
        _text, asks = self._draft("svc.py", src)
        self.assertEqual(len(asks), 1, asks)
        self.assertTrue(asks[0].startswith("- Observed at `svc.py:2`"), asks)
        notes = _text.split("## Context")[1]
        for line, says in ((5, "swallows the error"), (8, "unnamed number"),
                           (10, "can never run")):
            self.assertRegex(notes, "- Observed at `svc.py:{}`.*{}".format(line, says))

    def test_marker_outside_a_comment_is_not_a_question(self):  # verifies: REQ-EXTRACT-1099#CASE-2
        src = ('label = "TODO later"\n'
               "# keep TODO.md in step\n"
               "def go():\n"
               "    return 1\n")
        _text, asks = self._draft("plain.py", src)
        self.assertEqual(asks, [])

    def test_clean_file_is_asked_nothing(self):  # verifies: REQ-EXTRACT-1099#CASE-3
        text, asks = self._draft("clean.py", "def go():\n    return 1\n")
        self.assertEqual(asks, [])
        self.assertNotIn("Verify intent", text)

    def test_questions_are_capped_and_the_rest_counted(self):  # verifies: REQ-EXTRACT-1099#CASE-4
        cap = R.DRAFT_QUESTION_MAX
        src = "".join("x{0} = {0}  # noqa\n".format(i) for i in range(cap + 3))
        text, asks = self._draft("many.py", src)
        self.assertEqual(len(asks), 1)
        notes = text.split("## Context")[1]
        self.assertEqual(notes.count("- Observed at `"), cap - 1)
        self.assertIn("3 more signal(s)", notes)

    def test_regex_signals_apply_to_any_language(self):  # verifies: REQ-EXTRACT-1099#CASE-5
        src = "try { go(); } catch (e) {}\n// FIXME: race on reload\n"
        _text, asks = self._draft("app.js", src)
        self.assertEqual(len(asks), 1, asks)
        self.assertIn("`app.js:1`", asks[0])
        self.assertIn("swallows the error", asks[0])
        self.assertIn("`app.js:2`", _text.split("## Context")[1])

    def test_a_signal_inside_a_string_is_not_observed(self):  # verifies: REQ-EXTRACT-1099#CASE-6
        py = ('def f():\n    s = "# TODO: example"\n    t = "# noqa"\n    return s\n'
              "x = 1  # TODO: real\n")
        _text, asks = self._draft("strs.py", py)
        self.assertEqual(len(asks), 1, asks)
        self.assertIn("`strs.py:5`", asks[0])
        js = ('const text = "catch (e) {}";\nconst note = "// FIXME later";\n'
              "// catch (e) {} is wrong\n/* catch {} */\n")
        _text, asks = self._draft("strs.js", js)
        self.assertEqual(asks, [])
        _text, asks = self._draft("real.js", '// "quoted"\ntry { go(); } catch (e) {}\n')
        self.assertEqual(len(asks), 1, asks)
        self.assertIn("`real.js:2`", asks[0])
        text, asks = self._draft("open.py", 's = "# TODO: x\n')
        self.assertEqual(asks, [])
        self.assertIn("comment markers", text.split("## Context")[1])

    def test_a_partial_scan_says_what_it_did_not_look_for(self):  # verifies: REQ-EXTRACT-1099#CASE-7
        for name, src in (("bad.py", "def f(:\n    pass\n"),
                          ("main.rs", "fn main() { let x = 5; }\n")):
            text, asks = self._draft(name, src)
            self.assertEqual(asks, [], name)
            self.assertIn("not looked for", text.split("## Context")[1], name)
        text, _asks = self._draft("clean.py", "def go():\n    return 1\n")
        self.assertNotIn("not looked for", text.split("## Context")[1])


class DraftObservedSurface(unittest.TestCase):  # tested-by: ARCH-EXTRACT-008  # tested-by: REQ-EXTRACT-851
    def test_where_lists_signatures_contract_stays_empty(self):  # verifies: REQ-EXTRACT-851#CASE-4  # verifies: REQ-EXTRACT-851#CASE-5  # verifies: REQ-EXTRACT-851#CASE-6  # verifies: ARCH-EXTRACT-008#CASE-6
        with tempfile.TemporaryDirectory() as d:
            code = os.path.join(d, "code")
            _write(os.path.join(code, "svc.py"),
                   '"""Talks to the API."""' + chr(10) + "def fetch(url):" + chr(10) + "    pass" + chr(10)
                   + "def parse(text, strict):" + chr(10) + "    pass" + chr(10))
            _write(os.path.join(code, "raw.go"), "package raw" + chr(10))
            rd = os.path.join(d, "requirements")
            with redirect_stdout(io.StringIO()):
                R.cmd_extract(R.Workspace({}, {}, rd, code))
            with open(os.path.join(rd, "DRAFT-SVC.md"), encoding="utf-8") as f:
                svc = f.read()
            where = svc.split("## Context")[1]
            self.assertIn("`def fetch(url)`", where)
            self.assertIn("`def parse(text, strict)`", where)
            self.assertIn("module: Talks to the API.", where)
            self.assertEqual(R._bullets(svc, "description"), [])
            with open(os.path.join(rd, "DRAFT-RAW.md"), encoding="utf-8") as f:
                self.assertNotIn("Observed surface", f.read())     # no parser for Go: no hint, no noise


class StatementSize(unittest.TestCase):  # tested-by: ARCH-ATOMICITY-049  # tested-by: REQ-ATOMICITY-824  # tested-by: REQ-ATOMICITY-825
    """The `statement-size` heuristic: measured per CLAUSE, advisory, and deliberately
    blind to atomicity. The blindness is asserted, not just documented — see AC-6."""
    CONTRACT = "## WHAT — Contract (normative)"
    ACCEPT = "## HOW — Acceptance (= tests)"

    def _body(self, contract):
        return "# T\n\n{}\n{}\n{}\n- ok.\n- ok.\n- ok.\n".format(
            self.CONTRACT, contract, self.ACCEPT)

    def _findings(self, contract, exempt=None):
        meta = {"status": "confirmed"}
        if exempt:
            meta["lint_exempt"] = exempt
        r = {"meta": meta, "body": self._body(contract)}
        return R.lint_requirement("REQ-X-001", r)

    @staticmethod
    def _words(n, word="alpha"):
        return " ".join([word] * n)

    def test_clause_over_the_threshold_is_reported_once(self):  # verifies: ARCH-ATOMICITY-049#CASE-1  # verifies: REQ-ATOMICITY-824#CASE-4  # verifies: REQ-ATOMICITY-824#CASE-5  # verifies: REQ-ATOMICITY-825#CASE-2
        fs = self._findings("- {}.\n".format(self._words(155)))
        hits = [f for f in fs if f["check"] == "statement-size"]
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["severity"], "warn")          # advisory: never an error
        self.assertEqual(hits[0]["clause_n"], 1)
        self.assertIn("155 words", hits[0]["detail"])

    def test_clause_under_the_threshold_is_silent(self):  # verifies: ARCH-ATOMICITY-049#CASE-2
        fs = self._findings("- {}.\n".format(self._words(140)))
        self.assertNotIn("statement-size", [f["check"] for f in fs])

    def test_a_backticked_span_counts_as_one_word(self):  # verifies: ARCH-ATOMICITY-049#CASE-3  # verifies: REQ-ATOMICITY-825#CASE-3
        # 20 plain words + one 60-word code span = 21 counted words, well under the ceiling.
        clause = "- {} `{}`.\n".format(self._words(20), self._words(140, "code"))
        self.assertEqual(len(clause.split()), 161)              # raw split would trip the ceiling
        self.assertEqual(R._clause_words(clause[2:]), 21)      # collapsed count does not
        self.assertNotIn("statement-size", [f["check"] for f in self._findings(clause)])

    def test_a_nested_sub_bullet_is_its_own_clause(self):  # verifies: ARCH-ATOMICITY-049#CASE-4  # verifies: REQ-ATOMICITY-825#CASE-4
        contract = "- {}.\n  - {}.\n".format(self._words(40), self._words(155))
        hits = [f for f in self._findings(contract) if f["check"] == "statement-size"]
        self.assertEqual(len(hits), 1)                         # the parent is not flagged
        self.assertEqual(hits[0]["clause_n"], 2)               # the sub-bullet is

    def test_lint_exempt_silences_the_check(self):  # verifies: ARCH-ATOMICITY-049#CASE-5  # verifies: REQ-ATOMICITY-824#CASE-6
        contract = "- {}.\n".format(self._words(155))
        self.assertIn("statement-size", [f["check"] for f in self._findings(contract)])
        fs = self._findings(contract, exempt=["statement-size"])   # frontmatter yields a real list
        self.assertNotIn("statement-size", [f["check"] for f in fs])

    def test_a_short_clause_with_two_obligations_passes(self):  # verifies: ARCH-ATOMICITY-049#CASE-6  # verifies: REQ-ATOMICITY-824#CASE-2  # verifies: REQ-ATOMICITY-825#CASE-1
        # The epistemic limit, asserted as behaviour: this clause is NOT atomic, and the
        # check passes it anyway. Passing proves nothing about atomicity — a future change
        # that made this fail would be claiming a determination the engine cannot make.
        contract = ("- The service issues a token on valid credentials, and the service "
                    "revokes it on logout.\n")
        self.assertLess(R._clause_words(contract[2:]), R.LINT_STATEMENT_WORDS)
        self.assertNotIn("statement-size", [f["check"] for f in self._findings(contract)])

    def test_a_glossary_comment_is_not_a_clause(self):  # verifies: REQ-ATOMICITY-825#CASE-6
        # _prose_lint does not skip HTML comments; _contract_clauses must, or the template's
        # own glossary block would be measured as a clause.
        contract = "<!-- {} -->\n- short.\n".format(self._words(160))
        self.assertEqual([n for n, _ in R._contract_clauses(self._body(contract))], [1])
        self.assertNotIn("statement-size", [f["check"] for f in self._findings(contract)])

    def test_wrapped_clause_is_joined_before_counting(self):  # verifies: REQ-ATOMICITY-825#CASE-7
        # The reason this check cannot reuse _prose_lint: these files wrap near 95 columns,
        # so an 80-word clause reaches the per-line checks as six ~13-word lines.
        words = self._words(155).split()
        wrapped = "- " + "\n  ".join(" ".join(words[i:i + 13]) for i in range(0, 155, 13)) + ".\n"
        self.assertTrue(max(len(l.split()) for l in wrapped.splitlines()) < 25)
        hits = [f for f in self._findings(wrapped) if f["check"] == "statement-size"]
        self.assertEqual(len(hits), 1)


class Decompose(unittest.TestCase):  # tested-by: ARCH-DECOMPOSE-050  # tested-by: REQ-DECOMPOSE-837  # tested-by: REQ-DECOMPOSE-838  # tested-by: REQ-DECOMPOSE-839
    """`lint --decompose`: opt-in, writes one draft per statement-size finding, never
    touches the parent, and is a no-op on re-run."""
    CONTRACT = "## WHAT — Contract (normative)"
    ACCEPT = "## HOW — Acceptance (= tests)"

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.reqs_dir = os.path.join(self.tmp, "requirements")
        os.makedirs(self.reqs_dir)
        self.long = " ".join(["alpha"] * 155)
        self.body = "# T\n\n{}\n- {}.\n{}\n- ok.\n- ok.\n- ok.\n".format(
            self.CONTRACT, self.long, self.ACCEPT)
        self.parent = os.path.join(self.reqs_dir, "REQ-AUTH-012.md")
        _write(self.parent, "---\nid: REQ-AUTH-012\nstatus: confirmed\n---\n" + self.body)
        self.reqs = {"REQ-AUTH-012": {
            "meta": {"status": "confirmed", "layer": "feature", "owner": "Ana"},
            "body": self.body}}

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _lint(self, reqs_dir=None, **kw):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = R.cmd_lint(R.Workspace(self.reqs, None, reqs_dir), **kw)
        return code, buf.getvalue()

    def _created(self):
        return sorted(f for f in os.listdir(self.reqs_dir) if f != "REQ-AUTH-012.md")

    def test_default_run_reports_but_writes_nothing(self):  # verifies: ARCH-DECOMPOSE-050#CASE-1  # verifies: REQ-DECOMPOSE-837#CASE-1  # verifies: REQ-LINT-863#CASE-2
        code, out = self._lint()
        self.assertIn("statement-size", out)
        self.assertEqual(self._created(), [])          # the hook and CI run this path
        self.assertEqual(code, 0)

    def test_decompose_creates_one_draft_depending_on_the_parent(self):  # verifies: ARCH-DECOMPOSE-050#CASE-2  # verifies: REQ-DECOMPOSE-837#CASE-2  # verifies: REQ-DECOMPOSE-838#CASE-1  # verifies: REQ-DECOMPOSE-838#CASE-2
        self._lint(decompose=True, reqs_dir=self.reqs_dir)
        made = self._created()
        self.assertEqual(len(made), 1)
        text = open(os.path.join(self.reqs_dir, made[0]), encoding="utf-8").read()
        self.assertIn("status: draft", text)
        self.assertIn("depends_on: [REQ-AUTH-012]", text)
        self.assertIn(self.long, text)                 # the clause is carried over verbatim

    def test_the_parent_is_never_modified(self):  # verifies: ARCH-DECOMPOSE-050#CASE-3  # verifies: REQ-DECOMPOSE-839#CASE-1
        before = open(self.parent, "rb").read()
        self._lint(decompose=True, reqs_dir=self.reqs_dir)
        self.assertEqual(open(self.parent, "rb").read(), before)

    def test_clause_12_does_not_stand_for_clause_1(self):
        # tested-by: REQ-DECOMPOSE-839 @unit
        _write(os.path.join(self.reqs_dir, "X.md"), "<!-- decomposed-from: REQ-A-001#12 -->\n")
        self.assertTrue(R.decompose._already_decomposed(self.reqs_dir, "REQ-A-001", 12))
        self.assertFalse(R.decompose._already_decomposed(self.reqs_dir, "REQ-A-001", 1))

    def test_the_draft_records_that_the_split_was_by_word_count(self):  # verifies: ARCH-DECOMPOSE-050#CASE-4  # verifies: REQ-DECOMPOSE-839#CASE-2  # verifies: REQ-DECOMPOSE-839#CASE-3
        _, out = self._lint(decompose=True, reqs_dir=self.reqs_dir)
        text = open(os.path.join(self.reqs_dir, self._created()[0]), encoding="utf-8").read()
        self.assertIn("WORD COUNT, never by obligation", text)
        self.assertIn("word count, not by obligation", out)   # and on stdout

    def test_the_id_takes_the_next_free_corpus_number(self):  # verifies: ARCH-DECOMPOSE-050#CASE-5  # verifies: REQ-DECOMPOSE-838#CASE-3
        _write(os.path.join(self.reqs_dir, "REQ-ZZ-049.md"), "---\nid: REQ-ZZ-049\n---\n")
        self._lint(decompose=True, reqs_dir=self.reqs_dir)
        self.assertIn("REQ-AUTH-050.md", self._created())

    def test_a_scaffold_asks_no_question_and_names_a_command_that_exists(self):
        from reqmap_engine.decompose import DECOMPOSED_TEMPLATE as text
        self.assertNotIn("Verify intent", text)     # how to split is no question (ADR-0114)
        self.assertNotIn("`lint", text)             # `lint` is no verb since v8
        self.assertNotIn("<precondition>", text)    # an empty section, as ADR-0107 has it

    def test_rerunning_skips_the_same_clause(self):  # verifies: ARCH-DECOMPOSE-050#CASE-6  # verifies: REQ-DECOMPOSE-839#CASE-4
        self._lint(decompose=True, reqs_dir=self.reqs_dir)
        made = self._created()
        stamp = open(os.path.join(self.reqs_dir, made[0]), "rb").read()
        _, out = self._lint(decompose=True, reqs_dir=self.reqs_dir)
        self.assertIn("skipped", out)
        self.assertIn("has none left", out)            # not "has none": it was skipped
        self.assertEqual(self._created(), made)        # no second file under a fresh number
        self.assertEqual(open(os.path.join(self.reqs_dir, made[0]), "rb").read(), stamp)

    def test_decompose_without_reqs_dir_writes_nothing(self):
        code, out = self._lint(decompose=True)         # defensive: no directory, no write
        self.assertIn("statement-size", out)
        self.assertEqual(self._created(), [])
        self.assertEqual(code, 0)

    def test_already_decomposed_skips_undecodable_sibling(self):  # bug: decompose-except-oserror-only
        _write(os.path.join(self.reqs_dir, "REQ-AUTH-013.md"), "status: draft\n")
        bad = os.path.join(self.reqs_dir, "REQ-BAD-014.md")
        with open(bad, "wb") as f:
            f.write(b"\xff\xfe\x00bad utf-8 \x80\x81")
        # must not raise UnicodeDecodeError; simply skip the undecodable sibling
        self.assertFalse(R._already_decomposed(self.reqs_dir, "REQ-AUTH-012", 1))


class OversizeUnify(unittest.TestCase):  # tested-by: ARCH-DECOMPOSE-050  # tested-by: ARCH-NEXT-013  # tested-by: REQ-DECOMPOSE-839
    """The shared `_oversize` predicate: `next`'s Granularity bucket and
    `lint_requirement`'s `ac-count-high` check must report the identical id set for the
    same corpus -- same threshold (LINT_AC_MAX, unchanged), same LINT_STATUSES scope
    (drafts excluded), same `lint_exempt: [ac-count-high]` honoring. Also covers
    `--decompose`'s ac-count-high triage-stub path, extended alongside the predicate."""
    ACCEPT = "## HOW — Acceptance (= tests)"

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.reqs_dir = os.path.join(self.tmp, "requirements")
        os.makedirs(self.reqs_dir)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _body(self, n):
        return "# T\n\n{}\n{}".format(
            self.ACCEPT, "".join("- AC {}.\n".format(i) for i in range(n)))

    def _granularity_ids(self, out):
        m = re.search(r"Granularity \(\d+\)\n((?:  .+\n)+)", out)
        ids = set()
        if m:
            for line in m.group(1).splitlines():
                mm = re.match(r"  (\S+)   \(", line)
                if mm:
                    ids.add(mm.group(1))
        return ids

    def test_next_and_lint_agree_on_ac_count_high_set(self):
        reqs = {}
        for n in range(5, 10):
            reqs["REQ-N{}-001".format(n)] = {
                "meta": {"status": "confirmed", "layer": "feature"},
                "body": self._body(n)}
            reqs["REQ-N{}X-002".format(n)] = {
                "meta": {"status": "confirmed", "layer": "feature",
                         "lint_exempt": ["ac-count-high"]},
                "body": self._body(n)}
        members = {rid: [("implements", "x.py", 1), ("tested-by", "t.py", 1)] for rid in reqs}
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.cmd_next(R.Workspace(reqs, members), True)
        next_ids = self._granularity_ids(buf.getvalue())
        lint_ids = {rid for rid, r in reqs.items()
                    if "ac-count-high" in [f["check"] for f in R.lint_requirement(rid, r)]}
        self.assertEqual(next_ids, lint_ids)
        # a bug that leaves both sets empty (or both wrong in the same way) would still
        # pass the equality check above -- pin the actual expected members too.
        self.assertEqual(lint_ids, {"REQ-N8-001", "REQ-N9-001"})

    def test_oversize_predicate_excludes_draft_status(self):
        r = {"meta": {"status": "draft", "layer": "feature"}, "body": self._body(9)}
        self.assertFalse(R._oversize("REQ-DRAFT-001", r))
        reqs = {"REQ-DRAFT-001": r}
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.cmd_next(R.Workspace(reqs, {}), True)
        self.assertNotIn("Granularity", buf.getvalue())

    def test_decompose_covers_statement_size_only(self):  # verifies: ARCH-DECOMPOSE-050#CASE-7  # verifies: REQ-DECOMPOSE-839#CASE-5
        """`--decompose` must NOT scaffold anything for an over-LINT_AC_MAX parent.
        An `ac-count-high` triage-stub path existed briefly and was removed before it
        shipped: it was unreachable in the live corpus (0 non-exempt oversize
        requirements) and ADR-0022, adopted in the same change, forbids shipping on a
        signal with no fire rate and no confirmation sample. This test is the tripwire
        against re-adding it without meeting that bar."""
        body = self._body(8)
        _write(os.path.join(self.reqs_dir, "REQ-BIG-012.md"),
               "---\nid: REQ-BIG-012\nstatus: confirmed\n---\n" + body)
        reqs = {"REQ-BIG-012": {
            "meta": {"status": "confirmed", "layer": "feature", "owner": "Ana"},
            "body": body}}
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.cmd_lint(R.Workspace(reqs, None, self.reqs_dir), decompose=True)
        out = buf.getvalue()
        # the finding is still REPORTED (warn-only check untouched) ...
        self.assertIn("ac-count-high", out)
        # ... but nothing is written for it.
        self.assertEqual(
            sorted(f for f in os.listdir(self.reqs_dir) if f != "REQ-BIG-012.md"), [],
            "--decompose scaffolded a file for an ac-count-high finding; that path was "
            "removed on purpose (ADR-0022) and must not come back without its bar met")
        self.assertNotIn("triage stub", out)

    def test_no_ac_count_high_decompose_symbols_remain(self):
        """Grep-level guard: the removed path leaves no orphan behind."""
        src = open(R.__file__, encoding="utf-8").read()
        for sym in ("_decompose_ac_count_high", "AC_COUNT_TRIAGE_TEMPLATE"):
            self.assertNotIn(sym, src, "{} was reintroduced".format(sym))


class LiveCorpusReachability(unittest.TestCase):  # tested-by: ARCH-DECOMPOSE-050
    """Skeptic-stage closure: the OversizeUnify tests above run against SYNTHETIC
    corpora that manufacture a non-exempt over-threshold parent this repo does not
    actually have, so they stay green even if ARCH-DECOMPOSE-050's prose overclaims
    what `--decompose` reaches in THIS corpus. This test reads the real corpus and
    pins the honest-narrowing sentence in place: `--decompose` covers `statement-size`
    only, and `ac-count-high` fires on nobody here."""

    def test_arch_decompose_050_prose_matches_live_corpus_reachability(self):
        real_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "requirements")
        reqs = R.load_requirements(real_dir)
        non_exempt_over = [rid for rid, r in reqs.items() if R._oversize(rid, r)]
        text = open(os.path.join(real_dir, "ARCH-DECOMPOSE-050.md"), encoding="utf-8").read()
        self.assertEqual(
            non_exempt_over, [],
            "the live corpus now has a non-exempt oversize requirement ({}) -- "
            "ARCH-DECOMPOSE-050's reachability prose is stale".format(non_exempt_over))
        self.assertIn("not currently reachable", text)


class FanOut(unittest.TestCase):  # tested-by: ARCH-FANOUT-052  # tested-by: REQ-FANOUT-852
    """Hierarchy breadth on the satisfies graph, leaves exempt."""
    CONTRACT = "## WHAT — Contract (normative)"
    ACCEPT = "## HOW — Acceptance (= tests)"

    def _body(self):
        return "# T\n\n{}\n- `x` does one thing.\n{}\n- a.\n- b.\n- c.\n".format(
            self.CONTRACT, self.ACCEPT)

    def _checks(self, children):
        r = {"meta": {"status": "confirmed"}, "body": self._body()}
        return [f["check"] for f in R.lint_requirement("REQ-P-001", r, children=children)]

    def _level_checks(self, level, children):
        r = {"meta": {"status": "confirmed", "level": level}, "body": self._body()}
        return [f for f in R.lint_requirement("REQ-P-001", r, children=children)
                if f["check"] == "fan-out"]

    def test_too_few_children_is_reported_without_a_declared_level(self):
        # The fallback band (5-20) still carries a floor: a repo that never adopts the
        # `level:` axis must see exactly what it saw before (ADR-0019's doubly-opt-in rule).
        fs = [f for f in R.lint_requirement(
            "REQ-P-001", {"meta": {"status": "confirmed"}, "body": self._body()},
            children=3) if f["check"] == "fan-out"]
        self.assertEqual(len(fs), 1)
        self.assertEqual(fs[0]["severity"], "warn")
        self.assertIn("too few", fs[0]["detail"])

    # Per-level ceilings, with no floor at either declared level. A blind review of all
    # nine findings the old uniform floor produced confirmed 0 of 9 as real, and three of
    # them had appeared *because* the corpus was correctly cleaned up — so the floor was
    # dropped rather than retuned. See ARCH-FANOUT-052 and CHANGELOG v3.1.0.
    def test_architecture_has_no_floor(self):  # verifies: ARCH-FANOUT-052#CASE-1  # verifies: REQ-FANOUT-852#CASE-5
        self.assertEqual(self._level_checks("architecture", 3), [])

    def test_architecture_ceiling_is_thirty(self):  # verifies: ARCH-FANOUT-052#CASE-3  # verifies: REQ-FANOUT-852#CASE-4
        self.assertEqual(self._level_checks("architecture", 30), [])
        fs = self._level_checks("architecture", 32)
        self.assertEqual(len(fs), 1)
        self.assertIn("too many", fs[0]["detail"])
        self.assertIn("over 30", fs[0]["detail"])

    def test_system_ceiling_is_ten(self):  # verifies: ARCH-FANOUT-052#CASE-6  # verifies: REQ-FANOUT-852#CASE-4
        self.assertEqual(self._level_checks("system", 10), [])
        fs = self._level_checks("system", 11)
        self.assertEqual(len(fs), 1)
        self.assertIn("over 10", fs[0]["detail"])
        # the same count is silent one level down — that is the point of per-level bands
        self.assertEqual(self._level_checks("architecture", 11), [])

    def test_a_count_inside_the_band_is_silent(self):  # verifies: ARCH-FANOUT-052#CASE-2
        self.assertNotIn("fan-out", self._checks(8))

    def test_too_many_children_is_reported(self):  # verifies: ARCH-FANOUT-052#CASE-3  # verifies: REQ-FANOUT-852#CASE-1
        fs = [f for f in R.lint_requirement(
            "REQ-P-001", {"meta": {"status": "confirmed"}, "body": self._body()},
            children=25) if f["check"] == "fan-out"]
        self.assertEqual(len(fs), 1)
        self.assertIn("too many", fs[0]["detail"])

    def test_a_leaf_is_never_reported(self):  # verifies: ARCH-FANOUT-052#CASE-4  # verifies: REQ-FANOUT-852#CASE-3
        self.assertNotIn("fan-out", self._checks(0))

    def test_a_corpus_with_no_satisfies_edges_reports_nothing(self):  # verifies: ARCH-FANOUT-052#CASE-5
        # `children` omitted entirely is the shape cmd_lint passes for a corpus that has
        # never adopted `satisfies:` — the check must stay silent there.
        self.assertNotIn("fan-out", self._checks(None))

    def test_the_band_is_read_against_satisfies_not_depends_on(self):  # verifies: REQ-FANOUT-852#CASE-2
        # depends_on out-degree in this corpus maxes out at 3; a 5-20 band read against it
        # would flag every requirement. Guard the axis, not just the numbers.
        self.assertEqual((R.LINT_FANOUT_MIN, R.LINT_FANOUT_MAX), (5, 20))
        reqs = {"REQ-H-001": {"meta": {"status": "confirmed"}, "body": self._body()}}
        for key, seen in (("depends_on", 0), ("satisfies", 1)):
            kids = {"REQ-K-%03d" % i: {"meta": {"status": "confirmed", key: ["REQ-H-001"]},
                                       "body": self._body()} for i in range(25)}
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_lint(R.Workspace(dict(reqs, **kids), None, None))
            self.assertEqual(seen, buf.getvalue().count("25 requirement(s) satisfy"), key)


class NoShrinkVerb(unittest.TestCase):  # tested-by: ARCH-DECOMPOSE-050
    """ADR-0027 (superseding ADR-0021): the engine deletes a requirement through one
    path, `_wipe`, which resets everything; v9.0.0 removed the other (ADR-0109).

    This test is trivially green the day it is written — that is the point. It
    fails the moment a second delete path appears, which routes the author back
    to docs/adr/0021-corpus-grows-only-by-design.md to revisit the decision
    deliberately instead of drifting past it."""

    _DELETE_CALLS = ("os.remove", "os.unlink", "shutil.rmtree", "os.rename", "shutil.move")

    def _enclosing_def(self, lines, idx):
        """Name of the innermost top-level `def` above line *idx*, or None."""
        for j in range(idx, -1, -1):
            if lines[j].startswith("def "):
                return lines[j][4:].split("(")[0]
        return None

    def test_delete_calls_live_only_in_wipe(self):
        src = open(R.__file__, encoding="utf-8").read().split("\n")
        offenders = []
        for i, line in enumerate(src):
            code = line.split("#", 1)[0]           # ignore mentions in comments
            if not any(call + "(" in code for call in self._DELETE_CALLS):
                continue
            owner = self._enclosing_def(src, i)
            if owner != "_wipe":   # ADR-0109
                offenders.append("{}:{} in {}() -> {}".format(
                    os.path.basename(R.__file__), i + 1, owner, line.strip()))
        self.assertEqual(offenders, [], "\n".join(
            ["a second requirement-removing path appeared; ADR-0109 sanctions exactly one",
             "(_wipe). Adding one is allowed, but it",
             "supersedes that record — write the new ADR first, then update this test:"]
            + offenders))


class ExtractRungs(unittest.TestCase):  # tested-by: REQ-EXTRACT-981
    """ADR-0030: extraction drafts a pyramid, and marks every rung it invented."""

    def _extract(self, d):
        rq = os.path.join(d, "requirements")
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.cmd_extract(R.Workspace(R.load_requirements(rq), {}, rq, d))
        return rq, buf.getvalue()

    @staticmethod
    def _meta(path):
        with open(path, encoding="utf-8") as f:
            return R.parse_frontmatter(f.read())[0]

    def test_a_code_draft_asserts_its_rung(self):  # verifies: REQ-EXTRACT-981#CASE-1
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "src", "thing.py"), "def a():\n    return 1\n")
            rq, _ = self._extract(d)
            drafts = [f for f in os.listdir(rq) if f.startswith("DRAFT-")]
            self.assertEqual(len(drafts), 1)
            meta = self._meta(os.path.join(rq, drafts[0]))
        self.assertEqual(meta.get("level"), "code")
        self.assertEqual(meta.get("level_source"), "auto")

    def test_one_architecture_draft_per_source_directory(self):  # verifies: REQ-EXTRACT-981#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "src", "store", "a.py"), "def a():\n    return 1\n")
            _write(os.path.join(d, "src", "store", "b.py"), "def b():\n    return 2\n")
            _write(os.path.join(d, "src", "cli", "c.py"), "def c():\n    return 3\n")
            rq, _ = self._extract(d)
            arch = sorted(f for f in os.listdir(rq) if f.startswith("ARCH-"))
            kids = {}
            for f in os.listdir(rq):
                if not f.startswith("DRAFT-"):
                    continue
                m = self._meta(os.path.join(rq, f))
                kids.setdefault(R._as_list(m.get("satisfies"))[0], []).append(f)
        self.assertEqual(len(arch), 2, arch)
        # each architecture draft is satisfied by exactly the drafts of its own directory
        self.assertEqual(sorted(len(v) for v in kids.values()), [1, 2])

    def test_the_system_rung_is_a_named_hole(self):  # verifies: REQ-EXTRACT-981#CASE-3
        """A stakeholder need is not in the source. The engine refuses to guess one and
        says so in the node's own title, rather than minting a plausible-looking need."""
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "src", "a.py"), "def a():\n    return 1\n")
            rq, _ = self._extract(d)
            needs = [f for f in os.listdir(rq) if f.startswith("SYS-")]
            self.assertEqual(len(needs), 1, needs)
            path = os.path.join(rq, needs[0])
            meta = self._meta(path)
            with open(path, encoding="utf-8") as f:
                body = f.read()
            arch = [f for f in os.listdir(rq) if f.startswith("ARCH-")]
            up = {R._as_list(self._meta(os.path.join(rq, a)).get("satisfies"))[0] for a in arch}
        self.assertEqual(meta.get("layer"), "need")
        self.assertEqual(meta.get("level"), "system")
        self.assertEqual(meta.get("level_source"), "auto")
        self.assertIn("NAME THIS NEED", body)
        self.assertEqual(up, {meta["id"]})

    def test_a_second_run_overwrites_nothing(self):  # verifies: REQ-EXTRACT-981#CASE-4
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "src", "a.py"), "def a():\n    return 1\n")
            rq, _ = self._extract(d)
            before = {f: open(os.path.join(rq, f), encoding="utf-8").read()
                      for f in os.listdir(rq)}
            self._extract(d)
            after = {f: open(os.path.join(rq, f), encoding="utf-8").read()
                     for f in os.listdir(rq)}
        self.assertEqual(before, after)

    def test_a_flat_repo_is_told_its_one_directory_is_past_the_band(self):  # verifies: REQ-EXTRACT-981#CASE-5
        with tempfile.TemporaryDirectory() as d:
            for i in range(31):
                _write(os.path.join(d, "m{}.py".format(i)), "def f{}():\n    return 1\n".format(i))
            _rq, out = self._extract(d)
        self.assertIn("note: 1 `level: architecture` parent(s) hold more than 30 children "
                      "(largest: ARCH-ROOT-001, 31)", out)
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "src", "a.py"), "def a():\n    return 1\n")
            _rq, out = self._extract(d)
        self.assertNotIn("note:", out)


class ExtractSecondRun(unittest.TestCase):  # tested-by: REQ-EXTRACT-981  # tested-by: REQ-EXTRACT-850  # tested-by: REQ-EXTRACT-1216
    """`init` on a repository that already holds its drafts, as it is after code has grown."""

    def _init(self, d, files):
        rq = os.path.join(d, "requirements")
        os.makedirs(rq, exist_ok=True)
        for rel in files:
            _write(os.path.join(d, *rel.split("/")), "x = 1\n")
        reqs = R.load_requirements(rq)
        ws = R.Workspace(reqs, R.scan_members(d, rq), rq, d)
        with redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as noted:
            R.cmd_candidates(ws)
        self.plan, self.plan_noted = json.loads(out.getvalue()), noted.getvalue()
        with redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as noted:
            R.cmd_extract(ws)
        self.said, self.noted = out.getvalue(), noted.getvalue()
        now = R.load_requirements(rq)
        # whatever the corpus looks like, the plan names what `init` then writes
        self.assertEqual(
            {c["draft_id"]: [c["arch_id"]] for c in self.plan["candidates"] if c["draft_id"]},
            {rid: r["meta"]["satisfies"] for rid, r in now.items()
             if rid.startswith("DRAFT-") and rid not in reqs
             and "(prose capability)" not in r["body"]})     # the plan lists no prose
        return rq, now

    def test_a_new_file_joins_the_parent_of_its_own_directory(self):  # verifies: REQ-EXTRACT-981#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _rq, reqs = self._init(d, ["app/src/lib/a.py", "src/lib/b.py"])
            self.assertEqual(["ARCH-SRC-LIB-002"], reqs["DRAFT-SRC-LIB-B"]["meta"]["satisfies"])
            _rq, reqs = self._init(d, ["src/lib/c.py"])
            self.assertEqual(["ARCH-SRC-LIB-002"], reqs["DRAFT-SRC-LIB-C"]["meta"]["satisfies"])
            self.assertEqual({"ARCH-SRC-LIB-002"},
                             {c["arch_id"] for c in self.plan["candidates"] if c["arch_id"]})
            _rq, reqs = self._init(d, ["web/src/lib/d.py"])
        self.assertEqual(["ARCH-SRC-LIB-003"], reqs["DRAFT-WEB-SRC-LIB-D"]["meta"]["satisfies"])

    @staticmethod
    def _arch(rq, name="ARCH-SRC-001"):
        with open(os.path.join(rq, name + ".md"), encoding="utf-8", newline="") as f:
            return f.read()

    def test_a_new_draft_is_listed_in_its_generated_parent(self):  # verifies: REQ-EXTRACT-1216#CASE-1
        for eol in ("\n", "\r\n"):
            with self.subTest(eol=eol), tempfile.TemporaryDirectory() as d:
                rq, _reqs = self._init(d, ["src/a.py"])
                before = self._arch(rq).replace("\r\n", "\n").replace("\n", eol)
                with open(os.path.join(rq, "ARCH-SRC-001.md"), "w", encoding="utf-8",
                          newline="") as f:
                    f.write(before)
                self._init(d, ["src/b.py", "src/c.py"])
                link = "- [[DRAFT-SRC-{}]]" + eol
                self.assertEqual(before.replace(link.format("A"), "".join(
                    link.format(k) for k in "ABC")), self._arch(rq))
                self.assertIn("ARCH-SRC-001: 2 new draft(s) listed", self.said)

    def test_a_parent_a_person_wrote_in_is_left_alone(self):  # verifies: REQ-EXTRACT-1216#CASE-2
        link = "- [[DRAFT-SRC-A]]"
        for old, new in ((link, "- Money is taken once. [[DRAFT-SRC-A]]"),
                         (link, link + "\n- A refund is a new charge."),
                         (link, link + "\n\nWritten by hand."),
                         ("status: draft", "status: confirmed"),
                         ("level_source: auto\n", "")):
            with self.subTest(new=new), tempfile.TemporaryDirectory() as d:
                rq, _reqs = self._init(d, ["src/a.py"])
                text = self._arch(rq).replace("\r\n", "\n")
                self.assertIn(old, text)
                _write(os.path.join(rq, "ARCH-SRC-001.md"), text.replace(old, new))
                before = self._arch(rq)
                _rq, reqs = self._init(d, ["src/b.py"])
                self.assertEqual(before, self._arch(rq))
                self.assertEqual(["ARCH-SRC-001"], reqs["DRAFT-SRC-B"]["meta"]["satisfies"])
                self.assertNotIn("listed", self.said)

    def test_a_draft_already_listed_is_not_listed_twice(self):  # verifies: REQ-EXTRACT-1216#CASE-3
        with tempfile.TemporaryDirectory() as d:
            rq, _reqs = self._init(d, ["src/a.py", "src/b.py"])
            before = self._arch(rq)
            os.remove(os.path.join(rq, "DRAFT-SRC-B.md"))
            self._init(d, ["src/b.py"])                 # written again, without its tag
            self.assertTrue(os.path.exists(os.path.join(rq, "DRAFT-SRC-B.md")))
            self.assertEqual(before, self._arch(rq))

    @staticmethod
    def _edit(rq, name, *pairs, to=None):
        path = os.path.join(rq, name + ".md")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        for old, new in pairs:
            text = text.replace(old, new)
        os.remove(path)
        _write(os.path.join(rq, (to or name) + ".md"), text)

    def _renamed(self, d, new="ARCH-TAKE-PAYMENT-001", src="src/a.py"):
        """`init` on one file, then its parent renamed as the parent's own text asks."""
        rq, reqs = self._init(d, [src])
        old, = [rid for rid in reqs if rid.startswith("ARCH-")]
        self._edit(rq, old, (old, new), to=new)
        for rid in reqs:
            if rid.startswith("DRAFT-"):
                self._edit(rq, rid, (old, new))
        return rq, new

    def _parents(self, reqs):
        return sorted(rid for rid in reqs if rid.startswith("ARCH-"))

    def test_a_renamed_parent_keeps_its_directory(self):  # verifies: REQ-EXTRACT-981#CASE-6
        for src in ("src/a.py", "src/a.php"):               # `init` cannot tag this .php
            with self.subTest(src=src), tempfile.TemporaryDirectory() as d:
                _rq, new = self._renamed(d, src=src)
                _rq, reqs = self._init(d, ["src/b.py"])
                self.assertEqual([new], self._parents(reqs))
                self.assertEqual([new], reqs["DRAFT-SRC-B"]["meta"]["satisfies"])
                self.assertIn("- [[DRAFT-SRC-B]]", reqs[new]["body"])
                self.assertIn(new + ": 1 new draft(s) listed", self.said)
                self.assertEqual([new], self.plan["pyramid"]["architecture"])

    def test_a_renamed_parent_in_a_shared_file_is_not_written_twice(self):  # verifies: REQ-EXTRACT-981#CASE-6
        with tempfile.TemporaryDirectory() as d:
            rq, new = self._renamed(d)
            os.replace(os.path.join(rq, new + ".md"), os.path.join(rq, "payments.md"))
            _rq, reqs = self._init(d, ["src/b.py"])
            self.assertFalse(os.path.exists(os.path.join(rq, new + ".md")))
        self.assertEqual([new], self._parents(reqs))
        self.assertEqual("payments.md", os.path.basename(reqs[new]["path"]))
        self.assertIn("- [[DRAFT-SRC-B]]", reqs[new]["body"])

    def test_parent_and_child_both_renamed(self):  # verifies: REQ-EXTRACT-981#CASE-6
        with tempfile.TemporaryDirectory() as d:
            rq, new = self._renamed(d)
            self._edit(rq, "DRAFT-SRC-A", ("DRAFT-SRC-A", "PAY-A-001"), to="PAY-A-001")
            _write(os.path.join(d, "src", "a.py"), tag("PAY-A-001") + "\nx = 1\n")
            _rq, reqs = self._init(d, ["src/b.py"])
        self.assertEqual([new], self._parents(reqs))
        self.assertEqual([new], reqs["DRAFT-SRC-B"]["meta"]["satisfies"])

    def test_two_directories_merged_under_one_parent(self):  # verifies: REQ-EXTRACT-981#CASE-6
        with tempfile.TemporaryDirectory() as d:
            rq, _reqs = self._init(d, ["src/a.py", "web/w.py"])
            os.remove(os.path.join(rq, "ARCH-WEB-001.md"))
            self._edit(rq, "DRAFT-WEB-W", ("ARCH-WEB-001", "ARCH-SRC-001"))
            _rq, reqs = self._init(d, ["src/b.py", "web/x.py"])
        self.assertEqual(["ARCH-SRC-001"], self._parents(reqs))
        self.assertIn("- [[DRAFT-SRC-B]]", reqs["ARCH-SRC-001"]["body"])
        self.assertIn("- [[DRAFT-WEB-X]]", reqs["ARCH-SRC-001"]["body"])

    def test_a_confirmed_parent_gets_the_draft_and_keeps_its_text(self):  # verifies: REQ-EXTRACT-981#CASE-6
        with tempfile.TemporaryDirectory() as d:
            rq, new = self._renamed(d)
            self._edit(rq, new, ("status: draft", "status: confirmed"))
            before = self._arch(rq, new)
            _rq, reqs = self._init(d, ["src/b.py"])
            self.assertEqual(before, self._arch(rq, new))
        self.assertEqual([new], reqs["DRAFT-SRC-B"]["meta"]["satisfies"])
        self.assertIn(new + ": 1 new draft(s) under it, its text left as it is", self.said)

    def test_two_parents_for_one_directory_are_named(self):  # verifies: REQ-EXTRACT-981#CASE-7
        with tempfile.TemporaryDirectory() as d:
            rq, _reqs = self._init(d, ["src/a.py", "src/b.py"])
            for kid, new in (("DRAFT-SRC-A", "ARCH-PAY-001"), ("DRAFT-SRC-B", "ARCH-REFUND-001")):
                _write(os.path.join(rq, new + ".md"),
                       self._arch(rq).replace("ARCH-SRC-001", new))
                self._edit(rq, kid, ("ARCH-SRC-001", new))
            os.remove(os.path.join(rq, "ARCH-SRC-001.md"))
            _rq, reqs = self._init(d, ["src/c.py"])
        self.assertEqual(["ARCH-SRC-001"], reqs["DRAFT-SRC-C"]["meta"]["satisfies"])
        for said in (self.noted, self.plan_noted):
            self.assertIn("`src` are under 2 architecture requirements "
                          "(ARCH-PAY-001, ARCH-REFUND-001)", said)
            self.assertIn("ARCH-SRC-001", said)

    def test_only_a_live_architecture_parent_is_reused(self):  # verifies: REQ-EXTRACT-981#CASE-6
        hole = R.SYS_PLACEHOLDER_ID
        for change in ("deleted", "need", "deprecated", "by hand"):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as d:
                rq, new = self._renamed(d)
                if change == "deprecated":
                    self._edit(rq, new, ("status: draft", "status: deprecated"))
                elif change == "by hand":           # a rung a person set says nothing of `src`
                    self._edit(rq, "DRAFT-SRC-A", ("level_source: auto\n", ""))
                else:
                    os.remove(os.path.join(rq, new + ".md"))
                    if change == "need":
                        self._edit(rq, "DRAFT-SRC-A", (new, hole))
                _rq, reqs = self._init(d, ["src/b.py"])
                self.assertEqual(["ARCH-SRC-001"], reqs["DRAFT-SRC-B"]["meta"]["satisfies"])
                self.assertEqual("", self.noted)

    def test_the_plan_gives_files_of_one_name_the_ids_init_writes(self):  # verifies: REQ-PLANDRAFTID-1010#CASE-1
        with tempfile.TemporaryDirectory() as d:
            self._init(d, ["src/a.js", "src/a.py", "src/a.ts"])     # `_init` compares the two
            self.assertEqual(["DRAFT-SRC-A", "DRAFT-SRC-A-2", "DRAFT-SRC-A-3"],
                             [c["draft_id"] for c in self.plan["candidates"]])
            self._init(d, ["src/a.go"])
            self.assertEqual(["DRAFT-SRC-A-4"], [
                c["draft_id"] for c in self.plan["candidates"] if c["draft_id"]])

    def test_a_new_file_whose_id_is_taken_gets_a_draft_of_its_own(self):  # verifies: REQ-EXTRACT-850#CASE-1
        with tempfile.TemporaryDirectory() as d:
            self._init(d, ["src/a.py"])
            rq, reqs = self._init(d, ["src/a.js"])
            self.assertIn("DRAFT-SRC-A-2", reqs)
            self.assertEqual("src/a.js", R.scan_members(d, rq)["DRAFT-SRC-A-2"][0][1])

    def test_a_draft_whose_source_has_no_tag_still_holds_its_id(self):  # verifies: REQ-EXTRACT-850#CASE-1
        with tempfile.TemporaryDirectory() as d:
            self._init(d, ["src/page.php"])                 # a type `init` cannot tag here
            for new in (["src/page.js"], []):
                rq, reqs = self._init(d, new)
                drafts = {rid: r["body"] for rid, r in reqs.items() if rid.startswith("DRAFT-")}
                self.assertEqual(["DRAFT-SRC-PAGE", "DRAFT-SRC-PAGE-2"], sorted(drafts))
                self.assertIn("extracted from src/page.php.", drafts["DRAFT-SRC-PAGE"])
                self.assertIn("extracted from src/page.js.", drafts["DRAFT-SRC-PAGE-2"])
                self.assertIn("DRAFT-SRC-PAGE-2", R.scan_members(d, rq))

    def test_a_draft_moved_to_another_file_is_not_written_again(self):  # verifies: REQ-EXTRACT-851#CASE-3
        with tempfile.TemporaryDirectory() as d:
            rq, _reqs = self._init(d, ["src/page.php"])     # a type `init` cannot tag here
            os.replace(os.path.join(rq, "DRAFT-SRC-PAGE.md"), os.path.join(rq, "pages.md"))
            self._init(d, [])
            self.assertFalse(os.path.exists(os.path.join(rq, "DRAFT-SRC-PAGE.md")))

    def test_a_named_need_does_not_bring_the_hole_back(self):  # verifies: REQ-PLANLEVEL-1006#CASE-2
        with tempfile.TemporaryDirectory() as d:
            rq, _reqs = self._init(d, ["src/a.py"])
            hole = R.SYS_PLACEHOLDER_ID
            for name in (hole, "ARCH-SRC-001"):
                path = os.path.join(rq, name + ".md")
                with open(path, encoding="utf-8") as f:
                    text = f.read()
                _write(path, text.replace(hole, "SYS-PAY-001"))
            os.replace(os.path.join(rq, hole + ".md"), os.path.join(rq, "SYS-PAY-001.md"))
            _rq, reqs = self._init(d, ["src/b.py"])
            self.assertNotIn(hole, reqs)
            self.assertIsNone(self.plan["pyramid"]["system"])
            self.assertNotIn("architecture draft(s) proposed", self.said)
            _rq, reqs = self._init(d, ["lib/c.py"])     # a new group still needs one
            self.assertIn(hole, reqs)

    def test_the_root_directory_has_a_title(self):  # verifies: REQ-EXTRACT-981#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _rq, reqs = self._init(d, ["a.py"])
        self.assertIn("# root\n", reqs["ARCH-ROOT-001"]["body"])

    def test_the_question_of_a_prose_draft_is_no_old_question(self):  # verifies: REQ-EXTRACT-850#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "prompts", "one.md"), "# One\n\n## A\n\n## B\n")
            _rq, reqs = self._init(d, [])
        self.assertIn("2 sections", R._verify_bullets(reqs["DRAFT-PROMPTS-ONE"]["body"])[0])
        self.assertEqual([], R.unsorted_questions(reqs))


class CasesAtomicity049(unittest.TestCase):  # tested-by: ARCH-ATOMICITY-049  # tested-by: REQ-ATOMICITY-824  # tested-by: REQ-ATOMICITY-825
    def test_default_statement_size_threshold_is_150(self):  # verifies: REQ-ATOMICITY-824#CASE-3
        self.assertEqual(R.LINT_STATEMENT_WORDS, 150)

    def test_long_acceptance_step_produces_no_statement_size_finding(self):  # verifies: REQ-ATOMICITY-825#CASE-5
        words = " ".join(["beta"] * 200)
        body = ("# T\n\n## WHAT — Contract (normative)\n- short clause.\n\n"
                "## HOW — Acceptance (= tests)\nAC-1\n  Given {}\n  Then ok\n".format(words))
        r = {"meta": {"status": "confirmed"}, "body": body}
        fs = R.lint_requirement("REQ-X-001", r)
        self.assertNotIn("statement-size", [f["check"] for f in fs])


class FanOutCount(unittest.TestCase):  # tested-by: ARCH-FANOUT-052  # tested-by: REQ-FANOUT-852
    def test_a_parent_written_twice_counts_the_child_once(self):
        reqs = {"ARCH-P-001": {"meta": {}, "body": ""},
                "REQ-A-001": {"meta": {"satisfies": ["ARCH-P-001", "ARCH-P-001"]}, "body": ""}}
        self.assertEqual(1, R._fanin_and_kids(reqs)[1]["ARCH-P-001"])
        self.assertEqual(1, R._corpus_shape(reqs)["satisfies_edges"])
        self.assertEqual([["REQ-A-001", "ARCH-P-001"]],
                         R._build_map_data(reqs, {})["upstream_edges"])
        self.assertEqual(["REQ-A-001"], R.model._satisfied_by(reqs)["ARCH-P-001"])


class CasesFanout052(unittest.TestCase):  # tested-by: ARCH-FANOUT-052  # tested-by: REQ-FANOUT-852
    CONTRACT = "## WHAT — Contract (normative)"
    ACCEPT = "## HOW — Acceptance (= tests)"

    def _body(self):
        return "# T\n\n{}\n- `x` does one thing.\n{}\n- a.\n- b.\n- c.\n".format(
            self.CONTRACT, self.ACCEPT)

    def test_fan_out_finding_does_not_fail_the_run(self):  # verifies: REQ-FANOUT-852#CASE-6
        reqs = {"REQ-P-001": {"meta": {"status": "confirmed", "level": "architecture"},
                              "body": self._body()}}
        for i in range(32):
            rid = "REQ-C-{:03d}".format(i)
            reqs[rid] = {"meta": {"status": "confirmed", "satisfies": ["REQ-P-001"]},
                        "body": self._body()}
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = R.cmd_lint(R.Workspace(reqs))
        self.assertIn("fan-out", buf.getvalue())
        self.assertEqual(code, 0)

    def test_lint_exempt_fan_out_suppresses_finding(self):  # verifies: REQ-FANOUT-852#CASE-7
        r = {"meta": {"status": "confirmed", "lint_exempt": ["fan-out"]}, "body": self._body()}
        fs = [f for f in R.lint_requirement("REQ-P-001", r, children=3) if f["check"] == "fan-out"]
        self.assertEqual(fs, [])


class DraftBreadth(unittest.TestCase):  # tested-by: ARCH-FANOUT-052  # tested-by: REQ-FANOUT-1214
    """`sync` names a draft parent over its ceiling; the lint reads no draft."""
    def _reqs(self, n, status="draft", **meta):
        reqs = {"ARCH-P-001": {"meta": dict(meta, status=status, level="architecture")}}
        for i in range(n):
            reqs["REQ-C-%03d" % i] = {"meta": {"status": "draft", "level": "code",
                                               "satisfies": ["ARCH-P-001"]}}
        return reqs

    def _note(self, reqs):
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.note_draft_breadth(reqs)
        return buf.getvalue()

    def _run(self, n, verb):
        with tempfile.TemporaryDirectory() as d:
            rd = os.path.join(d, "requirements")
            os.mkdir(rd)
            for rid, r in self._reqs(n).items():
                up = "satisfies: [ARCH-P-001]\n" if "satisfies" in r["meta"] else ""
                with open(os.path.join(rd, rid + ".md"), "w", encoding="utf-8") as fh:
                    fh.write("---\nid: {}\nstatus: draft\nlevel: {}\nlayer: feature\n"
                             "owner: A\n{}---\n\n# {}\n\n## Description\n- It does {}.\n"
                             .format(rid, r["meta"]["level"], up, rid, rid))
            p = subprocess.run([sys.executable, "-X", "utf8", os.path.abspath(R.__file__),
                                verb, "--reqs", rd, "--code", d], cwd=d,
                               capture_output=True, text=True, encoding="utf-8")
        return p.returncode, p.stdout

    def test_sync_names_an_oversized_draft_parent(self):  # verifies: REQ-FANOUT-1214#CASE-1
        code, out = self._run(31, "sync")
        self.assertEqual(code, 0, out)
        self.assertIn("hold more than 30 children (largest: ARCH-P-001, 31)", out)
        self.assertEqual(out.count("children (largest"), 1)

    def test_sync_is_silent_at_the_ceiling(self):  # verifies: REQ-FANOUT-1214#CASE-2
        code, out = self._run(30, "sync")
        self.assertEqual(code, 0, out)
        self.assertNotIn("children (largest", out)

    def test_a_confirmed_parent_is_left_to_the_lint(self):  # verifies: REQ-FANOUT-1214#CASE-3
        self.assertEqual(self._note(self._reqs(31, "confirmed")), "")

    def test_an_exempt_parent_is_not_named(self):  # verifies: REQ-FANOUT-1214#CASE-4
        self.assertIn("ARCH-P-001", self._note(self._reqs(31)))
        self.assertEqual(self._note(self._reqs(31, lint_exempt=["fan-out"])), "")

    def test_gate_does_not_print_the_note(self):  # verifies: REQ-FANOUT-1214#CASE-5
        self.assertNotIn("children (largest", self._run(31, "gate")[1])


class CasesDecompose050(unittest.TestCase):  # tested-by: ARCH-DECOMPOSE-050  # tested-by: REQ-DECOMPOSE-837
    def test_no_invocation_site_passes_decompose(self):  # verifies: REQ-DECOMPOSE-837#CASE-3
        repo_root = os.path.join(os.path.dirname(os.path.abspath(R.__file__)), "..", "..")
        hook = os.path.join(repo_root, ".githooks", "pre-commit")
        ci = os.path.join(repo_root, ".github", "workflows", "ci.yml")
        if not (os.path.exists(hook) and os.path.exists(ci)):
            self.skipTest("hook/ci files not present (engine seeded outside this repo)")
        for p in (hook, ci):
            text = open(p, encoding="utf-8").read()
            self.assertNotIn("--decompose", text, p)


class PlaceholderLint(unittest.TestCase):  # tested-by: REQ-LINT-1171 @unit
    """A confirmed requirement whose text is still the scaffold passed the gate."""

    def _found(self, clauses, case, status="confirmed"):
        body = ("# T\n\n> why\n\n## Description\nEvery bullet below is binding.\n"
                + clauses + "\n## Cases\nCASE-1 — t\n" + case)
        r = {"meta": {"status": status}, "body": body}
        return [f["detail"] for f in R.lint_requirement("REQ-X-001", r)
                if f["check"] == "empty-section"], r

    TODO = ("- TODO: the behavior.\n- `x` does one thing.\n",
            "  Given  TODO\n  When   TODO\n  Then   TODO\n")

    def test_unwritten_clauses_and_cases_are_counted(self):  # verifies: REQ-LINT-1171#CASE-1
        got, _r = self._found(*self.TODO)
        self.assertEqual(got, ["'## Description' still holds 1 unwritten TODO clause(s)",
                               "'## Cases' still holds 1 unwritten TODO case(s)"])

    def test_prose_about_a_todo_is_not_a_placeholder(self):  # verifies: REQ-LINT-1171#CASE-2
        got, _r = self._found("- TODO.md lists the open work.\n",
                              "  Given  a TODO comment\n  When   TODO markers are read\n"
                              "  Then   one is found\n")
        self.assertEqual(got, [])

    def test_a_draft_is_not_checked(self):  # verifies: REQ-LINT-1171#CASE-3
        _got, r = self._found(*self.TODO, status="draft")
        out = io.StringIO()
        with redirect_stdout(out):
            R.cmd_lint(R.Workspace({"REQ-X-001": r}))
        self.assertNotIn("REQ-X-001", out.getvalue())


class CasesExtract(unittest.TestCase):  # tested-by: ARCH-EXTRACT-008  # tested-by: REQ-EXTRACT-849  # tested-by: REQ-EXTRACT-850  # tested-by: REQ-EXTRACT-851
    def test_draft_skips_already_tagged_file(self):  # verifies: REQ-EXTRACT-849#CASE-2  # verifies: ARCH-EXTRACT-008#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "auth.py"), tag("AUTH-LOGIN-001") + "\ndef login():\n    pass\n")
            reqs_dir = os.path.join(d, "requirements")
            members = {"AUTH-LOGIN-001": [("implements", "auth.py", 1)]}
            with redirect_stdout(io.StringIO()):
                R.cmd_extract(R.Workspace({}, members, reqs_dir, d))
            made = [n for n in os.listdir(reqs_dir) if n.startswith("DRAFT-")] if os.path.isdir(reqs_dir) else []
            self.assertEqual(made, [])

    def test_a_test_file_gets_no_draft(self):  # verifies: REQ-EXTRACT-849#CASE-4
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "core", "app.py"), "def go():\n    return 1\n")
            _write(os.path.join(d, "tests", "test_app.py"), "def test_go():\n    pass\n")
            reqs_dir = os.path.join(d, "requirements")
            with redirect_stdout(io.StringIO()):
                R.cmd_extract(R.Workspace({}, {}, reqs_dir, d))
            self.assertEqual(sorted(os.listdir(reqs_dir)), [
                "ARCH-CORE-001.md", "DRAFT-CORE-APP.md", R.SYS_PLACEHOLDER_ID + ".md"])

    def test_fresh_proposal_is_draft_with_no_placeholder(self):  # verifies: REQ-EXTRACT-850#CASE-2
        with tempfile.TemporaryDirectory() as d:
            code_root = os.path.join(d, "src")
            _write(os.path.join(code_root, "widget.py"), "def go():  # noqa\n    return 1\n")
            _write(os.path.join(code_root, "prompts", "ask.md"), "# Ask\n\n## Role\n\n## Steps\n")
            reqs_dir = os.path.join(d, "requirements")
            with redirect_stdout(io.StringIO()):
                R.cmd_extract(R.Workspace({}, {}, reqs_dir, code_root))
            made = R.load_requirements(reqs_dir)
            self.assertEqual(len(made), 5)      # two drafts, two directories, one need
            for rid, r in made.items():
                self.assertEqual(r["meta"]["status"], "draft", rid)
                self.assertNotIn("TODO", r["body"], rid)
                self.assertLessEqual(len(R._verify_bullets(r["body"])), 1, rid)
                self.assertTrue(R._placeholder_contract(r["body"]), rid)

    def test_marker_heavy_file_scores_higher_risk(self):  # verifies: REQ-EXTRACT-851#CASE-1
        with tempfile.TemporaryDirectory() as d:
            code_root = os.path.join(d, "src")
            clean_src = "\n".join("x{0} = {0}".format(i) for i in range(10)) + "\n"
            messy_src = ("x0 = 0  # TODO fix\n" + "y0 = 0  # noqa\n"
                         + "\n".join("x{0} = {0}".format(i) for i in range(2, 10)) + "\n")
            _write(os.path.join(code_root, "clean.py"), clean_src)
            _write(os.path.join(code_root, "messy.py"), messy_src)
            reqs_dir = os.path.join(d, "requirements")
            with redirect_stdout(io.StringIO()):
                R.cmd_extract(R.Workspace({}, {}, reqs_dir, code_root))
            clean_text = open(os.path.join(reqs_dir, "DRAFT-CLEAN.md"), encoding="utf-8").read()
            messy_text = open(os.path.join(reqs_dir, "DRAFT-MESSY.md"), encoding="utf-8").read()
            clean_risk = int(re.search(r"risk: (\d+)", clean_text).group(1))
            messy_risk = int(re.search(r"risk: (\d+)", messy_text).group(1))
            self.assertGreater(messy_risk, clean_risk)

    def test_risk_score_routes_review_flag(self):  # verifies: REQ-EXTRACT-851#CASE-2  # verifies: ARCH-EXTRACT-008#CASE-4
        with tempfile.TemporaryDirectory() as d:
            code_root = os.path.join(d, "src")
            _write(os.path.join(code_root, "messy.py"), "x = 1  # TODO fix\ny = 2  # noqa\n")
            _write(os.path.join(code_root, "clean.py"), "x = 1\ny = 2\n")
            reqs_dir = os.path.join(d, "requirements")
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_extract(R.Workspace({}, {}, reqs_dir, code_root))
            out = buf.getvalue()
            messy_line = [ln for ln in out.splitlines() if "DRAFT-MESSY" in ln][0]
            clean_line = [ln for ln in out.splitlines() if "DRAFT-CLEAN" in ln][0]
            self.assertTrue(messy_line.strip().startswith("REVIEW"), messy_line)
            self.assertTrue(clean_line.strip().startswith("auto-baseline"), clean_line)

    def test_rerun_does_not_overwrite_existing_draft(self):  # verifies: REQ-EXTRACT-851#CASE-3
        with tempfile.TemporaryDirectory() as d:
            code_root = os.path.join(d, "src")
            _write(os.path.join(code_root, "widget.py"), "def go():\n    return 1\n")
            reqs_dir = os.path.join(d, "requirements")
            with redirect_stdout(io.StringIO()):
                R.cmd_extract(R.Workspace({}, {}, reqs_dir, code_root))
            dest = os.path.join(reqs_dir, "DRAFT-WIDGET.md")
            custom = "hand-edited content\n"
            _write(dest, custom)
            with redirect_stdout(io.StringIO()):
                R.cmd_extract(R.Workspace({}, {}, reqs_dir, code_root))
            self.assertEqual(open(dest, encoding="utf-8").read(), custom)

    def test_rerun_keeps_a_draft_and_same_basenames_do_not_collide(self):  # verifies: ARCH-EXTRACT-008#CASE-5
        with tempfile.TemporaryDirectory() as d:
            code_root = os.path.join(d, "src")
            _write(os.path.join(code_root, "a", "utils.py"), "x = 1\n")
            _write(os.path.join(code_root, "b", "utils.py"), "y = 2\n")
            reqs_dir = os.path.join(d, "requirements")
            with redirect_stdout(io.StringIO()):
                R.cmd_extract(R.Workspace({}, {}, reqs_dir, code_root))
            made = sorted(n for n in os.listdir(reqs_dir) if n.startswith("DRAFT-"))
            self.assertEqual(made, ["DRAFT-A-UTILS.md", "DRAFT-B-UTILS.md"])
            dest = os.path.join(reqs_dir, "DRAFT-A-UTILS.md")
            _write(dest, "hand-edited content\n")
            with redirect_stdout(io.StringIO()):
                R.cmd_extract(R.Workspace({}, {}, reqs_dir, code_root))
            with open(dest, encoding="utf-8") as f:
                self.assertEqual(f.read(), "hand-edited content\n")


class CasesPromote(unittest.TestCase):  # tested-by: ARCH-PROMOTE-011  # tested-by: REQ-PROMOTE-894
    def test_only_first_status_line_rewritten(self):  # verifies: REQ-PROMOTE-894#CASE-1
        text = ("---\nid: X-1\nstatus: draft\nlayer: bus\n---\n\n"
                "# T\n\nThe deployment status: pending is tracked elsewhere.\n")
        new_text, n = R._set_frontmatter_status(text, "confirmed")
        self.assertEqual(n, 1)
        self.assertIn("status: confirmed", new_text)
        self.assertNotIn("status: draft", new_text)
        self.assertIn("The deployment status: pending is tracked elsewhere.\n", new_text)

    def test_hand_written_confirmed_with_no_code_is_an_error(self):  # verifies: ARCH-PROMOTE-011#CASE-3
        """Nothing stops a human typing `status: confirmed` into the frontmatter of a
        requirement no code implements — that is the cost of making confirmation an
        edit rather than a command. The gate is what catches it, as an error."""
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "AREA-A-001.md"),
                   REQ.format(id="AREA-A-001", status="confirmed", layer="feature",
                              extra="", title="Hand-confirmed"))
            reqs = R.load_requirements(d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = R.cmd_check(R.Workspace(reqs, {}, d, d), False)
        out = buf.getvalue()
        self.assertIn("RM006", out)
        self.assertIn("AREA-A-001", out)
        self.assertNotEqual(rc, 0, "RM006 is an error — the gate must fail")

class CasesCandidates(unittest.TestCase):  # tested-by: ARCH-CANDIDATES-009  # tested-by: REQ-CANDIDATES-827
    def test_candidate_carries_full_field_set(self):  # verifies: REQ-CANDIDATES-827#CASE-1
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "a.py"), '"""mod a."""\ndef f(x):\n    return x\n')
            reqs_dir = os.path.join(d, "requirements")
            reqs = R.load_requirements(reqs_dir)
            members = R.scan_members(d, reqs_dir)
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_candidates(R.Workspace(reqs, members, reqs_dir, d))
            plan = json.loads(buf.getvalue())
            cand = plan["candidates"][0]
            expected = {"suggested_id", "suggested_layer", "files", "docstrings", "signatures",
                        "imports", "depends_on", "tested_by", "importer_count", "existing_req",
                        "loc", "split_candidate", "is_test"}
            self.assertTrue(expected.issubset(cand.keys()), cand.keys())


class CasesLint014(unittest.TestCase):  # tested-by: REQ-LINT-863  # tested-by: REQ-LINT-864
    CONTRACT = "## WHAT — Contract (normative)"
    ACCEPT = "## HOW — Acceptance (= tests)"

    def _req(self, status, body):
        return {"meta": {"status": status}, "body": body}

    def _lint(self, reqs, strict=False):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = R.cmd_lint(R.Workspace(reqs), strict)
        return code, buf.getvalue()

    def test_one_run_surfaces_structural_and_readability_findings(self):  # verifies: REQ-LINT-863#CASE-1
        body = "# T\n\n{}\n- It shall do A and B and C and D.\n".format(self.CONTRACT)  # no Cases heading
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", body))
        pairs = [(f["severity"], f["check"]) for f in fs]
        self.assertIn(("error", "missing-section"), pairs)
        self.assertIn(("warn", "stacked-conditions"), pairs)

    def test_stacked_conditions_under_notes_never_fires(self):  # verifies: REQ-LINT-864#CASE-2
        body = ("# T\n\n{}\n- ok.\n\n{}\n- ok.\n\n"
                "## Notes & known limitations\n"
                "- It shall do A and B and C and D.\n").format(self.CONTRACT, self.ACCEPT)
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", body))
        self.assertFalse(any(f["check"] == "stacked-conditions" for f in fs))

    def test_blockquote_stacked_line_not_linted_as_prose(self):  # verifies: REQ-LINT-864#CASE-3
        body = "# T\n\n{}\n> It shall do A and B and C and D.\n".format(self.CONTRACT)
        self.assertEqual(R._prose_lint(body, "contract"), [])

    def test_missing_section_error_does_not_fail_non_strict_run(self):  # verifies: REQ-LINT-864#CASE-5
        body = "# T\n\n{}\n- the contract.\n".format(self.CONTRACT)  # no Cases heading
        reqs = {"REQ-X-001": self._req("confirmed", body)}
        code, _ = self._lint(reqs, strict=False)
        self.assertEqual(code, 0)

    def test_html_comments_and_the_block_separator_are_not_prose(self):  # verifies: REQ-LINT-864#CASE-7
        contract = ("- `init` writes the lock. <!-- keep it appropriate -->\n"
                    "<!-- guidance: a clause must stay short, and plain, and clear,\n"
                    "     and testable, or it is various -->\n\n"
                    "--------------------\n")
        body = "# T\n\n{}\n{}\n{}\n- ok.\n".format(self.CONTRACT, contract, self.ACCEPT)
        self.assertEqual(R._prose_lint(body, "contract"), ["`init` writes the lock."])
        self.assertEqual([c for _n, c in R._contract_clauses(body)],
                         ["`init` writes the lock."])
        fs = R.lint_requirement("REQ-X-001", self._req("confirmed", body))
        self.assertEqual([f["check"] for f in fs
                          if f["check"] in ("vague-term", "redundant-modal",
                                            "stacked-conditions")], [])


class CasesInit012(unittest.TestCase):  # tested-by: REQ-INIT-860  # tested-by: REQ-INIT-861
    def _init(self, code_root, wipe=False):
        reqs_dir = os.path.join(code_root, "requirements")
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = R.cmd_init(reqs_dir, code_root, wipe=wipe, apply_it=wipe)
        return code, buf.getvalue(), reqs_dir

    def test_dangling_tag_is_not_self_hosting(self):  # verifies: REQ-INIT-860#CASE-6
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "requirements", "CORE-Y-002.md"),
                   "---\nid: CORE-Y-002\nstatus: confirmed\n---\n\n# Cap\n")
            _write(os.path.join(d, "scripts", "reqmap.py"),
                   tag("CORE-GHOST-999") + "\nx = 1\n")
            self._init(d)
            ignore = open(os.path.join(d, ".reqmapignore"), encoding="utf-8").read()
            globs = [ln.strip() for ln in ignore.splitlines()
                     if ln.strip() and not ln.strip().startswith("#")]
        self.assertIn("scripts/reqmap.py", globs)

    def test_an_engine_file_that_is_not_utf8_never_stops_init(self):  # verifies: REQ-INIT-860#CASE-5
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "requirements", "CORE-X-001.md"),
                   "---\nid: CORE-X-001\nstatus: draft\nlayer: bus\n---\n\n# Cap\n")
            os.makedirs(os.path.join(d, "scripts"))
            with open(os.path.join(d, "scripts", "reqmap.py"), "wb") as f:
                f.write(b"# caf\xe9\n" + tag("CORE-X-001").encode() + b"\n")
            self.assertEqual(0, self._init(d)[0])
            self.assertNotIn("scripts/reqmap.py", _text(d, ".reqmapignore").splitlines())

    def test_a_gitignore_that_is_not_utf8_is_not_damaged(self):  # verifies: REQ-INIT-860#CASE-7
        for before, appended in ((b"caf\xe9/\r\n", True),
                                 ("node_modules/\n".encode("utf-16"), False)):
            with tempfile.TemporaryDirectory() as d:
                path = os.path.join(d, ".gitignore")
                with open(path, "wb") as f:
                    f.write(before)
                code, out, _ = self._init(d)
                self.assertEqual(0, code)
                with open(path, "rb") as f:
                    after = f.read()
                self.assertTrue(after.startswith(before))
                self.assertEqual(appended, b"requirements/_map.html" in after[len(before):])
                self.assertEqual(not appended, after == before)
                self.assertEqual(0 if appended else 1, out.count("UTF-16"))

    def test_draft_then_lock_then_map(self):
        ran = []
        with tempfile.TemporaryDirectory() as d, contextlib.ExitStack() as stack:
            _write(os.path.join(d, "app.py"), "x = 1\n")
            for name in ("cmd_map", "cmd_check", "cmd_extract"):
                real = getattr(R.init, name)

                def spy(*a, _name=name, _real=real, **kw):
                    ran.append(_name)
                    return _real(*a, **kw)
                stack.enter_context(mock.patch.object(R.init, name, spy))
            self._init(d)
        self.assertEqual(["cmd_extract", "cmd_check", "cmd_map"], ran)

    def test_lock_carries_hash_for_the_newly_drafted_requirement(self):  # verifies: REQ-INIT-861#CASE-1
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "app.py"), "x = 1\n")
            _, _, reqs_dir = self._init(d)
            drafts = [n[:-3] for n in os.listdir(reqs_dir) if n.startswith("DRAFT-") and n.endswith(".md")]
            self.assertTrue(drafts)
            lock = R.load_lock(reqs_dir)
        self.assertIn(drafts[0], lock)


def _rules(qs):
    return [q["rule"] for q in qs]


class Clarify(unittest.TestCase):  # tested-by: ARCH-CLARIFY-062  # tested-by: REQ-CLARIFY-956  # tested-by: REQ-CLARIFY-957  # tested-by: REQ-CLARIFY-1102
    def _qs(self, clauses, cases=("CASE-1 — c\n  Given x\n  When y\n  Then z",)):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "AREA-Q-001.md"), _spec("AREA-Q-001", clauses, cases))
            reqs = R.load_requirements(d)
            return R._clarify_questions("AREA-Q-001", reqs["AREA-Q-001"], reqs)

    def _run(self, d, rid=None, as_json=False):
        reqs = R.load_requirements(os.path.join(d, "requirements"))
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = R.cmd_clarify(reqs, rid, as_json=as_json)
        return code, buf.getvalue()

    def test_hedge_word_is_named(self):  # verifies: REQ-CLARIFY-956#CASE-1
        qs = self._qs(["`gate` reports errors quickly and refuses an invalid tag."])
        vague = [q for q in qs if q["rule"] == "vague-term"]
        self.assertTrue(vague)
        self.assertIn("quickly", vague[0]["question"])

    def test_boundary_question_points_at_the_clause_once(self):
        # tested-by: REQ-CLARIFY-1164 @integration
        # verifies: REQ-CLARIFY-1164#CASE-1
        clause = "The relay opens at least 100 ms after the pulse."
        cases = ("CASE-1\n  Given 99 ms\n  When sampled\n  Then closed",
                 "CASE-2\n  Given 101 ms\n  When sampled\n  Then open")
        qs = self._qs([clause, "Output stays high above 100 ms."], cases)
        q, = [item for item in qs if item["rule"] == "boundary-case"]
        self.assertEqual((q["severity"], q["where"], q["quote"]),
                         ("advisory", "clause 1", clause))
        self.assertIn("exactly 100 ms", q["question"])
        far = tuple("CASE-{}\n  Given {} ms\n  When sampled\n  Then read".format(i, ms)
                    for i, ms in enumerate((50, 200), 3))
        q, = [item for item in self._qs([clause], cases + far) if item["rule"] == "boundary-case"]
        self.assertIn("99", q["question"])
        self.assertIn("101", q["question"])

    def test_boundaries_need_both_sides_in_one_unit(self):
        # tested-by: REQ-CLARIFY-1164 @unit
        # verifies: REQ-CLARIFY-1164#CASE-2
        # verifies: REQ-CLARIFY-1164#CASE-3
        from reqmap_engine.clarify import _boundary_questions
        clause = "Open when t >= 100 ms."
        for values in ("99 ms and 101 s", "99 ms, 100ms, 101 ms", "99 ms", "0.99 ms and 101 ms"):
            self.assertFalse(list(_boundary_questions([clause], values)), values)
        for text in ("Wait 100 ms.", clause + " [[REQ-OTHER-002]]", "Example: `t >= 100 ms`"):
            self.assertFalse(list(_boundary_questions([text], "99 ms and 101 ms")))
        self.assertEqual(len(list(_boundary_questions([clause], "99ms and 101ms"))), 1)

    def test_a_number_asks_nothing(self):  # verifies: REQ-CLARIFY-956#CASE-2
        for clause in ("`gate` retries 3 times before it fails.",
                       "`viewer` turns amber below 60.",
                       "`gate` prints the list and exits 2."):
            self.assertEqual([q for q in self._qs([clause]) if q["where"] == "clause 1"], [],
                             clause)
        self.assertNotIn("number-without-unit", R.CLARIFY_BASIS)

    def test_a_need_is_not_asked_for_a_failure_path(self):  # verifies: REQ-CLARIFY-956#CASE-3
        happy = ("CASE-1 — ok\n  Given a repo\n  When it runs\n  Then it writes",)
        for layer, asked in (("need", False), ("feature", True)):
            with tempfile.TemporaryDirectory() as d:
                _write(os.path.join(d, "AREA-N-001.md"),
                       _spec("AREA-N-001", ["`gate` writes the lock."], happy)
                       .replace("layer: feature", "layer: " + layer))
                reqs = R.load_requirements(d)
                self.assertEqual(reqs["AREA-N-001"]["meta"].get("layer"), layer)
                rules = _rules(R._clarify_questions("AREA-N-001", reqs["AREA-N-001"], reqs))
            self.assertEqual(asked, "no-failure-case" in rules, layer)

    def test_happy_path_only_asks_about_failure(self):  # verifies: REQ-CLARIFY-956#CASE-3
        happy = self._qs(["`gate` writes the lock."],
                         cases=("CASE-1 — ok\n  Given a repo\n  When it runs\n  Then it writes",))
        sad = self._qs(["`gate` writes the lock."],
                       cases=("CASE-1 — bad\n  Given an invalid lock\n  When it runs\n  Then it refuses",))
        self.assertIn("no-failure-case", _rules(happy))
        self.assertNotIn("no-failure-case", _rules(sad))

    def test_an_atomic_scenario_is_read_as_the_case(self):  # verifies: REQ-CLARIFY-956#CASE-3
        def rules(then):
            text = ("---\nid: AREA-A-001\nstatus: confirmed\nlayer: feature\n---\n\n# T\n\n"
                    "> `gate` writes the lock.\n\nScenario: one\n  Given a repo\n"
                    "  When it runs\n  Then " + then + "\n")
            with tempfile.TemporaryDirectory() as d:
                _write(os.path.join(d, "AREA-A-001.md"), text)
                reqs = R.load_requirements(d)
                return _rules(R._clarify_questions("AREA-A-001", reqs["AREA-A-001"], reqs))
        self.assertIn("no-failure-case", rules("it writes"))
        self.assertNotIn("no-failure-case", rules("it refuses the invalid lock"))

    def test_hedge_is_a_whole_word_outside_code(self):  # verifies: REQ-CLARIFY-1102#CASE-1
        for clause in ("`map` takes the fastest path.",
                       "`lint` flags words such as `appropriate`."):
            self.assertNotIn("vague-term", _rules(self._qs([clause])), clause)
        self.assertIn("vague-term", _rules(self._qs(["`gate` replies quickly."])))

    def test_counting_and_sizing_words_ask_nothing(self):  # verifies: REQ-CLARIFY-1102#CASE-5
        for clause in ("A tag binds several requirements.",
                       "One file may hold many requirements.",
                       "`health --json` keeps one small record.",
                       "`clarify` answers for a large corpus.",
                       "`init` reads various formats."):
            self.assertNotIn("vague-term", _rules(self._qs([clause])), clause)

    def test_a_delegating_clause_is_not_counted(self):  # verifies: REQ-CLARIFY-1102#CASE-2
        handed = ["`map` does thing {}. [[REQ-A-{:03d}]]".format(i, i) for i in range(1, 10)]
        qs = self._qs(handed + ["`map` writes the file."])
        self.assertNotIn("clause-without-case", _rules(qs))
        self.assertNotIn("over-scoped", _rules(qs))
        own = self._qs(["`map` writes the file.", "`map` names the file."])
        self.assertIn("clause-without-case", _rules(own))

    def test_no_clause_or_no_case_is_blocking(self):  # verifies: REQ-CLARIFY-956#CASE-4
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "AREA-E-001.md"),
                   "---\nid: AREA-E-001\nstatus: confirmed\nlayer: feature\n---\n\n# T\n")
            reqs = R.load_requirements(d)
            qs = R._clarify_questions("AREA-E-001", reqs["AREA-E-001"], reqs)
        blocking = [q for q in qs if q["severity"] == "blocking"]
        self.assertEqual({"no-contract", "no-cases"}, {q["rule"] for q in blocking})

    def test_ambiguous_actor(self):  # verifies: REQ-CLARIFY-956#CASE-6
        qs = self._qs(["It scans all files when the input is missing."])
        self.assertIn("ambiguous-actor", _rules(qs))
        self.assertIn("ambiguous-actor", _rules(self._qs(["The system retries the write."])))
        for clause in ("Every draft declares `satisfies:` the system placeholder.",
                       "The System Map groups nodes by area."):
            self.assertNotIn("ambiguous-actor", _rules(self._qs([clause])), clause)

    def test_a_split_is_asked_only_where_lint_warns(self):  # verifies: REQ-CLARIFY-1102#CASE-4
        def run(n_clauses, n_cases):
            clauses = ["`map` does thing {}.".format(i) for i in range(n_clauses)]
            cases = tuple("CASE-{} — c\n  Given x\n  When y\n  Then z".format(i)
                          for i in range(1, n_cases + 1))
            with tempfile.TemporaryDirectory() as d:
                _write(os.path.join(d, "AREA-S-001.md"), _spec("AREA-S-001", clauses, cases))
                reqs = R.load_requirements(d)
                r = reqs["AREA-S-001"]
                return (_rules(R._clarify_questions("AREA-S-001", r, reqs)),
                        [f["check"] for f in R.lint_requirement("AREA-S-001", r)])
        small_q, small_lint = run(8, 4)
        big_q, big_lint = run(11, 8)
        self.assertNotIn("over-scoped", small_q)
        self.assertNotIn("over-scoped", small_lint)
        self.assertIn("over-scoped", big_q)
        self.assertIn("over-scoped", big_lint)

    def test_all_every_any_ask_nothing(self):  # verifies: REQ-CLARIFY-1102#CASE-3
        qs = self._qs(["`gate` reads every file, all tags and any requirement."])
        self.assertEqual([q for q in qs if q["where"] == "clause 1"], [])

    def test_cases_all_from_one_input_kind_are_questioned(self):  # verifies: REQ-CLARIFY-956#CASE-5
        """The shape that let `search` ship: four cases, four qualities of one input kind."""
        cases = tuple(
            "CASE-{n} \u2014 c{n}\n  Given  a query that is {w}\n  When   it runs\n  Then   it answers"
            .format(n=n, w=w) for n, w in enumerate(("matching", "unmatched", "empty"), 1))
        cases += ("CASE-4 — c4\n  Given  a requirement id\n  When   it runs\n"
                  "  Then   it answers",)
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "AREA-Q-001.md"),
                   _spec("AREA-Q-001", ["`search` ranks by wording."], cases=cases))
            _write(os.path.join(d, "AREA-P-002.md"),
                   _spec("AREA-P-002", ["`map` draws the graph."],
                         cases=("CASE-1 \u2014 c\n  Given  a diagram\n  When   it runs\n  Then   ok",)))
            reqs = R.load_requirements(d)
            qs = R._clarify_questions("AREA-Q-001", reqs["AREA-Q-001"], reqs)
        mono = [q for q in qs if q["rule"] == "case-monoculture"]
        self.assertTrue(mono, _rules(qs))
        self.assertIn('3 of 4 Given lines open on the same word ("query")', mono[0]["question"])
        self.assertNotIn("Every case", mono[0]["question"])

    def test_the_corpus_own_subject_is_not_that_signal(self):  # verifies: REQ-CLARIFY-956#CASE-5
        """A corpus of requirements about requirements starts every case the same way; that
        is the domain, not a narrow focus, and flagging it would fire on 17% and say nothing."""
        cases = tuple(
            "CASE-{n} \u2014 c{n}\n  Given  a requirement that is {w}\n  When   it runs\n  Then   it answers"
            .format(n=n, w=w) for n, w in enumerate(("confirmed", "drafted", "retired"), 1))
        with tempfile.TemporaryDirectory() as d:
            # a real sample: the exclusion is a statement about the corpus, so it needs one
            for n in range(12):
                rid = "AREA-{}-{:03d}".format(chr(ord("A") + n), n + 1)
                _write(os.path.join(d, rid + ".md"),
                       _spec(rid, ["`gate` reads it."], cases=cases))
            reqs = R.load_requirements(d)
            qs = R._clarify_questions("AREA-A-001", reqs["AREA-A-001"], reqs)
        self.assertNotIn("case-monoculture", _rules(qs))

    def test_output_carries_rule_quote_and_suggestion(self):  # verifies: REQ-CLARIFY-957#CASE-1
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "requirements", "AREA-Q-001.md"),
                   _spec("AREA-Q-001", ["`gate` reports errors quickly."]))
            code, out = self._run(d, "AREA-Q-001")
        self.assertEqual(0, code)
        self.assertIn("vague-term", out)
        self.assertIn("quickly", out)
        self.assertIn("->", out)

    def test_corpus_view_reports_blocking_only(self):  # verifies: REQ-CLARIFY-957#CASE-2
        with tempfile.TemporaryDirectory() as d:
            rd = os.path.join(d, "requirements")
            _write(os.path.join(rd, "AREA-B-001.md"),
                   "---\nid: AREA-B-001\nstatus: confirmed\nlayer: feature\n---\n\n# B\n")
            _write(os.path.join(rd, "AREA-A-001.md"),
                   _spec("AREA-A-001", ["`gate` reports errors quickly."]))
            code, out = self._run(d)
        self.assertEqual(0, code)
        self.assertIn("AREA-B-001", out)
        self.assertNotIn("AREA-A-001", out)

    def test_json_carries_the_records(self):  # verifies: REQ-CLARIFY-957#CASE-3
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "requirements", "AREA-Q-001.md"),
                   _spec("AREA-Q-001", ["`gate` reports errors quickly."]))
            code, out = self._run(d, "AREA-Q-001", as_json=True)
        data = json.loads(out)
        self.assertEqual(0, code)
        self.assertEqual("AREA-Q-001", data["requirements"][0]["id"])
        self.assertTrue(data["requirements"][0]["questions"])

    def test_unknown_id_errors_clean_requirement_passes(self):  # verifies: REQ-CLARIFY-957#CASE-4  # verifies: ARCH-CLARIFY-062#CASE-1  # verifies: ARCH-CLARIFY-062#CASE-3
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "requirements", "AREA-C-001.md"),
                   _spec("AREA-C-001",
                         ["`gate` writes the lock file."],
                         cases=("CASE-1 — ok\n  Given an invalid lock\n  When `gate` runs\n  Then it refuses",)))
            missing, _ = self._run(d, "NOPE-X-001")
            clean, out = self._run(d, "AREA-C-001")
            _, corpus = self._run(d)
        self.assertEqual(1, missing)
        self.assertEqual(0, clean)
        self.assertIn("nothing unclear", out)
        self.assertIn("gate --show AREA-C-001", out)
        self.assertNotIn("<ID>", corpus)

    def test_questions_are_deterministic(self):  # verifies: ARCH-CLARIFY-062#CASE-2
        clauses = ["It scans all files quickly, retrying 3 times."]
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "AREA-Q-001.md"), _spec("AREA-Q-001", clauses))
            first, second = _in_two_processes(
                "import sys, json, reqmap as R; reqs = R.load_requirements(sys.argv[1]); "
                "print(json.dumps(R._clarify_questions('AREA-Q-001', reqs['AREA-Q-001'], reqs),"
                " default=str))", d)
        self.assertEqual(first, second)
        self.assertGreater(len(json.loads(first)), 1)  # several questions, so order matters


class RemedyCanAct(unittest.TestCase):  # tested-by: ARCH-DECOMPOSE-050  # tested-by: REQ-DECOMPOSE-839
    """Both checks are ERRORS under `--strict`, and `gate` always runs the lint strict.
    They named `clarify <ID> --decompose` as the fix; that flag acts on `statement-size`
    findings only, so following the advice printed `All clean` and wrote nothing — and
    left the author with `lint_exempt:`, the one action the skill says must never be the
    reflex. Reported from a consumer repo where nine auditors hit it independently."""

    def _fs(self, rid, r):
        return R.lint_requirement(rid, r, {}, {}, {})

    def _oversized(self, n_ac=9):
        cases = tuple("CASE-{} \u2014 c{}\n  Given x{}  When y{}  Then z".format(i, i, "", "", "")
                      for i in range(1, n_ac + 1))
        return _spec("A-BIG-001", ["`gate` writes the lock file."], cases=cases)

    def test_over_scoped_says_clearing_either_number_clears_it(self):
        # The trigger is `contract_n > MAX and ac_count > MAX`, so an author who brings
        # the criteria under the ceiling clears it without touching contract structure.
        # Nothing said so, and the exemption was the only visible way out.
        clauses = ["clause {} does a distinct thing.".format(i)
                   for i in range(1, R.LINT_CONTRACT_MAX + 3)]
        cases = tuple("CASE-{} \u2014 c{}\n  Given x{}  When y{}  Then z".format(i, i, "", "", "")
                      for i in range(1, R.LINT_AC_MAX + 3))
        body = _spec("A-BIG-002", clauses, cases=cases)
        fs = self._fs("A-BIG-002", {"meta": {"status": "confirmed", "layer": "feature",
                                             "owner": "Ana"}, "body": body})
        f = next((x for x in fs if x["check"] == "over-scoped"), None)
        self.assertIsNotNone(f, [x["check"] for x in fs])
        self.assertIn("either", f["detail"])
        self.assertIn("does not cover this check", f["detail"])

    def test_a_decompose_run_that_scaffolds_nothing_says_so(self):  # verifies: REQ-DECOMPOSE-839#CASE-6
        with tempfile.TemporaryDirectory() as d:
            rd = os.path.join(d, "requirements")
            _write(os.path.join(rd, "A-OK-001.md"),
                   _spec("A-OK-001", ["`gate` writes the lock file."]))
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_lint(R.Workspace(R.load_requirements(rd), {}, rd, d),
                           decompose=True, only="A-OK-001")
            out = buf.getvalue()
        self.assertIn("nothing scaffolded", out)
        self.assertIn("statement-size", out)

    def test_a_decompose_run_that_scaffolds_says_nothing_of_the_kind(self):
        # The disclosure must not fire on a run that DID scaffold, or it becomes noise.
        long_clause = " ".join("word{}".format(i) for i in range(R.LINT_STATEMENT_WORDS + 20))
        with tempfile.TemporaryDirectory() as d:
            rd = os.path.join(d, "requirements")
            _write(os.path.join(rd, "A-LONG-001.md"),
                   _spec("A-LONG-001", [long_clause + "."]))
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_lint(R.Workspace(R.load_requirements(rd), {}, rd, d),
                           decompose=True, only="A-LONG-001")
            out = buf.getvalue()
        self.assertIn("scaffolded", out)
        self.assertNotIn("nothing scaffolded", out)


class DemoteOnEdit(unittest.TestCase):  # tested-by: ARCH-PROMOTE-011  # tested-by: REQ-PROMOTE-974  # tested-by: REQ-PROMOTE-1205
    """An edited confirmed contract loses its confirmation, in sync."""

    BODY = (
        "---\n"
        "id: AREA-E-001\n"
        "status: confirmed\n"
        "level: code\n"
        "layer: feature\n"
        "owner: A\n"
        "---\n"
        "\n"
        "# Titled\n"
        "\n"
        "## Description\n"
        "> Why.\n"
        "\n"
        "Every bullet below is binding.\n"
        "- It does one thing.\n"
        "\n"
        "## Cases\n"
        "CASE-1\n"
        "  Given  a\n"
        "  When   b\n"
        "  Then   c\n"
    )

    def _seed(self, d):
        rq = os.path.join(d, "requirements")
        _write(os.path.join(rq, "AREA-E-001.md"), self.BODY)
        _write(os.path.join(d, "m.py"), tag("AREA-E-001") + "\ndef f():\n    return 1\n")
        return rq

    def _sync(self, d, accept=False):
        rq = os.path.join(d, "requirements")
        reqs = R.load_requirements(rq)
        members = R.scan_members(d, rq)
        buf = io.StringIO()
        with redirect_stdout(buf), redirect_stderr(io.StringIO()):
            R.cmd_check(R.Workspace(reqs, members, rq, d), True, accept_drift=accept)
        return buf.getvalue()

    def _status(self, rq):
        for line in open(os.path.join(rq, "AREA-E-001.md"), encoding="utf-8"):
            if line.startswith("status:"):
                return line.strip()
        return ""

    def _edit(self, rq):
        with open(os.path.join(rq, "AREA-E-001.md"), "a", encoding="utf-8") as f:
            f.write("- It also does a second thing.\n")

    def test_edited_confirmed_contract_is_demoted(self):  # verifies: ARCH-PROMOTE-011#CASE-1  # verifies: REQ-PROMOTE-974#CASE-1
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d)
            self._sync(d)                       # baseline
            self._edit(rq)
            out = self._sync(d)
            self.assertIn("demoted: AREA-E-001", out)
            self.assertIn("no longer gate", out)
            self.assertEqual(self._status(rq), "status: draft")
            # the baseline advanced in the same run, so a second sync is quiet
            self.assertNotIn("demoted:", self._sync(d))

    def test_an_implemented_contract_is_demoted_and_its_old_status_named(self):  # verifies: REQ-PROMOTE-974#CASE-1
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d)
            path = os.path.join(rq, "AREA-E-001.md")
            _write(path, self.BODY.replace("status: confirmed", "status: implemented"))
            self._sync(d)
            self._edit(rq)
            reqs = R.load_requirements(rq)
            buf = io.StringIO()
            with redirect_stdout(buf), redirect_stderr(io.StringIO()):
                R.cmd_check(R.Workspace(reqs, R.scan_members(d, rq), rq, d), True)
            self.assertIn("demoted: AREA-E-001  implemented -> draft", buf.getvalue())
            self.assertEqual(self._status(rq), "status: draft")
            # the same run's own summary counts it as a draft
            self.assertEqual("draft", reqs["AREA-E-001"]["meta"]["status"])

    def test_a_file_git_does_not_track_is_demoted(self):  # verifies: REQ-PROMOTE-1205#CASE-1
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d)
            self._commit_with_older_hash(d, rq)
            for args in (["rm", "-q", "--cached", "requirements/AREA-E-001.md"],
                         ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q",
                          "--amend", "-m", "baseline"]):
                subprocess.run(["git"] + args, cwd=d, check=True, capture_output=True)
            out = self._sync(d)
            self.assertIn("demoted: AREA-E-001", out)
            self.assertNotIn("re-baselined", out)

    def test_the_run_that_demoted_does_not_report_the_drift(self):  # verifies: REQ-PROMOTE-974#CASE-1
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d)
            self._sync(d)
            self._edit(rq)
            self.assertNotIn("RM018", self._sync(d))

    def test_a_new_requirement_is_not_drift(self):  # verifies: REQ-PROMOTE-974#CASE-2
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d)
            out = self._sync(d)                 # never been in the lock
            self.assertNotIn("demoted:", out)
            self.assertEqual(self._status(rq), "status: confirmed")

    def test_a_first_confirmation_holds(self):  # verifies: REQ-PROMOTE-974#CASE-6
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "src", "m.py"), "def f():\n    return 1\n")
            _write(os.path.join(d, "GUIDE.md"), "# Guide\n\n## Use\n\nRead this first.\n" * 9)
            rq = os.path.join(d, "requirements")
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                R.cmd_init(rq, d, minimal=True)
            reqs = R.load_requirements(rq)
            empty = {R.binding_hash(r["body"]) for r in reqs.values()
                     if r["meta"].get("level") != "architecture"}
            self.assertEqual(set(R.gate.EMPTY_DRAFTS), empty)   # a new template moves both
            path = os.path.join(rq, "DRAFT-SRC-M.md")
            with open(path, encoding="utf-8") as f:
                text = f.read()
            text = re.sub(r"<!-- Name.*?-->", "- `f` returns 1.", text, flags=re.S)
            text = re.sub(r"<!-- One.*?-->", "CASE-1\n  Given a\n  When b\n  Then c", text)
            text = text.replace("status: draft", "status: confirmed")
            _write(path, text)
            out = self._sync(d)
            self.assertNotIn("demoted", out)
            self.assertNotIn("RM018", out)
            self.assertEqual("confirmed", R.load_requirements(rq)["DRAFT-SRC-M"]["meta"]["status"])
            _write(path, text.replace("returns 1", "returns 2"))
            self.assertIn("demoted: DRAFT-SRC-M", self._sync(d))
            self.assertEqual("draft", R.load_requirements(rq)["DRAFT-SRC-M"]["meta"]["status"])

    def test_accept_drift_keeps_the_status(self):  # verifies: ARCH-PROMOTE-011#CASE-2  # verifies: REQ-PROMOTE-974#CASE-3
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d)
            self._sync(d)
            self._edit(rq)
            out = self._sync(d, accept=True)
            self.assertNotIn("demoted:", out)
            self.assertEqual(self._status(rq), "status: confirmed")
            # the drift it has just accepted is not reported back as drift
            self.assertIn("accepted drift on 1", out)
            self.assertNotIn("RM018", out)


    def _commit_with_older_hash(self, d, rq, engine="2025-01-01", named_in="map"):
        """A git repo whose committed lock holds a hash an older engine wrote for the
        same, unchanged text — the state a consumer is in right after re-vendoring. The
        engine that wrote it is named in the map committed beside it (an engine before
        2026-12-24) or in the member lock, with no map in git; `None` names it nowhere."""
        def git(*args):
            subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *args],
                           cwd=d, check=True, capture_output=True)
        git("init", "-q")
        self._sync(d)
        lock = os.path.join(rq, "_reqlock.json")
        with open(lock, encoding="utf-8") as f:
            data = json.load(f)
        data["AREA-E-001"] = "0123456789ab"
        with open(lock, "w", encoding="utf-8") as f:
            json.dump(data, f)
        sidecar = os.path.join(rq, "_memberlock.json")
        with open(sidecar, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(R.MAP_ENGINE_VERSION, data.pop("engine_version"))
        if engine and named_in == "lock":
            data["engine_version"] = engine
        _write(sidecar, json.dumps(data))
        if engine and named_in == "map":
            _write(os.path.join(rq, "_map.json"),
                   json.dumps({"engine_version": engine, "nodes": []}))
        git("add", "-A")
        git("commit", "-q", "-m", "baseline")

    def test_unchanged_text_under_a_new_hash_keeps_its_confirmation(self):  # verifies: REQ-PROMOTE-1205#CASE-1
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d)
            self._commit_with_older_hash(d, rq)
            out = self._sync(d)
            self.assertNotIn("demoted:", out)
            self.assertIn("re-baselined 1 confirmed contract", out)
            self.assertEqual(self._status(rq), "status: confirmed")
            with open(os.path.join(rq, "_driftlog.json"), encoding="utf-8") as f:
                log = json.load(f)
            self.assertIn("engine upgrade", log["accepted"]["AREA-E-001"]["reason"])
            self.assertNotIn("re-baselined", self._sync(d))

    def test_an_upgrade_is_recognised_with_no_map_in_git(self):  # verifies: REQ-PROMOTE-1205#CASE-3  # verifies: REQ-MEMBERDRIFT-879#CASE-5
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d)
            self._commit_with_older_hash(d, rq, named_in="lock")
            self.assertFalse(os.path.exists(os.path.join(rq, "_map.json")))
            out = self._sync(d)
            self.assertNotIn("demoted:", out)
            self.assertIn("re-baselined 1 confirmed contract", out)
            self.assertEqual(self._status(rq), "status: confirmed")

    def test_an_edit_after_the_lock_commit_is_still_demoted(self):  # verifies: REQ-PROMOTE-1205#CASE-1
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d)
            self._commit_with_older_hash(d, rq)
            self._edit(rq)
            out = self._sync(d)
            self.assertIn("demoted: AREA-E-001", out)
            self.assertNotIn("re-baselined", out)
            self.assertEqual(self._status(rq), "status: draft")

    def test_a_lock_written_by_this_same_engine_is_not_an_upgrade(self):  # verifies: REQ-PROMOTE-1205#CASE-2
        for engine, where in ((R.MAP_ENGINE_VERSION, "map"),
                              (R.MAP_ENGINE_VERSION, "lock"), (None, "")):
            with tempfile.TemporaryDirectory() as d:
                rq = self._seed(d)
                self._commit_with_older_hash(d, rq, engine=engine, named_in=where)
                out = self._sync(d)
                self.assertIn("demoted: AREA-E-001", out, engine)
                self.assertNotIn("re-baselined", out, engine)
                self.assertEqual(self._status(rq), "status: draft", engine)

    def test_init_over_an_edited_contract_demotes_it_and_records_nothing(self):  # verifies: REQ-PROMOTE-974#CASE-4
        engine = os.path.join(os.path.dirname(os.path.abspath(R.__file__)), "reqmap.py")
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d)
            self._sync(d)
            self._edit(rq)
            done = subprocess.run(
                [sys.executable, "-X", "utf8", engine, "init", "--minimal", "--no-site",
                 "--root", d], capture_output=True, text=True, encoding="utf-8",
                timeout=300, env=dict(os.environ, CLAUDE_PROJECT_DIR=""))
            self.assertIn("demoted: AREA-E-001", done.stdout, done.stderr)
            self.assertEqual(self._status(rq), "status: draft")
            self.assertFalse(os.path.exists(os.path.join(rq, "_driftlog.json")))

    def test_sync_ends_with_one_line_naming_what_it_demoted(self):  # verifies: REQ-PROMOTE-974#CASE-5
        engine = os.path.join(os.path.dirname(os.path.abspath(R.__file__)), "reqmap.py")

        def sync(d):
            return subprocess.run(
                [sys.executable, "-X", "utf8", engine, "sync", "--root", d, "--code", d],
                capture_output=True, text=True, encoding="utf-8", timeout=300,
                env=dict(os.environ, CLAUDE_PROJECT_DIR="")).stdout
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d)
            sync(d)
            self._edit(rq)
            last = sync(d).strip().splitlines()[-1]
            self.assertTrue(last.startswith(
                "Demoted 1 confirmed -> draft (contract changed): AREA-E-001"), last)
            self.assertIn("--accept-drift", last)
            self.assertNotIn("Demoted", sync(d))
        self.assertIsNone(R.demotion_summary([]))


class BaselineInputs(unittest.TestCase):  # tested-by: ARCH-DRIFT-003  # tested-by: REQ-DRIFT-1103  # tested-by: REQ-DRIFT-1104
    """A baseline that exists and cannot be used is said so, and a drift log this engine
    cannot keep is not overwritten. An absent baseline is first use and stays quiet."""

    BODY = DemoteOnEdit.BODY
    _seed = DemoteOnEdit._seed
    _status = DemoteOnEdit._status
    _edit = DemoteOnEdit._edit
    _sync = DemoteOnEdit._sync
    _commit_with_older_hash = DemoteOnEdit._commit_with_older_hash

    def _run(self, d, update=False, strict=False, accept=False):
        rq = os.path.join(d, "requirements")
        ws = R.Workspace(R.load_requirements(rq), R.scan_members(d, rq), rq, d)
        found, buf = [], io.StringIO()
        with redirect_stdout(buf), redirect_stderr(io.StringIO()):
            rc = R.cmd_check(ws, update, strict=strict, accept_drift=accept, findings=found)
        return rc, found, buf.getvalue()

    @staticmethod
    def _rules(found):
        return {f["rule"] for f in found}

    def _baselined(self, d):
        rq = self._seed(d)
        self._run(d, update=True)
        return rq

    def test_a_lock_entry_with_no_hash_is_named_and_strict_fails_on_it(self):  # verifies: REQ-DRIFT-1103#CASE-1
        for bad in (None, "", 7, ["x"]):
            with tempfile.TemporaryDirectory() as d:
                rq = self._baselined(d)
                lock = os.path.join(rq, "_reqlock.json")
                with open(lock, encoding="utf-8") as f:
                    data = json.load(f)
                data["AREA-E-001"] = bad
                with open(lock, "w", encoding="utf-8") as f:
                    json.dump(data, f)
                self._edit(rq)
                _rc, found, _out = self._run(d, strict=True)
                hit = [f for f in found if f["rule"] == "RM016"]
                self.assertEqual(["error"], [f["severity"] for f in hit], repr(bad))
                self.assertIn("AREA-E-001", str(hit[0]))
        with tempfile.TemporaryDirectory() as d:        # control: a real hash is drift
            rq = self._baselined(d)
            self._edit(rq)
            _rc, found, _out = self._run(d, strict=True)
            self.assertIn("RM018", self._rules(found))
            self.assertNotIn("RM016", self._rules(found))

    def test_a_member_lock_that_cannot_be_used_is_named(self):  # verifies: REQ-DRIFT-1103#CASE-2
        unusable = {"null": "null", "active record": '{"_schema":2,"members":{"AREA-E-001":[]}}',
                    "schema": '{"_schema": 99, "members": {}}',
                    "old schema": '{"_schema": 1, "members": {}}',
                    "no schema": '{"members": {}}',
                    "corrupt": '{ not json',
                    "not an object": '[1, 2]',
                    "members not an object": '{"_schema": 2, "members": [1]}',
                    "record not an object": '{"_schema": 2, "members": {"A-B-001": 5}}',
                    "hash not text": '{"_schema": 2, "members": {"A-B-001": {"a.py": null}}}'}
        for label, text in unusable.items():
            with tempfile.TemporaryDirectory() as d:
                rq = self._baselined(d)
                _write(os.path.join(rq, "_memberlock.json"), text)
                _rc, found, _out = self._run(d, strict=True)
                hit = [f for f in found if f["rule"] == "RM016"]
                self.assertEqual(1, len(hit), label)
                self.assertIn("_memberlock.json", str(hit[0]), label)
                self.assertEqual("error", hit[0]["severity"], label)

    def test_an_older_member_lock_is_rebaselined_by_sync(self):
        # verifies: REQ-MEMBERDRIFT-982#CASE-6
        with tempfile.TemporaryDirectory() as d:
            rq = self._baselined(d)
            path = os.path.join(rq, "_memberlock.json")
            _write(path, '{"_schema": 1, "members": {}}')
            self.assertIn("RM016", self._rules(self._run(d)[1]))
            self._run(d, update=True)
            with open(path, encoding="utf-8") as f:
                self.assertEqual(2, json.load(f)["_schema"])
            self.assertNotIn("RM016", self._rules(self._run(d)[1]))

    def test_sync_preserves_an_unusable_contract_lock(self):
        # verifies: REQ-DRIFT-1103#CASE-1
        for bad in ("null", '{"AREA-E-001":42}'):
            with tempfile.TemporaryDirectory() as d:
                rq = self._baselined(d)
                self._edit(rq)
                path = os.path.join(rq, "_reqlock.json")
                _write(path, bad)
                self.assertIn("RM016", self._rules(self._run(d, strict=True)[1]))
                rc, found, _ = self._run(d, update=True)
                self.assertEqual(rc, 1)
                self.assertIn("INPUT:baseline", self._rules(found))
                with open(path, encoding="utf-8") as f:
                    self.assertEqual(f.read(), bad)

    def test_an_absent_or_valid_baseline_is_not_a_problem(self):  # verifies: REQ-DRIFT-1103#CASE-3
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)                              # first use: nothing written yet
            _rc, found, _out = self._run(d, strict=True)
            self.assertNotIn("RM016", self._rules(found))
            self._run(d, update=True)                  # both baselines now valid
            _rc, found, _out = self._run(d, strict=True)
            self.assertNotIn("RM016", self._rules(found))

    def test_a_valid_baseline_still_catches_member_drift(self):  # verifies: REQ-DRIFT-1103#CASE-4
        with tempfile.TemporaryDirectory() as d:
            self._baselined(d)
            # the body of the function the tag sits above (ADR-0085), not a line beside it
            path = os.path.join(d, "m.py")
            with open(path, encoding="utf-8") as f:
                text = f.read()
            with open(path, "w", encoding="utf-8") as f:
                f.write(text.replace("return 1", "return 2"))
            _rc, found, _out = self._run(d, strict=True)
            self.assertIn("RM019", self._rules(found))

    def test_a_drift_log_this_engine_cannot_keep_is_not_overwritten(self):  # verifies: REQ-DRIFT-1104#CASE-1
        keep = {"null": "null", "newer schema": '{"_schema": 2, "accepted": {"B-C-001": {"hash": "ab", '
                                  '"reason": "keep me"}}}',
                "corrupt": '{ not json', "not an object": '[1]',
                "accepted not an object": '{"_schema": 1, "accepted": [1]}'}
        for label, text in keep.items():
            with tempfile.TemporaryDirectory() as d:
                rq = self._baselined(d)
                self._edit(rq)
                _write(os.path.join(rq, "_driftlog.json"), text)
                before = {n: open(os.path.join(rq, n), "rb").read()
                          for n in ("_driftlog.json", "_reqlock.json", "_memberlock.json")}
                rc, found, out = self._run(d, update=True, accept="why")
                self.assertEqual(1, rc, label)
                self.assertIn("INPUT:driftlog", self._rules(found), label)
                self.assertIn("the baseline was not advanced", out, label)
                for name, data in before.items():
                    with open(os.path.join(rq, name), "rb") as f:
                        self.assertEqual(data, f.read(), "{}: {}".format(label, name))
                self.assertEqual(self._status(rq), "status: confirmed", label)

    def test_an_upgrade_waiver_is_refused_too_when_the_log_cannot_be_kept(self):  # verifies: REQ-DRIFT-1104#CASE-2
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d)
            self._commit_with_older_hash(d, rq)
            _write(os.path.join(rq, "_driftlog.json"), '{"_schema": 2, "accepted": {}}')
            before = open(os.path.join(rq, "_reqlock.json"), "rb").read()
            rc, found, _out = self._run(d, update=True)
            self.assertEqual(1, rc)
            self.assertIn("INPUT:driftlog", self._rules(found))
            self.assertEqual(before, open(os.path.join(rq, "_reqlock.json"), "rb").read())

    def test_an_absent_or_valid_drift_log_takes_the_acceptance(self):  # verifies: REQ-DRIFT-1104#CASE-3
        for log in (None, '{"_schema": 1, "accepted": {}}'):
            with tempfile.TemporaryDirectory() as d:
                rq = self._baselined(d)
                self._edit(rq)
                if log:
                    _write(os.path.join(rq, "_driftlog.json"), log)
                rc, _found, out = self._run(d, update=True, accept="why")
                self.assertEqual(0, rc, repr(log))
                self.assertIn("accepted drift on 1", out)
                with open(os.path.join(rq, "_driftlog.json"), encoding="utf-8") as f:
                    self.assertEqual("why", json.load(f)["accepted"]["AREA-E-001"]["reason"])


class NewQuestionsAfterAnEdit(unittest.TestCase):  # tested-by: ARCH-CLARIFY-062  # tested-by: REQ-CLARIFY-975
    """Clarifying one requirement can raise a question its old text never had."""

    HEAD = ("---\n"
            "id: AREA-Q-001\n"
            "status: confirmed\n"
            "level: code\n"
            "layer: feature\n"
            "owner: A\n"
            "---\n"
            "\n"
            "# Titled\n"
            "\n"
            "## Description\n"
            "> Why.\n"
            "\n"
            "Every bullet below is binding.\n")
    CASES = ("\n## Cases\nCASE-1\n  Given  a\n  When   b\n  Then   c\n")

    def _write_req(self, rq, clauses):
        _write(os.path.join(rq, "AREA-Q-001.md"), self.HEAD + clauses + self.CASES)

    def _sync(self, d):
        rq = os.path.join(d, "requirements")
        reqs = R.load_requirements(rq)
        members = R.scan_members(d, rq)
        buf = io.StringIO()
        with redirect_stdout(buf), redirect_stderr(io.StringIO()):
            R.cmd_check(R.Workspace(reqs, members, rq, d), True, accept_drift=True)
        return buf.getvalue()

    def _seed(self, d, clauses):
        rq = os.path.join(d, "requirements")
        os.makedirs(rq, exist_ok=True)
        self._write_req(rq, clauses)
        _write(os.path.join(d, "m.py"), tag("AREA-Q-001") + "\ndef f():\n    return 1\n")
        return rq

    def test_a_new_blocking_question_is_reported(self):  # verifies: REQ-CLARIFY-975#CASE-1
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d, "- It does one thing.\n")
            self._sync(d)                                  # snapshot
            self._write_req(rq, "- It does one thing.\n")  # unchanged body, then break it
            # remove the Cases section entirely -> the `no-cases` blocking rule fires
            _write(os.path.join(rq, "AREA-Q-001.md"), self.HEAD + "- It does one thing.\n")
            out = self._sync(d)
            self.assertIn("New open question(s)", out)
            self.assertIn("AREA-Q-001", out)

    def test_an_unchanged_question_is_not_re_reported(self):  # verifies: REQ-CLARIFY-975#CASE-2
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d, "- It does one thing.\n")
            _write(os.path.join(rq, "AREA-Q-001.md"), self.HEAD + "- It does one thing.\n")
            self._sync(d)                                  # first sight of the question
            out = self._sync(d)                            # same question, second run
            self.assertNotIn("New open question(s)", out)
            _write(os.path.join(rq, "AREA-Q-001.md"), self.HEAD + "- It does two things.\n")
            out = self._sync(d)                            # reworded, same rule
            self.assertNotIn("New open question(s)", out)

    def test_a_brand_new_requirement_is_not_reported(self):  # verifies: REQ-CLARIFY-975#CASE-3
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d, "- It does one thing.\n")
            _write(os.path.join(rq, "AREA-Q-001.md"), self.HEAD + "- It does one thing.\n")
            out = self._sync(d)                            # never been in the snapshot
            self.assertNotIn("New open question(s)", out)

    def test_only_the_new_rule_is_named(self):  # verifies: REQ-CLARIFY-975#CASE-4
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d, "- It does one thing.\n")
            _write(os.path.join(rq, "AREA-Q-001.md"), self.HEAD + "- It does one thing.\n")
            self._sync(d)                                  # records no-cases
            _write(os.path.join(rq, "AREA-Q-001.md"), self.HEAD)  # no clause either
            out = self._sync(d)
            line = next(ln for ln in out.splitlines() if "AREA-Q-001:" in ln)
            self.assertIn("no-contract", line)
            self.assertNotIn("no-cases", line)

    def test_a_corrupt_snapshot_fails_open(self):  # verifies: REQ-CLARIFY-975#CASE-5
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d, "- It does one thing.\n")
            _write(os.path.join(rq, "AREA-Q-001.md"), self.HEAD + "- It does one thing.\n")
            _write(os.path.join(rq, "_clarifylock.json"), "{not json")
            out = self._sync(d)
            self.assertNotIn("New open question(s)", out)
            for rules in (None, 5, [["x"]], "vague"):
                _write(os.path.join(rq, "_clarifylock.json"),
                       json.dumps({"_schema": 1, "questions": {"AREA-Q-001": rules}}))
                self.assertEqual({}, R.locks.load_clarifylock(rq), rules)
                self._sync(d)

    def test_a_new_question_never_changes_the_exit_code(self):  # verifies: REQ-CLARIFY-975#CASE-6
        def run(d):
            rq = os.path.join(d, "requirements")
            ws = R.Workspace(R.load_requirements(rq), R.scan_members(d, rq), rq, d)
            buf = io.StringIO()
            with redirect_stdout(buf), redirect_stderr(io.StringIO()):
                code = R.cmd_check(ws, True, accept_drift=True)
            return code, buf.getvalue()
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d, "- It does one thing.\n")
            run(d)                                         # records no question
            _write(os.path.join(rq, "AREA-Q-001.md"), self.HEAD + "- It does one thing.\n")
            reported, out = run(d)
            self.assertIn("New open question(s)", out)
            os.remove(os.path.join(rq, "_clarifylock.json"))
            _write(os.path.join(rq, "AREA-Q-001.md"), self.HEAD + "- It does one thing.\n")
            silent, out = run(d)
            self.assertNotIn("New open question(s)", out)
            self.assertEqual(reported, silent)

    def test_an_advisory_question_is_not_tracked(self):  # verifies: REQ-CLARIFY-975#CASE-7
        with tempfile.TemporaryDirectory() as d:
            rq = self._seed(d, "- `gate` does one thing.\n")
            self._sync(d)                                  # records no question
            self._write_req(rq, "- `gate` does one thing quickly.\n")
            reqs = R.load_requirements(rq)
            self.assertIn("vague-term",
                          _rules(R._clarify_questions("AREA-Q-001", reqs["AREA-Q-001"], reqs)))
            out = self._sync(d)
            self.assertNotIn("New open question(s)", out)


class ClarifyInTheMap(unittest.TestCase):  # tested-by: ARCH-CLARIFY-062  # tested-by: REQ-CLARIFY-1100
    """The map carries what `clarify` asks, so the viewer can show it."""

    def _nodes(self, files):
        with tempfile.TemporaryDirectory() as d:
            for rid, text in files.items():
                _write(os.path.join(d, rid + ".md"), text)
            reqs = R.load_requirements(d)
            data = R._build_map_data(reqs, {})
        return reqs, {n["id"]: n for n in data["nodes"]}

    def test_node_carries_the_cli_questions_in_order(self):  # verifies: REQ-CLARIFY-1100#CASE-1
        reqs, nodes = self._nodes({"AREA-Q-001": _spec(
            "AREA-Q-001", ["`gate` reports errors quickly.", "`gate` retries 3 times."],
            ("CASE-1 — c\n  Given x\n  When y\n  Then z",))})
        want = R._clarify_questions("AREA-Q-001", reqs["AREA-Q-001"], reqs)
        self.assertEqual(nodes["AREA-Q-001"]["clarify"], want)
        self.assertIn("vague-term", [q["rule"] for q in want])
        self.assertTrue(all(set(q) == {"rule", "severity", "basis", "where", "quote", "question",
                                       "suggest"} for q in want))

    def test_nothing_unclear_is_an_empty_list(self):  # verifies: REQ-CLARIFY-1100#CASE-2
        _reqs, nodes = self._nodes({"AREA-Q-002": _spec(
            "AREA-Q-002", ["`gate` writes the lock."],
            ("CASE-1 — bad\n  Given an invalid lock\n  When it runs\n  Then it refuses",))})
        self.assertEqual(nodes["AREA-Q-002"]["clarify"], [])

    def test_blocking_questions_keep_their_severity(self):  # verifies: REQ-CLARIFY-1100#CASE-3
        _reqs, nodes = self._nodes({"AREA-Q-003": _spec(
            "AREA-Q-003", ["`gate` writes the lock."], ())})
        sev = {q["rule"]: q["severity"] for q in nodes["AREA-Q-003"]["clarify"]}
        self.assertEqual(sev.get("no-cases"), "blocking")

    def test_deprecated_requirement_asks_nothing(self):  # verifies: REQ-CLARIFY-956#CASE-7
        reqs, nodes = self._nodes({"AREA-Q-005": _spec(
            "AREA-Q-005", ["`gate` reports errors quickly."], (), status="deprecated")})
        self.assertEqual(R._clarify_questions("AREA-Q-005", reqs["AREA-Q-005"], reqs), [])
        self.assertEqual(nodes["AREA-Q-005"]["clarify"], [])

    def test_each_rule_names_the_basis_it_rests_on(self):  # verifies: REQ-CLARIFY-1100#CASE-4
        self.assertEqual(
            {rule for rule, basis in R.CLARIFY_BASIS.items() if basis == "structure"},
            {"no-contract", "no-cases"})
        self.assertEqual(
            {rule for rule, basis in R.CLARIFY_BASIS.items() if basis == "count"},
            {"over-scoped"})
        self.assertEqual(R.CLARIFY_BASIS["clause-without-case"], "wording")
        self.assertEqual(set(R.CLARIFY_BASIS.values()), {"structure", "count", "wording"})
        _reqs, nodes = self._nodes({"AREA-Q-004": _spec(
            "AREA-Q-004", ["`gate` reports errors quickly."], ())})
        basis = {q["rule"]: q["basis"] for q in nodes["AREA-Q-004"]["clarify"]}
        self.assertEqual(basis["no-cases"], "structure")
        self.assertEqual(basis["vague-term"], "wording")


class ClarifyWordLists(unittest.TestCase):  # tested-by: REQ-CLARIFY-1115
    """The word rules read lists a repository can replace, so a corpus written in
    another language is not judged by English words."""

    def setUp(self):
        self.saved = {k: list(getattr(R.config, k))
                      for k in ("CLARIFY_HEDGES", "CLARIFY_FAILURE_WORDS")}

    def tearDown(self):
        R.config.apply_config(self.saved, out=io.StringIO())

    def _rules_for(self, clause, case):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "AREA-L-001.md"), _spec(
                "AREA-L-001", [clause], ("CASE-1 — c\n  Given " + case
                                         + "\n  When y\n  Then z",)))
            reqs = R.load_requirements(d)
            return _rules(R._clarify_questions("AREA-L-001", reqs["AREA-L-001"], reqs))

    def test_a_configured_failure_word_answers_the_failure_question(self):  # verifies: REQ-CLARIFY-1115#CASE-1
        clause, case = "`portal` primește cererea.", "o cerere refuzată de server"
        self.assertIn("no-failure-case", self._rules_for(clause, case))
        R.config.apply_config({"CLARIFY_FAILURE_WORDS": ["refuz", "lipsă"]}, out=io.StringIO())
        self.assertNotIn("no-failure-case", self._rules_for(clause, case))

    def test_configured_hedges_replace_the_english_list(self):  # verifies: REQ-CLARIFY-1115#CASE-2
        R.config.apply_config({"CLARIFY_HEDGES": ["aproximativ"]}, out=io.StringIO())
        self.assertIn("vague-term", self._rules_for(
            "`portal` răspunde aproximativ imediat.", "o cerere refuzată"))
        self.assertNotIn("vague-term", self._rules_for(
            "`gate` replies quickly.", "an invalid tag"))

    def test_a_given_head_keeps_its_diacritics(self):  # verifies: REQ-CLARIFY-1115#CASE-3
        self.assertEqual("șablon", R.clarify._given_head("un șablon global"))
        self.assertEqual("ţară", R.clarify._given_head("o ţară nouă"))

    def test_a_list_of_the_wrong_type_is_refused(self):  # verifies: REQ-CLARIFY-1115#CASE-4
        out = io.StringIO()
        R.config.apply_config({"CLARIFY_FAILURE_WORDS": "refuz"}, out=out)
        self.assertIn("CLARIFY_FAILURE_WORDS", out.getvalue())
        self.assertEqual(self.saved["CLARIFY_FAILURE_WORDS"], R.config.CLARIFY_FAILURE_WORDS)

    def test_a_fault_is_a_failure_path_and_a_default_is_not(self):
        clause = "`lamp` turns on at dusk."
        self.assertNotIn("no-failure-case", self._rules_for(clause, "a sensor fault"))
        self.assertNotIn("no-failure-case", self._rules_for(clause, "a degraded sensor"))
        self.assertIn("no-failure-case", self._rules_for(clause, "the default threshold"))


class ClauseCaseGapIsOneQuestion(unittest.TestCase):  # tested-by: ARCH-CLARIFY-062  # tested-by: REQ-CLARIFY-956
    """The counter compares two numbers and never reads a case, so it may not
    accuse a clause by position — it says how many are uncovered, not which."""

    def _req(self, n_clauses, n_cases):
        body = ["---", "id: AREA-G-001", "status: draft", "level: code",
                "layer: feature", "owner: A", "---", "", "# Titled", "",
                "## Description", "> Why.", "", "Every bullet below is binding."]
        for i in range(1, n_clauses + 1):
            body.append("- Clause number %d does a thing." % i)
        body += ["", "## Cases"]
        for i in range(1, n_cases + 1):
            body += ["CASE-%d" % i, "  Given  a", "  When   b", "  Then   c", ""]
        return "\n".join(body) + "\n"

    def _questions(self, n_clauses, n_cases):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "AREA-G-001.md"), self._req(n_clauses, n_cases))
            reqs = R.load_requirements(d)
            return [q for q in R._clarify_questions("AREA-G-001", reqs["AREA-G-001"], reqs)
                    if q["rule"] == "clause-without-case"]

    def test_five_clauses_two_cases_raise_one_question_not_three(self):  # verifies: REQ-CLARIFY-956#CASE-3
        qs = self._questions(5, 2)
        self.assertEqual(len(qs), 1)
        self.assertIn("There are 5 clauses and 2 cases", qs[0]["question"])
        self.assertNotIn("have no case", qs[0]["question"])   # a count is not coverage

    def test_the_question_does_not_accuse_a_clause(self):
        qs = self._questions(4, 3)
        self.assertEqual(qs[0]["where"], "Cases")
        self.assertEqual(qs[0]["quote"], "")          # no clause is quoted as the culprit
        self.assertIn("one case may prove two clauses", qs[0]["question"])

    def test_a_case_per_clause_raises_nothing(self):
        self.assertEqual(self._questions(3, 3), [])


class DecomposeOnGroups(unittest.TestCase):  # tested-by: ARCH-DECOMPOSE-050  # tested-by: REQ-DECOMPOSE-994
    """`clarify <ID> --decompose` on a Description with bold group labels: one code-rung
    child per group, cases copied only on an unambiguous name match, no tags written, the
    parent never edited."""

    PARENT = """---
id: TOOL-UTILS
status: confirmed
level: architecture
layer: bus
owner: Ana
---

# Shared utilities

> WHY: one helper module, so nothing is reimplemented.

## Description
Every line in this section is binding.

**Module**
- The module uses only the standard library.

**`load_json_stdin(name)`**
- The function reads stdin and returns the parsed value.
- On empty stdin it exits 2 naming `name`.

**`is_headless()`**
- The function returns True only when `CLAUDE_HEADLESS` is exactly "1".

## Cases
CASE-1
  Given  empty stdin and the name "x.py"
  When   `load_json_stdin("x.py")` runs
  Then   it exits 2 and mentions x.py

CASE-2
  Given  `CLAUDE_HEADLESS` unset
  When   `is_headless()` runs, then `load_json_stdin` runs
  Then   both behave

CASE-3
  Given  any environment
  When   the package is imported
  Then   it imports cleanly

## Context
**Notes**
- prose that must survive untouched
"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.tmp, True)
        self.rd = os.path.join(self.tmp, "requirements"); os.makedirs(self.rd)
        _write(os.path.join(self.rd, "TOOL-UTILS.md"), self.PARENT)
        _write(os.path.join(self.tmp, "lib", "utils.py"),
               tag("TOOL-UTILS") + "\n\ndef load_json_stdin(name):\n    return 1\n\n"
               "def is_headless():\n    return False\n")

    def _run(self, only="TOOL-UTILS", apply_it=False):
        ws = R.Workspace.load(self.rd, self.tmp)
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = R.cmd_decompose_groups(ws, only=only, apply_it=apply_it, code_root=self.tmp)
        return rc, buf.getvalue()

    def _files(self):
        return sorted(f for f in os.listdir(self.rd) if f.endswith(".md"))

    def test_the_authors_group_labels_are_the_seams(self):  # verifies: REQ-DECOMPOSE-994#CASE-1
        rc, _ = self._run(apply_it=True)
        self.assertEqual(rc, 0)
        self.assertEqual(self._files(), ["TOOL-UTILS-IS-HEADLESS.md", "TOOL-UTILS-LOAD-JSON-STDIN.md",
                                         "TOOL-UTILS-MODULE.md", "TOOL-UTILS.md"])
        child = io.open(os.path.join(self.rd, "TOOL-UTILS-LOAD-JSON-STDIN.md"), encoding="utf-8").read()
        for needle in ("level: code", "level_source: auto", "status: draft", "satisfies: [TOOL-UTILS]",
                       "- The function reads stdin and returns the parsed value.",
                       "- On empty stdin it exits 2 naming `name`."):
            self.assertIn(needle, child)

    def test_a_case_with_no_label_keeps_its_text(self):  # verifies: REQ-DECOMPOSE-994#CASE-2
        head = self.PARENT.split("## Cases")[0].split("## HOW")[0].rstrip()
        _write(os.path.join(self.rd, "TOOL-UTILS.md"), head + "\n\n## Cases\n"
               "- `is_headless` answers True\n  on a build server.\n")
        self._run(apply_it=True)
        with open(os.path.join(self.rd, "TOOL-UTILS-IS-HEADLESS.md"), encoding="utf-8") as f:
            self.assertIn("CASE-1 — `is_headless` answers True on a build server.\n", f.read())

    def test_a_child_with_no_case_is_named_once_confirmed(self):  # verifies: REQ-LINT-1171#CASE-1
        """`Given <precondition>` counted as a written case, so nothing said it was scaffold."""
        self._run(apply_it=True)
        child = R.load_requirements(self.rd)["TOOL-UTILS-MODULE"]
        child["meta"]["status"] = "confirmed"
        said = [f["detail"] for f in R.lint_requirement("TOOL-UTILS-MODULE", child)
                if f["check"] == "empty-section"]
        self.assertEqual(["'## Cases' section present but has no criteria"], said)

    def test_a_rerun_writes_no_second_set_of_children(self):  # verifies: REQ-DECOMPOSE-994#CASE-1
        self._run(apply_it=True)
        first = self._files()
        rc, out = self._run(apply_it=True)
        self.assertEqual(rc, 0)
        self.assertEqual(self._files(), first)
        self.assertIn("0 child requirement(s) from 1 parent(s); 0 case(s) copied", out)

    def test_a_case_moves_only_when_it_names_exactly_one_subject(self):  # verifies: REQ-DECOMPOSE-994#CASE-2
        rc, out = self._run(apply_it=True)
        child = io.open(os.path.join(self.rd, "TOOL-UTILS-LOAD-JSON-STDIN.md"), encoding="utf-8").read()
        parent = io.open(os.path.join(self.rd, "TOOL-UTILS.md"), encoding="utf-8").read()
        self.assertIn("mentions x.py", child)            # CASE-1 named one subject: copied
        self.assertIn("mentions x.py", parent)            # ...and still on the parent
        for other in ("TOOL-UTILS-IS-HEADLESS.md", "TOOL-UTILS-MODULE.md"):
            text = io.open(os.path.join(self.rd, other), encoding="utf-8").read()
            self.assertNotIn("both behave", text)         # named two subjects: no child
        self.assertIn("2 to none", out)

    def test_no_tag_is_written_and_expected_members_are_listed(self):  # verifies: REQ-DECOMPOSE-994#CASE-3
        src_before = io.open(os.path.join(self.tmp, "lib", "utils.py"), encoding="utf-8").read()
        self._run(apply_it=True)
        src_after = io.open(os.path.join(self.tmp, "lib", "utils.py"), encoding="utf-8").read()
        self.assertEqual(src_before, src_after)
        child = io.open(os.path.join(self.rd, "TOOL-UTILS-IS-HEADLESS.md"), encoding="utf-8").read()
        self.assertIn("`lib/utils.py:", child)
        self.assertEqual(child.count("TOOL-UTILS-IS-HEADLESS"), 1)   # its own id only, no self-tag

    def test_too_many_groups_is_refused_not_split(self):  # verifies: REQ-DECOMPOSE-994#CASE-4
        groups = "".join("**g{}**\n- clause {}.\n\n".format(i, i) for i in range(R.LINT_AC_MAX + 1))
        body = self.PARENT.split("## Description")[0] + "## Description\n" + groups + "## Cases\nCASE-1 x\n"
        _write(os.path.join(self.rd, "TOOL-UTILS.md"), body)
        rc, out = self._run(apply_it=True)
        self.assertEqual(self._files(), ["TOOL-UTILS.md"])
        self.assertIn("refused", out)
        self.assertIn("**g0**", out)
        self.assertIn("Merge the labels", out)

    def test_the_dry_run_is_a_dry_run(self):  # verifies: REQ-DECOMPOSE-994#CASE-5
        before = {f: io.open(os.path.join(self.rd, f), encoding="utf-8").read() for f in self._files()}
        rc, out = self._run(apply_it=False)
        self.assertEqual(rc, 0)
        self.assertIn("Nothing written", out)
        self.assertIn("TOOL-UTILS-LOAD-JSON-STDIN", out)
        after = {f: io.open(os.path.join(self.rd, f), encoding="utf-8").read() for f in self._files()}
        self.assertEqual(before, after)

    def test_the_parent_is_never_edited(self):  # verifies: REQ-DECOMPOSE-994#CASE-6
        # Moving the text left 33 parents holding only `see [[child]]` pointers; deleting
        # the children then destroyed their contracts with a green gate. A copy cannot.
        before = io.open(os.path.join(self.rd, "TOOL-UTILS.md"), encoding="utf-8").read()
        self._run(apply_it=True)
        after = io.open(os.path.join(self.rd, "TOOL-UTILS.md"), encoding="utf-8").read()
        self.assertEqual(before, after)
        for f in self._files():
            if f != "TOOL-UTILS.md":
                os.remove(os.path.join(self.rd, f))      # reject the split
        groups = R._contract_groups(R.load_requirements(self.rd)["TOOL-UTILS"]["body"])
        self.assertEqual(["Module", "`load_json_stdin(name)`", "`is_headless()`"],
                         [label for label, _ in groups])
        self.assertIn("On empty stdin it exits 2 naming `name`.", groups[1][1])

    def test_a_label_with_a_note_after_it_is_still_a_group(self):  # verifies: REQ-DECOMPOSE-994#CASE-7
        # `**Label** (note)` was read as prose and glued onto the previous group's last
        # clause, label and all: five groups became three children.
        _write(os.path.join(self.rd, "TOOL-UTILS.md"), self.PARENT.replace(
            "**`is_headless()`**\n", "**`is_headless()`** (the environment probe)\n"))
        self._run(apply_it=True)
        self.assertIn("TOOL-UTILS-IS-HEADLESS.md", self._files())
        loader = io.open(os.path.join(self.rd, "TOOL-UTILS-LOAD-JSON-STDIN.md"),
                         encoding="utf-8").read()
        self.assertNotIn("is_headless", loader)
        self.assertNotIn("**", loader.split("## Description")[1].split("## Cases")[0]
                         .split("binding.")[1])

    def test_a_code_requirement_is_not_split(self):  # verifies: REQ-DECOMPOSE-994#CASE-4
        _write(os.path.join(self.rd, "TOOL-UTILS.md"),
               self.PARENT.replace("level: architecture", "level: code"))
        rc, out = self._run(apply_it=True)
        self.assertEqual(rc, 0)
        self.assertIn("level: code", out)
        self.assertEqual(self._files(), ["TOOL-UTILS.md"])
        reqs = R.load_requirements(self.rd)
        self.assertFalse(R.decomposable(reqs["TOOL-UTILS"]))
        self.assertIsNone(R.audittail._decompose_candidates_line(reqs))

    def test_a_requirement_with_no_groups_falls_through(self):
        _write(os.path.join(self.rd, "TOOL-UTILS.md"),
               self.PARENT.replace("**Module**\n", "").replace("**`load_json_stdin(name)`**\n", "")
               .replace("**`is_headless()`**\n", ""))
        rc, out = self._run(apply_it=True)
        self.assertIsNone(rc)                      # the caller then runs the clause-level path
        self.assertEqual(self._files(), ["TOOL-UTILS.md"])

    def test_sync_tail_names_the_fix_until_a_child_exists(self):  # verifies: REQ-AUDIT-973#CASE-1
        def tail():
            ws = R.Workspace.load(self.rd, self.tmp)
            buf = io.StringIO()
            with redirect_stdout(buf):
                R._audit_summary(ws.reqs, ws.members, self.rd, self.tmp)
            return buf.getvalue()
        out = tail()
        self.assertIn("1 requirement(s) carry contract groups and no code children", out)
        self.assertIn("clarify --decompose", out)
        self._run(apply_it=True)                    # children now satisfy the parent
        self.assertNotIn("carry contract groups and no code children", tail())

    def test_corpus_wide_plans_every_grouped_requirement(self):
        _write(os.path.join(self.rd, "TOOL-OTHER.md"),
               self.PARENT.replace("id: TOOL-UTILS", "id: TOOL-OTHER"))
        _write(os.path.join(self.rd, "TOOL-FLAT.md"),
               "---\nid: TOOL-FLAT\nstatus: confirmed\n---\n\n# F\n\n## Description\n- one.\n\n## Cases\nCASE-1 x\n")
        rc, out = self._run(only=None, apply_it=False)
        self.assertIn("TOOL-UTILS  (3 contract groups", out)
        self.assertIn("TOOL-OTHER  (3 contract groups", out)
        self.assertNotIn("TOOL-FLAT  (", out)
        self.assertIn("6 child requirement(s) from 2 parent(s)", out)


class PlanMatchesWritePath(unittest.TestCase):  # tested-by: REQ-PLANTAGGED-1005 @unit  # tested-by: REQ-PLANLEVEL-1006 @unit  # tested-by: REQ-PLANDRAFTID-1010 @unit
    """`--plan` exists to say what `init` will write. Two things it got wrong: it counted
    only `implements:` as coverage (so tested-by-linked tests read as NEW drafts the write
    path would skip), and it carried no rung at all."""

    def _repo(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        reqs = os.path.join(d, "requirements")
        os.makedirs(reqs)
        os.makedirs(os.path.join(d, "core"))
        os.makedirs(os.path.join(d, "tests"))
        _write(os.path.join(reqs, "ARCH-FOO-001.md"), _spec("ARCH-FOO-001", ["does a thing"]))
        _write(os.path.join(d, "core", "app.py"), tag("ARCH-FOO-001") + "\ndef f(): pass\n")
        _write(os.path.join(d, "tests", "test_app.py"),
               tb_tag("ARCH-FOO-001") + "\ndef test_f(): pass\n")
        return d, reqs

    def _plan(self, d, reqs):
        ws = R.Workspace(R.load_requirements(reqs), R.scan_members(d, reqs), reqs, d)
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.cmd_candidates(ws)
        return json.loads(buf.getvalue()), ws

    def test_a_drafted_id_never_repeats_one_held_in_another_file(self):
        # verifies: REQ-EXTRACT-981#CASE-4
        d, reqs = self._repo()
        _write(os.path.join(reqs, "core.md"), _spec("ARCH-CORE-001", ["is confirmed"]))
        _write(os.path.join(d, "core", "new.py"), "x = 1\n")
        plan, ws = self._plan(d, reqs)
        self.assertEqual({"ARCH-CORE-002"}, {c["arch_id"] for c in plan["candidates"]
                                             if c.get("arch_id")})
        with redirect_stdout(io.StringIO()):
            R.cmd_extract(ws)
        self.assertFalse(os.path.exists(os.path.join(reqs, "ARCH-CORE-001.md")))
        self.assertTrue(os.path.exists(os.path.join(reqs, "ARCH-CORE-002.md")))
        self.assertEqual("confirmed", R.load_requirements(reqs)["ARCH-CORE-001"]["meta"]["status"])

    def test_a_tested_by_file_is_not_reported_as_new(self):  # verifies: REQ-PLANTAGGED-1005#CASE-1
        d, reqs = self._repo()
        plan, _ws = self._plan(d, reqs)
        new = [c["suggested_id"] for c in plan["candidates"] if not c["existing_req"]]
        self.assertEqual(new, [], "a file linked by tested-by: is already accounted for")

    def test_plan_and_write_path_agree_on_what_is_new(self):  # verifies: REQ-PLANTAGGED-1005#CASE-2
        d, reqs = self._repo()
        plan, ws = self._plan(d, reqs)
        predicted = {c["suggested_id"] for c in plan["candidates"] if not c["existing_req"]}
        before = set(os.listdir(reqs))
        with redirect_stdout(io.StringIO()):
            R.cmd_extract(ws)
        wrote = {f for f in set(os.listdir(reqs)) - before if f.startswith("DRAFT-")}
        self.assertEqual(bool(predicted), bool(wrote))

    def test_an_untagged_file_is_still_reported(self):  # verifies: REQ-PLANTAGGED-1005#CASE-3
        d, reqs = self._repo()
        _write(os.path.join(d, "core", "loose.py"), "def g(): pass\n")
        plan, ws = self._plan(d, reqs)
        new = [c for c in plan["candidates"] if not c["existing_req"]]
        self.assertEqual([c["files"] for c in new], [["core/loose.py"]])
        before = set(os.listdir(reqs))
        with redirect_stdout(io.StringIO()):
            R.cmd_extract(ws)
        self.assertEqual(sorted(set(os.listdir(reqs)) - before),
                         ["ARCH-CORE-001.md", "DRAFT-CORE-LOOSE.md", R.SYS_PLACEHOLDER_ID + ".md"])

    def test_plan_carries_the_rung_and_the_pyramid(self):  # verifies: REQ-PLANLEVEL-1006#CASE-1
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        reqs = os.path.join(d, "requirements")
        os.makedirs(reqs)
        os.makedirs(os.path.join(d, "core"))
        os.makedirs(os.path.join(d, "web"))
        _write(os.path.join(d, "core", "engine.py"), "def run(): pass\n")
        _write(os.path.join(d, "web", "views.py"), "def index(): pass\n")
        plan, _ws = self._plan(d, reqs)
        self.assertEqual(plan["pyramid"]["architecture"], ["ARCH-CORE-001", "ARCH-WEB-001"])
        self.assertEqual(plan["pyramid"]["system"], R.SYS_PLACEHOLDER_ID)
        got = {c["suggested_id"]: (c["level"], c["arch_id"]) for c in plan["candidates"]}
        self.assertEqual(got["CORE-ENGINE-001"], ("code", "ARCH-CORE-001"))
        self.assertEqual(got["WEB-VIEWS-001"], ("code", "ARCH-WEB-001"))

    def test_the_planned_pyramid_is_the_one_written(self):  # verifies: REQ-PLANLEVEL-1006#CASE-2
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        reqs = os.path.join(d, "requirements")
        os.makedirs(reqs)
        os.makedirs(os.path.join(d, "core"))
        _write(os.path.join(d, "core", "engine.py"), "def run(): pass\n")
        plan, ws = self._plan(d, reqs)
        with redirect_stdout(io.StringIO()):
            R.cmd_extract(ws)
        written = R.load_requirements(reqs)
        for aid in plan["pyramid"]["architecture"]:
            self.assertIn(aid, written)
            self.assertEqual(written[aid]["meta"]["level"], "architecture")
        self.assertEqual(written[plan["pyramid"]["system"]]["meta"]["level"], "system")
        for c in plan["candidates"]:
            if c["level"] != "code":
                continue
            kid = next(r for r in written.values()
                       if r["meta"].get("level") == "code" and c["files"][0] in r["body"])
            self.assertEqual(R._as_list(kid["meta"]["satisfies"]), [c["arch_id"]])

    def test_draft_id_is_the_id_the_write_path_mints(self):  # verifies: REQ-PLANDRAFTID-1010#CASE-1
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        reqs = os.path.join(d, "requirements")
        os.makedirs(reqs)
        os.makedirs(os.path.join(d, "core"))
        _write(os.path.join(d, "core", "engine.py"), "def run(): pass\n")
        plan, ws = self._plan(d, reqs)
        c = plan["candidates"][0]
        # the two ids differ ON PURPOSE and the plan states both, rather than renaming either
        self.assertEqual(c["suggested_id"], "CORE-ENGINE-001")
        self.assertEqual(c["draft_id"], "DRAFT-CORE-ENGINE")
        with redirect_stdout(io.StringIO()):
            R.cmd_extract(ws)
        written = R.load_requirements(reqs)
        self.assertIn(c["draft_id"], written)          # the plan predicted the written id
        self.assertNotIn(c["suggested_id"], written)   # and did not claim to be it

    def test_an_already_linked_candidate_carries_no_draft_id(self):  # verifies: REQ-PLANDRAFTID-1010#CASE-2
        d, reqs = self._repo()
        plan, _ws = self._plan(d, reqs)
        for c in plan["candidates"]:
            self.assertIsNone(c["draft_id"])   # not drafted: no id is claimed for it

    def test_the_draft_marker_is_untouched(self):  # verifies: REQ-PLANDRAFTID-1010#CASE-3
        # the whole point of disclosure over unification: `DRAFT-` stays the marker that a
        # requirement is an unreviewed auto-draft, which several call sites key on.
        self.assertTrue(R._draft_id("core/engine.py").startswith("DRAFT-"))

    def test_an_already_linked_candidate_gets_no_rung(self):  # verifies: REQ-PLANLEVEL-1006#CASE-3
        d, reqs = self._repo()
        plan, _ws = self._plan(d, reqs)
        for c in plan["candidates"]:
            self.assertIsNone(c["level"])        # not drafted -> no rung is claimed
            self.assertIsNone(c["arch_id"])
        self.assertEqual(plan["pyramid"], {"architecture": [], "system": None})


class InitTagsTheSource(unittest.TestCase):  # tested-by: REQ-INITTAG-1008 @unit
    """`init` wrote a stub and left the source untagged, so the file stayed in the untagged
    bucket forever while `gate --risk` kept proposing the `init` that had already run."""

    def _repo(self, files):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        reqs = os.path.join(d, "requirements")
        os.makedirs(reqs)
        for rel, body in files.items():
            p = os.path.join(d, rel.replace("/", os.sep))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write(body)
        ws = R.Workspace(R.load_requirements(reqs), R.scan_members(d, reqs), reqs, d)
        with redirect_stdout(io.StringIO()):
            R.cmd_extract(ws)
        return d, reqs

    def _read(self, d, rel):
        with open(os.path.join(d, rel.replace("/", os.sep)), encoding="utf-8", newline="") as f:
            return f.read()

    def test_the_drafted_source_becomes_a_member(self):  # verifies: REQ-INITTAG-1008#CASE-1
        d, reqs = self._repo({"core/engine.py": "def run(): pass\n"})
        members = R.scan_members(d, reqs)
        self.assertEqual({fp for hits in members.values() for _r, fp, _l in hits},
                         {"core/engine.py"})
        self.assertEqual(R.orphans._scan_untagged(d, reqs), [])      # the advice loop closes

    def test_the_comment_marker_matches_the_language(self):  # verifies: REQ-INITTAG-1008#CASE-2
        d, _reqs = self._repo({"core/a.py": "x = 1\n", "core/b.jsx": "export const B = 1;\n",
                               "core/c.css": "a { color: red }\n", "core/d.sql": "select 1;\n"})
        self.assertTrue(self._read(d, "core/a.py").startswith("# implements: "))
        self.assertTrue(self._read(d, "core/b.jsx").startswith("// implements: "))
        self.assertTrue(self._read(d, "core/c.css").startswith("/* implements: "))
        self.assertTrue(self._read(d, "core/d.sql").startswith("-- implements: "))

    def test_a_line_that_must_stay_first_stays_first(self):  # verifies: REQ-INITTAG-1008#CASE-3
        charset = "@charset " + chr(34) + "utf-8" + chr(34) + ";\n"
        d, _reqs = self._repo({"core/hook.py": "#!/usr/bin/env python\nx = 1\n",
                               "core/s.css": charset + "a { color: red }\n"})
        self.assertTrue(self._read(d, "core/hook.py").startswith("#!/usr/bin/env python\n"))
        self.assertTrue(self._read(d, "core/s.css").startswith(charset))

    def test_a_directive_read_only_at_the_top_stays_there(self):  # verifies: REQ-INITTAG-1008#CASE-3
        head = "#!/usr/bin/env python\n# -*- coding: latin-1 -*-\n"
        docker = "# syntax=docker/dockerfile:1\n"
        d, _reqs = self._repo({"core/old.py": head + "x = 1\n",
                               "core/Dockerfile": docker + "FROM scratch\n",
                               "core/plain.py": "# a comment\nx = 1\n"})
        self.assertTrue(self._read(d, "core/old.py").startswith(head + "# implements: "))
        self.assertTrue(self._read(d, "core/Dockerfile").startswith(docker + "# implements: "))
        self.assertTrue(self._read(d, "core/plain.py").startswith("# implements: "))

    def test_a_php_page_never_shows_the_tag(self):  # verifies: REQ-INITTAG-1008#CASE-3
        pages = {"core/a.php": "<html>\n<?php f(); ?>\n</html>\n",
                 "core/b.php": "<?php f(); ?>\n<p>Hi</p>\n"}
        d, _reqs = self._repo(dict(pages, **{"core/c.php": "<?php\nf();\n"}))
        for rel, body in pages.items():
            self.assertEqual(body, self._read(d, rel))
        self.assertTrue(self._read(d, "core/c.php").startswith("<?php\n// implements: "))

    def test_prose_frontmatter_stays_first(self):  # verifies: REQ-INITTAG-1008#CASE-3
        # A prompt file whose `---` block is not on line 1 has no frontmatter at all.
        head = "---\ntitle: Editor\n---\n"
        crlf = head.replace("\n", "\r\n")
        d, reqs = self._repo({"prompts/a.md": head + "## Role\n", "prompts/b.md": crlf + "x\r\n",
                              "prompts/c.md": "---\nnever closed\n"})
        self.assertTrue(self._read(d, "prompts/a.md").startswith(head + "<!-- implements: "))
        self.assertTrue(self._read(d, "prompts/b.md").startswith(crlf + "<!-- implements: "))
        self.assertTrue(self._read(d, "prompts/c.md").startswith("<!-- implements: "))
        self.assertEqual(R.orphans._scan_untagged(d, reqs), [])

    def test_a_test_file_is_left_alone(self):  # verifies: REQ-INITTAG-1008#CASE-4
        body = "def test_a(): pass\n"
        d, reqs = self._repo({"tests/test_a.py": body, "core/a.py": "x = 1\n"})
        self.assertEqual(self._read(d, "tests/test_a.py"), body)
        self.assertEqual(R.orphans._scan_untagged(d, reqs), [])
        out = io.StringIO()
        with redirect_stdout(out):
            R.cmd_extract(R.Workspace({}, R.scan_members(d, reqs), reqs, d))
        self.assertIn("1 test file(s) got no draft and no tag", out.getvalue())

    def test_the_plan_claims_no_draft_for_a_test(self):  # verifies: REQ-EXTRACT-849#CASE-4
        d, reqs = self._repo({"tests/test_a.py": "def test_a(): pass\n"})
        out = io.StringIO()
        with redirect_stdout(out):
            R.cmd_candidates(R.Workspace({}, {}, reqs, d))
        plan = json.loads(out.getvalue())
        self.assertEqual([c["draft_id"] for c in plan["candidates"]], [None])
        self.assertEqual(plan["pyramid"], {"architecture": [], "system": None})

    def test_crlf_survives_the_insertion(self):  # verifies: REQ-INITTAG-1008#CASE-5
        d, _reqs = self._repo({"core/w.jsx": "export const A = 1;\r\nexport const B = 2;\r\n"})
        body = self._read(d, "core/w.jsx")
        self.assertIn("implements: ", body)
        self.assertEqual(body.count("\r\n"), 3)          # tag + both originals
        self.assertNotIn("\n", body.replace("\r\n", ""))  # not one line flattened to LF

    def _raw_repo(self, name, data):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        reqs = os.path.join(d, "requirements")
        os.makedirs(reqs)
        with open(os.path.join(d, name), "wb") as f:
            f.write(data)
        ws = R.Workspace(R.load_requirements(reqs), R.scan_members(d, reqs), reqs, d)
        with redirect_stdout(io.StringIO()):
            R.cmd_extract(ws)
        with open(os.path.join(d, name), "rb") as f:
            return f.read()

    def test_non_utf8_bytes_survive_the_tag_insertion(self):  # verifies: REQ-INITTAG-1008#CASE-5
        body = b"# caf\xe9 latin-1\nx = 1\n"
        out = self._raw_repo("core/m.py".replace("/", "_"), body)
        self.assertIn(b"caf\xe9 latin-1", out)          # was silently deleted
        self.assertTrue(out.endswith(body))

    def test_a_utf8_bom_stays_the_first_bytes(self):  # verifies: REQ-INITTAG-1008#CASE-3
        out = self._raw_repo("m.py", b"\xef\xbb\xbfx = 1\n")
        self.assertTrue(out.startswith(b"\xef\xbb\xbf# implements: "))
        self.assertTrue(out.endswith(b"x = 1\n"))
        self.assertEqual(out.count(b"\xef\xbb\xbf"), 1)

    def test_an_already_tagged_source_is_left_alone(self):  # verifies: REQ-INITTAG-1008#CASE-7
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        reqs = os.path.join(d, "requirements")
        os.makedirs(reqs)
        _write(os.path.join(reqs, "ARCH-FOO-001.md"), _spec("ARCH-FOO-001", ["does a thing"]))
        body = tag("ARCH-FOO-001") + "\ndef f(): pass\n"
        _write(os.path.join(d, "app.py"), body)
        ws = R.Workspace(R.load_requirements(reqs), R.scan_members(d, reqs), reqs, d)
        with redirect_stdout(io.StringIO()):
            R.cmd_extract(ws)
        self.assertEqual(self._read(d, "app.py").count("implements:"), 1)

    def test_wipe_then_init_is_a_fixed_point(self):  # verifies: REQ-INITTAG-1008#CASE-6
        d, reqs = self._repo({"core/engine.py": "#!/usr/bin/env python\ndef run(): pass\n"})
        seen = []
        for _ in range(3):
            with redirect_stdout(io.StringIO()):
                R.cmd_init(reqs, d, wipe=True, apply_it=True)
            seen.append(self._read(d, "core/engine.py"))
        self.assertEqual(seen[0], seen[1])
        self.assertEqual(seen[1], seen[2])
        self.assertEqual(len(seen[0].splitlines()), 3)   # shebang + tag + code, never growing


def _release_repo(d, version="1.4.0", milestones=None, bars=None, changelog=None):
    """A minimal consumer repo: a version file, a plan, optionally a CHANGELOG."""
    reqs = os.path.join(d, "requirements")
    os.makedirs(reqs, exist_ok=True)
    if version:
        _write(os.path.join(d, "package.json"),
               '{\n  "name": "x",\n  "version": "%s",\n  "private": true\n}\n' % version)
    _write(os.path.join(reqs, "_planning.json"), json.dumps({
        "lanes": ["Feature"], "milestones": milestones or {}, "bars": bars or []}))
    if changelog is not None:
        _write(os.path.join(d, "CHANGELOG.md"), changelog)
    return reqs


def _release(d, reqs, version=True, apply_it=False, as_json=False):
    ws = R.Workspace(R.load_requirements(reqs), R.scan_members(d, reqs), reqs, d)
    out = io.StringIO()
    with redirect_stdout(out):
        rc = R.cmd_release(ws, d, reqs, version=version, apply_it=apply_it, as_json=as_json)
    return rc, out.getvalue()


def _text(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as f:
        return f.read()


class VersionFiles(unittest.TestCase):  # tested-by: REQ-VERSIONFILES-1014 @unit
    """Where a repository declares its version."""

    def test_the_usual_files_are_found_and_a_dependency_pin_is_not(self):  # verifies: REQ-VERSIONFILES-1014#CASE-1
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0")
            _write(os.path.join(d, "pyproject.toml"),
                   '[tool.black]\nversion = "9.9.9"\n\n[project]\nname = "x"\nversion = "1.4.0"\n')
            self.assertEqual([("package.json", "1.4.0"), ("pyproject.toml", "1.4.0")],
                             R.version_files(reqs, d))

    def test_a_configured_file_replaces_the_probe(self):  # verifies: REQ-VERSIONFILES-1014#CASE-2
        saved = R.config.VERSION_FILES
        try:
            with tempfile.TemporaryDirectory() as d:
                reqs = _release_repo(d, "1.4.0")
                _write(os.path.join(d, "meta", "VERSION"), "2.0.1\n")
                R.config.apply_config({"VERSION_FILES": ["meta/VERSION"]}, out=io.StringIO())
                self.assertEqual([("meta/VERSION", "2.0.1")], R.version_files(reqs, d))
        finally:
            R.config.VERSION_FILES = saved

    def test_a_bump_rewrites_the_version_and_nothing_else(self):  # verifies: REQ-VERSIONFILES-1014#CASE-3
        cargo = ('[package]\nname = "x"\nversion = "1.4.0"  # keep\n\n'
                 '[dependencies]\nserde = { version = "1.0" }\n')
        with tempfile.TemporaryDirectory() as d:
            _release_repo(d, "1.4.0")
            _write(os.path.join(d, "Cargo.toml"), cargo)
            self.assertTrue(R.write_version_file(os.path.join(d, "package.json"), "1.5.0"))
            self.assertTrue(R.write_version_file(os.path.join(d, "Cargo.toml"), "1.5.0"))
            self.assertEqual('{\n  "name": "x",\n  "version": "1.5.0",\n  "private": true\n}\n',
                             _text(d, "package.json"))
            self.assertEqual(cargo.replace('"1.4.0"', '"1.5.0"'), _text(d, "Cargo.toml"))

    def test_no_version_file_is_an_empty_answer(self):  # verifies: REQ-VERSIONFILES-1014#CASE-4
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, version=None)
            self.assertEqual([], R.version_files(reqs, d))

    def test_init_says_where_the_version_is_read(self):
        for version, said, code in (("1.4.0", "package.json (1.4.0)", True),
                                    ("1.4.0", "package.json (1.4.0)", False),
                                    (None, "no version file found", False)):
            with tempfile.TemporaryDirectory() as d:
                if code:
                    _write(os.path.join(d, "app.py"), "def f(x):\n    return x\n")
                if version:
                    _write(os.path.join(d, "package.json"), '{"version": "%s"}\n' % version)
                buf = io.StringIO()
                with redirect_stdout(buf):
                    R.cmd_init(os.path.join(d, "requirements"), d)
                line, = [ln for ln in buf.getvalue().splitlines() if ln.startswith("version: ")]
                self.assertIn(said, line)

    def test_the_files_beside_the_requirements_directory_are_probed(self):  # verifies: REQ-VERSIONFILES-1014#CASE-1
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "pkg", "VERSION"), "1.4.0\n")
            self.assertEqual([("pkg/VERSION", "1.4.0")],
                             R.version_files(os.path.join(d, "pkg", "requirements"), d))

    def test_a_marketplace_moves_both_of_its_versions(self):  # verifies: REQ-VERSIONFILES-1014#CASE-5
        market = ('{\n  "version": "1.4.0",\n  "plugins": [\n'
                  '    {"name": "x", "version": "1.4.0"},\n'
                  '    {"name": "other", "version": "0.3.0"}\n  ]\n}\n')
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0")
            _write(os.path.join(d, ".claude-plugin", "marketplace.json"), market)
            self.assertIn((".claude-plugin/marketplace.json", "1.4.0"), R.version_files(reqs, d))
            self.assertTrue(R.write_version_file(
                os.path.join(d, ".claude-plugin", "marketplace.json"), "1.5.0"))
            self.assertEqual(market.replace('"1.4.0"', '"1.5.0"'),
                             _text(d, ".claude-plugin", "marketplace.json"))


    def test_a_bump_moves_the_declared_version_not_a_nested_one(self):  # verifies: REQ-VERSIONFILES-1014#CASE-3
        nested = '{"name":"x","config":{"version":"9.9.9"},"version":"1.4.0"}'
        with tempfile.TemporaryDirectory() as d:
            for name, text in (("package.json", nested), ("market/marketplace.json", nested),
                               ("VERSION", "v1.4.0\r\n# keep in step\r\nbuild 77\r\n")):
                path = os.path.join(d, name)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8", newline="") as f:
                    f.write(text)
                self.assertTrue(R.write_version_file(path, "1.5.0"), name)
                with open(path, encoding="utf-8", newline="") as f:
                    self.assertEqual(text.replace("1.4.0", "1.5.0"), f.read(), name)
                self.assertFalse(R.write_version_file(path, "1.5.0"), name)

    def test_toml_spellings_and_a_bom_are_read_and_bumped(self):  # verifies: REQ-VERSIONFILES-1014#CASE-1  # verifies: REQ-VERSIONFILES-1014#CASE-3
        for name, text, want in (
                ("a.toml", '[project]  # meta\nversion = "1.4.0"\n', "1.4.0"),
                ("b.toml", "[project]\nversion = '1.4.0'\n", "1.4.0"),
                ("c.toml", '[project]\nname = "x"\n[tool.y]  # z\nversion = "9.9.9"\n', None),
                ("d.toml", '[package]\nname = "x"\n[[bin]]\nversion = "9.9.9"\n', None),
                ("package.json", '\ufeff{"version": "1.4.0"}\n', "1.4.0"),
                ("VERSION", "\ufeff1.4.0\n", "1.4.0")):
            with tempfile.TemporaryDirectory() as d:
                path = os.path.join(d, name)
                _write(path, text)
                self.assertEqual(want, R.versions.read_version_file(path), name)
                self.assertEqual(bool(want), R.write_version_file(path, "1.5.0"), name)
                self.assertEqual(text.replace("1.4.0", "1.5.0"), _text(path), name)


class ChangelogForms(unittest.TestCase):  # tested-by: REQ-CHANGELOGFORMS-1015 @unit
    """A CHANGELOG is read in the convention its ecosystem writes it in."""

    LOG = ("# Changelog\n\n## [Unreleased]\n- pending\n\n## [1.2.0] - 2026-09-01\n**Big.**\n\n"
           "## v1.1.0 - 2026-08-01\nsmall\n\n## 1.0.0 (2026-07-01)\nfirst\n")

    def test_every_form_is_read_and_unreleased_is_not(self):  # verifies: REQ-CHANGELOGFORMS-1015#CASE-1
        got = R.history.parse_changelog(self.LOG)
        self.assertEqual([("v1.2.0", "2026-09-01", "Big"), ("v1.1.0", "2026-08-01", "small"),
                          ("v1.0.0", "2026-07-01", "first")],
                         [(e["version"], e["date"], e["headline"]) for e in got])

    def test_a_new_entry_follows_the_form_the_file_uses(self):  # verifies: REQ-CHANGELOGFORMS-1015#CASE-2
        h = R.history
        self.assertEqual("## [1.3.0] - 2026-09-20",
                         h.release_heading(h.changelog_style(self.LOG), "v1.3.0", "2026-09-20"))
        plugin = "## plugin `v7.1.0` — 2026-09-01\n**x.**\n"
        self.assertEqual("## plugin `v7.2.0` — 2026-09-20",
                         h.release_heading(h.changelog_style(plugin), "v7.2.0", "2026-09-20"))
        self.assertEqual("keep", h.changelog_style(""))

    def test_a_heading_inside_a_fence_is_an_example(self):  # verifies: REQ-CHANGELOGFORMS-1015#CASE-1
        head = ("# Changelog\n\n```\n## [Unreleased]\n## v9.9.9 - 2026-01-01\n```\n\n")
        last = "## [1.4.0] - 2026-09-01\nold\n```\n## v8.8.8 - 2026-01-01\n```\nend\n"
        self.assertEqual([("v1.4.0", last.split("\n", 1)[1].strip())], [
            (e["version"], e["body"]) for e in R.history.parse_changelog(head + last)])
        self.assertTrue(R.history.entry_body(head + last, "v1.4.0").endswith("end"))
        self.assertEqual("keep", R.history.changelog_style(head + last))
        self.assertEqual(head + "NEW\n\n" + last, R.release._insert_entry(head + last, "NEW\n"))

    def test_init_seeds_a_changelog_once_and_does_not_scan_it(self):  # verifies: REQ-CHANGELOGFORMS-1015#CASE-3
        with tempfile.TemporaryDirectory() as d:
            reqs = os.path.join(d, "requirements")
            with redirect_stdout(io.StringIO()):
                R.cmd_init(reqs, d)
            self.assertIn("## [Unreleased]", _text(d, "CHANGELOG.md"))
            _write(os.path.join(d, "CHANGELOG.md"), "# mine\n")
            with redirect_stdout(io.StringIO()):
                R.cmd_init(reqs, d)
            self.assertEqual("# mine\n", _text(d, "CHANGELOG.md"))
            self.assertIn("CHANGELOG.md", _text(d, ".reqmapignore").splitlines())


class StatusWriteKeepsTheText(unittest.TestCase):  # tested-by: REQ-PROMOTE-894 @unit
    def test_a_status_write_keeps_every_other_character(self):  # verifies: REQ-PROMOTE-894#CASE-5
        odd = "a\u2028b\x85c\x0bd\x0ce"
        for eol in ("\n", "\r\n"):
            with tempfile.TemporaryDirectory() as d:
                path = os.path.join(d, "AREA-R-001.md")
                text = _spec("AREA-R-001", ["`gate` writes " + odd + "."]).replace("\n", eol)
                with open(path, "wb") as f:
                    f.write(text.encode("utf-8"))
                R.author._write_frontmatter_status(
                    R.load_requirements(d)["AREA-R-001"], "draft")
                with open(path, "rb") as f:
                    got = f.read().decode("utf-8")
            self.assertEqual(text.replace("status: confirmed", "status: draft"), got)

    def test_a_byte_order_mark_and_the_spacing_before_the_value_stay(self):  # verifies: REQ-PROMOTE-894#CASE-2  # verifies: REQ-PROMOTE-894#CASE-3
        text = "\ufeff" + _spec("AREA-R-001", ["`gate` writes."]).replace(
            "status: confirmed", "status:   confirmed  # by A")
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "AREA-R-001.md")
            _write(path, text)
            R.author._write_frontmatter_status(R.load_requirements(d)["AREA-R-001"], "draft")
            self.assertEqual(text.replace("confirmed", "draft"), _text(path))

    def test_only_the_given_block_of_a_module_file_changes(self):  # verifies: REQ-PROMOTE-894#CASE-4
        text = "\n".join(_spec("AREA-R-00%d" % n, ["`gate` writes."]) for n in (1, 2, 3))
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "module.md")
            _write(path, text)
            R.author._write_frontmatter_status(R.load_requirements(d)["AREA-R-002"], "draft")
            self.assertEqual(["confirmed", "draft", "confirmed"],
                             [r["meta"]["status"] for r in R.load_requirements(d).values()])
            self.assertEqual(text, _text(path).replace("status: draft", "status: confirmed"))


class InitPrintsAssistantInstructions(unittest.TestCase):  # tested-by: REQ-INIT-1132 @unit
    """An assistant that does not load the skill still learns the gate: `init`
    prints what to paste, and writes no instructions file."""

    def test_the_block_is_printed_and_no_file_is_written(self):  # verifies: REQ-INIT-1132#CASE-1
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "app.py"), "def f(x):\n    return x\n")
            reqs = os.path.join(d, "requirements")
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_init(reqs, d)
            out = buf.getvalue()
            written = [p for p in (".github/copilot-instructions.md", "AGENTS.md")
                       if os.path.exists(os.path.join(d, *p.split("/")))]
            # pasted where it is meant to go, it must not fail the next gate
            _write(os.path.join(d, ".github", "copilot-instructions.md"),
                   out.split("AGENTS.md:\n", 1)[1])
            with redirect_stdout(io.StringIO()):
                gate = R.cmd_check(R.Workspace(R.load_requirements(reqs),
                                               R.scan_members(d, reqs), reqs, d),
                                   update_lock=False)
        self.assertEqual([], written)
        self.assertIn("paste into .github/copilot-instructions.md or AGENTS.md:", out)
        for line in R.init.ASSISTANT_BLOCK:
            self.assertIn("  - " + line.format(e="reqmap.py"), out)
        self.assertLessEqual(len(R.init.ASSISTANT_BLOCK), 4)
        self.assertEqual(0, gate)

    def test_no_line_reads_as_a_tag(self):  # verifies: REQ-INIT-1132#CASE-2
        for line in R.init.ASSISTANT_BLOCK:
            self.assertEqual([], R.TAG_RE.findall(line.format(e="scripts/reqmap.py")))

    def test_the_engine_path_is_the_one_the_repository_runs(self):  # verifies: REQ-INIT-1132#CASE-3
        inside = os.path.dirname(R.init.ENGINE_DIR)    # the engine sits in its scripts/
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.init._print_assistant_block(inside)
        self.assertIn("`python scripts/reqmap.py gate --full`", buf.getvalue())
        with tempfile.TemporaryDirectory() as d:
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.init._print_assistant_block(d)
        self.assertIn("`python reqmap.py gate --full`", buf.getvalue())


class VersionAlignment(unittest.TestCase):  # tested-by: REQ-VERSIONALIGN-1016 @unit
    """Where the version files, the CHANGELOG and the tags disagree."""

    def test_files_that_disagree_are_named(self):  # verifies: REQ-VERSIONALIGN-1016#CASE-1
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0")
            _write(os.path.join(d, "VERSION"), "1.3.0\n")
            lines = R.version_alignment_lines(reqs, d)
            self.assertEqual(["version files disagree: package.json 1.4.0, VERSION 1.3.0"], lines)

    def test_a_changelog_behind_the_files_asks_for_the_entry(self):  # verifies: REQ-VERSIONALIGN-1016#CASE-2
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", changelog="## [1.3.0] - 2026-09-01\n**x.**\n")
            lines = R.version_alignment_lines(reqs, d)
            self.assertTrue(any("v1.3.0" in ln and "write its entry" in ln for ln in lines))

    def test_a_tag_below_the_files_is_the_normal_state(self):  # verifies: REQ-VERSIONALIGN-1016#CASE-3
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", changelog="## [1.4.0] - 2026-09-01\n**x.**\n")
            with mock.patch.object(R.versions, "newest_tag", return_value=((1, 3, 0), "v1.3.0")):
                self.assertEqual([], R.version_alignment_lines(reqs, d))

    def test_a_tag_above_the_files_is_reported(self):  # verifies: REQ-VERSIONALIGN-1016#CASE-4
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", changelog="## [1.4.0] - 2026-09-01\n**x.**\n")
            with mock.patch.object(R.versions, "newest_tag", return_value=((1, 5, 0), "v1.5.0")):
                lines = R.version_alignment_lines(reqs, d)
            self.assertEqual(1, sum("git tag v1.5.0 is above" in ln for ln in lines))

    def test_nothing_to_compare_reports_nothing(self):  # verifies: REQ-VERSIONALIGN-1016#CASE-5
        with tempfile.TemporaryDirectory() as d:
            reqs = os.path.join(d, "requirements")
            os.makedirs(reqs)
            with mock.patch.object(R.versions, "newest_tag", return_value=None):
                self.assertEqual([], R.version_alignment_lines(reqs, d))


class NextVersion(unittest.TestCase):  # tested-by: REQ-NEXTVERSION-1017 @unit
    """The next release's number is read from the plan."""

    def test_the_lowest_planned_version_above_the_baseline(self):  # verifies: REQ-NEXTVERSION-1017#CASE-1
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", milestones={
                "v1.4.0": {"due": "2026-09-01"}, "v1.6.0": {"due": "2026-10-09"},
                "v1.5.0": {"due": "2026-10-02"}})
            self.assertEqual("v1.5.0", R.next_planned_version(reqs, d))

    def test_nothing_planned_above_the_baseline_is_none(self):  # verifies: REQ-NEXTVERSION-1017#CASE-2
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", milestones={"v1.4.0": {"due": "2026-09-01"}})
            self.assertIsNone(R.next_planned_version(reqs, d))

    def test_a_bar_milestone_counts_as_planned(self):  # verifies: REQ-NEXTVERSION-1017#CASE-3
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", bars=[{"title": "b", "start": "2026-09-21",
                                                    "milestone": "v1.4.1"}])
            self.assertEqual("v1.4.1", R.next_planned_version(reqs, d))

    def test_the_baseline_is_the_highest_of_files_tag_and_changelog(self):  # verifies: REQ-NEXTVERSION-1017#CASE-1
        plan = {"v1.5.0": {"due": "2026-10-02"}, "v1.6.0": {"due": "2026-10-09"}}
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", plan)
            with mock.patch.object(R.versions, "newest_tag", return_value=((1, 5, 0), "v1.5.0")):
                self.assertEqual("v1.6.0", R.next_planned_version(reqs, d))
            _write(os.path.join(d, "CHANGELOG.md"), "## [1.5.0] - 2026-10-02\nx\n")
            self.assertEqual("v1.6.0", R.next_planned_version(reqs, d))


class ReleaseCommand(unittest.TestCase):  # tested-by: REQ-RELEASECMD-1018 @unit  # tested-by: REQ-PLANADVANCE-1020 @unit  # tested-by: REQ-RELEASEREADY-1176 @unit
    """`sync --release`: plan first, write only with --apply."""

    PLAN = {"v1.5.0": {"due": "2026-10-02", "label": "Export to CSV"},
            "v1.6.0": {"due": "2026-10-09"}}
    BARS = [{"title": "CSV writer", "start": "2026-09-28", "end": "2026-10-02",
             "milestone": "v1.5.0", "req": "REQ-CSV-001"},
            {"title": "Later thing", "start": "2026-10-05", "milestone": "v1.6.0"}]

    def test_a_dry_run_writes_nothing(self):  # verifies: REQ-RELEASECMD-1018#CASE-1
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", self.PLAN, self.BARS, changelog="# Changelog\n")
            before = (_text(d, "package.json"), _text(d, "CHANGELOG.md"),
                      _text(reqs, "_planning.json"))
            rc, out = _release(d, reqs)
            self.assertEqual(0, rc)
            self.assertIn("release v1.5.0", out)
            self.assertEqual(before, (_text(d, "package.json"), _text(d, "CHANGELOG.md"),
                                      _text(reqs, "_planning.json")))

    def test_apply_bumps_the_files_and_writes_the_entry_under_unreleased(self):  # verifies: REQ-RELEASECMD-1018#CASE-2
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", self.PLAN, self.BARS,
                                 changelog="# Changelog\n\n## [Unreleased]\n- collected fix\n")
            rc, _ = _release(d, reqs, apply_it=True)
            self.assertEqual(0, rc)
            self.assertIn('"version": "1.5.0"', _text(d, "package.json"))
            log = _text(d, "CHANGELOG.md")
            self.assertLess(log.index("## [Unreleased]"), log.index("## [1.5.0] - "))
            self.assertEqual("**Export to CSV.**\n\n- CSV writer (REQ-CSV-001)\n- collected fix",
                             R.history.entry_body(log, "v1.5.0"))

    def test_apply_with_nothing_planned_is_refused(self):  # verifies: REQ-RELEASECMD-1018#CASE-3
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0")
            rc, out = _release(d, reqs, apply_it=True)
            self.assertEqual(2, rc)
            self.assertIn("no planned milestone above v1.4.0", out)
            self.assertIn('"version": "1.4.0"', _text(d, "package.json"))

    def test_a_named_version_not_above_the_baseline_is_refused(self):  # verifies: REQ-RELEASECMD-1018#CASE-4
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", self.PLAN, self.BARS)
            rc, out = _release(d, reqs, version="v1.4.0", apply_it=True)
            self.assertEqual(2, rc)
            self.assertIn("v1.4.0 is not above v1.4.0", out)
            rc, out = _release(d, reqs, version="v1.5.0-rc1", apply_it=True)
            self.assertEqual(2, rc)
            self.assertIn("'v1.5.0-rc1' is not a version", out)
            self.assertNotIn("no planned milestone", out)

    def test_a_milestone_that_is_not_ready_asks_for_the_number(self):  # verifies: REQ-RELEASEREADY-1176#CASE-1  # verifies: REQ-RELEASEREADY-1176#CASE-2
        for due, todo, why in (
                ("2999-01-01", None, "due 2999-01-01"),
                ("2026-10-02", "## v2.0\n- [ ] One\n- [x] Two\n- [ ] Three\n",
                 "2 open item(s) in TODO.md")):
            with tempfile.TemporaryDirectory() as d:
                reqs = _release_repo(d, "1.4.0", {"v2.0.0": {"due": due}},
                                     changelog="# Changelog\n")
                if todo:
                    _write(os.path.join(d, "TODO.md"), todo)
                rc, out = _release(d, reqs, apply_it=True)
                self.assertEqual(2, rc, why)
                self.assertIn("v2.0.0 (" + why + ")", out)
                self.assertIn("sync --release v1.4.1", out)
                self.assertIn('"version": "1.4.0"', _text(d, "package.json"))
                self.assertEqual("# Changelog\n", _text(d, "CHANGELOG.md"))

    def test_a_due_date_holds_whichever_way_the_version_is_spelled(self):  # verifies: REQ-RELEASEREADY-1176#CASE-1
        # `next_planned_version` picks one spelling from a set, so the answer
        # changed with PYTHONHASHSEED: each spelling is asked for here.
        later = {"v2.0.0": {"due": "2999-01-01"}}
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", later, [
                {"title": "b", "start": "2026-09-21", "milestone": "v2.0"}])
            for name in ("v2.0", "v2.0.0", "2.0.0"):
                self.assertIn("due 2999-01-01", R.release._not_ready(
                    name, reqs, d, R.shipped_baseline(reqs, d)) or "", name)
            with mock.patch.object(R.release, "next_planned_version", return_value="v2.0"):
                rc, out = _release(d, reqs, apply_it=True)
            self.assertEqual(2, rc, out)
            self.assertIn('"version": "1.4.0"', _text(d, "package.json"))

    def test_a_named_version_or_a_ready_milestone_is_released(self):  # verifies: REQ-RELEASEREADY-1176#CASE-3
        for due, version, shipped in (("2999-01-01", "v1.4.1", "1.4.1"),
                                      ("2999-01-01", "v2.0.0", "2.0.0"),
                                      ("2026-10-02", True, "2.0.0")):
            with tempfile.TemporaryDirectory() as d:
                reqs = _release_repo(d, "1.4.0", {"v2.0.0": {"due": due}},
                                     changelog="# Changelog\n")
                rc, out = _release(d, reqs, version=version, apply_it=True)
                self.assertEqual(0, rc, out)
                self.assertIn('"version": "{}"'.format(shipped), _text(d, "package.json"))

    def test_a_milestone_due_today_is_ready(self):  # verifies: REQ-RELEASEREADY-1176#CASE-3
        today = R.release.datetime.date.today().isoformat()
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", {"v2.0.0": {"due": today}}, changelog="# C\n")
            self.assertEqual(0, _release(d, reqs, apply_it=True)[0])

    def test_a_gate_error_refuses_the_release(self):
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", self.PLAN, self.BARS, changelog="# Changelog\n")
            _write(os.path.join(d, "app.py"), tag("AREA-GONE-001") + "\ndef f(): pass\n")
            before = (_text(d, "CHANGELOG.md"), _text(reqs, "_planning.json"))
            rc, out = _release(d, reqs, apply_it=True)
            self.assertEqual(2, rc)
            self.assertIn("gate reports 1 error(s)", out)
            self.assertIn('"version": "1.4.0"', _text(d, "package.json"))
            self.assertEqual(before, (_text(d, "CHANGELOG.md"), _text(reqs, "_planning.json")))

    def test_a_second_apply_does_not_write_the_entry_twice(self):  # verifies: REQ-RELEASECMD-1018#CASE-5
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", self.PLAN, self.BARS, changelog="# Changelog\n")
            _release(d, reqs, version="v1.5.0", apply_it=True)
            with mock.patch.object(R.release, "shipped_baseline", return_value=None):
                _release(d, reqs, version="v1.5.0", apply_it=True)
            self.assertEqual(1, _text(d, "CHANGELOG.md").count("## [1.5.0]"))

    def test_no_version_file_and_no_tag_is_refused(self):  # verifies: REQ-RELEASECMD-1018#CASE-6
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, None, self.PLAN, self.BARS, changelog="# Changelog\n")
            before = (_text(d, "CHANGELOG.md"), _text(reqs, "_planning.json"))
            rc, out = _release(d, reqs, apply_it=True)
            self.assertEqual(2, rc)
            self.assertIn("no version file to bump and no tag to follow", out)
            self.assertEqual(before, (_text(d, "CHANGELOG.md"), _text(reqs, "_planning.json")))

    def test_tags_only_releases_with_a_note_to_tag_by_hand(self):  # verifies: REQ-RELEASECMD-1018#CASE-7
        tag = ((1, 4, 0), "v1.4.0")
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, None, self.PLAN, self.BARS, changelog="# Changelog\n")
            with mock.patch.object(R.release, "newest_tag", return_value=tag), \
                    mock.patch.object(R.versions, "newest_tag", return_value=tag):
                rc, out = _release(d, reqs, apply_it=True)
            self.assertEqual(0, rc, out)
            self.assertIn("note     no version file: nothing is bumped", out)
            self.assertIn("## [1.5.0] - ", _text(d, "CHANGELOG.md"))

    def test_a_linked_bar_is_worded_as_its_roadmap_item(self):  # verifies: REQ-RELEASECMD-1018#CASE-2
        bars = [dict(self.BARS[0], title="CSV", roadmap="CSV writer for every export"),
                {"title": "Docs", "start": "2026-09-28", "milestone": "v1.5.0"}]
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", self.PLAN, bars, changelog="# Changelog\n")
            _write(os.path.join(d, "ROADMAP.md"),
                   "# Roadmap\n\n## Now\n\n- [ ] CSV writer for every export | req: REQ-CSV-001\n")
            self.assertEqual(0, _release(d, reqs, apply_it=True)[0])
            self.assertEqual("**Export to CSV.**\n\n"
                             "- CSV writer for every export (REQ-CSV-001)\n- Docs",
                             R.history.entry_body(_text(d, "CHANGELOG.md"), "v1.5.0"))

    def test_a_changelog_that_is_not_utf8_refuses_and_writes_nothing(self):  # verifies: REQ-RELEASECMD-1018#CASE-3
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", self.PLAN, self.BARS)
            log = os.path.join(d, "CHANGELOG.md")
            with open(log, "wb") as f:
                f.write(b"# Changelog\n\nR\xe9sum\xe9\n")

            def snapshot():
                out = []
                for path in (log, os.path.join(d, "package.json"),
                             os.path.join(reqs, "_planning.json")):
                    with open(path, "rb") as f:
                        out.append(f.read())
                return out
            before = snapshot()
            self.assertEqual(0, _release(d, reqs, as_json=True)[0])
            rc, out = _release(d, reqs, apply_it=True)
            self.assertEqual(2, rc)
            self.assertIn("CHANGELOG.md is not UTF-8", out)
            self.assertEqual(before, snapshot())

    def test_a_bar_named_by_its_aliases_keeps_its_text(self):  # verifies: REQ-RELEASECMD-1018#CASE-2
        bars = [{"name": "CSV writer", "reqId": "REQ-CSV-001", "start": "2026-09-28",
                 "milestone": "v1.5.0"}]
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", self.PLAN, bars, changelog="# Changelog\n")
            self.assertEqual(0, _release(d, reqs, apply_it=True)[0])
            self.assertEqual("**Export to CSV.**\n\n- CSV writer (REQ-CSV-001)",
                             R.history.entry_body(_text(d, "CHANGELOG.md"), "v1.5.0"))

    def test_the_entry_goes_under_unreleased_or_above_the_newest_release(self):  # verifies: REQ-RELEASECMD-1018#CASE-2
        last = "## 1.4.0 (2026-09-01)\nx\n"
        for head, order in (("## Unreleased\n- fix\n\n", ["## Unreleased", "## v1.5.0", "- fix"]),
                            ("## How to read\ntext\n\n", ["text", "## v1.5.0", "## 1.4.0"])):
            with tempfile.TemporaryDirectory() as d:
                reqs = _release_repo(d, "1.4.0", self.PLAN, self.BARS, changelog=head + last)
                self.assertEqual(0, _release(d, reqs, apply_it=True)[0])
                at = [_text(d, "CHANGELOG.md").index(part) for part in order]
                self.assertEqual(sorted(at), at, head)

    def test_a_release_keeps_the_byte_order_mark_and_line_endings(self):  # verifies: REQ-RELEASECMD-1018#CASE-2
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0")
            plan = json.dumps({"milestones": self.PLAN, "bars": self.BARS}, indent=2) + "\n"
            for path, text in ((os.path.join(d, "CHANGELOG.md"),
                                "\ufeff## v1.4.0 - 2026-09-01\r\nx\r\n"),
                               (os.path.join(reqs, "_planning.json"), plan.replace("\n", "\r\n"))):
                with open(path, "w", encoding="utf-8", newline="") as f:
                    f.write(text)
            self.assertEqual(0, _release(d, reqs, apply_it=True)[0])
            with open(os.path.join(d, "CHANGELOG.md"), encoding="utf-8", newline="") as f:
                log = f.read()
            with open(os.path.join(reqs, "_planning.json"), "rb") as f:
                raw = f.read()
        self.assertTrue(log.startswith("\ufeff## v1.5.0 - "), log[:20])
        self.assertEqual(1, log.count("\ufeff"))
        self.assertNotIn(b"v1.5.0", raw)
        self.assertEqual(raw.count(b"\n"), raw.count(b"\r\n"))

    def test_a_note_is_the_label_and_a_wrong_type_never_crashes(self):  # verifies: REQ-RELEASECMD-1018#CASE-2
        for entry, bar, want in (
                ({"note": "Export"}, {"title": "CSV"}, "**Export.**\n\n- CSV"),
                ({"due": "2026-10-02", "label": 5}, {"title": 7, "roadmap": 8},
                 "**Release v1.5.0.**\n\n- 7")):
            bars = [dict(bar, start="2026-09-28", milestone="v1.5.0")]
            with tempfile.TemporaryDirectory() as d:
                reqs = _release_repo(d, "1.4.0", {"v1.5.0": entry}, bars, "# Changelog\n")
                self.assertEqual(0, _release(d, reqs, apply_it=True)[0])
                self.assertEqual(want, R.history.entry_body(_text(d, "CHANGELOG.md"), "v1.5.0"))

    def test_the_plan_drops_the_released_version_and_keeps_the_rest(self):  # verifies: REQ-PLANADVANCE-1020#CASE-1
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", self.PLAN, self.BARS, changelog="# Changelog\n")
            _release(d, reqs, apply_it=True)
            plan = json.loads(_text(reqs, "_planning.json"))
            self.assertEqual(["v1.6.0"], list(plan["milestones"]))
            self.assertEqual(["Later thing"], [b["title"] for b in plan["bars"]])
            self.assertEqual(["Feature"], plan["lanes"])

    def test_after_a_release_the_plan_is_current_and_names_the_next(self):  # verifies: REQ-PLANADVANCE-1020#CASE-2
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", self.PLAN, self.BARS, changelog="# Changelog\n")
            _release(d, reqs, apply_it=True)
            self.assertIsNone(R.stale_plan_milestones(reqs, d))
            self.assertEqual([], R.version_alignment_lines(reqs, d))
            self.assertEqual("v1.6.0", R.next_planned_version(reqs, d))

    def test_a_dry_run_leaves_the_plan_as_it_was(self):  # verifies: REQ-PLANADVANCE-1020#CASE-3
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", self.PLAN, self.BARS, changelog="# Changelog\n")
            before = _text(reqs, "_planning.json")
            self.assertEqual(0, _release(d, reqs)[0])
            self.assertEqual(before, _text(reqs, "_planning.json"))


class ReleaseWorkflow(unittest.TestCase):  # tested-by: REQ-RELEASEWORKFLOW-1019 @unit
    """`init` gives a GitHub repo the workflow that tags the declared version once."""

    WORKFLOW = os.path.join(".github", "workflows", "reqmap-release.yml")

    def test_init_seeds_the_workflow_on_a_github_repo(self):  # verifies: REQ-RELEASEWORKFLOW-1019#CASE-1
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, ".github"))
            with mock.patch.object(R.release, "release_workflow",
                                   return_value="name: release\nsync --release --json\n"):
                with redirect_stdout(io.StringIO()):
                    R.cmd_init(os.path.join(d, "requirements"), d)
            self.assertEqual("name: release\nsync --release --json\n", _text(d, self.WORKFLOW))

    def test_a_github_remote_is_enough_and_a_missing_engine_is_said(self):  # verifies: REQ-RELEASEWORKFLOW-1019#CASE-1  # verifies: REQ-RELEASEWORKFLOW-1019#CASE-4
        for url, made in (("https://github.com/o/r.git", True), ("https://example.org/r.git", False)):
            with tempfile.TemporaryDirectory() as d:
                for args in (["init", "-q"], ["remote", "add", "origin", url]):
                    subprocess.run(["git", "-C", d] + args, check=True, capture_output=True)
                reqs = os.path.join(d, "requirements")
                created, notes = R.seed_release_files(d, reqs)
                self.assertNotIn(".github/workflows/reqmap-release.yml", created)
                self.assertEqual(made, "the engine is not inside" in " ".join(notes), url)
                with mock.patch.object(R.release, "release_workflow", return_value="name: r\n"):
                    R.seed_release_files(d, reqs)
                self.assertEqual(made, os.path.exists(os.path.join(d, self.WORKFLOW)), url)

    def test_a_subdirectory_of_a_repository_gets_no_workflow(self):  # verifies: REQ-RELEASEWORKFLOW-1019#CASE-3
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            sub = os.path.join(d, "packages", "a")
            os.makedirs(os.path.join(sub, ".github"))
            with mock.patch.object(R.release, "release_workflow", return_value="name: release\n"):
                created, notes = R.seed_release_files(sub, os.path.join(sub, "requirements"))
            self.assertNotIn(".github/workflows/reqmap-release.yml", created)
            self.assertFalse(os.path.exists(os.path.join(sub, self.WORKFLOW)))
            self.assertIn("not the git root", " ".join(notes))

    def test_an_existing_workflow_is_never_overwritten(self):  # verifies: REQ-RELEASEWORKFLOW-1019#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, self.WORKFLOW), "mine\n")
            created, _ = R.seed_release_files(d, os.path.join(d, "requirements"))
            self.assertNotIn(".github/workflows/reqmap-release.yml", created)
            self.assertEqual("mine\n", _text(d, self.WORKFLOW))

    def test_a_repo_off_github_gets_no_workflow(self):  # verifies: REQ-RELEASEWORKFLOW-1019#CASE-3
        with tempfile.TemporaryDirectory() as d:
            with redirect_stdout(io.StringIO()):
                R.cmd_init(os.path.join(d, "requirements"), d)
            self.assertFalse(os.path.exists(os.path.join(d, ".github")))

    def test_the_workflow_runs_the_vendored_engine_and_releases_once(self):  # verifies: REQ-RELEASEWORKFLOW-1019#CASE-4
        scripts = os.path.dirname(os.path.dirname(os.path.abspath(R.release.__file__)))
        root = os.path.dirname(scripts)
        text = R.release_workflow(root, os.path.join(root, "requirements"))
        self.assertIn("python {}/reqmap.py sync --release --json --reqs requirements --code ."
                      .format(os.path.basename(scripts)), text)
        self.assertIn('[ "$exists" = "true" ]', text)
        self.assertIn("gh release create", text)
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(R.release_workflow(d, os.path.join(d, "requirements")))
            # an engine on another Windows drive: relpath raises instead of answering ".."
            with mock.patch.object(R.release.os.path, "relpath",
                                   side_effect=ValueError("path is on mount 'D:'")):
                self.assertIsNone(R.release_workflow(d, os.path.join(d, "requirements")))

    def test_the_workflow_runs_only_when_a_release_can_happen(self):  # verifies: REQ-RELEASEWORKFLOW-1019#CASE-7
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "VERSION"), "1.2.0\n")
            with mock.patch.object(R.release, "__file__",
                                   os.path.join(d, "scripts", "reqmap_engine", "release.py")):
                text = R.release_workflow(d, os.path.join(d, "requirements"))
        self.assertIn('    paths: ["VERSION", "CHANGELOG.md"]\n', text)
        self.assertIn("  workflow_dispatch:\n", text)
        # a `\` the template's own string literal swallowed joined two commands on one line
        self.assertIn("--code . \\\n            > release.json", text)
        self.assertIn('"$GITHUB_SHA" \\\n            --title', text)
        # no entry, no release: the notes are never the bare version name
        self.assertIn('write(d["notes"] or "")', text)
        self.assertLess(text.index('[ ! -s notes.md ]'), text.index("gh release create"))

    def test_json_reports_the_declared_version_its_tag_and_notes(self):  # verifies: REQ-RELEASEWORKFLOW-1019#CASE-5
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.5.0",
                                 changelog="## [1.6.0] - 2026-10-09\n**Not yet.**\n\n"
                                           "## [1.5.0] - 2026-10-02\n**Export to CSV.**\n")
            _, out = _release(d, reqs, as_json=True)
            got = json.loads(out)
            self.assertEqual(("v1.5.0", False, "**Export to CSV.**"),
                             (got["declared"], got["tag_exists"], got["notes"]))

    def test_a_two_part_version_finds_its_entry(self):  # verifies: REQ-RELEASEWORKFLOW-1019#CASE-5
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, None, changelog="## 1.5 - 2026-10-02\n**Export.**\n")
            _write(os.path.join(d, "VERSION"), "1.5\n")
            got = json.loads(_release(d, reqs, as_json=True)[1])
            self.assertEqual(("v1.5.0", "**Export.**"), (got["declared"], got["notes"]))

    def test_a_missing_workflow_is_named_and_never_written(self):  # verifies: REQ-RELEASEWORKFLOW-1019#CASE-6
        plan = {"v1.5.0": {"due": "2026-10-02"}}
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", plan, changelog="# Changelog\n")
            os.makedirs(os.path.join(d, ".github"))
            rc, out = _release(d, reqs, apply_it=True)
            self.assertEqual(0, rc, out)
            self.assertIn("note     no .github/workflows/reqmap-release.yml", out)
            self.assertFalse(os.path.exists(os.path.join(d, self.WORKFLOW)))
            _write(os.path.join(d, self.WORKFLOW), "mine\n")
            _, again = _release(d, reqs, version="v1.6.0")
            self.assertNotIn("reqmap-release.yml", again)


class ReleaseEndToEnd(unittest.TestCase):  # tested-by: ARCH-RELEASE-072 @integration
    """init, plan, release, through the command line."""

    def _run(self, d, *args):
        engine = os.path.join(os.path.dirname(os.path.abspath(R.__file__)), "reqmap.py")
        return subprocess.run([sys.executable, "-X", "utf8", engine] + list(args)
                              + ["--reqs", "requirements", "--code", "."],
                              cwd=d, capture_output=True, text=True, encoding="utf-8")

    def test_init_then_release_through_the_cli(self):  # verifies: ARCH-RELEASE-072#CASE-1
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "package.json"), '{"name": "x", "version": "0.1.0"}\n')
            self.assertEqual(0, self._run(d, "init", "--no-site").returncode)
            plan = os.path.join(d, "requirements", "_planning.json")
            data = json.loads(_text(plan))
            data["milestones"] = {"v0.2.0": {"due": "2026-10-02", "label": "First feature"}}
            _write(plan, json.dumps(data))
            done = self._run(d, "sync", "--release", "--apply")
            self.assertEqual(0, done.returncode, done.stdout + done.stderr)
            self.assertIn('"version": "0.2.0"', _text(d, "package.json"))
            self.assertIn("## [0.2.0] - ", _text(d, "CHANGELOG.md"))

    def test_nothing_planned_is_refused_through_the_cli(self):  # verifies: ARCH-RELEASE-072#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "package.json"), '{"name": "x", "version": "0.1.0"}\n')
            self.assertEqual(0, self._run(d, "init", "--no-site").returncode)
            done = self._run(d, "sync", "--release", "--apply")
            self.assertEqual(2, done.returncode, done.stdout + done.stderr)
            self.assertIn('"version": "0.1.0"', _text(d, "package.json"))

    def test_a_hand_bump_is_reported_by_the_audit_and_fails_nothing(self):  # verifies: ARCH-RELEASE-072#CASE-3
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "package.json"), '{"name": "x", "version": "0.1.0"}\n')
            self.assertEqual(0, self._run(d, "init", "--no-site").returncode)
            _write(os.path.join(d, "package.json"), '{"name": "x", "version": "0.3.0"}\n')
            _write(os.path.join(d, "CHANGELOG.md"), "# Changelog\n\n## [0.1.0] - 2026-09-01\n**First.**\n")
            audit = self._run(d, "gate", "--audit")
            self.assertEqual(0, audit.returncode, audit.stdout + audit.stderr)
            self.assertIn("while the version files declare v0.3.0", audit.stdout)
            sync = self._run(d, "sync")
            self.assertEqual(0, sync.returncode, sync.stdout + sync.stderr)
            self.assertIn("while the version files declare v0.3.0", sync.stdout)
            health = json.loads(self._run(d, "gate", "--risk", "--json").stdout)
            self.assertIn("v0.3.0", " ".join(health["version_alignment"]))


class PlanDates(unittest.TestCase):  # tested-by: REQ-PLANDATES-1022 @unit
    """`sync` suggests a bar's date when the work it names finished, or ran over."""

    REQS = {"REQ-DONE-001": {"meta": {"status": "confirmed"}},
            "REQ-OPEN-002": {"meta": {"status": "draft"}}}
    MEMBERS = {"REQ-DONE-001": [("implements", "src/done.py", 1),
                                ("tested-by", "tests/test_done.py", 1)],
               "REQ-OPEN-002": [("implements", "src/open.py", 1)]}

    def _suggest(self, bars, touched="2026-09-12", today="2026-09-16"):
        with mock.patch.object(R.plandrift, "_last_touched", return_value=touched):
            return R.bar_date_suggestions(bars, self.REQS, self.MEMBERS, ".", today)

    def test_work_done_early_suggests_the_real_end(self):  # verifies: REQ-PLANDATES-1022#CASE-1
        got = self._suggest([{"title": "A", "req": "REQ-DONE-001",
                              "start": "2026-09-07", "end": "2026-10-02"}])
        self.assertEqual([("done", "2026-10-02", "2026-09-12")],
                         [(s["kind"], s["planned"], s["actual"]) for s in got])
        self.assertIn("set its `end` to 2026-09-12", R.bar_date_lines(got)[0])

    def test_the_first_day_counts_and_the_last_is_not_late(self):  # verifies: REQ-PLANDATES-1022#CASE-3  # verifies: REQ-PLANDATES-1022#CASE-4
        same = {"title": "A", "req": "REQ-DONE-001", "start": "2026-09-12", "end": "2026-10-02"}
        self.assertEqual(["2026-09-12"], [s["actual"] for s in self._suggest([same])])
        self.assertEqual([], self._suggest([{"title": "B", "req": "REQ-OPEN-002",
                                             "start": "2026-09-01", "end": "2026-09-16"}]))

    def test_only_implementing_code_dates_an_implemented_requirement(self):  # verifies: REQ-PLANDATES-1022#CASE-1
        reqs = {"REQ-DONE-001": {"meta": {"status": "implemented"}}}
        bar = {"title": "A", "req": "REQ-DONE-001", "start": "2026-09-07", "end": "2026-10-02"}
        with mock.patch.object(R.plandrift, "_last_touched", side_effect=lambda _root, path: (
                "2026-09-20" if path.startswith("tests/") else "2026-09-12")):
            got = R.bar_date_suggestions([bar], reqs, self.MEMBERS, ".", "2026-09-25")
        self.assertEqual(["2026-09-12"], [s["actual"] for s in got])

    def test_work_that_matches_its_plan_is_silent(self):  # verifies: REQ-PLANDATES-1022#CASE-2
        self.assertEqual([], self._suggest([{"title": "A", "req": "REQ-DONE-001",
                                             "start": "2026-09-07", "end": "2026-09-12"}]))

    def test_code_older_than_the_bar_is_not_its_finish(self):  # verifies: REQ-PLANDATES-1022#CASE-3
        self.assertEqual([], self._suggest([{"title": "A", "req": "REQ-DONE-001",
                                             "start": "2026-09-14", "end": "2026-10-02"}]))

    def test_an_open_requirement_past_its_end_is_overdue(self):  # verifies: REQ-PLANDATES-1022#CASE-4
        got = self._suggest([{"title": "B", "req": "REQ-OPEN-002",
                              "start": "2026-09-01", "end": "2026-09-10"},
                             {"title": "C", "req": "REQ-OPEN-002",
                              "start": "2026-09-14", "end": "2026-09-30"},
                             {"title": "D", "start": "2026-09-01", "end": "2026-09-02"}])
        self.assertEqual([("B", "overdue")], [(s["title"], s["kind"]) for s in got])
        self.assertIn("move its `end`", R.bar_date_lines(got)[0])

    def test_a_bar_other_sources_call_done_is_not_overdue(self):  # verifies: REQ-PLANDATES-1022#CASE-5
        late = {"req": "REQ-OPEN-002", "start": "2026-09-01", "end": "2026-09-10"}
        ticked = [{"name": "B", "horizon": "now", "req": "REQ-OPEN-002", "done": True}]
        with mock.patch.object(R.plandrift, "_last_touched", return_value="2026-09-12"):
            by_progress = R.bar_date_suggestions(
                [dict(late, title="B", progress=100)], self.REQS, self.MEMBERS, ".", "2026-09-16")
            by_item = R.bar_date_suggestions(
                [dict(late, title="B")], self.REQS, self.MEMBERS, ".", "2026-09-16", ticked)
        self.assertEqual(([], []), (by_progress, by_item))

    def test_status_before_the_bar_is_read_from_git_history(self):  # verifies: REQ-PLANDATES-1022#CASE-7
        def commit(d, status, when):
            _write(os.path.join(d, "requirements", "REQ-MON-003.md"),
                   _spec("REQ-MON-003", ["It stays green."], status=status))
            env = dict(os.environ, GIT_AUTHOR_DATE=when + "T12:00:00",
                       GIT_COMMITTER_DATE=when + "T12:00:00")
            for args in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t",
                                         "commit", "-q", "-m", status]):
                subprocess.run(["git", "-C", d] + args, check=True, env=env,
                               capture_output=True)
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True, capture_output=True)
            commit(d, "draft", "2026-09-01")
            commit(d, "confirmed", "2026-09-10")
            req = {"meta": {"status": "confirmed"},
                   "path": os.path.join(d, "requirements", "REQ-MON-003.md")}
            done = R.plandrift.done_before
            self.assertFalse(done("REQ-MON-003", req, "2026-09-05", d))
            self.assertTrue(done("REQ-MON-003", req, "2026-09-15", d))
            self.assertFalse(done("REQ-MON-003", {"meta": {}}, "2026-09-15", d))

    def test_a_bar_on_a_requirement_done_before_it_started_is_never_read_as_finished(self):  # verifies: REQ-PLANDATES-1022#CASE-7
        waiting = {"title": "Stays green", "req": "REQ-DONE-001",
                   "start": "2026-09-07", "end": "2026-09-14"}
        with mock.patch.object(R.plandrift, "done_before", return_value=True):
            early = self._suggest([dict(waiting, end="2026-10-02")])
            late = self._suggest([waiting])
            ticked = self._suggest([dict(waiting, progress=100)])
        self.assertEqual([], early)                     # a later commit is not its finish
        self.assertEqual([("Stays green", "overdue")],
                         [(s["title"], s["kind"]) for s in late])
        self.assertEqual([], ticked)                    # progress still says done

    def test_a_shared_requirement_lends_its_items_to_no_bar(self):  # verifies: REQ-PLANDATES-1022#CASE-6
        items = [{"name": "Other work", "horizon": "now", "req": "REQ-OPEN-002", "done": True},
                 {"name": "Still open", "horizon": "now", "req": "REQ-OPEN-002", "done": False}]
        bars = [{"title": "B", "req": "REQ-OPEN-002", "start": "2026-09-01", "end": "2026-09-10"},
                {"title": "C", "req": "REQ-OPEN-002", "start": "2026-09-01", "end": "2026-09-10"}]
        self.assertEqual([], R.plandrift.bar_items(bars[0], items, bars))
        self.assertFalse(R.plandrift.bar_done(bars[0], self.REQS, items, bars))
        solo = [bars[0]]
        self.assertEqual(2, len(R.plandrift.bar_items(bars[0], items, solo)))
        self.assertFalse(R.plandrift.bar_done(bars[0], self.REQS, items, solo))

    def test_an_open_item_keeps_a_confirmed_bar_open(self):  # verifies: REQ-PLANDATES-1022#CASE-5
        bar = {"title": "v1.2 bugs", "req": "REQ-DONE-001",
               "start": "2026-09-07", "end": "2026-09-14"}
        open_item = [{"name": "v1.2 bugs", "horizon": "now", "done": False}]
        done = R.plandrift.bar_done
        self.assertTrue(done(bar, self.REQS, [], [bar]))            # no list: status decides
        self.assertFalse(done(bar, self.REQS, open_item, [bar]))
        self.assertTrue(done(bar, self.REQS, [dict(open_item[0], done=True)], [bar]))
        with mock.patch.object(R.plandrift, "_last_touched", return_value="2026-09-12"):
            got = R.bar_date_suggestions([bar], self.REQS, self.MEMBERS, ".",
                                         "2026-09-16", open_item)
        self.assertEqual([("v1.2 bugs", "overdue")], [(s["title"], s["kind"]) for s in got])

    def test_a_roadmap_key_links_the_bar_whatever_its_title(self):  # verifies: REQ-PLANDATES-1022#CASE-6
        items = [{"name": "v1.2 bugs", "horizon": "now", "done": False},
                 {"name": "v1.2 bugs (70)", "horizon": "now", "done": False}]
        linked = {"title": "v1.2 bugs (70)", "roadmap": "v1.2 bugs"}
        self.assertEqual(["v1.2 bugs"], [it["name"] for it in
                                        R.plandrift.bar_items(linked, items, [linked])])
        plain = {"title": "v1.2 bugs (70)"}
        self.assertEqual(["v1.2 bugs (70)"], [it["name"] for it in
                                             R.plandrift.bar_items(plain, items, [plain])])


class RoadmapAndBars(unittest.TestCase):  # tested-by: REQ-RELEASEROADMAP-1023 @unit  # tested-by: REQ-UNPLANNED-1024 @unit
    """ROADMAP items against the bars that schedule them."""

    ITEMS = [
        {"name": "CSV writer", "horizon": "now", "req": "REQ-CSV-001", "done": False},
        {"name": "Parser speed", "horizon": "next", "req": "REQ-PARSE-002", "done": False},
        {"name": "Viewer A", "horizon": "next", "req": "REQ-VIEW-003", "done": False},
        {"name": "Viewer B", "horizon": "next", "req": "REQ-VIEW-003", "done": False},
        {"name": "Shipped", "horizon": "now", "req": "REQ-OLD-004", "done": True},
        {"name": "Someday", "horizon": "later", "req": None, "done": False},
    ]

    def test_a_release_suggests_ticking_the_items_its_bars_carry_out(self):  # verifies: REQ-RELEASEROADMAP-1023#CASE-1
        bars = [{"title": "csv writer", "req": "REQ-OTHER"},
                {"title": "Speed-up", "req": "REQ-PARSE-002"},
                {"title": "Viewer work", "req": "REQ-VIEW-003"}]
        self.assertEqual(["CSV writer", "Parser speed"],
                         [it["name"] for it in R.items_for_bars(self.ITEMS, bars)])

    def test_a_done_item_is_never_suggested(self):  # verifies: REQ-RELEASEROADMAP-1023#CASE-3
        self.assertEqual([], R.items_for_bars(self.ITEMS, [{"title": "Shipped", "req": "REQ-OLD-004"}]))

    def test_a_bar_s_roadmap_key_names_its_item(self):  # verifies: REQ-RELEASEROADMAP-1023#CASE-4  # verifies: REQ-UNPLANNED-1024#CASE-4
        bars = [{"title": "CSV (3)", "roadmap": "CSV writer"}]
        self.assertEqual(["CSV writer"], [it["name"] for it in R.items_for_bars(self.ITEMS, bars)])
        self.assertNotIn("CSV writer", [it["name"] for it in R.unplanned_items(self.ITEMS, bars)])

    def test_the_release_plan_names_the_items_and_writes_none(self):  # verifies: REQ-RELEASEROADMAP-1023#CASE-2
        with tempfile.TemporaryDirectory() as d:
            reqs = _release_repo(d, "1.4.0", {"v1.5.0": {"due": "2026-10-02"}},
                                 [{"title": "CSV writer", "start": "2026-09-28",
                                   "milestone": "v1.5.0"}], changelog="# Changelog\n")
            roadmap = "# Roadmap\n\n## Now\n\n- [ ] CSV writer | req: REQ-CSV-001\n"
            _write(os.path.join(d, "ROADMAP.md"), roadmap)
            rc, out = _release(d, reqs, apply_it=True)
            self.assertEqual(0, rc)
            self.assertIn("tick     ROADMAP.md (by hand, if it is done): CSV writer", out)
            self.assertEqual(roadmap, _text(d, "ROADMAP.md"))

    def test_now_and_next_items_without_a_bar_are_counted(self):  # verifies: REQ-UNPLANNED-1024#CASE-1
        bars = [{"title": "CSV writer"}, {"title": "x", "req": "REQ-VIEW-003"}]
        self.assertEqual(["Parser speed"],
                         [it["name"] for it in R.unplanned_items(self.ITEMS, bars)])
        self.assertIn("1 Now/Next ROADMAP item(s) have no bar", R.unplanned_line(self.ITEMS, bars))

    def test_everything_scheduled_is_silent(self):  # verifies: REQ-UNPLANNED-1024#CASE-2
        bars = [{"title": "CSV writer"}, {"title": "y", "req": "REQ-PARSE-002"},
                {"title": "x", "req": "REQ-VIEW-003"}]
        self.assertIsNone(R.unplanned_line(self.ITEMS, bars))
        self.assertIsNone(R.unplanned_line(None, bars))

    def test_done_and_later_items_are_never_counted(self):  # verifies: REQ-UNPLANNED-1024#CASE-3
        self.assertEqual(["CSV writer", "Parser speed", "Viewer A", "Viewer B"],
                         [it["name"] for it in R.unplanned_items(self.ITEMS, [])])


class Site(unittest.TestCase):  # tested-by: ARCH-SITE-026
    """The project site: `sync` refreshes the engine-owned regions of
    docs/architecture.html and `init` scaffolds it."""
    # tested-by: REQ-SITE-924

    def _seed(self, d):
        reqs = os.path.join(d, "requirements")
        _write(os.path.join(reqs, "AREA-X-001.md"),
               "---\nid: AREA-X-001\nstatus: confirmed\nlayer: feature\n"
               "---\n# X\n> why\n")
        return reqs

    def _ws(self, d, reqs):
        return R.Workspace(R.load_requirements(reqs), R.scan_members(d, reqs))

    def _site(self, d, reqs, page, regions):
        with redirect_stdout(io.StringIO()):
            return R.cmd_site(self._ws(d, reqs), d, page, regions)

    def test_remote_url_normalises_scp_ssh_and_https(self):
        want = "https://github.com/o/r"
        self.assertEqual(want, R._normalise_remote("git@github.com:o/r.git"))
        self.assertEqual(want,
                         R._normalise_remote("https://github.com/o/r.git"))
        self.assertEqual(want,
                         R._normalise_remote("ssh://git@github.com:2222/o/r"))
        self.assertEqual(want, R._normalise_remote("https://u:p@ss@github.com/o/r"))
        for no_page in ("", "file:///srv/git/r.git", "/srv/git/r.git"):
            self.assertIsNone(R._normalise_remote(no_page), no_page)

    def test_remote_override(self):
        with mock.patch.dict(os.environ, {"REQMAP_REPO": "o/r"}):
            self.assertEqual("https://github.com/o/r",
                             R._git_remote_web_url("."))
        with mock.patch.dict(os.environ, {"REQMAP_REPO": ""}):
            self.assertIsNone(R._git_remote_web_url("."))

    def test_inject_region_refreshes_and_preserves_prose(self):
        html = ("<body>\n<h1>AUTHORED</h1>\n"
                "<!--##REQMAP:NAV##-->old<!--##/REQMAP:NAV##-->\n</body>")
        out = R._inject_region(html, "nav", "NEW")
        self.assertIn("<!--##REQMAP:NAV##-->\nNEW\n<!--##/REQMAP:NAV##-->",
                      out)
        self.assertIn("<h1>AUTHORED</h1>", out)
        self.assertNotIn("old", out)

    def test_inject_region_absent_goes_after_body_with_attributes(self):
        out = R._inject_region('<body class="x">\n<h1>hi</h1>\n</body>',
                               "nav", "NEW")
        self.assertLess(out.index("<body"), out.index("REQMAP:NAV"))
        self.assertLess(out.index("REQMAP:NAV"), out.index("</body>"))

    def test_inject_region_close_before_open_no_duplicate(self):
        html = ("<body>\n<!--##/REQMAP:NAV##-->stray\n"
                "<!--##REQMAP:NAV##-->old<!--##/REQMAP:NAV##-->\n</body>")
        out = R._inject_region(html, "nav", "NEW")
        self.assertEqual(1, out.count("<!--##REQMAP:NAV##-->"))
        self.assertNotIn("old", out)

    def test_an_unclosed_marker_takes_no_authored_text(self):  # verifies: REQ-SITE-924#CASE-1
        """The second run replaced everything from the unclosed marker to the new region."""
        page = ("<head><!--##REQMAP:NAV##--><title>Mine</title></head>\n"
                "<body>\n<h1>AUTHORED</h1>\n</body>")
        first = R._inject_region(page, "nav", "NEW")
        self.assertEqual(R._inject_region(first, "nav", "NEW"), first)
        self.assertIn("<title>Mine</title></head>\n<body>", first)
        self.assertEqual(R._extract_region(first, "nav"), "NEW")

    def test_extract_region_roundtrip(self):
        html = R._inject_region("<body></body>", "stats", "DATA")
        self.assertEqual("DATA", R._extract_region(html, "stats"))
        self.assertIsNone(R._extract_region("<body></body>", "stats"))

    def test_render_nav_omits_absent_targets(self):
        # verifies: REQ-SITE-924#CASE-3
        nav = R._render_region("nav", {"repo_url": None, "map_ok": False})
        self.assertNotIn("<a", nav)
        self.assertIn('class="nav-links"', nav)
        nav = R._render_region("nav", {"repo_url": "https://github.com/o/r",
                                       "map_ok": True})
        self.assertIn('href="https://github.com/o/r"', nav)
        self.assertIn('href="map.html"', nav)

    def test_render_nav_escapes_repo_url(self):
        nav = R._render_region("nav", {"repo_url": "https://x/<script>",
                                       "map_ok": False})
        self.assertNotIn("<script>", nav)
        self.assertIn("&lt;script&gt;", nav)

    def test_render_stats_counts_from_graph(self):
        data = {"nodes": [{"id": "A-1", "layer": "bus",
                           "status": "confirmed"},
                          {"id": "B-2", "layer": "feature",
                           "status": "confirmed"},
                          {"id": "C-3", "layer": "feature",
                           "status": "draft"}],
                "edges": [["B-2", "A-1"]]}
        ctx = R._site_context_from_data(data, repo_url=None, map_ok=False)
        stats = R._render_region("stats", ctx)
        self.assertTrue(stats.startswith('<div class="stat">'))
        self.assertIn("<b>3</b><span>requirements", stats)
        self.assertIn("<b>2</b><span>confirmed", stats)
        self.assertIn(R.MAP_ENGINE_VERSION, stats)

    def test_attach_is_idempotent(self):  # verifies: REQ-SITE-924#CASE-1  # verifies: ARCH-SITE-026#CASE-1
        with tempfile.TemporaryDirectory() as d:
            reqs = self._seed(d)
            page = os.path.join(d, "page.html")
            _write(page, "<body>\n<h1>Mine</h1>\n</body>")
            self._site(d, reqs, page, ["nav", "stats"])
            first = _text(page)
            self._site(d, reqs, page, ["nav", "stats"])
            second = _text(page)
            self.assertEqual(first, second)
            self.assertIn("<h1>Mine</h1>", second)

    def test_no_remote_degrades(self):  # verifies: ARCH-SITE-026#CASE-2
        with tempfile.TemporaryDirectory() as d:
            reqs = self._seed(d)
            page = os.path.join(d, "page.html")
            _write(page, "<body></body>")
            with mock.patch.object(R.site, "_git_remote_web_url",
                                   return_value=None):
                rc = self._site(d, reqs, page, ["nav"])
            self.assertEqual(0, rc)
            self.assertNotIn("GitHub", _text(page))

    def test_scaffold_writes_full_page(self):  # verifies: REQ-SITE-924#CASE-2  # verifies: ARCH-SITE-026#CASE-3
        with tempfile.TemporaryDirectory() as d:
            reqs = self._seed(d)
            target = os.path.join(d, "docs", "architecture.html")
            self._site(d, reqs, target, ["nav", "stats"])
            html = _text(target)
            self.assertIn("<!--##REQMAP:NAV##-->", html)
            self.assertIn("<!--##REQMAP:STATS##-->", html)
            self.assertIn("<!-- author me -->", html)
            self.assertNotIn("%%REPO", html)

    def test_scaffold_escapes_repo_name(self):
        with tempfile.TemporaryDirectory() as d:
            reqs = self._seed(d)
            target = os.path.join(d, "docs", "architecture.html")
            with mock.patch.object(R.site, "_repo_name",
                                   return_value='x"><script>bad</script>'), \
                 mock.patch.object(R.site, "_git_remote_web_url",
                                   return_value=None):
                self._site(d, reqs, target, ["nav"])
            html = _text(target)
            self.assertNotIn("<script>bad</script>", html)
            self.assertIn("&lt;script&gt;", html)

    def test_pages_bootstrap_never_clobbers_index(self):
        # verifies: REQ-SITE-924#CASE-4
        with tempfile.TemporaryDirectory() as d:
            docs = os.path.join(d, "docs")
            index = os.path.join(docs, "index.html")
            _write(index, "<h1>landing</h1>")
            R._site_pages_bootstrap(docs)
            self.assertEqual("<h1>landing</h1>",
                             _text(index))
            self.assertTrue(os.path.isfile(os.path.join(docs, ".nojekyll")))
            fresh = os.path.join(d, "fresh")
            R._site_pages_bootstrap(fresh)
            self.assertIn("./architecture.html",
                          _text(os.path.join(fresh, "index.html")))
            self.assertTrue(os.path.isfile(os.path.join(fresh, ".nojekyll")))

    def test_init_scaffolds_site_when_absent(self):  # verifies: ARCH-SITE-026#CASE-5
        # verifies: REQ-SITE-924#CASE-5
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "docs"))
            _write(os.path.join(d, "a.py"), "x = 1\n")
            with redirect_stdout(io.StringIO()):
                R.cmd_init(os.path.join(d, "requirements"), d, no_site=False)
            page = os.path.join(d, "docs", "architecture.html")
            self.assertIn("<!--##REQMAP:NAV##-->",
                          _text(page))
            self.assertTrue(os.path.isfile(
                os.path.join(d, "docs", "index.html")))

    def test_init_no_site_flag_skips(self):  # verifies: REQ-SITE-924#CASE-5
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "docs"))
            _write(os.path.join(d, "a.py"), "x = 1\n")
            with redirect_stdout(io.StringIO()):
                R.cmd_init(os.path.join(d, "requirements"), d, no_site=True)
            self.assertFalse(os.path.exists(
                os.path.join(d, "docs", "architecture.html")))

    def test_a_failed_site_step_prints_one_note(self):  # tested-by: REQ-SITE-924
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "docs"))
            _write(os.path.join(d, "a.py"), "x = 1\n")
            out = io.StringIO()
            with mock.patch.object(R.init, "cmd_site", side_effect=OSError("disk full")), \
                 redirect_stdout(out):
                rc = R.cmd_init(os.path.join(d, "requirements"), d)
            self.assertEqual(rc, 0)
            self.assertEqual(out.getvalue().count("note: site step skipped (disk full)."), 1)
            self.assertTrue(os.path.isfile(os.path.join(d, "requirements", "_map.json")))

    def test_site_stale_fires_only_after_tampering(self):  # verifies: ARCH-SITE-026#CASE-4
        # verifies: REQ-SITE-924#CASE-6
        with tempfile.TemporaryDirectory() as d:
            reqs = self._seed(d)
            page = os.path.join(d, "docs", "architecture.html")
            self._site(d, reqs, page, ["stats"])
            ws = self._ws(d, reqs)
            data = R._build_map_data(ws.reqs, ws.members)
            self.assertIsNone(R.site_stale(data, d))
            with mock.patch.object(R.site, "MAP_ENGINE_VERSION", "2999-01-01"):
                self.assertIsNone(R.site_stale(data, d))    # an engine bump is no change
            cur = _text(page)
            _write(page, cur.replace(R._extract_region(cur, "stats"),
                                     "TAMPERED"))
            self.assertEqual("architecture.html", R.site_stale(data, d))

    def test_sync_refreshes_the_default_page(self):
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            page = os.path.join(d, "docs", "architecture.html")
            _write(page, "<body><!--##REQMAP:STATS##-->0"
                         "<!--##/REQMAP:STATS##--></body>")
            old = sys.argv
            sys.argv = ["reqmap", "sync", "--root", d]
            try:
                # the verdict is not under test: only what a passing sync does
                with mock.patch.object(R, "cmd_check", return_value=0), \
                     redirect_stdout(io.StringIO()), \
                     redirect_stderr(io.StringIO()):
                    R.main()
            finally:
                sys.argv = old
            html = _text(page)
            self.assertIn("<b>1</b><span>requirements", html)
            self.assertIn("<!--##REQMAP:NAV##-->", html)

    def test_bare_sync_leaves_a_page_with_no_region_alone(self):
        # verifies: REQ-SITE-924#CASE-7
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            page = os.path.join(d, "docs", "architecture.html")
            foreign = "<body><h1>Built elsewhere</h1></body>"
            _write(page, foreign)
            old = sys.argv
            sys.argv = ["reqmap", "sync", "--root", d]
            try:
                with mock.patch.object(R, "cmd_check", return_value=0), \
                     redirect_stdout(io.StringIO()), \
                     redirect_stderr(io.StringIO()):
                    R.main()
            finally:
                sys.argv = old
            self.assertEqual(_text(page), foreign)


class MinimalInit(unittest.TestCase):
    # tested-by: REQ-INIT-861
    def test_minimal_skips_optional_scaffolding_and_keeps_existing_files(self):
        # verifies: REQ-INIT-861#CASE-5
        with tempfile.TemporaryDirectory() as d:
            reqs = os.path.join(d, 'requirements')
            _write(os.path.join(d, 'ROADMAP.md'), '# Existing roadmap\n')
            with redirect_stdout(io.StringIO()):
                self.assertEqual(R.cmd_init(reqs, d, minimal=True), 0)
                self.assertEqual(R.cmd_init(reqs, d, minimal=True), 0)
            for path in ('_map.md', '_map.json', '_reqlock.json'):
                self.assertTrue(os.path.exists(os.path.join(reqs, path)))
            for path in ('CHANGELOG.md', '.mcp.json', '.vscode/mcp.json',
                         'requirements/_planning.json', 'docs/architecture.html'):
                self.assertFalse(os.path.exists(os.path.join(d, path)), path)
            with open(os.path.join(d, 'ROADMAP.md')) as f:
                self.assertEqual(f.read(), '# Existing roadmap\n')
            args = R._build_parser().parse_args(['init', '--minimal'])
            self.assertTrue(args.minimal)


class SiteBytes(unittest.TestCase):  # tested-by: REQ-SITE-924
    def _site(self, raw, refresh_only=False):
        with tempfile.TemporaryDirectory() as d:
            page = os.path.join(d, "page.html")
            with open(page, "wb") as f:
                f.write(raw)
            out = io.StringIO()
            with redirect_stdout(out):
                rc = R.cmd_site(R.Workspace({}, {}), d, attach=page, regions=["nav", "stats"],
                                refresh_only=refresh_only)
            with open(page, "rb") as f:
                return rc, f.read(), out.getvalue()

    def test_a_page_that_is_not_utf8_is_left_alone(self):  # verifies: REQ-SITE-924#CASE-7
        raw = b"<body>\xe9</body>\n"
        self.assertEqual(self._site(raw, refresh_only=True), (0, raw, ""))
        rc, after, out = self._site(raw)
        self.assertEqual((rc, after, len(out.splitlines())), (0, raw, 1))

    def test_the_page_keeps_its_line_endings(self):  # verifies: REQ-SITE-924#CASE-1
        for nl in (b"\n", b"\r\n"):
            raw = nl.join([b"<body>", b"<h1>Mine</h1>", b"</body>", b""])
            after = self._site(raw)[1]
            self.assertEqual(after.count(b"\n"), after.count(nl), nl)
            self.assertIn(b"<h1>Mine</h1>" + nl + b"</body>" + nl, after)
            self.assertEqual(self._site(after)[1], after)
