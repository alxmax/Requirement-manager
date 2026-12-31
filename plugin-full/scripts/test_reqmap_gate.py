"""The verdict: gate rules, drift in both directions, `--since` scoping, `--strict`,
`--json`, test links and per-criterion coverage, traceability and the V-model rungs.

Part of the `test_reqmap` suite — run it through the aggregator (`python
scripts/test_reqmap.py`), or on its own with `python -m unittest test_reqmap_gate`."""
import ast
import errno
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reqmap as R


from test_reqmap_common import (  # noqa: F401  (fixtures used across the parts)
    _write, _ROLE, tag, gtag_html, _TB_ROLE, _VERIFY_ROLE,
    tb_tag, v_tag, REQ, _ac_body, _SPEC_TMPL, _spec, _req_with_verify,
    _in_two_processes)



class Gate(unittest.TestCase):  # tested-by: REQ-DRIFT-841  # tested-by: REQ-DRIFT-842
    def _check(self, files):
        with tempfile.TemporaryDirectory() as d:
            for name, body in files.items():
                _write(os.path.join(d, name), body)
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = R.cmd_check(R.Workspace(reqs, members, d, d), False)
            return code, buf.getvalue()

    def test_bare_scalar_depends_on_no_percharacter_errors(self):  # bug #5  tested-by: ARCH-CHECK-006
        files = {
            "AREA-FOO-001.md": REQ.format(id="AREA-FOO-001", status="baseline", layer="feature",
                                          extra="depends_on: AREA-BAR-002\n", title="Foo"),
            "AREA-BAR-002.md": REQ.format(id="AREA-BAR-002", status="baseline", layer="bus", extra="", title="Bar"),
        }
        code, out = self._check(files)
        self.assertNotIn("depends_on missing", out)
        self.assertEqual(code, 0)

    def test_corrupt_lock_does_not_crash(self):  # bug #6  tested-by: ARCH-DRIFT-003  # verifies: ARCH-DRIFT-003#CASE-3  # verifies: REQ-DRIFT-842#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "_reqlock.json"), "")        # empty
            self.assertEqual(R.load_lock(d), {})
            _write(os.path.join(d, "_reqlock.json"), "{not json")  # garbage
            self.assertEqual(R.load_lock(d), {})
            with open(os.path.join(d, "_reqlock.json"), "wb") as f:
                f.write(b'{"A": "\xff\xfe\x80"}')               # non-UTF-8 / binary
            self.assertEqual(R.load_lock(d), {})                # must fail open, not crash
            _write(os.path.join(d, "_reqlock.json"), "[]")      # valid JSON, wrong type
            self.assertEqual(R.load_lock(d), {})                # non-dict must fail open too
            _write(os.path.join(d, "_reqlock.json"), "null")
            self.assertEqual(R.load_lock(d), {})

    def test_update_lock_missing_dir_no_crash(self):  # bug #13  # verifies: REQ-DRIFT-842#CASE-3
        with tempfile.TemporaryDirectory() as d:
            missing = os.path.join(d, "does", "not", "exist")
            R.save_lock(missing, {"A": "b"})  # must not raise
            self.assertTrue(os.path.exists(os.path.join(missing, "_reqlock.json")))

    def test_save_then_load_roundtrip(self):  # verifies: ARCH-DRIFT-003#CASE-4  # verifies: REQ-DRIFT-842#CASE-1
        with tempfile.TemporaryDirectory() as d:
            R.save_lock(d, {"A-B-001": "abc123def456", "C-D-002": "0123456789ab"})
            self.assertEqual(R.load_lock(d), {"A-B-001": "abc123def456", "C-D-002": "0123456789ab"})

    def test_binding_hash_tracks_contract_not_commentary(self):  # tested-by: ARCH-DRIFT-003  # verifies: ARCH-DRIFT-003#CASE-1  # verifies: ARCH-DRIFT-003#CASE-2  # verifies: REQ-DRIFT-841#CASE-3
        base = ("# T\n\n## WHAT — Contract (normative)\n- shall do X\n\n"
                "## HOW — Acceptance (= tests)\nAC-1\n  Then X holds\n")
        notes_a = base + "\n## WHAT — Notes & known limitations\n- footgun A\n"
        notes_b = base + "\n## WHAT — Verify intent\n- Observed: weird thing. Bug?\n"
        # commentary (Notes / Verify-intent) must NOT change the binding hash
        self.assertEqual(R.binding_hash(notes_a), R.binding_hash(notes_b))
        # changing the Contract MUST change it
        self.assertNotEqual(R.binding_hash(base), R.binding_hash(base.replace("shall do X", "shall do Y")))
        # changing an acceptance criterion MUST change it
        self.assertNotEqual(R.binding_hash(base), R.binding_hash(base.replace("X holds", "Y holds")))
        # a commentary heading that merely CONTAINS a normative keyword must NOT leak in
        trap = base + "\n## Notes — contract caveats\n- not normative.\n"
        self.assertEqual(R.binding_hash(base), R.binding_hash(trap))
        # ...and editing that non-normative section must not trip drift
        self.assertEqual(R.binding_hash(trap), R.binding_hash(trap.replace("not normative", "EDITED")))

    def test_dashless_normative_heading_is_hashed_and_detected(self):  # tested-by: ARCH-DRIFT-003
        # `## WHAT Contract` (no em-dash) must be (a) detected as a Contract section by the
        # gate AND (b) folded into the drift hash — else a confirmed req passes the gate but
        # silently never drifts (empty hash). Regression guard for the heading-match gap.
        nodash = ("# T\n\n## WHAT Contract\n- shall do X\n\n"
                  "## HOW Acceptance\nAC-1\n  Then X holds\n")
        self.assertTrue(R._has_section(nodash, "contract"))
        self.assertTrue(R._has_section(nodash, "acceptan"))
        self.assertNotEqual(R.binding_hash(nodash), R.binding_hash(""))               # not the empty hash
        self.assertNotEqual(R.binding_hash(nodash),
                            R.binding_hash(nodash.replace("shall do X", "shall do Y")))  # tracks edits

    def test_has_section_anchored_to_label(self):  # tested-by: ARCH-CHECK-006
        # a commentary heading that merely mentions the keyword is NOT the section
        self.assertFalse(R._has_section("# T\n\n## Notes — contract caveats\n- x\n", "contract"))
        # canonical, bare, and dash-less label forms all count
        for h in ("## WHAT — Contract (normative)", "## Contract", "## WHAT Contract"):
            self.assertTrue(R._has_section("# T\n\n" + h + "\n- x\n", "contract"), h)

    def test_drift_warn_names_member_locations(self):  # tested-by: ARCH-CHECK-006  # verifies: ARCH-CHECK-006#CASE-4  # verifies: REQ-CHECK-829#CASE-1  # verifies: REQ-CHECK-829#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "AREA-FOO-001.md"),
                   REQ.format(id="AREA-FOO-001", status="confirmed", layer="bus", extra="", title="Foo")
                   + "\n## Input\n- x\n## Output\n- y\n## Acceptance\n- z\n")
            _write(os.path.join(d, "mod.py"), tag("AREA-FOO-001") + "\n")
            _write(os.path.join(d, "_reqlock.json"), '{"AREA-FOO-001": "stalehash0000"}')  # != current
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_check(R.Workspace(reqs, members, d), False)
            out = buf.getvalue()
            self.assertIn("DRIFT", out)
            self.assertIn("re-check 1 member", out)   # actionable count
            self.assertIn("mod.py:1", out)            # names the member location

    def test_confirmed_missing_contract_section_warns(self):
        # tested-by: ARCH-CHECK-006  # tested-by: REQ-CHECK-1040
        # verifies: REQ-CHECK-1040#CASE-1
        files = {
            "AREA-FOO-001.md": (
                "---\nid: AREA-FOO-001\nstatus: confirmed\nlayer: bus\n---\n\n"
                "# Foo\n\n"
                "## HOW — Acceptance (= tests)\n- Given X When Y Then Z\n"
            ),
            "src.py": tag("AREA-FOO-001") + "\n" + tb_tag("AREA-FOO-001") + "\n",
        }
        code, out = self._check(files)
        self.assertIn("missing '## Description'", out)
        self.assertEqual(code, 0)  # WARN, not error

    def test_confirmed_missing_acceptance_section_warns(self):
        # tested-by: ARCH-CHECK-006  # verifies: REQ-CHECK-1040#CASE-2
        files = {
            "AREA-FOO-001.md": (
                "---\nid: AREA-FOO-001\nstatus: confirmed\nlayer: bus\n---\n\n"
                "# Foo\n\n"
                "## WHAT — Contract (normative)\n- It shall do X\n"
            ),
            "src.py": tag("AREA-FOO-001") + "\n" + tb_tag("AREA-FOO-001") + "\n",
        }
        code, out = self._check(files)
        self.assertIn("missing '## Cases'", out)
        self.assertEqual(code, 0)  # WARN, not error

    def test_confirmed_with_both_sections_no_section_lint_warn(self):
        # tested-by: ARCH-CHECK-006  # verifies: REQ-CHECK-1040#CASE-3
        files = {
            "AREA-FOO-001.md": (
                "---\nid: AREA-FOO-001\nstatus: confirmed\nlayer: bus\n---\n\n"
                "# Foo\n\n"
                "## WHAT — Contract (normative)\n- It shall do X\n\n"
                "## HOW — Acceptance (= tests)\n- Given X When Y Then Z\n"
            ),
            "src.py": tag("AREA-FOO-001") + "\n" + tb_tag("AREA-FOO-001") + "\n",
        }
        code, out = self._check(files)
        # the fixture is written in the LEGACY form, and must still satisfy both checks
        self.assertNotIn("missing '## Description'", out)
        self.assertNotIn("missing '## Cases'", out)

    def test_need_without_validation_warns_once_the_repo_opts_in(self):  # tested-by: ARCH-VLEVEL-037 @unit  # verifies: REQ-TRACE-935#CASE-4  # tested-by: REQ-VLEVEL-946  # verifies: REQ-VLEVEL-946#CASE-1
        # Two needs: one validated, one not. The repo has opted in (a validated-against
        # tag exists), so the unvalidated need warns and the validated one does not.
        files = {
            "NEED-A-001.md": REQ.format(id="NEED-A-001", status="confirmed", layer="need",
                                        extra="", title="Validated need"),
            "NEED-B-002.md": REQ.format(id="NEED-B-002", status="confirmed", layer="need",
                                        extra="", title="Unvalidated need"),
            "t_probe.py": "# validated-against: NEED-A-001\ndef test_x():\n    pass\n",
        }
        _, out = self._check(files)
        self.assertIn("NEED-B-002", out)
        self.assertIn("validated-against", out)

    def test_need_without_validation_is_silent_until_the_repo_opts_in(self):  # tested-by: ARCH-VLEVEL-037 @unit  # verifies: REQ-VLEVEL-946#CASE-2  # verifies: ARCH-VLEVEL-037#CASE-5
        # No validated-against tag anywhere: the rule must not fire at all, so a repo
        # that never adopts the role sees no new warnings.
        files = {
            "NEED-B-002.md": REQ.format(id="NEED-B-002", status="confirmed", layer="need",
                                        extra="", title="Unvalidated need"),
        }
        _, out = self._check(files)
        self.assertNotIn("validated-against", out)

    def test_bus_verified_only_at_system_level_warns(self):  # tested-by: ARCH-VLEVEL-037 @unit  # verifies: REQ-VLEVEL-946#CASE-3
        files = {
            "CORE-X-001.md": REQ.format(id="CORE-X-001", status="confirmed", layer="bus",
                                        extra="", title="Foundation"),
            "impl.py": "# implements: CORE-X-001\ndef go():\n    return 1\n",
            "t_sys.py": "# tested-by: CORE-X-001 @system\ndef test_e2e():\n    pass\n",
        }
        _, out = self._check(files)
        self.assertIn("@system", out)

    def test_bus_with_a_lower_level_link_is_silent(self):  # tested-by: ARCH-VLEVEL-037 @unit
        files = {
            "CORE-X-001.md": REQ.format(id="CORE-X-001", status="confirmed", layer="bus",
                                        extra="", title="Foundation"),
            "impl.py": "# implements: CORE-X-001\ndef go():\n    return 1\n",
            "t_sys.py": "# tested-by: CORE-X-001 @system\ndef test_e2e():\n    pass\n",
            "t_unit.py": "# tested-by: CORE-X-001 @unit\ndef test_unit():\n    pass\n",
        }
        _, out = self._check(files)
        self.assertNotIn("verified only at @system", out)

    def test_bus_with_no_levelled_link_is_never_judged(self):  # tested-by: ARCH-VLEVEL-037 @unit  # verifies: REQ-VLEVEL-946#CASE-4
        # opt-in per requirement: an unlevelled tested-by link is not evidence either way
        files = {
            "CORE-X-001.md": REQ.format(id="CORE-X-001", status="confirmed", layer="bus",
                                        extra="", title="Foundation"),
            "impl.py": "# implements: CORE-X-001\ndef go():\n    return 1\n",
            "t_plain.py": "# tested-by: CORE-X-001\ndef test_x():\n    pass\n",
        }
        _, out = self._check(files)
        self.assertNotIn("verified only at @system", out)

    def test_feature_verified_only_at_system_level_is_silent(self):  # tested-by: ARCH-VLEVEL-037 @unit  # verifies: REQ-VLEVEL-946#CASE-5
        # rule 2 is about foundation code only — a feature may legitimately be end-to-end
        files = {
            "REQ-X-001.md": REQ.format(id="REQ-X-001", status="confirmed", layer="feature",
                                       extra="", title="Feature"),
            "impl.py": "# implements: REQ-X-001\ndef go():\n    return 1\n",
            "t_sys.py": "# tested-by: REQ-X-001 @system\ndef test_e2e():\n    pass\n",
        }
        _, out = self._check(files)
        self.assertNotIn("verified only at @system", out)

    def test_only_the_unvalidated_need_is_named(self):  # verifies: ARCH-VLEVEL-037#CASE-4
        files = {
            "NEED-A-001.md": REQ.format(id="NEED-A-001", status="confirmed", layer="need",
                                        extra="", title="Validated need"),
            "NEED-B-002.md": REQ.format(id="NEED-B-002", status="confirmed", layer="need",
                                        extra="", title="Unvalidated need"),
            "t_probe.py": "# validated-against: NEED-A-001\ndef test_x():\n    pass\n",
        }
        _, out = self._check(files)
        named = [ln for ln in out.splitlines() if "validated-against" in ln]
        self.assertEqual(len(named), 1, out)
        self.assertIn("NEED-B-002", named[0])

    def test_system_only_bus_warns_until_any_one_thing_changes(self):  # verifies: ARCH-VLEVEL-037#CASE-6
        def out_for(layer, *test_tags):
            files = {"CORE-X-001.md": REQ.format(id="CORE-X-001", status="confirmed",
                                                 layer=layer, extra="", title="Foundation"),
                     "impl.py": tag("CORE-X-001") + "\ndef go():\n    return 1\n"}
            for i, t in enumerate(test_tags):
                files["t_{}.py".format(i)] = t + "\ndef test_{}():\n    pass\n".format(i)
            return self._check(files)[1]
        system, msg = tb_tag("CORE-X-001") + " @system", "verified only at @system"
        self.assertIn(msg, out_for("bus", system))
        self.assertNotIn(msg, out_for("bus", system, tb_tag("CORE-X-001") + " @unit"))
        self.assertNotIn(msg, out_for("bus", tb_tag("CORE-X-001")))
        self.assertNotIn(msg, out_for("feature", system))


class DocBundle(unittest.TestCase):  # tested-by: ARCH-DOCBUNDLE-026  # tested-by: REQ-DOCBUNDLE-840
    """A large docs/ HTML doc with no generated-from lineage is the doc-sync blind
    spot — it drifts from the requirements it derives from with nothing linking them."""
    def _big(self, n=None):
        return "<html>" + "x" * (R.DOC_BUNDLE_MIN_BYTES + 10 if n is None else n) + "</html>"

    # generated-from comment built at runtime so THIS .py source registers no phantom member
    def _gtag(self, cap):
        return "<!-- {}-from: {} -->\n".format("generated", cap)

    def test_large_untagged_docs_html_is_flagged(self):  # verifies: ARCH-DOCBUNDLE-026#CASE-1  # verifies: REQ-DOCBUNDLE-840#CASE-1
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "docs", "arch.html"), self._big())
            members = R.scan_members(d, None)
            self.assertEqual(R.untagged_doc_bundles(d, members), ["docs/arch.html"])
            exact = R.DOC_BUNDLE_MIN_BYTES - len("<html></html>")
            for n, want in ((exact, ["docs/arch.html"]), (exact - 1, [])):
                _write(os.path.join(d, "docs", "arch.html"), self._big(n))
                self.assertEqual(want, R.untagged_doc_bundles(d, members), n)

    def test_small_docs_html_not_flagged(self):  # verifies: ARCH-DOCBUNDLE-026#CASE-2  # verifies: REQ-DOCBUNDLE-840#CASE-5
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "docs", "small.html"), "<html>tiny</html>")
            members = R.scan_members(d, None)
            self.assertEqual(R.untagged_doc_bundles(d, members), [])

    def test_tagged_large_docs_html_not_flagged(self):  # verifies: ARCH-DOCBUNDLE-026#CASE-3  # verifies: REQ-DOCBUNDLE-840#CASE-5
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "docs", "arch.html"), self._gtag("REQ-DOC-001") + self._big())
            members = R.scan_members(d, None)
            self.assertEqual(R.untagged_doc_bundles(d, members), [])

    def test_engine_outputs_and_nondocs_excluded(self):  # verifies: ARCH-DOCBUNDLE-026#CASE-4  # verifies: REQ-DOCBUNDLE-840#CASE-2  # verifies: REQ-DOCBUNDLE-840#CASE-3
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "docs", "map.html"), self._big())   # engine's published viewer
            _write(os.path.join(d, "docs", "_x.html"), self._big())    # _-prefixed generated output
            _write(os.path.join(d, "top.html"), self._big())           # not under docs/
            members = R.scan_members(d, None)
            self.assertEqual(R.untagged_doc_bundles(d, members), [])

    def test_reqmapignore_suppresses(self):  # verifies: ARCH-DOCBUNDLE-026#CASE-5  # verifies: REQ-DOCBUNDLE-840#CASE-4
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "docs", "poster.html"), self._big())
            _write(os.path.join(d, ".reqmapignore"), "docs/poster.html\n")
            members = R.scan_members(d, None)
            self.assertEqual(R.untagged_doc_bundles(d, members), [])

    def test_gate_surfaces_the_warn(self):  # verifies: ARCH-DOCBUNDLE-026#CASE-6
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "docs", "arch.html"), self._big())
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_check(R.Workspace(reqs, members, d, d), False)
            self.assertIn("docs/arch.html", buf.getvalue())
            self.assertIn("generated-from", buf.getvalue())


class MemberDrift(unittest.TestCase):  # tested-by: ARCH-MEMBERDRIFT-027  # tested-by: REQ-MEMBERDRIFT-879  # tested-by: REQ-MEMBERDRIFT-880
    """Reverse-direction drift: a dedicated member (code/doc) changed while the
    confirmed requirement's own contract stayed put — behaviour shipped, spec stale.
    Scoped to mono-requirement files so a shared engine file is not blamed for all."""
    def _req(self, d, rid="REQ-MD-001", status="confirmed"):
        _write(os.path.join(d, rid + ".md"),
               "---\nid: {}\nstatus: {}\nlayer: feature\nowner: Alex\n---\n\n"
               "# T\n## WHAT — Contract (normative)\n- it shall foo\n".format(rid, status))

    def _member(self, d, body, rid="REQ-MD-001", rel="src/foo.py"):
        _write(os.path.join(d, *rel.split("/")), tag(rid) + "\n" + body + "\n")

    def _state(self, d):
        reqs = R.load_requirements(d)
        members = R.scan_members(d, d)
        lock = {rid: R.binding_hash(r["body"]) for rid, r in reqs.items()}
        return reqs, members, lock

    def test_only_mono_requirement_files_recorded(self):  # verifies: ARCH-MEMBERDRIFT-027#CASE-1  # verifies: REQ-MEMBERDRIFT-879#CASE-3
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "solo.py"), tag("REQ-AA-001") + "\n")
            _write(os.path.join(d, "shared.py"), tag("REQ-BB-001") + "\n" + tag("REQ-CC-001") + "\n")
            mh = R.compute_member_hashes(d, R.scan_members(d, d))
            self.assertIn("solo.py", mh.get("REQ-AA-001", {}))
            self.assertNotIn("REQ-BB-001", mh)   # shared.py belongs to two requirements
            self.assertNotIn("REQ-CC-001", mh)

    def test_only_code_and_generated_docs_are_members_to_hash(self):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "doc.md"), gtag_html("REQ-AA-001") + "\n")
            _write(os.path.join(d, "test_a.py"), "# {}: REQ-AA-001\n".format(_TB_ROLE))
            mh = R.compute_member_hashes(d, R.scan_members(d, d))
            self.assertEqual({"REQ-AA-001": ["doc.md"]}, {k: list(v) for k, v in mh.items()})

    def test_file_sha_normalizes_line_endings(self):  # CRLF (Windows) == LF (CI)  # verifies: REQ-MEMBERDRIFT-879#CASE-4
        with tempfile.TemporaryDirectory() as d:
            lf = os.path.join(d, "lf.py")
            crlf = os.path.join(d, "crlf.py")
            with open(lf, "wb") as f:
                f.write(b"def run():\n    return 0\n")
            with open(crlf, "wb") as f:
                f.write(b"def run():\r\n    return 0\r\n")
            self.assertEqual(R._file_sha(lf), R._file_sha(crlf))
            with open(crlf, "wb") as f:
                f.write(b"def run():\r    return 0\r")
            self.assertEqual(R._file_sha(lf), R._file_sha(crlf))

    def test_memberlock_roundtrip_and_failopen(self):  # verifies: ARCH-MEMBERDRIFT-027#CASE-2  # verifies: REQ-MEMBERDRIFT-879#CASE-1  # verifies: REQ-MEMBERDRIFT-879#CASE-2
        with tempfile.TemporaryDirectory() as d:
            R.save_memberlock(d, {"REQ-AA-001": {"solo.py": "abc"}})
            self.assertEqual(R.load_memberlock(d), {"REQ-AA-001": {"solo.py": "abc"}})
            _write(os.path.join(d, "_memberlock.json"),
                   json.dumps({"_schema": 999, "members": {"X": {}}}))   # newer schema → degrade
            self.assertEqual(R.load_memberlock(d), {})
            _write(os.path.join(d, "_memberlock.json"), "{ broken")
            self.assertEqual(R.load_memberlock(d), {})

    def test_changed_member_unchanged_contract_is_flagged(self):  # verifies: ARCH-MEMBERDRIFT-027#CASE-3  # verifies: REQ-MEMBERDRIFT-880#CASE-1
        with tempfile.TemporaryDirectory() as d:
            self._req(d); self._member(d, "ORIGINAL = 1")
            reqs, members, lock = self._state(d)
            memberlock = R.compute_member_hashes(d, members)
            self._member(d, "CHANGED = 2")     # edit the member, leave the requirement alone
            self.assertEqual(R.member_drift(reqs, members, lock, memberlock, d),
                             [("REQ-MD-001", "src/foo.py")])

    def test_contract_also_changed_not_flagged(self):  # verifies: REQ-MEMBERDRIFT-880#CASE-1
        with tempfile.TemporaryDirectory() as d:
            self._req(d); self._member(d, "ORIGINAL = 1")
            reqs, members, lock = self._state(d)
            memberlock = R.compute_member_hashes(d, members)
            self._member(d, "CHANGED = 2")
            lock = {"REQ-MD-001": "stale-hash"}   # contract drifted too → forward drift owns it
            self.assertEqual(R.member_drift(reqs, members, lock, memberlock, d), [])

    def test_non_confirmed_not_flagged(self):  # verifies: REQ-MEMBERDRIFT-880#CASE-2
        with tempfile.TemporaryDirectory() as d:
            self._req(d, status="baseline"); self._member(d, "ORIGINAL = 1")
            reqs, members, lock = self._state(d)
            memberlock = R.compute_member_hashes(d, members)
            self._member(d, "CHANGED = 2")
            self.assertEqual(R.member_drift(reqs, members, lock, memberlock, d), [])

    def test_new_member_without_baseline_not_flagged(self):  # verifies: REQ-MEMBERDRIFT-880#CASE-3
        with tempfile.TemporaryDirectory() as d:
            self._req(d); self._member(d, "ORIGINAL = 1")
            reqs, members, lock = self._state(d)
            self._member(d, "CHANGED = 2")
            self.assertEqual(R.member_drift(reqs, members, lock, {}, d), [])   # no baseline yet

    def test_gate_warns_and_strict_promotes(self):  # verifies: ARCH-MEMBERDRIFT-027#CASE-4  # verifies: REQ-MEMBERDRIFT-880#CASE-4
        with tempfile.TemporaryDirectory() as d:
            self._req(d); self._member(d, "ORIGINAL = 1")
            reqs = R.load_requirements(d); members = R.scan_members(d, d)
            R.cmd_check(R.Workspace(reqs, members, d, d), True)   # baseline both locks
            self._member(d, "CHANGED = 2")
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = R.cmd_check(R.Workspace(reqs, members, d, d), False)
            self.assertIn("MEMBER DRIFT", buf.getvalue())
            self.assertEqual(code, 0)                          # warn-only by default
            with redirect_stdout(io.StringIO()):
                strict_code = R.cmd_check(R.Workspace(reqs, members, d, d), False, True)
            self.assertEqual(strict_code, 1)                   # --strict-promotable


_BIG_PY = "".join("x{0} = {0}\n".format(i) for i in range(200))   # >= ORPHAN_CODE_MIN_LOC lines


class OrphanCode(unittest.TestCase):  # tested-by: ARCH-ORPHANCODE-034  # tested-by: REQ-ORPHANCODE-888
    def test_large_untagged_program_file_reported(self):  # verifies: ARCH-ORPHANCODE-034#CASE-1  # verifies: REQ-ORPHANCODE-888#CASE-1
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "mod.py"), _BIG_PY)
            self.assertEqual(R.orphan_code_files(d, set()), ["mod.py"])

    def test_a_large_test_file_is_not_orphan_code(self):  # verifies: REQ-ORPHANCODE-888#CASE-6
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "tests", "test_big.py"), _BIG_PY)
            self.assertEqual(R.orphan_code_files(d, set()), [])

    def test_small_untagged_not_reported(self):  # verifies: ARCH-ORPHANCODE-034#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "mod.py"), "x = 1\ny = 2\n")
            self.assertEqual(R.orphan_code_files(d, set()), [])

    def test_the_threshold_itself_is_reported(self):
        # verifies: ARCH-ORPHANCODE-034#CASE-1  # verifies: ARCH-ORPHANCODE-034#CASE-2
        with tempfile.TemporaryDirectory() as d:
            n = R.config.ORPHAN_CODE_MIN_LOC
            _write(os.path.join(d, "at.py"), "x = 1\n" * n)
            _write(os.path.join(d, "below.py"), "x = 1\n" * (n - 1))
            self.assertEqual(R.orphan_code_files(d, set()), ["at.py"])

    def test_each_membership_tag_silences_the_gate(self):  # verifies: REQ-ORPHANCODE-888#CASE-3
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "A-FOO-001.md"), REQ.format(
                id="A-FOO-001", status="baseline", layer="feature", extra="", title="T"))
            for role in ("implements", "tested-by", "generated-from", "validated-against"):
                _write(os.path.join(d, role + ".py"),
                       "# {}: A-FOO-001\n".format(role) + _BIG_PY)
            _write(os.path.join(d, "untagged.py"), _BIG_PY)
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_check(R.Workspace(R.load_requirements(d), R.scan_members(d, d), d, d), False)
            named = [l for l in buf.getvalue().splitlines() if "no membership tag" in l]
            self.assertEqual(1, len(named), named)
            self.assertIn("untagged.py", named[0])

    def test_covered_file_not_reported(self):  # verifies: ARCH-ORPHANCODE-034#CASE-3  # verifies: REQ-ORPHANCODE-888#CASE-3
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "mod.py"), _BIG_PY)
            self.assertEqual(R.orphan_code_files(d, {"mod.py"}), [])

    def test_non_program_ext_not_reported(self):  # verifies: ARCH-ORPHANCODE-034#CASE-4  # verifies: REQ-ORPHANCODE-888#CASE-4
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "big.txt.md"), _BIG_PY)
            _write(os.path.join(d, "big.html"), _BIG_PY)
            self.assertEqual(R.orphan_code_files(d, set()), [])

    def test_reqmapignore_suppresses(self):  # verifies: ARCH-ORPHANCODE-034#CASE-5  # verifies: REQ-ORPHANCODE-888#CASE-5
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "vendor", "big.py"), _BIG_PY)
            _write(os.path.join(d, ".reqmapignore"), "vendor/*\n")
            self.assertEqual(R.orphan_code_files(d, set()), [])

    def test_gate_warns_and_exit_unchanged_even_strict(self):  # verifies: ARCH-ORPHANCODE-034#CASE-6  # verifies: REQ-ORPHANCODE-888#CASE-1
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "A-FOO-001.md"), REQ.format(
                id="A-FOO-001", status="baseline", layer="feature", extra="", title="T"))
            _write(os.path.join(d, "orphan.py"), _BIG_PY)
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = R.cmd_check(R.Workspace(reqs, members, d, d), False)
            self.assertIn("orphan.py", buf.getvalue())
            self.assertIn("no membership tag", buf.getvalue())
            self.assertEqual(code, 0)
            with redirect_stdout(io.StringIO()):   # never strict-promoted (advisory ceiling)
                strict_code = R.cmd_check(R.Workspace(reqs, members, d, d), False, True)
            self.assertEqual(strict_code, 0)

    def test_verifies_tag_counts_as_covered_at_gate(self):  # verifies: ARCH-ORPHANCODE-034#CASE-3
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "A-FOO-001.md"), REQ.format(
                id="A-FOO-001", status="baseline", layer="feature", extra="", title="T"))
            # runtime-built so THIS test file registers no phantom AC coverage
            vtag = "# {}: A-FOO-001#AC-1\n".format("veri" + "fies")
            _write(os.path.join(d, "test_mod.py"), vtag + _BIG_PY)
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_check(R.Workspace(reqs, members, d, d), False)
            self.assertNotIn("test_mod.py", buf.getvalue())


class DriftDependents(unittest.TestCase):  # tested-by: ARCH-DRIFTIMPACT-035  # tested-by: REQ-DRIFTIMPACT-843
    _CONTRACT = "\n## Contract\n- x\n## Acceptance\n- y\n"

    def _gate(self, d, dep_ids):
        _write(os.path.join(d, "AREA-FOO-001.md"),
               REQ.format(id="AREA-FOO-001", status="confirmed", layer="bus",
                          extra="", title="Foo") + self._CONTRACT)
        for dep in dep_ids:
            _write(os.path.join(d, dep + ".md"),
                   REQ.format(id=dep, status="baseline", layer="feature",
                              extra="depends_on: [AREA-FOO-001]\n", title=dep))
        _write(os.path.join(d, "mod.py"), tag("AREA-FOO-001") + "\n")
        _write(os.path.join(d, "_reqlock.json"), '{"AREA-FOO-001": "stalehash0000"}')
        reqs = R.load_requirements(d)
        members = R.scan_members(d, d)
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.cmd_check(R.Workspace(reqs, members, d, d), False)
        return buf.getvalue()

    def test_dependent_named_on_drift(self):  # verifies: ARCH-DRIFTIMPACT-035#CASE-1  # verifies: REQ-DRIFTIMPACT-843#CASE-1
        with tempfile.TemporaryDirectory() as d:
            out = self._gate(d, ["AREA-BAR-002"])
            self.assertIn("DRIFT", out)
            self.assertIn("review dependent(s): AREA-BAR-002", out)

    def test_no_dependents_no_clause(self):  # verifies: ARCH-DRIFTIMPACT-035#CASE-2  # verifies: REQ-DRIFTIMPACT-843#CASE-4
        with tempfile.TemporaryDirectory() as d:
            out = self._gate(d, [])
            self.assertIn("DRIFT", out)
            self.assertNotIn("review dependent", out)

    def test_two_dependents_sorted(self):  # verifies: ARCH-DRIFTIMPACT-035#CASE-3  # verifies: REQ-DRIFTIMPACT-843#CASE-2
        with tempfile.TemporaryDirectory() as d:
            out = self._gate(d, ["AREA-BAZ-003", "AREA-BAR-002"])   # written unsorted
            self.assertIn("review dependent(s): AREA-BAR-002, AREA-BAZ-003", out)


class Staleness(unittest.TestCase):  # tested-by: ARCH-CHECK-006
    def test_engine_version_at_reads_and_missing(self):  # bug: warn-if-stale-untested
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "reqmap.py")
            _write(p, 'X = 1\nMAP_ENGINE_VERSION = "2099-12-31"\n')
            self.assertEqual(R._engine_version_at(p), "2099-12-31")
            self.assertIsNone(R._engine_version_at(os.path.join(d, "nope.py")))

    def test_engine_version_at_finds_real_engine(self):  # bug: staleness-probe-4k-truncation
        # The probe must parse the REAL engine file, not just synthetic fixtures:
        # a bounded read() went stale the day the file header outgrew the bound.
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reqmap.py")
        self.assertEqual(R._engine_version_at(p), R.MAP_ENGINE_VERSION)

    def test_engine_version_at_ignores_docstring_mention(self):  # bug: staleness-probe-4k-truncation
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "reqmap.py")
            _write(p, '"""doc says MAP_ENGINE_VERSION = "1999-01-01" as an example"""\n'
                      'MAP_ENGINE_VERSION = "2099-12-31"\n')
            self.assertEqual(R._engine_version_at(p), "2099-12-31")

    def test_warn_if_stale_names_the_older_side(self):  # bug: warn-if-stale-untested
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "scripts", "reqmap.py"),
                   'MAP_ENGINE_VERSION = "2099-12-31"\n')
            old = os.environ.get("CLAUDE_PLUGIN_ROOT")
            try:
                os.environ["CLAUDE_PLUGIN_ROOT"] = d
                buf = io.StringIO()
                with redirect_stdout(buf):
                    R.warn_if_stale()
                self.assertIn("stale", buf.getvalue())
                os.environ.pop("CLAUDE_PLUGIN_ROOT")          # no env -> silent
                buf2 = io.StringIO()
                with redirect_stdout(buf2):
                    R.warn_if_stale()
                self.assertEqual(buf2.getvalue(), "")
                os.environ["CLAUDE_PLUGIN_ROOT"] = d          # plugin older -> no re-seed
                _write(os.path.join(d, "scripts", "reqmap.py"),
                       'MAP_ENGINE_VERSION = "2000-01-01"\n')
                buf3 = io.StringIO()
                with redirect_stdout(buf3):
                    R.warn_if_stale()
                self.assertIn("installed plugin is older", buf3.getvalue())
                self.assertNotIn("re-seed:", buf3.getvalue())
                _write(os.path.join(d, "scripts", "reqmap.py"),   # equal -> silent
                       f'MAP_ENGINE_VERSION = "{R.MAP_ENGINE_VERSION}"\n')
                buf4 = io.StringIO()
                with redirect_stdout(buf4):
                    R.warn_if_stale()
                self.assertEqual(buf4.getvalue(), "")
            finally:
                if old is not None:
                    os.environ["CLAUDE_PLUGIN_ROOT"] = old
                else:
                    os.environ.pop("CLAUDE_PLUGIN_ROOT", None)


class GateErrors(unittest.TestCase):  # tested-by: ARCH-CHECK-006  # tested-by: REQ-CHECK-828  # tested-by: REQ-CHECK-829  # tested-by: REQ-CHECK-830  # tested-by: REQ-CHECK-833
    def _check(self, files):
        with tempfile.TemporaryDirectory() as d:
            for name, body in files.items():
                _write(os.path.join(d, name), body)
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = R.cmd_check(R.Workspace(reqs, members, d, d), False)
            return code, buf.getvalue()

    def test_invalid_status_errors_and_exits_nonzero(self):  # bug: gate-never-asserted-to-fail  # verifies: ARCH-CHECK-006#CASE-3  # verifies: REQ-CHECK-828#CASE-2
        code, out = self._check({"A-FOO-001.md": REQ.format(
            id="A-FOO-001", status="bogus", layer="feature", extra="", title="T")})
        self.assertIn("invalid status", out)
        self.assertEqual(code, 1)

    def test_invalid_layer_errors(self):  # verifies: ARCH-CHECK-006#CASE-3  # verifies: REQ-CHECK-828#CASE-2
        code, out = self._check({"A-FOO-001.md": REQ.format(
            id="A-FOO-001", status="baseline", layer="bogus", extra="", title="T")})
        self.assertIn("invalid layer", out)
        self.assertEqual(code, 1)

    def test_depends_on_missing_errors(self):  # verifies: ARCH-CHECK-006#CASE-3  # verifies: REQ-CHECK-828#CASE-3
        code, out = self._check({"A-FOO-001.md": REQ.format(
            id="A-FOO-001", status="baseline", layer="feature",
            extra="depends_on: [GHOST-X-999]\n", title="T")})
        self.assertIn("depends_on missing GHOST-X-999", out)
        self.assertEqual(code, 1)

    def test_dangling_tag_errors(self):  # verifies: ARCH-CHECK-006#CASE-1  # verifies: REQ-CHECK-828#CASE-1
        code, out = self._check({"mod.py": tag("GHOST-CAP-001") + "\n"})
        self.assertIn("dangling tag", out)
        self.assertEqual(code, 1)

    def test_confirmed_without_implements_errors(self):  # verifies: ARCH-CHECK-006#CASE-2  # verifies: REQ-CHECK-828#CASE-4
        code, out = self._check({"A-FOO-001.md": REQ.format(
            id="A-FOO-001", status="confirmed", layer="bus", extra="", title="T")})
        self.assertIn("no implements", out)
        self.assertEqual(code, 1)

    def test_test_exempt_suppresses_test_warn(self):
        # verifies: REQ-CHECK-829#CASE-4
        code, out = self._check({
            "A-FOO-001.md": REQ.format(id="A-FOO-001", status="confirmed", layer="bus",
                                       extra="test_exempt: covered by manual QA\n", title="T"),
            "mod.py": tag("A-FOO-001") + "\n"})
        self.assertNotIn("tested-by", out)
        self.assertEqual(code, 0)

    def test_untracked_lock_flagged_then_cleared(self):  # uncommitted-lock gap
        # verifies: REQ-CHECK-830#CASE-5  # verifies: REQ-CHECK-830#CASE-6
        import subprocess as _sp
        with tempfile.TemporaryDirectory() as d:
            reqs_dir = os.path.join(d, "requirements")
            os.makedirs(reqs_dir)
            R.save_lock(reqs_dir, {"REQ-A-001": "abc"})
            _write(os.path.join(reqs_dir, "_memberlock.json"), '{"_schema": 2, "members": {}}')
            # not a git work tree yet -> fail open, no false positive
            self.assertEqual([], R.untracked_locks(reqs_dir))
            for args in (["init", "-q"], ["config", "user.email", "t@t"], ["config", "user.name", "t"]):
                _sp.run(["git", "-C", d, *args], check=True, capture_output=True)
            # lock on disk but untracked -> flagged
            self.assertEqual(["_reqlock.json", "_memberlock.json"],
                             [os.path.basename(p) for p in R.untracked_locks(reqs_dir)])
            # once tracked -> cleared
            _sp.run(["git", "-C", d, "add", "-A"], check=True, capture_output=True)
            self.assertEqual([], R.untracked_locks(reqs_dir))

    def test_update_lock_writes_hashes(self):
        # verifies: REQ-CHECK-833#CASE-1
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "A-FOO-001.md"),
                   REQ.format(id="A-FOO-001", status="baseline", layer="bus", extra="", title="T"))
            reqs = R.load_requirements(d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_check(R.Workspace(reqs, R.scan_members(d, d), d), True)
            self.assertIn("A-FOO-001", R.load_lock(d))

    def test_corrupt_lock_warns_in_check(self):  # bug: corrupt-lock-disables-drift-silently  # verifies: ARCH-CHECK-006#CASE-5  # verifies: REQ-CHECK-830#CASE-4
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "A-FOO-001.md"),
                   REQ.format(id="A-FOO-001", status="baseline", layer="bus", extra="", title="T"))
            _write(os.path.join(d, "_reqlock.json"), "{ not json")
            reqs = R.load_requirements(d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = R.cmd_check(R.Workspace(reqs, R.scan_members(d, d), d), False)
            self.assertIn("unreadable", buf.getvalue())
            self.assertEqual(code, 0)   # corrupt lock is a WARN, never a hard error


class TestLink(unittest.TestCase):  # tested-by: ARCH-TESTLINK-018  # tested-by: REQ-TESTLINK-930  # tested-by: REQ-TESTLINK-931  # tested-by: REQ-TESTLINK-932
    def test_link_problem_missing_file(self):  # verifies: REQ-TESTLINK-930#CASE-2
        self.assertIn("does not exist", R._test_link_problem("/no/such/file_xyz.py"))

    def test_link_problem_real_test_file(self):  # verifies: REQ-TESTLINK-931#CASE-2
        self.assertEqual("", R._test_link_problem(__file__))   # this file has def test_

    def test_link_problem_testless_file(self):  # verifies: REQ-TESTLINK-930#CASE-3
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "notests.py")
            _write(p, "def helper():\n    return 1\n")
            self.assertIn("no test function", R._test_link_problem(p))

    def test_prose_it_call_is_not_a_test(self):  # bug-hunt #6
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "spec.md")
            _write(p, "The engine scans files; it (the parser) returns None.\n")
            self.assertIn("no test function", R._test_link_problem(p))

    def test_js_it_call_is_a_test(self):  # bug-hunt #6  # verifies: REQ-TESTLINK-931#CASE-4
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "spec.test.js")
            _write(p, "it('works', () => { expect(1).toBe(1); });\n")
            self.assertEqual("", R._test_link_problem(p))

    def test_a_typescript_module_file_with_a_call_is_a_test(self):
        # verifies: REQ-TESTLINK-931#CASE-4
        with tempfile.TemporaryDirectory() as d:
            for name in ("cart.test.mts", "cart.test.cts"):
                p = os.path.join(d, name)
                _write(p, "test('works', () => { expect(1).toBe(1); });\n")
                self.assertEqual("", R._test_link_problem(p), name)

    def test_go_test_func_recognized(self):  # bug-hunt #21  # verifies: REQ-TESTLINK-931#CASE-5
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "scan_test.go")
            _write(p, 'package main\nimport "testing"\nfunc TestScan(t *testing.T) {}\n')
            self.assertEqual("", R._test_link_problem(p))

    def test_rust_test_attr_recognized(self):  # bug-hunt #21  # verifies: REQ-TESTLINK-932#CASE-1
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "lib.rs")
            _write(p, "#[cfg(test)]\nmod t {\n  #[test]\n  fn checks() {}\n}\n")
            self.assertEqual("", R._test_link_problem(p))

    def test_py_runner_entry_recognized(self):  # stdlib suites drive checks from run()/main()  # verifies: REQ-TESTLINK-932#CASE-2  # verifies: ARCH-TESTLINK-018#CASE-5
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "test_thing.py")
            _write(p, 'def run():\n    return 0\nif __name__ == "__main__":\n    raise SystemExit(run())\n')
            self.assertEqual("", R._test_link_problem(p))

    def test_py_runner_entry_needs_main_guard(self):  # a bare main()/run() without __main__ is not a test
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "helper.py")
            _write(p, "def main():\n    return 0\n")
            self.assertIn("no test function", R._test_link_problem(p))

    def test_check_warns_warn_only_on_broken_link(self):  # verifies: REQ-TESTLINK-933#CASE-1  # verifies: REQ-TESTLINK-933#CASE-2  # verifies: ARCH-TESTLINK-018#CASE-1  # verifies: ARCH-TESTLINK-018#CASE-4
        with tempfile.TemporaryDirectory() as d:
            reqs = {"REQ-A-001": {"meta": {"status": "confirmed", "layer": "feature"},
                                  "body": "# T\n", "path": os.path.join(d, "REQ-A-001.md")}}
            members = {"REQ-A-001": [("implements", "src/foo.py", 1),
                                     ("tested-by", "tests/missing_test.py", 2)]}
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = R.cmd_check(R.Workspace(reqs, members, d, d), False)
            out = buf.getvalue()
            self.assertEqual(code, 0)                              # warn-only -> still passes
            named = [ln for ln in out.splitlines() if "tests/missing_test.py" in ln]
            self.assertEqual(1, len(named), out)
            self.assertTrue(named[0].startswith("WARN"), named[0])
            self.assertIn("REQ-A-001: tested-by tests/missing_test.py does not exist", named[0])


class AcVerify(unittest.TestCase):  # tested-by: ARCH-ACVERIFY-019  # tested-by: REQ-ACVERIFY-821  # tested-by: REQ-ACVERIFY-822
    def _check(self, files):
        with tempfile.TemporaryDirectory() as d:
            for name, body in files.items():
                _write(os.path.join(d, name), body)
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = R.cmd_check(R.Workspace(reqs, members, d, d), False)
            return code, buf.getvalue()

    def _req(self, acceptance, impl=True, tested=True):
        body = "---\nid: A-FOO-001\nstatus: confirmed\nlayer: bus\n---\n\n" + \
               _ac_body(acceptance=acceptance)
        files = {"A-FOO-001.md": body}
        code = "x=1\n"
        if impl:
            code += "# {}: A-FOO-001\n".format("implements")
        if tested:
            code += "# {}: A-FOO-001\ndef test_x():\n    pass\n".format("tested" + "-by")
        files["mod.py"] = code
        return files

    def test_scan_ac_verifies_parses_tag(self):  # verifies: ARCH-ACVERIFY-019#CASE-1  # verifies: REQ-ACVERIFY-821#CASE-1
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "t.py"), v_tag("REQ-X-001", "AC-1") + "\n")
            cover = R.scan_ac_verifies(d, d)
            self.assertIn("REQ-X-001", cover)
            self.assertIn("AC-1", cover["REQ-X-001"])

    def test_scan_ac_verifies_requires_ac_suffix(self):  # verifies: REQ-ACVERIFY-821#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "t.py"), "# {}: REQ-X-001\n".format(_VERIFY_ROLE))  # no #AC
            self.assertEqual(R.scan_ac_verifies(d, d), {})

    def test_one_tag_may_list_several_cases(self):  # verifies: REQ-ACVERIFY-821#CASE-5
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "t.py"),
                   v_tag("REQ-X-001", "CASE-3") + ", REQ-Y-002#CASE-4 , REQ-X-001#AC-5, note\n")
            cover = R.scan_ac_verifies(d, d)
            self.assertEqual({k: sorted(v) for k, v in cover.items()},
                             {"REQ-X-001": ["AC-5", "CASE-3"], "REQ-Y-002": ["CASE-4"]})
            self.assertEqual(R.scan_all(d, d)[1], cover)

    def test_labeled_acs_extracts_labels(self):
        body = _ac_body(acceptance="AC-1\n  Given a\nAC-2\n  Given b")
        self.assertEqual(R._labeled_acs(body), ["AC-1", "AC-2"])

    def test_labeled_acs_empty_on_bullet_acs(self):
        body = _ac_body(acceptance="- a bullet criterion.\n- another one.")
        self.assertEqual(R._labeled_acs(body), [])

    def test_partial_coverage_warns_the_uncovered(self):  # verifies: ARCH-ACVERIFY-019#CASE-1  # verifies: REQ-ACVERIFY-821#CASE-1  # verifies: REQ-ACVERIFY-821#CASE-4  # verifies: REQ-ACVERIFY-823#CASE-3
        files = self._req("AC-1\n  Given a\n  Then b\nAC-2\n  Given c\n  Then d")
        files["mod.py"] += v_tag("A-FOO-001", "AC-1") + "\n"   # only AC-1 covered
        code, out = self._check(files)
        self.assertIn("1/2 automatable criteria", out)         # ONE aggregated line
        self.assertIn("missing AC-2", out)
        self.assertNotIn("missing AC-1", out)
        self.assertEqual(code, 0)                              # warn-only

    def test_partial_coverage_is_one_warning_not_one_per_criterion(self):  # verifies: REQ-ACVERIFY-821#CASE-3
        # partial adoption must not cost more than adopting nothing (feedback 10b):
        # four uncovered criteria produce ONE line, not four.
        files = self._req("\n".join("AC-{0}\n  Given a{0}\n  Then b{0}".format(i)
                                    for i in range(1, 6)))
        files["mod.py"] += v_tag("A-FOO-001", "AC-1") + "\n"
        _, out = self._check(files)
        self.assertEqual(out.count("automatable criteria"), 1)
        self.assertIn("missing AC-2, AC-3, AC-4, AC-5", out)

    def test_a_repeated_label_is_one_criterion(self):  # verifies: REQ-ACVERIFY-821#CASE-3  # verifies: REQ-ACVERIFY-821#CASE-4
        files = self._req("AC-1\n  Given a\n  Then b\nAC-2\n  Given c\n  Then d\n"
                          "AC-2\n  Given e\n  Then f")
        files["mod.py"] += v_tag("A-FOO-001", "AC-1") + "\n"
        _, out = self._check(files)
        self.assertIn("1/2 automatable criteria", out)
        self.assertIn("missing AC-2", out)
        self.assertNotIn("AC-2, AC-2", out)

    def test_manual_criteria_excluded_from_per_ac_warning(self):  # verifies: ARCH-ACVERIFY-019#CASE-5  # verifies: REQ-ACVERIFY-822#CASE-3
        # `verifiable by: inspection` can never carry a `verifies:` tag — counting it
        # produces a warning nobody can ever clear (feedback 10a).
        files = self._req("AC-1  <!-- verifiable by: automated test -->\n  Given a\n  Then b\n"
                          "AC-2  <!-- verifiable by: inspection -->\n  Given c\n  Then d")
        files["mod.py"] += v_tag("A-FOO-001", "AC-1") + "\n"
        _, out = self._check(files)
        self.assertNotIn("automatable criteria", out)

    def test_unedited_template_marker_is_not_manual(self):
        # the template ships `automated test | manual | inspection | load test`; an
        # author who never chose has not declared the criterion unautomatable.
        body = _ac_body(acceptance="AC-1  <!-- verifiable by: automated test | manual | "
                                   "inspection | load test -->\n  Given a\n  Then b")
        self.assertEqual(R._automatable_acs(body), ["AC-1"])


    def test_full_coverage_silent(self):  # verifies: ARCH-ACVERIFY-019#CASE-2
        files = self._req("AC-1\n  Given a\n  Then b\nAC-2\n  Given c\n  Then d")
        files["mod.py"] += v_tag("A-FOO-001", "AC-1") + "\n" + v_tag("A-FOO-001", "AC-2") + "\n"
        _, out = self._check(files)
        self.assertNotIn("automatable criteria", out)

    def test_no_verify_tags_is_optin_silent(self):  # verifies: ARCH-ACVERIFY-019#CASE-3  # verifies: REQ-ACVERIFY-822#CASE-1
        files = self._req("AC-1\n  Given a\n  Then b\nAC-2\n  Given c\n  Then d")  # zero verifies tags
        _, out = self._check(files)
        self.assertNotIn("automatable criteria", out)

    def test_bullet_acs_exempt(self):  # verifies: ARCH-ACVERIFY-019#CASE-4  # verifies: REQ-ACVERIFY-822#CASE-2
        files = self._req("- a bullet criterion.\n- another one.")
        files["mod.py"] += v_tag("A-FOO-001", "AC-1") + "\n"   # tag present but ACs unlabelled
        _, out = self._check(files)
        self.assertNotIn("automatable criteria", out)


class AcCoverageEmission(unittest.TestCase):  # tested-by: ARCH-ACVERIFY-019  # tested-by: REQ-ACVERIFY-823
    """`clauses`/`covered`/`gap` are emitted by the ENGINE or not at all. The viewer
    used to invent them (clauses = contract-line count, covered = all-or-nothing),
    so a requirement with three real tests rendered "0 / 8 clauses covered"."""

    def _node(self, acceptance, cover):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "A-FOO-001.md"),
                   "---\nid: A-FOO-001\nstatus: confirmed\nlayer: bus\n---\n\n"
                   + _ac_body(acceptance=acceptance))
            reqs = R.load_requirements(d)
            return R._build_map_data(reqs, {}, {"A-FOO-001": cover})["nodes"][0]

    def test_absent_when_no_verifies_tag_adopted(self):  # verifies: REQ-ACVERIFY-823#CASE-1
        node = self._node("AC-1\n  Given a\nAC-2\n  Given b", {})
        self.assertNotIn("clauses", node)
        self.assertNotIn("covered", node)

    def test_absent_for_unlabelled_bullet_acs(self):
        node = self._node("- one.\n- two.", {"AC-1": [("t.py", 1)]})
        self.assertNotIn("clauses", node)

    def test_partial_coverage_emitted_with_gap(self):  # verifies: ARCH-ACVERIFY-019#CASE-6  # verifies: REQ-ACVERIFY-823#CASE-1  # verifies: REQ-ACVERIFY-823#CASE-2
        node = self._node("AC-1\n  Given a\nAC-2\n  Given b", {"AC-1": [("t.py", 1)]})
        self.assertEqual((node["clauses"], node["covered"]), (2, 1))
        self.assertIn("AC-2", node["gap"])

    def test_full_coverage_has_no_gap(self):  # verifies: REQ-ACVERIFY-823#CASE-2
        node = self._node("AC-1\n  Given a", {"AC-1": [("t.py", 1)]})
        self.assertEqual((node["clauses"], node["covered"]), (1, 1))
        self.assertNotIn("gap", node)

    def test_manual_criteria_not_counted_as_clauses(self):  # verifies: ARCH-ACVERIFY-019#CASE-5
        node = self._node("AC-1\n  Given a\nAC-2  <!-- verifiable by: inspection -->\n  Given b",
                          {"AC-1": [("t.py", 1)]})
        self.assertEqual((node["clauses"], node["covered"]), (1, 1))


class ImplExemptLayers(unittest.TestCase):  # tested-by: ARCH-TRACE-020  # tested-by: ARCH-PROMOTE-011  # tested-by: REQ-TRACE-935
    """`confirm` refused a `layer: need` the gate, `health` and the risk map all
    exempt — so this repo's own SYS-SSOT-001 could only become confirmed by editing
    the file around the command. One predicate now answers for all four."""

    def test_gate_does_not_error_on_confirmed_aggregate(self):  # verifies: ARCH-TRACE-020#CASE-5  # verifies: REQ-TRACE-935#CASE-1
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "REQ-AGG-003.md"),
                   REQ.format(id="REQ-AGG-003", status="confirmed", layer="aggregate",
                              extra="depends_on: [REQ-A-001]\n", title="Agg"))
            _write(os.path.join(d, "REQ-A-001.md"),
                   REQ.format(id="REQ-A-001", status="confirmed", layer="feature", extra="", title="A"))
            _write(os.path.join(d, "a.py"), tag("REQ-A-001") + "\n")
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            self.assertEqual(R._link_sync_errors(reqs, members), [])

    def test_gate_warns_on_an_aggregate_covered_by_nothing(self):  # verifies: REQ-TRACE-935#CASE-2
        """An aggregate is exempt from implements and tested-by because its
        `depends_on` covers it. An empty list claims the exemption and supplies
        nothing. The `confirm` verb refused this until v5.0.0 folded it away; nothing
        replaced the guard, and a confirmed aggregate with `depends_on: []` passed the
        gate silently until RM031."""
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "REQ-AGG-004.md"),
                   REQ.format(id="REQ-AGG-004", status="confirmed", layer="aggregate",
                              extra="depends_on: []\n", title="Empty agg"))
            reqs = R.load_requirements(d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = R.cmd_check(R.Workspace(reqs, {}, d, d), False)
        out = buf.getvalue()
        self.assertIn("RM031", out)
        self.assertIn("REQ-AGG-004", out)
        self.assertEqual(rc, 0, "RM031 is a warning, never a build failure")

    def test_aggregate_is_not_flagged_unimplemented_by_risk(self):
        node = {"status": "confirmed", "layer": "aggregate", "members": [],
                "verify": [], "test_exempt": None}
        self.assertNotIn("unimplemented", R._risk_signals(node))


class ShellTestedBy(unittest.TestCase):  # tested-by: ARCH-TESTLINK-018  # tested-by: REQ-TESTLINK-932
    """Four real bash suites warned forever because no pattern matched shell."""

    def test_bash_function_recognized(self):  # verifies: REQ-TESTLINK-932#CASE-3  # verifies: ARCH-TESTLINK-018#CASE-6
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "checks.sh")
            _write(p, "#!/usr/bin/env bash\ntest_backup_runs() {\n  [ -f x ]\n}\n")
            self.assertEqual(R._test_link_problem(p), "")

    def test_bats_case_recognized(self):  # verifies: REQ-TESTLINK-932#CASE-3
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "suite.bats")
            _write(p, '@test "restore drill" {\n  run ./restore\n}\n')
            self.assertEqual(R._test_link_problem(p), "")

    def test_test_sh_naming_convention_accepted(self):  # verifies: REQ-TESTLINK-932#CASE-4
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "backup-check.test.sh")
            _write(p, "#!/bin/sh\n./backup-check --dry-run || exit 1\n")
            self.assertEqual(R._test_link_problem(p), "")


    def test_bare_test_sh_name_recognized(self):  # bug: sh-test-name-re-bare-test
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "test.sh")
            _write(p, "#!/bin/sh\n./run-checks --dry-run\n")
            self.assertEqual(R._test_link_problem(p), "")

    def test_bare_tests_sh_name_recognized(self):  # bug: sh-test-name-re-bare-test
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "tests.sh")
            _write(p, "#!/bin/sh\n./run-checks --dry-run\n")
            self.assertEqual(R._test_link_problem(p), "")


class GoogleTestTestedBy(unittest.TestCase):  # tested-by: ARCH-TESTLINK-018  # tested-by: REQ-TESTLINK-932
    """A C++ suite declares its tests with GoogleTest macros, which no other pattern
    matched, so every C++ tested-by link warned."""

    def test_googletest_macros_recognized(self):  # verifies: REQ-TESTLINK-932#CASE-5
        bodies = ("TEST(Widget, Closes) {\n  EXPECT_TRUE(close());\n}\n",
                  "TEST_F(WidgetFixture, Stops) {\n  ASSERT_EQ(0, stop());\n}\n",
                  "TEST_P(WidgetParam, Retries) {}\n",
                  "TYPED_TEST(WidgetTyped, Opens) {}\n",
                  "TYPED_TEST_P(WidgetTypedP, Opens) {}\n")
        with tempfile.TemporaryDirectory() as d:
            for i, body in enumerate(bodies):
                p = os.path.join(d, "widget_test{}.cpp".format(i))
                _write(p, '#include <gtest/gtest.h>\n' + body)
                self.assertEqual(R._test_link_problem(p), "", body)

    def test_mock_only_header_is_not_a_test(self):  # verifies: REQ-TESTLINK-932#CASE-6
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "mock_widget.h")
            _write(p, "class MockWidget : public Widget {\n"
                      " public:\n  MOCK_METHOD(int, close, (), (override));\n};\n")
            self.assertIn("no test function", R._test_link_problem(p))

    def test_lowercase_test_call_in_cpp_is_not_a_test(self):  # verifies: REQ-TESTLINK-932#CASE-6
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "widget.cpp")
            _write(p, "int run() { return self_test(1) + MY_TEST(2); }\n")
            self.assertIn("no test function", R._test_link_problem(p))


class CTestMarkers(unittest.TestCase):  # tested-by: ARCH-TESTLINK-018  # tested-by: REQ-TESTLINK-1223
    """Every C suite but a GoogleTest one warned, because it registers its tests by a macro."""

    BODIES = ("void test_a(void) {}\nint main(void) {\n  RUN_TEST(test_a);\n}\n",
              "const struct CMUnitTest t[] = {cmocka_unit_test(adds)};\n",
              "const struct CMUnitTest t[] = {\n  cmocka_unit_test_setup(adds, up)};\n",
              "START_TEST(adds)\n{\n}\nEND_TEST\n",
              'TEST_CASE("adds", "[x]") {\n}\n',
              'static void all(void) {\n  UtTest_Add(A, 0, 0, "A");\n}\n',
              "void UtTest_Setup(void) {\n  ADD_TEST(A);\n}\n")

    def _problem(self, name, body):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, name)
            _write(p, body)
            return R._test_link_problem(p)

    def test_each_framework_passes(self):  # verifies: REQ-TESTLINK-1223#CASE-1
        for body in self.BODIES:
            self.assertEqual(self._problem("a_checks.c", body), "", body)

    def test_a_marker_in_another_language_does_not(self):  # verifies: REQ-TESTLINK-1223#CASE-2
        for body in self.BODIES:
            self.assertIn("no test function", self._problem("notes.md", body), body)

    def test_c_code_with_no_test_still_warns(self):  # verifies: REQ-TESTLINK-1223#CASE-3
        for body in ("int run(void) { return MY_RUN_TEST(1); }\n",
                     "/* RUN_TEST(a) is missing */\nint f(void) { return 0; }\n",
                     "// START_TEST(a)\nint f(void) { return 0; }\n",
                     "#define RUN_TEST(f) f()\n"):
            self.assertIn("no test function", self._problem("app.c", body), body)


class LanguageTestMarkers(unittest.TestCase):  # tested-by: ARCH-TESTLINK-018  # tested-by: REQ-TESTLINK-1166  # tested-by: REQ-TESTLINK-1224
    """Tags are read in Kotlin, Java, C#, Swift and Scala files, but no pattern knew
    how those languages declare a test, so every such tested-by link warned."""

    def _problems(self, name, bodies):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, name)
            for body in bodies:
                _write(p, body)
                yield body, R._test_link_problem(p)

    def _accepts(self, name, *bodies):
        for body, problem in self._problems(name, bodies):
            self.assertEqual(problem, "", body)

    def _refuses(self, name, *bodies):
        for body, problem in self._problems(name, bodies):
            self.assertIn("no test function", problem, body)

    def test_jvm_annotations(self):  # verifies: REQ-TESTLINK-1166#CASE-1
        kotlin = ("class CartTest {\n    @Test\n    fun an_empty_cart_costs_nothing() {}\n}\n",
                  "class CartTest {\n    @Test fun `an empty cart costs nothing`() {}\n}\n",
                  "    @DisplayName(\"empty\") @org.junit.jupiter.api.Test\n    fun empty() {}\n")
        self._accepts("CartTest.kt", *kotlin)
        self._accepts("CartTest.kts", *kotlin)
        self._accepts("CartTest.java", *(
            "class CartTest {\r\n  @" + a + "\r\n  void empty() {}\r\n}\r\n" for a in (
                "Test", "Test(timeout = 5)", "ParameterizedTest", "RepeatedTest(3)",
                "TestFactory", "TestTemplate")))

    def test_dotnet_attributes(self):  # verifies: REQ-TESTLINK-1166#CASE-2
        self._accepts("CartTests.cs", *(
            "public class CartTests {\n    [" + a + "]\n    public void Empty() {}\n}\n" for a in (
                "Fact", "Fact(Skip = \"slow\")", "Theory, InlineData(1)", "Trait(\"a\", \"b\"), Fact",
                "Xunit.Fact", "Test", "TestCase(1)", "TestCaseSource(nameof(Rows))",
                "TestMethod", "DataTestMethod")))

    def test_swift_functions_and_attribute(self):  # verifies: REQ-TESTLINK-1166#CASE-3
        self._accepts("CartTests.swift",
                      "final class CartTests: XCTestCase {\n    func testEmptyCart() {}\n}\n",
                      "    @MainActor override func testEmptyCart() async throws {}\n",
                      "@Test(\"empty cart\") func emptyCart() {}\n")
        self._refuses("CartTests.swift", "func testCart(items: Int) -> Cart { Cart() }\n",
                      "func makeCart() {}\n")

    def test_scala_calls_and_annotation(self):  # verifies: REQ-TESTLINK-1166#CASE-4
        self._accepts("CartTest.scala", "  test(\"empty\") { assert(true) }\n",
                      "  it(\"is empty\") { assert(true) }\n",
                      "  property(\"sum\") = forAll { (n: Int) => n == n }\n",
                      "  @Test\n  def emptyCart(): Unit = ()\n")

    def test_kotlin_spec_classes(self):  # verifies: REQ-TESTLINK-1224#CASE-1
        self._accepts("CartSpec.kt", *(
            "class CartSpec : " + spec for spec in (
                'StringSpec({\n    "an empty cart is free" {\n    }\n})\n',
                'StringSpec({ "an empty cart is free" { } })\n',
                'FunSpec({\n    test("empty").config(enabled = true) {\n    }\n})\n',
                'DescribeSpec({\n    describe("cart") {\n        it("is empty") { }\n    }\n})\n',
                'BehaviorSpec({\n    given("a cart") {\n        then("it is empty") { }\n    }\n})\n',
                'FreeSpec({\n    "cart" - {\n        "is empty" { }\n    }\n})\n',
                'WordSpec({\n    "cart" should {\n        "be empty" { }\n    }\n})\n',
                'FeatureSpec({\n    feature("cart") {\n        scenario("empty") { }\n    }\n})\n',
                'ExpectSpec({\n    expect("empty") { }\n})\n',
                'ShouldSpec() {\n    init {\n        should("be empty") { }\n    }\n}\n')),
            'object CartSpec : Spek({\r\n    describe("cart") {\r\n        it("is empty") { }\r\n    }\r\n})\r\n',
            'class CartSpec(\n    val db: Db,\n) : io.kotest.core.spec.style.FunSpec({\n    test("a") { }\n})\n')
        self._refuses("CartSpec.kt", "class CartSpec : StringSpec({\n})\n",
                      'class Page {\n    fun show() {\n        "div" { }\n    }\n}\n',
                      '// class A : StringSpec({\nclass Page {\n    "div" { }\n}\n')

    def test_scala_sentences(self):  # verifies: REQ-TESTLINK-1224#CASE-2
        self._accepts("CartSpec.scala", *("class CartSpec {\n  " + line + "\n}\n" for line in (
            '"A cart" should "be empty" in { }', 'it should "be empty" in { }',
            '"A cart" can "be empty" in { }', 'they should "be empty" in { }',
            '"A cart" must "be empty" taggedAs(Slow) in { }', '"be empty" in { }')))
        self._refuses("Cart.scala", 'class Cart {\n  // it should "be empty" in { }\n}\n',
                      'class Cart {\n  "A cart" should "be empty" ignore { }\n}\n')

    def test_a_marker_after_other_attributes_on_its_line(self):
        # verifies: REQ-TESTLINK-1166#CASE-1  # verifies: REQ-TESTLINK-1166#CASE-2
        # verifies: REQ-TESTLINK-1166#CASE-3  # verifies: REQ-TESTLINK-1166#CASE-4
        self._accepts("CartTest.kt", '@DisplayName("empty (new)") @Test fun empty() {}\n')
        self._accepts("CartTests.cs", '    [Trait("a", "b")] [Fact]\n',
                      '    [Trait("a", "b")][Theory, InlineData(1)]\n',
                      '    [Trait("a", "b[0]")] [Fact]\n', '    [Trait("a", "b (c)"), Fact]\n')
        self._accepts("CartTests.swift", "    @MainActor @Test func empty() {}\n",
                      "    @available(iOS 16, *) @Test func empty() {}\n",
                      "    @available(iOS 16, *) func testEmpty() {}\n",
                      "    override @objc func testEmpty() {}\n")
        self._accepts("CartTest.scala", "  @Ignore @Test def empty(): Unit = ()\n")
        self._refuses("CartTests.cs", "    [Trait] int First() => rows[Test];\n")
        self._refuses("CartTests.swift", "// call it @Test\nlet a = @Test\n")

    def test_a_utf16_file_is_read_as_the_scan_reads_it(self):
        # verifies: REQ-TESTLINK-1166#CASE-2  # verifies: REQ-TESTLINK-930#CASE-3
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "CartTests.cs")
            with open(p, "wb") as f:
                f.write("    [Fact]\n".encode("utf-16"))
            self.assertEqual("", R._test_link_problem(p))
            with open(p, "wb") as f:
                f.write("int a;\n".encode("utf-16"))
            self.assertIn("no test function", R._test_link_problem(p))

    def test_a_mention_is_not_a_test(self):  # verifies: REQ-TESTLINK-1166#CASE-5
        jvm = ("import org.junit.Test\n\n// @Test goes here\n/**\n * @Test\n */\n"
               "class Cart {\n    @TestOnly fun reset() {}\n}\n")
        self._refuses("Cart.kt", jvm, "class Cart {\n    fun total() = 0\n}\n")
        self._refuses("Cart.java", jvm)
        self._refuses("Cart.cs", "using Xunit;\n// [Fact]\n[Testable]\npublic class Cart {\n"
                                 "    int First() => rows[Test];\n}\n")
        self._refuses("Cart.scala", "class Cart { val latest = 1 } // test(x)\n")
        for name, marker in (("a.kt", "@Test"), ("a.java", "@Test"), ("a.cs", "[Fact]"),
                             ("a.swift", "func testCart()"), ("a.scala", 'test("empty") { }')):
            self._refuses(name, "/*\n    " + marker + "\n*/\n", "/* open\n" + marker + "\n",
                          'let a = """\n' + marker + '\n"""\n')
            # what only looks like the start of a comment or a string hides nothing
            self._accepts(name, "/* old */ " + marker + "\n", 'let a = "/*"\n' + marker + "\n",
                          "let a = '\"'; let b = \"/*\"\n" + marker + "\n",
                          "// see src/**\n" + marker + "\n")

    def test_markers_count_only_under_their_extension(self):  # verifies: REQ-TESTLINK-1166#CASE-6
        for name in ("notes.md", "cart.py"):
            self._refuses(name, "@Test\n[Fact]\nfunc testCart()\ntest(\"empty\")\n")

    def test_a_long_file_without_a_test_is_read_quickly(self):
        bodies = {"a.kt": "@A " * 60000, "b.cs": "[A, " * 50000 + "\n" + "[" + "a.b, " * 40000,
                  "c.swift": "word " * 40000 + "\n" * 40000, "d.scala": " " * 200000,
                  "e.kt": "class A : FunSpec({\n" * 2000, "f.kt": "a: " * 40000,
                  "g.scala": '"a" should ' * 20000}
        start = time.perf_counter()
        for name, body in bodies.items():
            self._refuses(name, body)
        self.assertLess(time.perf_counter() - start, 5.0)

    def test_the_gate_is_silent_on_a_tagged_junit_file(self):  # verifies: REQ-TESTLINK-1166#CASE-7
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "A-FOO-001.md"),
                   "---\nid: A-FOO-001\nstatus: confirmed\nlayer: bus\n---\n\n" + _ac_body())
            _write(os.path.join(d, "Cart.kt"), tag("A-FOO-001").replace("#", "//") + "\nclass Cart\n")
            _write(os.path.join(d, "CartTest.kt"), tb_tag("A-FOO-001").replace("#", "//")
                   + "\nclass CartTest {\n    @Test\n    fun empty() {}\n}\n")
            members = R.scan_members(d, d)
            self.assertTrue(any("CartTest.kt" in str(m) for m in members["A-FOO-001"]), members)
            buf = io.StringIO()
            with redirect_stdout(buf), redirect_stderr(io.StringIO()):
                R.cmd_check(R.Workspace(R.load_requirements(d), members, d, d), False, False)
            self.assertNotIn("contains no test function", buf.getvalue())


class TestLinkOnDraft(unittest.TestCase):  # tested-by: ARCH-TESTLINK-018  # tested-by: REQ-TESTLINK-930  # tested-by: REQ-TESTLINK-933
    """A tested-by pointing at a non-test file is wrong the day it is written; the
    check ran only on `confirmed`, so a draft-only corpus audited nothing."""

    def _check(self, status, strict=False):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "A-FOO-001.md"),
                   "---\nid: A-FOO-001\nstatus: {}\nlayer: bus\n---\n\n".format(status)
                   + _ac_body())
            _write(os.path.join(d, "widget.py"), tag("A-FOO-001") + "\n" + tb_tag("A-FOO-001")
                   + "\ndef render():\n    return 1\n")
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf), redirect_stderr(io.StringIO()):
                code = R.cmd_check(R.Workspace(reqs, members, d, d), False, strict)
            return code, buf.getvalue()

    def test_draft_link_to_non_test_file_warns(self):  # verifies: REQ-TESTLINK-930#CASE-1
        code, out = self._check("draft")
        self.assertIn("contains no test function", out)
        self.assertEqual(code, 0)                       # warn-only

    def test_draft_link_problem_is_not_strict_promoted(self):  # verifies: REQ-TESTLINK-933#CASE-3  # verifies: ARCH-TESTLINK-018#CASE-7
        # a draft-heavy consumer running `gate --strict` must not start failing
        code, out = self._check("draft", strict=True)
        self.assertEqual(code, 0)
        self.assertIn("WARN", out)

    def test_confirmed_link_problem_still_fails_under_strict(self):  # verifies: REQ-TESTLINK-933#CASE-3
        code, _ = self._check("confirmed", strict=True)
        self.assertEqual(code, 1)

    def test_confirmed_link_to_non_test_file_warns(self):  # verifies: ARCH-TESTLINK-018#CASE-3
        code, out = self._check("confirmed")
        self.assertIn("A-FOO-001: tested-by widget.py contains no test function", out)
        self.assertEqual(code, 0)


class ListWhereOneValueBelongs(unittest.TestCase):  # tested-by: ARCH-PARSE-001, ARCH-MAP-007
    def test_it_is_named_or_read_and_never_a_traceback(self):
        for key, code in (("status", 1), ("layer", 1), ("level", 1), ("form", 1),
                          ("area", 0), ("priority", 0)):
            with self.subTest(key), tempfile.TemporaryDirectory() as d:
                meta = dict({"status": "draft", "layer": "bus"}, **{key: "[one, two]"})
                _write(os.path.join(d, "A-FOO-001.md"), "---\nid: A-FOO-001\n" + "".join(
                    "{}: {}\n".format(*kv) for kv in meta.items()) + "---\n\n" + _ac_body())
                buf = io.StringIO()
                with redirect_stdout(buf), redirect_stderr(io.StringIO()):
                    rc = R.cmd_check(R.Workspace.load(d, d), False)
                    R.cmd_map(R.Workspace.load(d, d), d)
                    R.cmd_next(R.Workspace.load(d, d), False)
                self.assertEqual(code, rc, buf.getvalue())
                self.assertEqual(bool(code), "invalid {} '[one, two]'".format(key) in buf.getvalue())


class GateMapFreshness(unittest.TestCase):  # tested-by: ARCH-MAP-007  # tested-by: REQ-MAP-871
    """`gate` said nothing about a stale committed map, so a consumer running only
    `gate` before committing found out from a red CI run (twice, in one repo)."""

    def _gate(self, d):
        reqs = R.load_requirements(d)
        members = R.scan_members(d, d)
        buf = io.StringIO()
        with redirect_stdout(buf), redirect_stderr(io.StringIO()):
            self.rc = R.cmd_check(R.Workspace(reqs, members, d, d), False)
        return buf.getvalue()

    def _seed(self, d):
        _write(os.path.join(d, "A-FOO-001.md"),
               "---\nid: A-FOO-001\nstatus: confirmed\nlayer: bus\n---\n\n" + _ac_body())
        _write(os.path.join(d, "a.py"), tag("A-FOO-001") + "\n")

    def test_fresh_map_is_silent(self):
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            reqs, members = R.load_requirements(d), R.scan_members(d, d)
            with redirect_stdout(io.StringIO()):
                R.cmd_map(R.Workspace(reqs, members, d), d)
            self.assertNotIn("committed map is stale", self._gate(d))

    def test_stale_map_warns(self):  # verifies: REQ-MAP-871#CASE-6
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            reqs, members = R.load_requirements(d), R.scan_members(d, d)
            with redirect_stdout(io.StringIO()):
                R.cmd_map(R.Workspace(reqs, members, d), d)
            _write(os.path.join(d, "A-FOO-002.md"),      # registry changed, map not regenerated
                   "---\nid: A-FOO-002\nstatus: draft\nlayer: bus\n---\n\n" + _ac_body())
            with open(os.path.join(d, "_map.json"), encoding="utf-8") as f:
                before = f.read()
            out = self._gate(d)
            self.assertIn("committed map is stale", out)
            self.assertIn("_map.json", out)
            self.assertEqual(0, self.rc)                 # the rule warns; the map check fails
            with open(os.path.join(d, "_map.json"), encoding="utf-8") as f:
                self.assertEqual(before, f.read())       # the gate never rewrites it

    def test_only_a_map_git_tracks_is_compared(self):  # verifies: REQ-MAP-871#CASE-6
        engine = os.path.join(os.path.dirname(os.path.abspath(R.__file__)), "reqmap.py")

        def run(*args):
            return subprocess.run(list(args), cwd=d, capture_output=True, text=True,
                                  encoding="utf-8", timeout=300)

        def gate():
            r = run(sys.executable, "-X", "utf8", engine, "gate")
            return r.returncode, r.stdout
        with tempfile.TemporaryDirectory() as d:
            rd = os.path.join(d, "requirements")
            self._seed(rd)
            _write(os.path.join(d, "app.py"), tag("A-FOO-001") + "\n")
            run("git", "init", "-q")
            run(sys.executable, "-X", "utf8", engine, "sync")
            path = os.path.join(rd, "A-FOO-001.md")
            with open(path, encoding="utf-8") as f:
                text = f.read()
            _write(path, text.replace("layer: bus", "layer: feature"))
            rc, out = gate()
            self.assertEqual(0, rc, out)
            self.assertNotIn("map is stale", out)
            self.assertIn("no committed map to check", out)
            run("git", "add", "requirements/_map.json")
            rc, out = gate()
            self.assertEqual(1, rc, out)
            self.assertIn("map is stale: _map.json", out)
            self.assertNotIn("_map.md", out)

    def test_absent_map_is_not_stale(self):
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            self.assertNotIn("committed map is stale", self._gate(d))




class DependsOnCycles(unittest.TestCase):  # tested-by: ARCH-CHECK-006  # tested-by: REQ-CHECK-831
    """A cycle makes the layering claim false, and nothing looked for one — it showed
    up as a 71,000px-wide viewer canvas on a real 59-requirement corpus."""

    def _req(self, rid, deps):
        return REQ.format(id=rid, status="confirmed", layer="feature",
                          extra="depends_on: [{}]\n".format(", ".join(deps)), title=rid)

    def _load(self, d, graph):
        for rid, deps in graph.items():
            _write(os.path.join(d, rid + ".md"), self._req(rid, deps) + "\n" + _ac_body())
            _write(os.path.join(d, rid.lower().replace("-", "_") + ".py"), tag(rid) + "\n")
        return R.load_requirements(d)

    def test_no_cycle_reports_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            reqs = self._load(d, {"A-X-001": ["A-X-002"], "A-X-002": [], "A-X-003": ["A-X-002"]})
            self.assertEqual(R._dependency_cycles(reqs), [])

    def test_two_node_cycle_found(self):
        with tempfile.TemporaryDirectory() as d:
            reqs = self._load(d, {"A-X-001": ["A-X-002"], "A-X-002": ["A-X-001"]})
            cycles = R._dependency_cycles(reqs)
            self.assertEqual(len(cycles), 1)
            self.assertEqual(cycles[0][0], cycles[0][-1])          # closes where it opened
            self.assertEqual(set(cycles[0]), {"A-X-001", "A-X-002"})

    def test_longer_cycle_reported_once(self):
        with tempfile.TemporaryDirectory() as d:
            reqs = self._load(d, {"A-X-001": ["A-X-002"], "A-X-002": ["A-X-003"],
                                  "A-X-003": ["A-X-001"], "A-X-004": ["A-X-001"]})
            cycles = R._dependency_cycles(reqs)
            self.assertEqual(len(cycles), 1)
            self.assertEqual(len(cycles[0]), 4)                    # 3 nodes + the repeat

    def test_dangling_dependency_is_not_a_cycle(self):
        with tempfile.TemporaryDirectory() as d:
            reqs = self._load(d, {"A-X-001": ["GHOST-X-999"]})
            self.assertEqual(R._dependency_cycles(reqs), [])

    def test_self_dependency_is_a_cycle(self):
        with tempfile.TemporaryDirectory() as d:
            reqs = self._load(d, {"A-X-001": ["A-X-001"]})
            self.assertEqual(len(R._dependency_cycles(reqs)), 1)

    def test_gate_warns_and_does_not_error(self):
        # verifies: ARCH-CHECK-006#CASE-6  # verifies: REQ-CHECK-831#CASE-3
        with tempfile.TemporaryDirectory() as d:
            self._load(d, {"A-X-001": ["A-X-002"], "A-X-002": ["A-X-001"]})
            reqs, members = R.load_requirements(d), R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf), redirect_stderr(io.StringIO()):
                code = R.cmd_check(R.Workspace(reqs, members, d, d), False)
            out = buf.getvalue()
            self.assertIn("depends_on cycle", out)
            self.assertIn("A-X-001 -> A-X-002 -> A-X-001", out)
            self.assertEqual(code, 0)                              # warn-only

    def test_strict_does_not_promote_the_cycle_warning(self):  # verifies: REQ-CHECK-831#CASE-4
        # a consumer whose corpus has a cycle must not see a green CI turn red on upgrade
        with tempfile.TemporaryDirectory() as d:
            self._load(d, {"A-X-001": ["A-X-002"], "A-X-002": ["A-X-001"]})
            reqs, members = R.load_requirements(d), R.scan_members(d, d)
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                code = R.cmd_check(R.Workspace(reqs, members, d, d), False, True)
            self.assertEqual(code, 0)


class SyncMapNotRegenerated(unittest.TestCase):  # tested-by: ARCH-CHECK-006  # tested-by: REQ-CHECK-1133
    """`sync` writes the map whatever the gate's verdict: a first check of an existing
    repository fails, and that is when its map is read. The exit code stays the gate's."""

    def _sync(self, d):
        old_argv, err = sys.argv, io.StringIO()
        sys.argv = ["reqmap", "sync", "--root", d, "--code", d]
        try:
            with redirect_stdout(io.StringIO()), redirect_stderr(err):
                rc = R.main()
        finally:
            sys.argv = old_argv
        return rc, err.getvalue()

    def _seed(self, d, reqs_dir):
        _write(os.path.join(reqs_dir, "A-FOO-001.md"),
               "---\nid: A-FOO-001\nstatus: confirmed\nlayer: bus\n---\n\n" + _ac_body())
        _write(os.path.join(d, "a.py"), tag("A-FOO-001") + "\n")

    def _failing(self, d):
        reqs_dir = os.path.join(d, "requirements")
        self._seed(d, reqs_dir)
        _write(os.path.join(d, "b.py"), tag("GHOST-X-999") + "\n")   # dangling tag -> gate error
        return reqs_dir

    def _health(self, reqs_dir):
        with io.open(os.path.join(reqs_dir, "_map.json"), encoding="utf-8") as f:
            return json.load(f)["health"]

    def test_a_failing_sync_writes_the_map_and_keeps_the_exit_code(self):  # verifies: REQ-CHECK-1133#CASE-1
        with tempfile.TemporaryDirectory() as d:
            reqs_dir = self._failing(d)
            rc, err = self._sync(d)
            self.assertEqual(rc, 1)
            self.assertIn("the map was written with the errors above in it", err)
            self.assertNotIn("`map`", err)                  # names no verb that does not exist
            self.assertTrue(os.path.exists(os.path.join(reqs_dir, "_map.json")))

    def test_the_map_carries_the_gate_error_lines(self):  # verifies: REQ-CHECK-1133#CASE-2
        with tempfile.TemporaryDirectory() as d:
            reqs_dir = self._failing(d)
            self._sync(d)
            health = self._health(reqs_dir)
        self.assertEqual(1, health["gate_errors"])
        self.assertEqual(
            ["dangling tag: code references GHOST-X-999 but no requirement exists"],
            health["gate_error_lines"])
        self.assertFalse(health["gate_link_sync_clean"])

    def test_the_map_carries_frontmatter_and_depends_on_errors(self):  # verifies: REQ-CHECK-1133#CASE-7
        with tempfile.TemporaryDirectory() as d:
            reqs_dir = os.path.join(d, "requirements")
            self._seed(d, reqs_dir)
            _write(os.path.join(reqs_dir, "A-BAR-002.md"),
                   "---\nid: A-BAR-002\nstatus: draft\nlayer: nowhere\n"
                   "depends_on: [GONE-X-001]\n---\n\n" + _ac_body())
            self._sync(d)
            health = self._health(reqs_dir)
        self.assertEqual(["A-BAR-002: invalid layer 'nowhere'",
                          "A-BAR-002: depends_on missing GONE-X-001"], health["gate_error_lines"])
        self.assertEqual(2, health["gate_errors"])

    def test_a_failing_sync_rebuilds_only_the_map(self):  # verifies: REQ-CHECK-1133#CASE-3
        with tempfile.TemporaryDirectory() as d:
            reqs_dir = self._failing(d)
            old_argv = sys.argv
            sys.argv = ["reqmap", "sync", "--root", d, "--code", d]
            page = os.path.join(d, "docs", "architecture.html")
            _write(page, "<body><!--##REQMAP:STATS##-->old<!--##/REQMAP:STATS##--></body>")
            before = Path(page).read_bytes()
            try:
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    rc = R.main()
            finally:
                sys.argv = old_argv
            self.assertEqual(1, rc)
            self.assertTrue(os.path.exists(os.path.join(reqs_dir, "_map.json")))
            self.assertEqual(before, Path(page).read_bytes())

    def test_a_clean_map_lists_no_gate_errors(self):  # verifies: REQ-CHECK-1133#CASE-4
        with tempfile.TemporaryDirectory() as d:
            reqs_dir = os.path.join(d, "requirements")
            self._seed(d, reqs_dir)
            rc, _err = self._sync(d)
            health = self._health(reqs_dir)
        self.assertEqual(0, rc)
        self.assertEqual([], health["gate_error_lines"])

    def test_clean_sync_writes_the_map(self):  # verifies: REQ-CHECK-833#CASE-2
        with tempfile.TemporaryDirectory() as d:
            reqs_dir = os.path.join(d, "requirements")
            self._seed(d, reqs_dir)
            rc, err = self._sync(d)
            self.assertEqual(rc, 0, err)
            self.assertTrue(os.path.exists(os.path.join(reqs_dir, "_map.json")))


class Traceability(unittest.TestCase):  # tested-by: ARCH-TRACE-020  # tested-by: REQ-TRACE-934  # tested-by: REQ-TRACE-935

    def _check(self, files):
        with tempfile.TemporaryDirectory() as d:
            for name, body in files.items():
                _write(os.path.join(d, name), body)
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = R.cmd_check(R.Workspace(reqs, members, d, d), False)
            return code, buf.getvalue()

    def _feature(self, rid, extra=""):
        body = REQ.format(id=rid, status="confirmed", layer="feature", extra=extra, title="T")
        body += ("\n## WHAT — Contract (normative)\n- It shall x.\n\n"
                 "## HOW — Acceptance (= tests)\n- a.\n")
        return body

    def test_satisfies_parses_into_a_list(self):  # verifies: REQ-TRACE-934#CASE-1
        meta, _body = R.parse_frontmatter("---\nid: A-X-001\nsatisfies: [SYS-SSOT-001]\n---\n# T\n")
        self.assertEqual(["SYS-SSOT-001"], meta["satisfies"])

    def test_need_layer_is_valid(self):
        self.assertIn("need", R.VALID_LAYER)

    def test_dangling_satisfies_warns_not_errors(self):  # verifies: ARCH-TRACE-020#CASE-1  # verifies: REQ-TRACE-934#CASE-2
        files = {"A-FOO-001.md": self._feature("A-FOO-001", "satisfies: [GHOST-X-999]\n"),
                 "mod.py": "# {}: A-FOO-001\ndef test_a():\n    pass\n".format("tested" + "-by") +
                           "# {}: A-FOO-001\n".format("implements")}
        code, out = self._check(files)
        self.assertIn("satisfies GHOST-X-999", out)
        self.assertEqual(code, 0)                              # warn, not error

    def test_orphan_need_warns(self):  # verifies: ARCH-TRACE-020#CASE-2  # verifies: REQ-TRACE-934#CASE-3
        need = REQ.format(id="NEED-X-001", status="confirmed", layer="need", extra="", title="N")
        need += "\n## WHAT — Contract (normative)\n- want.\n\n## HOW — Acceptance (= tests)\n- a.\n"
        _, out = self._check({"NEED-X-001.md": need})
        self.assertIn("need has no requirement that satisfies it", out)

    def _levelled(self, rid, level, extra=""):
        return self._feature(rid, "level: {}\n{}".format(level, extra))

    def _tagged(self, *rids):
        return "".join("# {}: {}\n# {}: {}\ndef test_{}():\n    pass\n".format(
            "implements", r, "tested" + "-by", r, i) for i, r in enumerate(rids))

    def test_architecture_group_with_no_code_member_warns(self):  # verifies: REQ-TRACE-934#CASE-4
        need = REQ.format(id="SYS-X-001", status="confirmed", layer="need", extra="level: system\n", title="N")
        need += "\n## WHAT — Contract (normative)\n- want.\n\n## HOW — Acceptance (= tests)\n- a.\n"
        files = {"SYS-X-001.md": need,
                 "ARCH-X-002.md": self._levelled("ARCH-X-002", "architecture", "satisfies: [SYS-X-001]\n"),
                 "mod.py": self._tagged("ARCH-X-002")}
        code, out = self._check(files)
        self.assertIn("ARCH-X-002: level: architecture groups no `level: code` requirement", out)
        self.assertNotIn("SYS-X-001: level: system groups", out)   # it has its architecture member
        self.assertEqual(code, 0)                                   # warn, not error

    def test_code_requirement_with_no_group_warns(self):  # verifies: REQ-TRACE-934#CASE-5
        files = {"REQ-X-003.md": self._levelled("REQ-X-003", "code"),
                 "mod.py": self._tagged("REQ-X-003")}
        code, out = self._check(files)
        self.assertIn("REQ-X-003: level: code satisfies nothing", out)
        self.assertEqual(code, 0)

    def test_complete_ladder_and_unlevelled_corpus_are_silent(self):  # verifies: REQ-TRACE-934#CASE-4  # verifies: REQ-TRACE-934#CASE-5
        need = REQ.format(id="SYS-X-001", status="confirmed", layer="need", extra="level: system\n", title="N")
        need += "\n## WHAT — Contract (normative)\n- want.\n\n## HOW — Acceptance (= tests)\n- a.\n"
        ladder = {"SYS-X-001.md": need,
                  "ARCH-X-002.md": self._levelled("ARCH-X-002", "architecture", "satisfies: [SYS-X-001]\n"),
                  "REQ-X-003.md": self._levelled("REQ-X-003", "code", "satisfies: [ARCH-X-002]\n"),
                  "mod.py": self._tagged("ARCH-X-002", "REQ-X-003")}
        _, out = self._check(ladder)
        self.assertNotIn("RM032", out)
        flat = {"A-FOO-001.md": self._feature("A-FOO-001"), "B-BAR-002.md": self._feature("B-BAR-002"),
                "mod.py": self._tagged("A-FOO-001", "B-BAR-002")}
        _, out = self._check(flat)
        self.assertNotIn("RM032", out)   # no `level:` declared: the axis is never touched

    def _need(self, rid, extra=""):
        body = REQ.format(id=rid, status="confirmed", layer="need",
                          extra="level: system\n" + extra, title="N")
        return body + "\n## WHAT — Contract (normative)\n- want.\n\n## HOW — Acceptance (= tests)\n- a.\n"

    def test_two_parents_on_the_rung_above_warn_on_a_draft_too(self):  # verifies: REQ-TRACE-934#CASE-6
        draft = REQ.format(id="ARCH-X-003", status="draft", layer="feature",
                           extra="level: architecture\nsatisfies: [SYS-A-001, SYS-B-002]\n", title="T")
        files = {"SYS-A-001.md": self._need("SYS-A-001"), "SYS-B-002.md": self._need("SYS-B-002"),
                 "ARCH-X-003.md": draft}
        code, out = self._check(files)
        self.assertEqual(out.count("satisfies 2 `level: system` requirements"), 1)
        self.assertIn("ARCH-X-003", out)
        self.assertEqual(code, 0)                                   # warn, not error

    def test_the_same_parent_written_twice_is_one_parent(self):
        files = {"SYS-A-001.md": self._need("SYS-A-001"),
                 "ARCH-X-003.md": self._levelled("ARCH-X-003", "architecture",
                                                 "satisfies: [SYS-A-001, SYS-A-001]\n"),
                 "REQ-X-004.md": self._levelled("REQ-X-004", "code", "satisfies: [ARCH-X-003]\n"),
                 "mod.py": self._tagged("ARCH-X-003", "REQ-X-004")}
        self.assertNotIn("RM032", self._check(files)[1])

    def test_a_retired_requirement_is_not_asked_to_fix_its_place(self):
        files = {"SYS-A-001.md": self._need("SYS-A-001"), "SYS-B-002.md": self._need("SYS-B-002"),
                 "ARCH-X-003.md": REQ.format(
                     id="ARCH-X-003", status="deprecated", layer="feature", title="T",
                     extra="level: architecture\nsatisfies: [SYS-A-001, SYS-B-002]\n")}
        self.assertNotIn("RM032 ARCH-X-003", self._check(files)[1])

    def test_a_retired_sub_need_does_not_make_an_apex(self):
        files = {"SYS-A-001.md": self._need("SYS-A-001"),
                 "SYS-B-002.md": self._need("SYS-B-002", "satisfies: [SYS-A-001]\n").replace(
                     "status: confirmed", "status: deprecated"),
                 "ARCH-X-003.md": self._levelled("ARCH-X-003", "architecture",
                                                 "satisfies: [SYS-A-001]\n"),
                 "REQ-X-004.md": self._levelled("REQ-X-004", "code", "satisfies: [ARCH-X-003]\n"),
                 "mod.py": self._tagged("ARCH-X-003", "REQ-X-004")}
        self.assertNotIn("RM032", self._check(files)[1])

    def test_a_parent_on_another_rung_warns(self):
        files = {"SYS-A-001.md": self._need("SYS-A-001"),
                 "REQ-X-004.md": self._levelled("REQ-X-004", "code", "satisfies: [SYS-A-001]\n"),
                 "mod.py": self._tagged("REQ-X-004")}
        code, out = self._check(files)
        self.assertIn("REQ-X-004: level: code satisfies SYS-A-001 at another rung", out)
        self.assertIn("SYS-A-001: level: system groups no `level: architecture`", out)
        self.assertEqual(0, code)

    def test_the_ladder_is_asked_of_enforced_requirements_once(self):
        # A draft may still lack its group and its members; a need nothing
        # satisfies is RM015's finding, and an unknown parent is RM005's.
        def draft(rid, level, extra=""):
            return REQ.format(id=rid, status="draft", layer="feature", title="T",
                              extra="level: {}\n{}".format(level, extra))
        files = {"SYS-A-001.md": self._need("SYS-A-001"),
                 "ARCH-X-003.md": draft("ARCH-X-003", "architecture"),
                 "REQ-X-004.md": draft("REQ-X-004", "code"),
                 "REQ-X-005.md": self._levelled("REQ-X-005", "code", "satisfies: [GHOST-X-999]\n"),
                 "mod.py": self._tagged("REQ-X-005")}
        _, out = self._check(files)
        self.assertNotIn("RM032", out)
        self.assertIn("RM015 SYS-A-001", out)
        self.assertIn("RM005 REQ-X-005", out)

    def test_an_apex_with_sub_needs_holds_needs_not_architecture(self):  # verifies: REQ-TRACE-934#CASE-7
        tree = {"SYS-X-001.md": self._need("SYS-X-001"),
                "SYS-X-002.md": self._need("SYS-X-002", "satisfies: [SYS-X-001]\n"),
                "ARCH-X-003.md": self._levelled("ARCH-X-003", "architecture", "satisfies: [SYS-X-002]\n"),
                "REQ-X-004.md": self._levelled("REQ-X-004", "code", "satisfies: [ARCH-X-003]\n"),
                "mod.py": self._tagged("ARCH-X-003", "REQ-X-004")}
        _, out = self._check(tree)
        self.assertNotIn("RM032", out)   # the apex groups its sub-need; no architecture needed
        tree["ARCH-X-003.md"] = self._levelled("ARCH-X-003", "architecture", "satisfies: [SYS-X-001]\n")
        tree["SYS-X-005.md"] = self._need("SYS-X-005", "satisfies: [SYS-X-002]\n")
        _, out = self._check(tree)
        self.assertIn("ARCH-X-003: satisfies SYS-X-001, an apex with sub-needs", out)
        self.assertIn("SYS-X-005: level: system under the sub-need SYS-X-002", out)

    def test_satisfied_need_not_orphan(self):  # verifies: ARCH-TRACE-020#CASE-2  # verifies: REQ-TRACE-934#CASE-3
        need = REQ.format(id="NEED-X-001", status="confirmed", layer="need", extra="", title="N")
        need += "\n## WHAT — Contract (normative)\n- want.\n\n## HOW — Acceptance (= tests)\n- a.\n"
        files = {"NEED-X-001.md": need,
                 "A-FOO-001.md": self._feature("A-FOO-001", "satisfies: [NEED-X-001]\n"),
                 "mod.py": "# {}: A-FOO-001\ndef test_a():\n    pass\n".format("tested" + "-by") +
                           "# {}: A-FOO-001\n".format("implements")}
        _, out = self._check(files)
        self.assertNotIn("unaddressed", out)
        self.assertNotIn("NEED-X-001: need has no", out)

    def test_need_exempt_from_implements_and_tested(self):  # verifies: ARCH-TRACE-020#CASE-3  # verifies: REQ-CHECK-828#CASE-6  # verifies: REQ-CHECK-829#CASE-5  # verifies: REQ-TRACE-935#CASE-3
        need = REQ.format(id="NEED-X-001", status="confirmed", layer="need", extra="", title="N")
        need += "\n## WHAT — Contract (normative)\n- want.\n\n## HOW — Acceptance (= tests)\n- a.\n"
        # satisfied so the orphan warn is silent; assert NO implements/tested-by finding for the need
        files = {"NEED-X-001.md": need,
                 "A-FOO-001.md": self._feature("A-FOO-001", "satisfies: [NEED-X-001]\n"),
                 "mod.py": "# {}: A-FOO-001\ndef test_a():\n    pass\n".format("tested" + "-by") +
                           "# {}: A-FOO-001\n".format("implements")}
        code, out = self._check(files)
        self.assertNotIn("NEED-X-001: status", out)            # no "no implements" error
        self.assertNotIn("NEED-X-001: confirmed but no tested-by", out)
        self.assertEqual(code, 0)

    def test_show_prints_upstream_both_directions(self):  # verifies: ARCH-TRACE-020#CASE-4  # verifies: REQ-TRACE-935#CASE-5
        need = REQ.format(id="NEED-X-001", status="confirmed", layer="need", extra="", title="N")
        feat = self._feature("A-FOO-001", "satisfies: [NEED-X-001]\n")
        reqs = {"NEED-X-001": {"meta": {"status": "confirmed", "layer": "need"}, "body": need,
                               "path": "requirements/NEED-X-001.md"},
                "A-FOO-001": {"meta": {"status": "confirmed", "layer": "feature",
                                       "satisfies": ["NEED-X-001"]}, "body": feat,
                              "path": "requirements/A-FOO-001.md"}}
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.cmd_show(R.Workspace(reqs, {}), "A-FOO-001")
        self.assertIn("Satisfies (upstream): NEED-X-001", buf.getvalue())
        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            R.cmd_show(R.Workspace(reqs, {}), "NEED-X-001")
        self.assertIn("Satisfied by: A-FOO-001", buf2.getvalue())

    def test_map_data_carries_upstream(self):  # verifies: REQ-TRACE-935#CASE-6
        reqs = {"NEED-X-001": {"meta": {"status": "confirmed", "layer": "need"}, "body": "# N\n"},
                "A-FOO-001": {"meta": {"status": "confirmed", "layer": "feature",
                                       "satisfies": ["NEED-X-001"]}, "body": "# T\n"}}
        data = R._build_map_data(reqs, {})
        node = next(n for n in data["nodes"] if n["id"] == "A-FOO-001")
        need = next(n for n in data["nodes"] if n["id"] == "NEED-X-001")
        self.assertEqual(node["satisfies"], ["NEED-X-001"])
        self.assertEqual(need["satisfied_by"], ["A-FOO-001"])
        self.assertIn(["A-FOO-001", "NEED-X-001"], data["upstream_edges"])

    def test_map_data_need_has_no_unimplemented_risk(self):  # wiring guard: layer reaches _risk_signals at build
        reqs = {"NEED-X-001": {"meta": {"status": "confirmed", "layer": "need"}, "body": "# N\n"},
                "A-FOO-001": {"meta": {"status": "confirmed", "layer": "feature"}, "body": "# T\n"}}
        data = R._build_map_data(reqs, {})   # neither has members
        need = next(n for n in data["nodes"] if n["id"] == "NEED-X-001")
        feat = next(n for n in data["nodes"] if n["id"] == "A-FOO-001")
        self.assertNotIn("unimplemented", [r["signal"] for r in need["risks"]])   # gate-exempt
        self.assertIn("unimplemented", [r["signal"] for r in feat["risks"]])      # feature still flags


class MilestoneGate(unittest.TestCase):  # tested-by: ARCH-CHECK-006
    def _warns(self, milestone, status="confirmed"):
        with tempfile.TemporaryDirectory() as d:
            body = ("---\nid: A-X-001\nstatus: {}\nlayer: feature\nmilestone: {}\n---\n\n"
                    "# T\n\n## WHAT — Contract\n- x.\n\n## HOW — Acceptance\n- a.\n").format(status, milestone)
            _write(os.path.join(d, "A-X-001.md"), body)
            _write(os.path.join(d, "x.py"), tag("A-X-001") + "\n")   # implements so no orphan error
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_check(R.Workspace(reqs, members, d, d), False)
            return buf.getvalue()

    def test_malformed_milestone_warns(self):  # verifies: REQ-CHECK-830#CASE-2
        for bad in ("next", "1.14", "V1.0", "v1.14-beta"):
            self.assertIn("malformed", self._warns(bad), bad)

    def test_valid_milestone_silent(self):  # verifies: REQ-CHECK-830#CASE-1
        for ok in ("v1.14", "v1.04", "v2"):
            self.assertNotIn("malformed", self._warns(ok), ok)

    def test_deprecated_milestone_exempt(self):
        # verifies: REQ-CHECK-830#CASE-3
        self.assertNotIn("malformed", self._warns("next", status="deprecated"))


class LockUpdate(unittest.TestCase):
    def test_update_lock_prints_changed_hashes(self):
        """--update-lock must report which requirement hashes actually changed."""
        with tempfile.TemporaryDirectory() as d:
            rdir = os.path.join(d, "requirements")
            # Write a requirement
            _write(os.path.join(rdir, "REQ-A-001.md"),
                   REQ.format(id="REQ-A-001", status="draft",
                              layer="bus", extra="", title="T") +
                   "\n## WHAT — Contract\n- original contract\n")
            # Build initial lock
            reqs = R.load_requirements(rdir)
            members = {}
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_check(R.Workspace(reqs, members, rdir), True)
            # Now change the body so the hash differs
            _write(os.path.join(rdir, "REQ-A-001.md"),
                   REQ.format(id="REQ-A-001", status="draft",
                              layer="bus", extra="", title="T") +
                   "\n## WHAT — Contract\n- changed contract\n")
            reqs2 = R.load_requirements(rdir)
            buf2 = io.StringIO()
            with redirect_stdout(buf2):
                R.cmd_check(R.Workspace(reqs2, members, rdir), True)
            out = buf2.getvalue()
            self.assertIn("lock update:", out,
                          "update-lock must report hash changes — got: " + out)
            self.assertIn("REQ-A-001", out)

    def test_update_lock_reports_removed_entry(self):
        """--update-lock must report requirements removed from the lock."""
        with tempfile.TemporaryDirectory() as d:
            rdir = os.path.join(d, "requirements")
            # Write a requirement and build initial lock
            _write(os.path.join(rdir, "REQ-A-001.md"),
                   REQ.format(id="REQ-A-001", status="draft",
                              layer="bus", extra="", title="T"))
            reqs = R.load_requirements(rdir)
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_check(R.Workspace(reqs, {}, rdir), True)
            # Now delete the requirement file (simulate removal)
            os.remove(os.path.join(rdir, "REQ-A-001.md"))
            reqs2 = R.load_requirements(rdir)  # empty
            buf2 = io.StringIO()
            with redirect_stdout(buf2):
                R.cmd_check(R.Workspace(reqs2, {}, rdir), True)
            out = buf2.getvalue()
            self.assertIn("removed from lock", out,
                          "update-lock must report removed entries — got: " + out)
            self.assertIn("REQ-A-001", out)


class CheckStrict(unittest.TestCase):
    """--strict promotes drift and test-link integrity to errors."""

    def _setup_confirmed(self, d, contract="- shall do X"):
        """Write a confirmed req with a member tag; build and save the lock."""
        rdir = os.path.join(d, "requirements")
        body = (
            "---\nid: REQ-A-001\nstatus: confirmed\nlayer: bus\n---\n\n# T\n\n"
            "## WHAT — Contract\n{}\n\n"
            "## HOW — Acceptance\n- AC-1\n".format(contract)
        )
        _write(os.path.join(rdir, "REQ-A-001.md"), body)
        src = os.path.join(d, "src.py")
        _write(src, "# {}: REQ-A-001\n".format("impl" + "ements"))
        reqs = R.load_requirements(rdir)
        members = R.scan_members(d, rdir)
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.cmd_check(R.Workspace(reqs, members, rdir), True)
        return rdir

    def test_strict_clean_exits_0(self):
        """--strict: clean corpus exits 0."""
        with tempfile.TemporaryDirectory() as d:
            rdir = self._setup_confirmed(d)
            reqs = R.load_requirements(rdir)
            members = R.scan_members(d, rdir)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = R.cmd_check(R.Workspace(reqs, members, rdir), False, True)
            self.assertEqual(rc, 0)

    def test_strict_drift_exits_1(self):
        """--strict: a stale confirmed req (drift) exits 1; without --strict exits 0."""
        with tempfile.TemporaryDirectory() as d:
            rdir = self._setup_confirmed(d, contract="- shall do X")
            # Mutate the body to create drift
            body2 = (
                "---\nid: REQ-A-001\nstatus: confirmed\nlayer: bus\n---\n\n# T\n\n"
                "## WHAT — Contract\n- shall do Y (changed)\n\n"
                "## HOW — Acceptance\n- AC-1\n"
            )
            _write(os.path.join(rdir, "REQ-A-001.md"), body2)
            reqs = R.load_requirements(rdir)
            members = R.scan_members(d, rdir)
            buf = io.StringIO()
            # code_root=d is not optional here: cmd_check defaults it to "." and this
            # assertion counts DRIFT lines, so without it the run scans whatever the
            # process cwd happens to be. From plugin-full/ that is the REAL corpus, whose
            # own drift added a second DRIFT line and failed the test - passing from
            # plugin-full/scripts/ and failing from plugin-full/, both documented invocations.
            with redirect_stdout(buf):
                rc_normal = R.cmd_check(R.Workspace(reqs, members, rdir, d), False)
            buf2 = io.StringIO()
            with redirect_stdout(buf2):
                rc_strict = R.cmd_check(R.Workspace(reqs, members, rdir, d), False, True)
            self.assertEqual(rc_normal, 0, "without --strict, drift must exit 0")
            self.assertEqual(rc_strict, 1, "with --strict, drift must exit 1")
            # promoted warn must appear exactly once, not twice
            drift_lines = [l for l in buf2.getvalue().splitlines() if "DRIFT" in l]
            self.assertEqual(len(drift_lines), 1, "DRIFT line must appear exactly once under --strict")

    def test_strict_bad_testlink_exits_1(self):
        """--strict: confirmed req with missing tested-by file exits 1."""
        with tempfile.TemporaryDirectory() as d:
            rdir = os.path.join(d, "requirements")
            body = (
                "---\nid: REQ-A-001\nstatus: confirmed\nlayer: bus\n---\n\n# T\n\n"
                "## WHAT — Contract\n- shall do X\n\n"
                "## HOW — Acceptance\n- AC-1\n"
            )
            _write(os.path.join(rdir, "REQ-A-001.md"), body)
            _write(os.path.join(d, "src.py"),
                   "# {}: REQ-A-001\n".format("impl" + "ements"))
            # Inject a tested-by member pointing to a missing file
            members = {
                "REQ-A-001": [
                    ("implements", "src.py", 1),
                    ("tested-by", "missing_test.py", 1),
                ]
            }
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc_normal = R.cmd_check(R.Workspace(R.load_requirements(rdir), members, rdir), False)
            buf2 = io.StringIO()
            with redirect_stdout(buf2):
                rc_strict = R.cmd_check(R.Workspace(R.load_requirements(rdir), members, rdir), False, True)
            self.assertEqual(rc_normal, 0, "without --strict, bad test-link is warn")
            self.assertEqual(rc_strict, 1, "with --strict, bad test-link is error")
            tl_lines = [l for l in buf2.getvalue().splitlines() if "tested-by" in l]
            self.assertEqual(len(tl_lines), 1, "test-link line must appear exactly once under --strict")


class CheckJson(unittest.TestCase):
    """--json emits structured output, exit-code aligned with ok field."""

    def _make_clean_corpus(self, d):
        rdir = os.path.join(d, "requirements")
        body = (
            "---\nid: REQ-A-001\nstatus: confirmed\nlayer: bus\n---\n\n# T\n\n"
            "## WHAT — Contract\n- shall do X\n\n"
            "## HOW — Acceptance\n- AC-1\n"
        )
        _write(os.path.join(rdir, "REQ-A-001.md"), body)
        _write(os.path.join(d, "src.py"),
               "# {}: REQ-A-001\n".format("impl" + "ements"))
        reqs = R.load_requirements(rdir)
        members = R.scan_members(d, rdir)
        # build initial lock
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.cmd_check(R.Workspace(reqs, members, rdir), True)
        return rdir

    def test_json_clean_ok_true(self):
        """--json: clean corpus → ok=true, errors=[], exit 0."""
        with tempfile.TemporaryDirectory() as d:
            rdir = self._make_clean_corpus(d)
            reqs = R.load_requirements(rdir)
            members = R.scan_members(d, rdir)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = R.cmd_check(R.Workspace(reqs, members, rdir), False, mode=R.GateMode(as_json=True))
            data = json.loads(buf.getvalue())
            self.assertEqual(rc, 0)
            self.assertTrue(data["ok"])
            self.assertEqual(data["errors"], [])

    def test_json_error_ok_false_exit_1(self):
        """--json: a dangling tag → ok=false, errors non-empty, exit 1."""
        with tempfile.TemporaryDirectory() as d:
            rdir = os.path.join(d, "requirements")
            os.makedirs(rdir, exist_ok=True)
            # No requirements, but a member tag pointing to a nonexistent req
            _write(os.path.join(d, "src.py"),
                   "# {}: REQ-Z-999\n".format("impl" + "ements"))
            reqs = R.load_requirements(rdir)
            members = R.scan_members(d, rdir)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = R.cmd_check(R.Workspace(reqs, members, rdir), False, mode=R.GateMode(as_json=True))
            data = json.loads(buf.getvalue())
            self.assertEqual(rc, 1)
            self.assertFalse(data["ok"])
            self.assertTrue(len(data["errors"]) > 0)

    def test_json_exit_code_aligned(self):
        """ok field in JSON must be equivalent to exit 0 (both directions)."""
        with tempfile.TemporaryDirectory() as d:
            rdir = self._make_clean_corpus(d)
            reqs = R.load_requirements(rdir)
            members = R.scan_members(d, rdir)
            # clean: ok=true ⟺ exit 0
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = R.cmd_check(R.Workspace(reqs, members, rdir), False, mode=R.GateMode(as_json=True))
            data = json.loads(buf.getvalue())
            self.assertEqual(data["ok"], (rc == 0),
                             "ok must be True exactly when exit code is 0")
        with tempfile.TemporaryDirectory() as d:
            rdir = os.path.join(d, "requirements")
            os.makedirs(rdir, exist_ok=True)
            _write(os.path.join(d, "src.py"),
                   "# {}: REQ-Z-999\n".format("impl" + "ements"))
            reqs = R.load_requirements(rdir)
            members = R.scan_members(d, rdir)
            # error: ok=false ⟺ exit 1
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = R.cmd_check(R.Workspace(reqs, members, rdir), False, mode=R.GateMode(as_json=True))
            data = json.loads(buf.getvalue())
            self.assertEqual(data["ok"], (rc == 0),
                             "ok must be False exactly when exit code is 1")

    def test_json_has_warnings_key(self):
        """--json output must include a warnings key."""
        with tempfile.TemporaryDirectory() as d:
            rdir = self._make_clean_corpus(d)
            reqs = R.load_requirements(rdir)
            members = R.scan_members(d, rdir)
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_check(R.Workspace(reqs, members, rdir), False, mode=R.GateMode(as_json=True))
            data = json.loads(buf.getvalue())
            self.assertIn("warnings", data)


class CheckSince(unittest.TestCase):
    """--since <ref> scopes the gate to files changed since ref."""

    def _init_git_repo(self, d):
        """Initialize a minimal git repo in d so --since can call git diff."""
        subprocess.run(["git", "init", d], check=True, capture_output=True)
        subprocess.run(["git", "-C", d, "config", "user.email", "test@test.com"],
                       check=True, capture_output=True)
        subprocess.run(["git", "-C", d, "config", "user.name", "Test"],
                       check=True, capture_output=True)
        return d

    def _commit_all(self, d, msg="init"):
        subprocess.run(["git", "-C", d, "add", "-A"], check=True, capture_output=True)
        subprocess.run(["git", "-C", d, "commit", "-m", msg],
                       check=True, capture_output=True)

    def test_since_sees_last_tag_removed_even_with_an_invalid_base(self):
        # verifies: REQ-CHECK-828#CASE-4
        for change in ("delete", "edit", "rename"):
            with tempfile.TemporaryDirectory() as d:
                self._init_git_repo(d)
                root = Path(d) / "nested"
                req = root / "requirements"
                _write(str(req / "A-001.md"), _spec("A-001", ["Greet the user."]))
                source = root / "two words.py"
                _write(str(source), tag("A-001") + "\npass\n")
                self._commit_all(d)
                if change == "delete":
                    source.unlink()
                else:
                    if change == "rename":
                        source = source.rename(root / "renamed.py")
                    _write(str(source), "pass\n")
                self._commit_all(d, change)
                for ref in ("HEAD~1", "unknown-revision"):
                    p = subprocess.run(
                        [sys.executable, "-X", "utf8", os.path.abspath(R.__file__),
                         "gate", "--strict", "--since", ref, "--json"],
                        cwd=root, encoding="utf-8", capture_output=True)
                    self.assertEqual(p.returncode, 1, (ref, change, p.stdout, p.stderr))
                    rules = {f["rule"] for f in json.loads(p.stdout)["findings"]}
                    self.assertIn("RM006", rules)
                    self.assertEqual("RM000" in rules, ref == "unknown-revision")

    def test_since_fallback_on_bad_ref(self):
        """--since with a non-existent ref falls back to full scan and emits WARN."""
        with tempfile.TemporaryDirectory() as d:
            self._init_git_repo(d)
            rdir = os.path.join(d, "requirements")
            _write(os.path.join(rdir, "REQ-A-001.md"),
                   "---\nid: REQ-A-001\nstatus: confirmed\nlayer: bus\n---\n\n# T\n\n"
                   "## WHAT — Contract\n- shall do X\n\n## HOW — Acceptance\n- AC-1\n")
            _write(os.path.join(d, "src.py"),
                   "# {}: REQ-A-001\n".format("impl" + "ements"))
            self._commit_all(d)
            reqs = R.load_requirements(rdir)
            members = R.scan_members(d, rdir)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = R.cmd_check(R.Workspace(reqs, members, rdir), True, mode=R.GateMode(since="nonexistent-sha-9999"))
            out = buf.getvalue()
            self.assertIn("WARN", out,
                          "bad --since ref must fall back with a WARN")
            # Gate still ran (full scan fallback) — a clean corpus exits 0
            self.assertEqual(rc, 0)

    def test_since_only_checks_changed_files(self):
        """--since only validates reqs whose member files changed since the ref."""
        with tempfile.TemporaryDirectory() as d:
            self._init_git_repo(d)
            rdir = os.path.join(d, "requirements")
            # Two confirmed reqs
            for rid in ("REQ-A-001", "REQ-B-002"):
                _write(os.path.join(rdir, f"{rid}.md"),
                       f"---\nid: {rid}\nstatus: confirmed\nlayer: bus\n---\n\n# T\n\n"
                       "## WHAT — Contract\n- shall do X\n\n## HOW — Acceptance\n- AC-1\n")
            _write(os.path.join(d, "src_a.py"),
                   "# {}: REQ-A-001\n".format("impl" + "ements"))
            _write(os.path.join(d, "src_b.py"),
                   "# {}: REQ-B-002\n".format("impl" + "ements"))
            self._commit_all(d, "baseline")
            base_ref = subprocess.run(
                ["git", "-C", d, "rev-parse", "HEAD"],
                capture_output=True, text=True, check=True
            ).stdout.strip()
            # Modify only src_a.py
            _write(os.path.join(d, "src_a.py"),
                   "# {}: REQ-A-001\n# changed\n".format("impl" + "ements"))
            self._commit_all(d, "touch-a-only")

            reqs = R.load_requirements(rdir)
            members = R.scan_members(d, rdir)
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_check(R.Workspace(reqs, members, rdir, d), True, mode=R.GateMode(since=base_ref))
            # The check ran: REQ-A-001 member (src_a.py) was changed, so it was
            # included; REQ-B-002 was untouched.  Just verify it completes without
            # error (both are clean, no dangling tags).
            # Re-run and capture rc:
            reqs = R.load_requirements(rdir)
            members = R.scan_members(d, rdir)
            buf2 = io.StringIO()
            with redirect_stdout(buf2):
                rc = R.cmd_check(R.Workspace(reqs, members, rdir, d), False, mode=R.GateMode(since=base_ref))
            self.assertEqual(rc, 0)

    def test_since_fallback_no_git(self):
        """--since falls back gracefully when git is not available (monkeypatched)."""
        import unittest.mock as mock
        with tempfile.TemporaryDirectory() as d:
            rdir = os.path.join(d, "requirements")
            _write(os.path.join(rdir, "REQ-A-001.md"),
                   "---\nid: REQ-A-001\nstatus: confirmed\nlayer: bus\n---\n\n# T\n\n"
                   "## WHAT — Contract\n- shall do X\n\n## HOW — Acceptance\n- AC-1\n")
            _write(os.path.join(d, "src.py"),
                   "# {}: REQ-A-001\n".format("impl" + "ements"))
            reqs = R.load_requirements(rdir)
            members = R.scan_members(d, rdir)
            # Simulate git failure
            with mock.patch("subprocess.run", side_effect=FileNotFoundError("git not found")):
                buf = io.StringIO()
                with redirect_stdout(buf):
                    rc = R.cmd_check(R.Workspace(reqs, members, rdir), True, mode=R.GateMode(since="HEAD~1"))
            out = buf.getvalue()
            self.assertIn("WARN", out, "must WARN when git is unavailable")
            self.assertEqual(rc, 0, "clean corpus exits 0 even on git failure")

    def test_since_matches_when_the_root_is_spelled_differently(self):
        """A code_root spelled differently from git's own toplevel still matches.

        Regression for the Windows-only fail-open the CI portability matrix found on
        its first run: the caller's code_root carried an 8.3 short component
        (C:/Users/RUNNER~1/...) while `git rev-parse --show-toplevel` returns the
        long form, so abspath+normcase never made the two sets intersect, every member
        dropped out of the changed-set, and the gate passed a tree with a dangling tag
        in it. Reproduced here through a symlinked path, the POSIX shape of the same
        defect: both spellings must resolve to one key.
        """
        with tempfile.TemporaryDirectory() as d:
            real = os.path.join(d, "real-checkout")
            os.makedirs(real)
            link = os.path.join(d, "lnk")
            try:
                os.symlink(real, link, target_is_directory=True)
            except (OSError, NotImplementedError, AttributeError):
                self.skipTest("symlinks unavailable (Windows without developer mode)")
            self._init_git_repo(real)
            rdir = os.path.join(real, "requirements")
            _write(os.path.join(rdir, "REQ-A-001.md"),
                   "---\nid: REQ-A-001\nstatus: confirmed\nlayer: bus\n---\n\n# T\n\n"
                   "## WHAT — Contract\n- does X\n\n## HOW — Acceptance\n- AC-1\n")
            _write(os.path.join(real, "src_a.py"),
                   "# {}: REQ-A-001\n".format("impl" + "ements"))
            self._commit_all(real, "baseline")
            base_ref = subprocess.run(
                ["git", "-C", real, "rev-parse", "HEAD"],
                capture_output=True, text=True, check=True).stdout.strip()
            _write(os.path.join(real, "ghost.py"),
                   "# {}: REQ-GHOST-999\n".format("impl" + "ements"))
            self._commit_all(real, "add-ghost")

            # Everything below addresses the repo through the LINK spelling.
            lrdir = os.path.join(link, "requirements")
            reqs = R.load_requirements(lrdir)
            members = R.scan_members(link, lrdir)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = R.cmd_check(R.Workspace(reqs, members, lrdir, link), False, mode=R.GateMode(since=base_ref))
            self.assertEqual(rc, 1,
                             "a dangling tag must still be caught when code_root is "
                             "spelled differently than git's toplevel")

    def test_path_key_folds_an_alternate_spelling_of_one_directory(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "x.py")
            _write(f, "x=1\n")
            indirect = os.path.join(d, "sub", "..", "x.py")
            self.assertEqual(R._path_key(f), R._path_key(indirect))
            self.assertEqual(R._path_key(f), R._path_key(os.path.realpath(f)))

    def test_since_from_subdir_of_git_root(self):
        """--since must work when code_root is a subdirectory of the git root.

        `git diff` emits root-relative paths; the engine resolves the toplevel so
        the since-set lines up with member abspaths. Regression for the bug where
        running `gate --since` from a subdir silently checked zero requirements
        and passed even with a dangling tag in a changed file.
        """
        with tempfile.TemporaryDirectory() as d:
            self._init_git_repo(d)
            sub = os.path.join(d, "proj")          # code_root is a subdir of git root
            rdir = os.path.join(sub, "requirements")
            _write(os.path.join(rdir, "REQ-A-001.md"),
                   "---\nid: REQ-A-001\nstatus: confirmed\nlayer: bus\n---\n\n# T\n\n"
                   "## WHAT — Contract\n- shall do X\n\n## HOW — Acceptance\n- AC-1\n")
            _write(os.path.join(sub, "src_a.py"),
                   "# {}: REQ-A-001\n".format("impl" + "ements"))
            self._commit_all(d, "baseline")
            base_ref = subprocess.run(
                ["git", "-C", d, "rev-parse", "HEAD"],
                capture_output=True, text=True, check=True).stdout.strip()
            # A dangling tag (no such requirement) in a NEW file under the subdir.
            _write(os.path.join(sub, "ghost.py"),
                   "# {}: REQ-GHOST-999\n".format("impl" + "ements"))
            self._commit_all(d, "add-ghost")

            reqs = R.load_requirements(rdir)
            members = R.scan_members(sub, rdir)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = R.cmd_check(R.Workspace(reqs, members, rdir, sub), False, mode=R.GateMode(since=base_ref))
            self.assertEqual(
                rc, 1,
                "a dangling tag in a changed file under a subdir code_root must be caught")

    def test_since_update_lock_preserves_full_memberlock(self):  # verifies: REQ-MEMBERDRIFT-880#CASE-5
        """`--since --update-lock` must NOT wipe reverse-drift baselines for members
        whose files were unchanged since the ref. Regression: the memberlock was
        rebuilt from the --since-filtered member set, dropping the rest (#6)."""
        with tempfile.TemporaryDirectory() as d:
            self._init_git_repo(d)
            rdir = os.path.join(d, "requirements")
            for rid in ("REQ-A-001", "REQ-B-002"):
                _write(os.path.join(rdir, f"{rid}.md"),
                       f"---\nid: {rid}\nstatus: confirmed\nlayer: bus\n---\n\n# T\n\n"
                       "## WHAT — Contract\n- shall do X\n\n## HOW — Acceptance\n- AC-1\n")
            _write(os.path.join(d, "src_a.py"), "# {}: REQ-A-001\n".format("impl" + "ements"))
            _write(os.path.join(d, "src_b.py"), "# {}: REQ-B-002\n".format("impl" + "ements"))
            self._commit_all(d, "baseline")
            # Full baseline of the memberlock (both members recorded).
            reqs = R.load_requirements(rdir)
            members = R.scan_members(d, rdir)
            with redirect_stdout(io.StringIO()):
                R.cmd_check(R.Workspace(reqs, members, rdir, d), True)
            full_keys = set(R.load_memberlock(rdir))
            self.assertEqual(full_keys, {"REQ-A-001", "REQ-B-002"})
            base_ref = subprocess.run(
                ["git", "-C", d, "rev-parse", "HEAD"],
                capture_output=True, text=True, check=True).stdout.strip()
            # Change only src_a.py, then re-baseline scoped with --since.
            _write(os.path.join(d, "src_a.py"),
                   "# {}: REQ-A-001\n# changed\n".format("impl" + "ements"))
            self._commit_all(d, "touch-a")
            reqs = R.load_requirements(rdir)
            members = R.scan_members(d, rdir)
            with redirect_stdout(io.StringIO()):
                R.cmd_check(R.Workspace(reqs, members, rdir, d), True, mode=R.GateMode(since=base_ref))
            after_keys = set(R.load_memberlock(rdir))
            self.assertTrue(
                full_keys <= after_keys,
                "since+update-lock dropped unchanged members' baselines: {}".format(
                    full_keys - after_keys))

    def test_sync_names_the_member_it_accepted(self):  # verifies: REQ-MEMBERDRIFT-880#CASE-6
        """An accepting sync names the member instead of printing an RM019 warning for
        drift it has just cleared."""
        with tempfile.TemporaryDirectory() as d:
            rdir = os.path.join(d, "requirements")
            _write(os.path.join(rdir, "REQ-A-001.md"),
                   "---\nid: REQ-A-001\nstatus: confirmed\nlayer: bus\n---\n\n# T\n\n"
                   "## WHAT — Contract\n- shall do X\n\n## HOW — Acceptance\n- AC-1\n")
            src = os.path.join(d, "src_a.py")
            _write(src, "# {}: REQ-A-001\n".format("impl" + "ements"))

            def run(update_lock, accept=False):
                buf = io.StringIO()
                with redirect_stdout(buf):
                    R.cmd_check(R.Workspace(R.load_requirements(rdir),
                                            R.scan_members(d, rdir), rdir, d), update_lock,
                                accept_drift=accept)
                return buf.getvalue()
            run(True)
            _write(src, "# {}: REQ-A-001\nX = 1\n".format("impl" + "ements"))
            self.assertIn("RM019 REQ-A-001", run(False))   # the gate still warns
            out = run(True, "read again")
            self.assertNotIn("RM019", out)
            self.assertIn("accepted changed code: REQ-A-001 (src_a.py), reason: read again", out)
            self.assertNotIn("RM019", run(False))           # and it is cleared

    def test_since_keeps_tagged_doc_bundle_unwarned(self):  # bug: since-docbundle-false-flag
        """A tagged, unchanged docs/ bundle must not be flagged 'untagged' under
        --since just because its file fell out of the --since-filtered member set."""
        with tempfile.TemporaryDirectory() as d:
            self._init_git_repo(d)
            rdir = os.path.join(d, "requirements")
            _write(os.path.join(rdir, "REQ-A-001.md"),
                   "---\nid: REQ-A-001\nstatus: confirmed\nlayer: bus\n---\n\n# T\n\n"
                   "## WHAT — Contract\n- shall do X\n\n## HOW — Acceptance\n- AC-1\n")
            _write(os.path.join(d, "src.py"), "# {}: REQ-A-001\n".format("impl" + "ements"))
            # a >=50KB docs bundle, correctly tagged with generated-from
            _write(os.path.join(d, "docs", "big.html"),
                   "<!-- {}-from: REQ-A-001 -->\n".format("generated") + ("x" * 50001))
            self._commit_all(d, "baseline")
            base_ref = subprocess.run(
                ["git", "-C", d, "rev-parse", "HEAD"],
                capture_output=True, text=True, check=True).stdout.strip()
            # change only src.py; the docs bundle is untouched since base_ref
            _write(os.path.join(d, "src.py"), "# {}: REQ-A-001\n# changed\n".format("impl" + "ements"))
            self._commit_all(d, "touch-src")
            reqs = R.load_requirements(rdir)
            members = R.scan_members(d, rdir)
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_check(R.Workspace(reqs, members, rdir, d), False, mode=R.GateMode(since=base_ref))


    def test_since_unrelated_member_change_does_not_false_flag_implements(self):  # bug: check-since-filtered-existence
        """A confirmed requirement whose `implements:` tag file is UNCHANGED but whose
        `tested-by:` file changed under --since must not get a false 'no implements:
        tag found' error — the existence check must read the FULL scan, not the
        --since-filtered one."""
        with tempfile.TemporaryDirectory() as d:
            self._init_git_repo(d)
            rdir = os.path.join(d, "requirements")
            _write(os.path.join(rdir, "REQ-A-001.md"),
                   "---\nid: REQ-A-001\nstatus: confirmed\nlayer: bus\n---\n\n# T\n\n"
                   "## WHAT — Contract\n- shall do X\n\n## HOW — Acceptance\n- AC-1\n")
            _write(os.path.join(d, "src_a.py"), "# {}: REQ-A-001\n".format("impl" + "ements"))
            _write(os.path.join(d, "test_a.py"), "# {}: REQ-A-001\ndef test_a():\n    pass\n"
                   .format("tested" + "-by"))
            self._commit_all(d, "baseline")
            base_ref = subprocess.run(
                ["git", "-C", d, "rev-parse", "HEAD"],
                capture_output=True, text=True, check=True).stdout.strip()
            # Change ONLY test_a.py (the tested-by file); src_a.py (implements) is untouched.
            _write(os.path.join(d, "test_a.py"), "# {}: REQ-A-001\ndef test_a():\n    pass  # changed\n"
                   .format("tested" + "-by"))
            self._commit_all(d, "touch-test-only")

            reqs = R.load_requirements(rdir)
            members = R.scan_members(d, rdir)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = R.cmd_check(R.Workspace(reqs, members, rdir, d), False, mode=R.GateMode(since=base_ref))
            self.assertNotIn("no implements: tag found in code", buf.getvalue())
            self.assertEqual(rc, 0)


class PythonFloor(unittest.TestCase):  # tested-by: ARCH-PYFLOOR-040  # tested-by: REQ-PYFLOOR-902
    """The declared support floor. The predicate is tested rather than a real old
    interpreter: CI cannot install a 3.8 to watch reqmap refuse it, and a floor that is
    only asserted in prose is the failure mode this project exists to prevent."""

    def test_below_floor_names_both_versions_and_the_fix(self):  # verifies: REQ-PYFLOOR-902#CASE-4  # verifies: REQ-PYFLOOR-902#CASE-5
        msg = R._python_floor_error((3, 8, 10))
        self.assertIsNotNone(msg)
        self.assertIn("3.9", msg)          # required
        self.assertIn("3.8", msg)          # running
        self.assertIn("stdlib-only", msg)  # the fix: any newer interpreter, no install
        self.assertTrue(msg.isascii(), "message must survive a legacy Windows codepage")
        self.assertEqual(len(msg.splitlines()), 1)

    def test_at_and_above_floor_report_nothing(self):  # verifies: REQ-PYFLOOR-902#CASE-5
        for v in [R.MIN_PYTHON, (3, 12, 0), (3, 14, 1), (4, 0, 0)]:
            self.assertIsNone(R._python_floor_error(v), v)

    def test_running_interpreter_is_at_or_above_the_declared_floor(self):
        self.assertIsNone(R._python_floor_error())

    def test_main_refuses_an_old_interpreter_with_exit_2(self):  # verifies: REQ-PYFLOOR-902#CASE-3  # verifies: REQ-PYFLOOR-902#CASE-4
        import contextlib
        buf = io.StringIO()
        old_argv, old_ver = sys.argv, R.sys.version_info
        sys.argv = ["reqmap", "health"]
        try:
            R.sys.version_info = (3, 8, 10, "final", 0)
            with contextlib.redirect_stdout(buf):
                rc = R.main()
        finally:
            R.sys.version_info = old_ver
            sys.argv = old_argv
        self.assertEqual(rc, 2)                        # refusal, not a command result
        self.assertEqual(buf.getvalue(), R._python_floor_error((3, 8)) + "\n")

    def test_the_modules_loaded_before_the_refusal_parse_on_an_old_interpreter(self):
        # `main` refuses only once `import reqmap` has worked: newer syntax in a module
        # it loads would show an old interpreter a SyntaxError, not the refusal.
        code = ("import sys, reqmap; print('\\n'.join(m.__file__ for n, m in "
                "sorted(sys.modules.items()) if n.split('.')[0].startswith('reqmap')))")
        out = subprocess.run([sys.executable, "-X", "utf8", "-c", code], text=True, check=True,
                             cwd=os.path.dirname(os.path.abspath(R.__file__)),
                             encoding="utf-8", capture_output=True).stdout.split("\n")
        files = [p.strip() for p in out if p.strip()]
        self.assertGreater(len(files), 20)
        for path in files:
            with open(path, encoding="utf-8") as f:
                ast.parse(f.read(), path, feature_version=(3, 6))

    def test_floor_matches_the_oldest_python_in_the_ci_matrix(self):  # verifies: REQ-PYFLOOR-902#CASE-2
        """AC-3: the declared floor and the proven floor are one number. Skipped when
        the workflow is absent -- a seeded consumer copy has no .github/ of ours."""
        ci = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(R.__file__)))), ".github", "workflows", "ci.yml")
        if not os.path.exists(ci):
            self.skipTest("ci.yml not present (engine seeded outside this repo)")
        text = open(ci, encoding="utf-8").read()
        found = re.findall(r'"(3\.\d+)"', text)
        self.assertTrue(found, "no quoted python versions found in ci.yml")
        oldest = min(tuple(int(x) for x in v.split(".")) for v in found)
        self.assertEqual(oldest, R.MIN_PYTHON,
                         "MIN_PYTHON %r != oldest CI python %r" % (R.MIN_PYTHON, oldest))

    def test_main_below_floor_prints_both_versions_and_the_fix(self):  # verifies: ARCH-PYFLOOR-040#CASE-1
        buf = io.StringIO()
        old_argv, old_ver = sys.argv, R.sys.version_info
        sys.argv = ["reqmap", "health"]
        try:
            R.sys.version_info = (3, 8, 10, "final", 0)
            with redirect_stdout(buf), redirect_stderr(buf):
                rc = R.main()
        finally:
            R.sys.version_info = old_ver
            sys.argv = old_argv
        out = buf.getvalue()
        self.assertEqual(rc, 2)
        self.assertIn("needs Python %d.%d" % tuple(R.MIN_PYTHON[:2]), out)   # required
        self.assertIn("running 3.8", out)                                    # running
        self.assertIn("a newer interpreter is the entire fix", out)          # the fix

    def test_main_at_or_above_the_floor_runs_the_command(self):  # verifies: ARCH-PYFLOOR-040#CASE-2
        self.assertIsNone(R._python_floor_error())      # this interpreter is at or above it
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "requirements"))
            buf = io.StringIO()
            old_argv = sys.argv
            sys.argv = ["reqmap", "gate", "--risk", "--json", "--root", d]
            try:
                with redirect_stdout(buf), redirect_stderr(io.StringIO()):
                    rc = R.main()
            finally:
                sys.argv = old_argv
        self.assertEqual(rc, 0)
        self.assertNotIn("needs Python", buf.getvalue())
        self.assertIn("score", json.loads(buf.getvalue()))   # the command's own output

    def test_tests_job_oldest_python_is_the_floor_on_linux_and_windows(self):  # verifies: ARCH-PYFLOOR-040#CASE-3
        ci = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(R.__file__)))), ".github", "workflows", "ci.yml")
        if not os.path.exists(ci):
            self.skipTest("ci.yml not present (engine seeded outside this repo)")
        with open(ci, encoding="utf-8") as f:
            text = f.read()
        job = re.search(r"^  tests:\n(.*?)(?=^  \S)", text, re.S | re.M).group(1)
        matrix = re.search(r"matrix:\n(.*?)(?=^    \S)", job, re.S | re.M).group(1)
        oses = re.search(r"os:\s*\[([^\]]*)\]", matrix).group(1)
        pys = re.findall(r'"(3\.\d+)"', re.search(r"python:\s*\[([^\]]*)\]", matrix).group(1))
        self.assertIn("ubuntu-latest", oses)
        self.assertIn("windows-latest", oses)
        self.assertNotIn("exclude", matrix)     # a full cross product: every python on each OS
        self.assertEqual(min(tuple(int(x) for x in v.split(".")) for v in pys), R.MIN_PYTHON)


class IntentVerbDispatch(unittest.TestCase):  # tested-by: ARCH-CHECK-006
    """The renamed CLI surface: gate (report-only) + check (deprecation alias)."""

    def _run(self, *args, cwd):
        reqmap = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reqmap.py")
        return subprocess.run([sys.executable, "-X", "utf8", reqmap, *args],
                              cwd=cwd, capture_output=True, text=True)

    def _seed(self, d):
        rdir = os.path.join(d, "requirements")
        _write(os.path.join(rdir, "REQ-A-001.md"),
               REQ.format(id="REQ-A-001", status="draft", layer="feature", extra="", title="T"))

    def test_gate_runs_report_only(self):  # verifies: REQ-CHECK-833#CASE-3
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            r = self._run("gate", "--root", d, cwd=d)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertNotIn("lock updated", r.stdout)  # gate never touches the lock

    def test_removed_verbs_are_unknown(self):
        """v4.0.0 cut five verbs and folded six more into gate/sync/next. A removed
        verb must fail loudly at the parser, never fall through to a silent no-op."""
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            for verb in ("check", "map", "lint", "health", "scan", "export",
                         "plan", "coverage", "site", "findings", "gen-integration"):
                r = self._run(verb, "--root", d, cwd=d)
                self.assertNotEqual(r.returncode, 0, "{} still dispatches".format(verb))
                self.assertIn("invalid choice", r.stderr.lower())


    def test_new_verbs_dispatch(self):
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            for args in (("ask", "--dupes"), ("ask", "--bugs")):
                r = self._run(*args, "--root", d, cwd=d)
                self.assertEqual(r.returncode, 0, f"{args}: {r.stderr}")

    def test_old_verbs_are_unknown(self):
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            for verb in ("extract", "candidates", "similar", "promote"):
                r = self._run(verb, "--root", d, cwd=d)
                self.assertEqual(r.returncode, 2, f"{verb} should be unknown")
                self.assertIn("invalid choice", r.stderr)

    def test_help_groups_everyday_and_advanced(self):
        with tempfile.TemporaryDirectory() as d:
            r = self._run("--help", cwd=d)
            self.assertEqual(r.returncode, 0)
            self.assertIn("Author:", r.stdout)
            self.assertIn("Build:", r.stdout)
            self.assertIn("Read:", r.stdout)
            self.assertIn("gate", r.stdout)
            self.assertIn("sync", r.stdout)


class RegistryHelp(unittest.TestCase):  # tested-by: REQ-CMDREGISTRY-1085
    """Help drawn from the command registry, one verb at a time."""

    def _run(self, *args, cwd):
        reqmap = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "reqmap.py")
        return subprocess.run([sys.executable, "-X", "utf8", reqmap, *args],
                              cwd=cwd, capture_output=True, text=True,
                              encoding="utf-8")

    def test_overview_lists_verbs_and_where_to_start(self):
        # verifies: REQ-CMDREGISTRY-1085#CASE-1
        with tempfile.TemporaryDirectory() as d:
            r = self._run("--help", cwd=d)
        self.assertEqual(r.returncode, 0, r.stderr)
        for verb in R.COMMANDS:
            self.assertIn("  " + verb, r.stdout)
        self.assertEqual(r.stdout.count("(for assistants)"), 2)
        self.assertIn("gate --risk", r.stdout)

    def test_verb_help_lists_only_its_own_flags(self):
        # verifies: REQ-CMDREGISTRY-1085#CASE-2
        with tempfile.TemporaryDirectory() as d:
            for verb, spec in R.COMMANDS.items():
                own = {p["flag"] for p in spec["params"]}
                everyday = set(R.EVERYDAY.get(verb, ()))
                self.assertLessEqual(everyday, own, verb)
                for argv, want in (((verb, "--help"), everyday),
                                   ((verb, "--help", "--all"), own)):
                    r = self._run(*argv, cwd=d)
                    self.assertEqual(r.returncode, 0, r.stderr)
                    listed = set(re.findall(r"^  (--[a-z0-9-]+)", r.stdout, re.M))
                    self.assertEqual(listed, want, argv)
                    for flag in R.WORKSPACE_FLAGS:
                        self.assertIn(flag, r.stdout, argv)
                    hint = "{} more flag(s)".format(len(own) - len(want))
                    self.assertEqual(want != own, hint in r.stdout, argv)
                    self.assertEqual(bool(want), "Flags:" in r.stdout, argv)

    def test_bare_call_points_to_start_and_fails(self):
        # verifies: REQ-CMDREGISTRY-1085#CASE-3
        with tempfile.TemporaryDirectory() as d:
            r = self._run(cwd=d)
            self.assertEqual(os.listdir(d), [])
        self.assertEqual(r.returncode, 2)
        self.assertEqual(r.stdout, "")
        for verb in R.COMMANDS:
            self.assertIn(verb, r.stderr)
        self.assertIn("gate --risk", r.stderr)
        self.assertIn("1. reqmap.py init", r.stderr)

    def test_help_is_written_once(self):
        # verifies: REQ-CMDREGISTRY-1085#CASE-4
        ap = R._build_parser()
        self.assertEqual([a.dest for a in ap._actions if a.help], [])
        live = set(R.COMMANDS)
        for spec in R.COMMANDS.values():
            for p in spec["params"]:
                m = re.match(r"([a-z]+)( --[a-z-]+)?: ", p.get("help", ""))
                if m:
                    self.assertIn(m.group(1), live, p["flag"])

class NextSteps(unittest.TestCase):  # tested-by: REQ-NEXT-1163 @unit
    """The Next block: at most three commands, each with its reason."""

    def _cli(self, d, *args):
        reqmap = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reqmap.py")
        return subprocess.run([sys.executable, "-X", "utf8", reqmap, *args], cwd=d,
                              capture_output=True, text=True, encoding="utf-8")

    def _repo(self, d):
        """One confirmed, implemented, tested requirement, synced: nothing to do."""
        _write(os.path.join(d, "requirements", "A-FOO-001.md"),
               _spec("A-FOO-001", ["`f` returns its input."]))
        _write(os.path.join(d, "app.py"), "def f(x):  " + tag("A-FOO-001")
               + "\n    return x\n")
        _write(os.path.join(d, "test_app.py"), "def test_f():  " + tb_tag("A-FOO-001")
               + " @unit  " + v_tag("A-FOO-001", "CASE-1") + "\n    pass\n")
        r = self._cli(d, "sync", "--root", d, "--code", d)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def _steps(self, d):
        ws = R.Workspace.load(os.path.join(d, "requirements"), d)
        return R.nextsteps.next_steps(ws)

    def _stale(self, d):
        _write(os.path.join(d, "requirements", "A-BAR-002.md"),
               _spec("A-BAR-002", ["`g` is new."], status="draft"))

    @staticmethod
    def _tree(d):
        return {os.path.join(r, n): Path(r, n).read_bytes()
                for r, _ds, ns in os.walk(d) for n in ns}

    def test_a_stale_map_is_answered_with_sync(self):  # verifies: REQ-NEXT-1163#CASE-1
        with tempfile.TemporaryDirectory() as d:
            self._repo(d)
            self._stale(d)
            before = self._tree(d)
            r = self._cli(d)
            self.assertEqual(before, self._tree(d))
        self.assertEqual(2, r.returncode)
        self.assertEqual("", r.stdout)
        self.assertIn("Next:", r.stderr)
        self.assertRegex(r.stderr, r"\d\. reqmap\.py sync\n")

    def test_an_edited_confirmed_contract_comes_first(self):  # verifies: REQ-NEXT-1163#CASE-2
        with tempfile.TemporaryDirectory() as d:
            self._repo(d)
            p = os.path.join(d, "requirements", "A-FOO-001.md")
            with open(p, encoding="utf-8") as f:
                body = f.read()
            _write(p, body.replace("returns its input", "returns its input twice"))
            steps = self._steps(d)
        self.assertTrue(steps[0][0].startswith("sync --accept-drift"), steps)

    def test_a_clean_repository_has_nothing_to_do(self):  # verifies: REQ-NEXT-1163#CASE-3
        with tempfile.TemporaryDirectory() as d:
            self._repo(d)
            steps = self._steps(d)
        self.assertEqual([], steps)
        self.assertTrue(R.nextsteps.render(steps).startswith("Next: nothing to do"))

    def test_flags_are_repeated_and_both_places_agree(self):  # verifies: REQ-NEXT-1163#CASE-4
        with tempfile.TemporaryDirectory() as d:
            self._repo(d)
            self._stale(d)
            flags = ("--root", d, "--code", d)
            bare = self._cli(d, *flags).stderr
            risk = self._cli(d, "gate", "--risk", *flags).stdout

        def block(text):
            return text[text.index("Next:"):].split("\n\n")[0]
        self.assertEqual(block(bare), block(risk))
        cmds = [ln for ln in block(bare).splitlines() if ". reqmap.py " in ln]
        self.assertTrue(cmds)
        for ln in cmds:
            self.assertIn("--root " + d, ln)
            self.assertIn("--code " + d, ln)

    def test_the_order_the_limit_and_one_line_per_command(self):
        with tempfile.TemporaryDirectory() as d:
            self._repo(d)
            _write(os.path.join(d, "app.py"), "def f(x):  " + tag("A-FOO-001")
                   + "\n    return x + 1\n")
            self._stale(d)                     # changed code to accept, and a stale map
            accept = 'sync --accept-drift "<why>" --only A-FOO-001'
            steps = self._steps(d)
            self.assertEqual([accept, "sync", "gate --show A-BAR-002"], [c for c, _ in steps])
            self.assertIn("code of A-FOO-001 changed", steps[0][1])
            for rid, status in (("A-GON-003", "confirmed"), ("A-BAD-004", "nonsense")):
                _write(os.path.join(d, "requirements", rid + ".md"),
                       _spec(rid, ["`h` runs."], status=status))
            steps = self._steps(d)
            self.assertEqual(["gate", accept, "sync"], [c for c, _ in steps])
            self.assertIn("2 error(s)", steps[0][1])

    def test_every_report_repeats_the_flags_it_was_given(self):
        with tempfile.TemporaryDirectory() as d:
            self._repo(d)
            self._stale(d)
            for mode in (("--audit", "--root", d), ("--risk", "--roo", d)):
                out = self._cli(d, "gate", *mode).stdout
                self.assertIn("1. reqmap.py sync --root " + d + "\n", out, mode)

    def test_a_cache_flag_alone_is_no_verb(self):
        self.assertTrue(R._no_verb(["--cache", "--root=x", "--code", "y"]))
        self.assertFalse(R._no_verb(["--cache", "health"]))

    def test_no_requirements_and_a_failing_scan(self):  # verifies: REQ-NEXT-1163#CASE-5
        with tempfile.TemporaryDirectory() as d:
            empty = self._cli(d)
            os.makedirs(os.path.join(d, "requirements"))
            risk = self._cli(d, "gate", "--risk")
            self._repo(d)
            err = io.StringIO()
            with mock.patch.object(R.nextsteps, "next_steps", side_effect=OSError("x")), \
                    redirect_stderr(err), redirect_stdout(io.StringIO()):
                rc = R.usage.intercept(["--root", d])
        self.assertEqual(2, empty.returncode)
        self.assertIn("1. reqmap.py init", empty.stderr)
        self.assertIn("1. reqmap.py init", risk.stdout)
        self.assertEqual(0, risk.returncode)
        self.assertEqual(2, rc)
        self.assertNotIn("Next:", err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())
        self.assertIn("choose a verb", err.getvalue())


class SyncDriftGuard(unittest.TestCase):  # tested-by: ARCH-CHECK-006
    """sync must not silently re-baseline an edited confirmed contract."""

    def _confirmed_repo(self, d, body_tail=""):
        rdir = os.path.join(d, "requirements")
        _write(os.path.join(rdir, "REQ-A-001.md"),
               REQ.format(id="REQ-A-001", status="confirmed", layer="feature",
                          extra="", title="T") +
               "\n## WHAT — Contract\n- shall do the thing.\n## HOW — Acceptance\n- Given X When Y Then Z\n"
               + body_tail)
        _write(os.path.join(d, "impl.py"), "x = 1  " + tag("REQ-A-001"))
        _write(os.path.join(d, "test_impl.py"), "def test_a():\n    assert True  " + tb_tag("REQ-A-001"))
        return rdir

    def test_sync_demotes_confirmed_drift_without_flag(self):  # verifies: REQ-PROMOTE-974#CASE-1
        """An edited confirmed contract used to BLOCK the lock; it now loses its
        confirmation and the baseline advances. The safe outcome became the default."""
        with tempfile.TemporaryDirectory() as d:
            rdir = self._confirmed_repo(d)
            reqs = R.load_requirements(rdir); members = R.scan_members(d, rdir)
            with redirect_stdout(io.StringIO()):
                R.cmd_check(R.Workspace(reqs, members, rdir, d), True)  # seed lock
            lock_before = open(R.lock_path(rdir), encoding="utf-8").read()
            # edit the contract -> drift
            self._confirmed_repo(d, body_tail="\nMore contract text that changes the hash.\n")
            reqs2 = R.load_requirements(rdir)
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_check(R.Workspace(reqs2, members, rdir, d), True, accept_drift=False)
            self.assertIn("demoted:", buf.getvalue())
            self.assertNotEqual(open(R.lock_path(rdir), encoding="utf-8").read(), lock_before)

    def test_sync_accept_drift_advances_baseline(self):
        with tempfile.TemporaryDirectory() as d:
            rdir = self._confirmed_repo(d)
            reqs = R.load_requirements(rdir); members = R.scan_members(d, rdir)
            with redirect_stdout(io.StringIO()):
                R.cmd_check(R.Workspace(reqs, members, rdir, d), True)
            lock_before = open(R.lock_path(rdir), encoding="utf-8").read()
            self._confirmed_repo(d, body_tail="\nMore contract text that changes the hash.\n")
            reqs2 = R.load_requirements(rdir)
            with redirect_stdout(io.StringIO()):
                rc = R.cmd_check(R.Workspace(reqs2, members, rdir, d), True, accept_drift=True)
            self.assertEqual(rc, 0)
            self.assertNotEqual(open(R.lock_path(rdir), encoding="utf-8").read(), lock_before)  # advanced

    def test_json_path_survives_a_demotion(self):  # guard the as_json early-return
        with tempfile.TemporaryDirectory() as d:
            rdir = self._confirmed_repo(d)
            reqs = R.load_requirements(rdir); members = R.scan_members(d, rdir)
            with redirect_stdout(io.StringIO()):
                R.cmd_check(R.Workspace(reqs, members, rdir, d), True)
            self._confirmed_repo(d, body_tail="\nMore contract text that changes the hash.\n")
            reqs2 = R.load_requirements(rdir)
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = R.cmd_check(R.Workspace(reqs2, members, rdir, d), True, mode=R.GateMode(as_json=True), accept_drift=False)
            # drift no longer blocks the lock, so the json path reports a clean run;
            # the demotion is what carries the signal, and it is printed by name.
            self.assertEqual(rc, 0)
            self.assertIn("demoted:", buf.getvalue())
            self.assertEqual(json.loads(buf.getvalue().strip().splitlines()[-1])["ok"], True)


class BugHuntGateDrift(unittest.TestCase):  # tested-by: ARCH-CHECK-006  # tested-by: ARCH-DRIFT-003  # tested-by: REQ-DRIFT-841
    def test_version_key_orders_double_digit_suffix(self):
        self.assertGreater(R._ver_key("2026-06-03.10"), R._ver_key("2026-06-03.9"))
        self.assertGreater(R._ver_key("2026-06-04"), R._ver_key("2026-06-03.9"))
        self.assertGreater(R._ver_key("2026-06-03.2"), R._ver_key("2026-06-03"))

    def test_go_lowercase_func_is_not_a_test(self):  # verifies: REQ-TESTLINK-931#CASE-3
        self.assertIsNone(R._DEF_TEST_RE.search("func testHelper() {"))
        self.assertIsNotNone(R._DEF_TEST_RE.search("func TestThing(t *testing.T) {"))
        self.assertIsNotNone(R._DEF_TEST_RE.search("def test_x():"))
        self.assertIsNotNone(R._DEF_TEST_RE.search("    function testFoo() {"))

    def test_binding_hash_detects_cross_section_move(self):  # verifies: REQ-DRIFT-841#CASE-3
        a = "## WHAT — Contract\n- A\n## HOW — Acceptance\n- B\n- C\n"
        b = "## WHAT — Contract\n- A\n- B\n## HOW — Acceptance\n- C\n"
        self.assertNotEqual(R.binding_hash(a), R.binding_hash(b))

    def test_binding_hash_detects_indent_change(self):  # verifies: REQ-DRIFT-841#CASE-3
        a = "## WHAT — Contract\n- A\n  nested\n"
        b = "## WHAT — Contract\n- A\nnested\n"
        self.assertNotEqual(R.binding_hash(a), R.binding_hash(b))


class CheckAliasDriftGuard(unittest.TestCase):  # tested-by: ARCH-CHECK-006
    """The deprecated `check --update-lock` must enforce the same confirmed-drift
    guard as `sync`, and must not regenerate the map when the gate fails."""

    def _run(self, *args, cwd):
        reqmap = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reqmap.py")
        return subprocess.run([sys.executable, "-X", "utf8", reqmap, *args],
                              cwd=cwd, capture_output=True, text=True)

    def _confirmed_repo(self, d, clause):
        rdir = os.path.join(d, "requirements")
        _write(os.path.join(rdir, "REQ-A-001.md"),
               REQ.format(id="REQ-A-001", status="confirmed", layer="feature", extra="", title="T")
               + "\n## WHAT — Contract\n- %s\n## HOW — Acceptance\n- Given X When Y Then Z\n" % clause)
        _write(os.path.join(d, "impl.py"), "x = 1  " + tag("REQ-A-001"))
        _write(os.path.join(d, "test_impl.py"),
               "def test_a():\n    assert True  " + tb_tag("REQ-A-001"))
        return rdir

    def test_check_update_lock_blocks_confirmed_drift(self):
        with tempfile.TemporaryDirectory() as d:
            rdir = self._confirmed_repo(d, "shall do the thing")
            self._run("sync", "--root", d, cwd=d)                      # seed the baseline
            lock_before = open(R.lock_path(rdir), encoding="utf-8").read()
            self._confirmed_repo(d, "shall do the thing DIFFERENTLY")  # drift the contract
            r = self._run("check", "--update-lock", "--root", d, cwd=d)
            self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(open(R.lock_path(rdir), encoding="utf-8").read(), lock_before)

    def test_check_update_lock_skips_map_on_gate_error(self):
        with tempfile.TemporaryDirectory() as d:
            rdir = os.path.join(d, "requirements")
            _write(os.path.join(rdir, "REQ-A-001.md"),
                   REQ.format(id="REQ-A-001", status="draft", layer="feature", extra="", title="T"))
            _write(os.path.join(d, "impl.py"), "x = 1  " + tag("NOPE-X-001"))  # dangling -> gate error
            r = self._run("check", "--update-lock", "--root", d, cwd=d)
            self.assertNotEqual(r.returncode, 0)
            self.assertFalse(os.path.exists(os.path.join(rdir, "_map.json")),
                             "map must not be regenerated when the gate errors")


class BugHuntSince(unittest.TestCase):  # tested-by: ARCH-CHECK-006
    def test_since_decodes_non_ascii_paths(self):
        with tempfile.TemporaryDirectory() as d:
            for cfg in (["init", d],
                        ["-C", d, "config", "user.email", "t@t.com"],
                        ["-C", d, "config", "user.name", "T"],
                        ["-C", d, "config", "core.quotepath", "true"]):
                subprocess.run(["git", *cfg], check=True, capture_output=True)
            fp = os.path.join(d, "café.py")
            _write(fp, "x=1\n")
            subprocess.run(["git", "-C", d, "add", "-A"], check=True, capture_output=True)
            subprocess.run(["git", "-C", d, "commit", "-m", "init"], check=True, capture_output=True)
            base = subprocess.run(["git", "-C", d, "rev-parse", "HEAD"],
                                  capture_output=True, text=True).stdout.strip()
            _write(fp, "x=2\n")
            subprocess.run(["git", "-C", d, "add", "-A"], check=True, capture_output=True)
            subprocess.run(["git", "-C", d, "commit", "-m", "change"], check=True, capture_output=True)
            files = R._since_changed_files(base, d)
            self.assertIsNotNone(files)
            self.assertIn(R._path_key(fp), files)   # not abspath: 8.3 short names


class EngineVersionFreshness(unittest.TestCase):  # tested-by: ARCH-MAP-007  # tested-by: REQ-MAP-871
    def test_engine_version_alone_is_not_stale(self):  # verifies: REQ-MAP-871#CASE-3
        with tempfile.TemporaryDirectory() as d:
            rd = os.path.join(d, "requirements")
            _write(os.path.join(rd, "AREA-A-001.md"), REQ.format(id="AREA-A-001", status="baseline", layer="bus", extra="", title="A"))
            reqs = R.load_requirements(rd)
            with redirect_stdout(io.StringIO()):
                R.cmd_map(R.Workspace(reqs, {}, rd), d)
            p = os.path.join(rd, "_map.json")
            with open(p, encoding="utf-8") as f:
                text = f.read()
            self.assertIn('"engine_version": "' + R.MAP_ENGINE_VERSION + '"', text)
            _write(p, text.replace('"engine_version": "' + R.MAP_ENGINE_VERSION + '"', '"engine_version": "2000-01-01"'))
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = R.cmd_map(R.Workspace(reqs, {}, rd), d, True)
            self.assertEqual(code, 0, buf.getvalue())

    def test_another_command_list_alone_is_not_stale(self):  # verifies: REQ-MAP-871#CASE-3
        old, new = ({"nodes": [], "commands": {"ask": flags}} for flags in (["--design"], []))
        self.assertEqual(*(R._strip_generated(json.dumps(m)) for m in (old, new)))

    def test_a_release_span_alone_is_not_stale(self):  # verifies: REQ-MAP-871#CASE-3
        with tempfile.TemporaryDirectory() as d:
            rd = os.path.join(d, "requirements")
            _write(os.path.join(rd, "AREA-A-001.md"), REQ.format(id="AREA-A-001", status="baseline", layer="bus", extra="", title="A"))
            _write(os.path.join(d, "CHANGELOG.md"),
                   "# Changelog\n\n## plugin `v1.1.0` — 2026-01-21\n\n**Second.**\n\n"
                   "## plugin `v1.0.0` — 2026-01-18\n\n**First.**\n")
            reqs = R.load_requirements(rd)
            ws = R.Workspace(reqs, {}, rd)
            with redirect_stdout(io.StringIO()):
                R.cmd_map(ws, d)
            p = os.path.join(rd, "_map.json")
            with open(p, encoding="utf-8") as f:
                data = json.load(f)
            entry = data["history"][0]["entries"][0]
            self.assertEqual("v1.1.0", entry["version"])
            # What a tag pushed after the commit does: the point becomes a span.
            entry["first_commit"], entry["last_commit"] = "2026-01-19", "2026-01-21"
            _write(p, json.dumps(data, indent=2))
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(R.cmd_map(ws, d, True), 0, buf.getvalue())
            entry["headline"] = "Something else"
            _write(p, json.dumps(data, indent=2))
            buf = io.StringIO()
            with redirect_stdout(buf):
                self.assertEqual(R.cmd_map(ws, d, True), 1, buf.getvalue())
            self.assertIn("_map.json", buf.getvalue())

    def test_a_history_of_the_wrong_shape_is_compared_not_a_crash(self):  # verifies: REQ-MAP-871#CASE-3
        for history in (5, True, None, "x", {"a": 1}, [5, None], [{"entries": 5}],
                        [{"entries": [5, None]}]):
            with self.subTest(history=history):
                text = json.dumps({"nodes": [], "history": history})
                self.assertEqual(history, json.loads(R._strip_generated(text))["history"])


class ClosedPipe(unittest.TestCase):  # tested-by: ARCH-PIPE-046  # tested-by: REQ-PIPE-893
    def test_broken_pipe_and_windows_einval_exit_zero(self):  # verifies: REQ-PIPE-893#CASE-1  # verifies: ARCH-PIPE-046#CASE-1
        def boom_pipe():
            raise BrokenPipeError()
        def boom_einval():
            raise OSError(errno.EINVAL, "Invalid argument")
        with mock.patch.object(R, "_pipe_closed", return_value=0):
            self.assertEqual(R._run_cli(boom_pipe), 0)
            self.assertEqual(R._run_cli(boom_einval), 0)

    def test_a_real_process_whose_reader_leaves_exits_zero(self):  # verifies: REQ-PIPE-893#CASE-1
        code = ("import sys, reqmap as R\n"
                "def endless():\n"
                "    while True: print('x' * 200)\n"
                "sys.exit(R._run_cli(endless))\n")
        with subprocess.Popen([sys.executable, "-X", "utf8", "-c", code],
                              cwd=os.path.dirname(os.path.abspath(R.__file__)),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE) as p:
            p.stdout.readline()
            p.stdout.close()
            err = p.stderr.read()
            self.assertEqual(p.wait(timeout=60), 0)
        self.assertEqual(err, b"")

    def test_other_oserror_propagates(self):  # verifies: REQ-PIPE-893#CASE-2  # verifies: ARCH-PIPE-046#CASE-2
        # an EINVAL that names a file is a bad path, not a reader that left
        for error in (OSError(errno.ENOENT, "missing"),
                      OSError(errno.EINVAL, "Invalid argument", "a?b.md")):
            with mock.patch.object(R, "_pipe_closed", return_value=0), \
                 self.assertRaises(OSError) as caught:
                R._run_cli(mock.Mock(side_effect=error))
            self.assertIs(caught.exception, error)

    def test_normal_exit_code_passes_through(self):  # verifies: REQ-PIPE-893#CASE-3  # verifies: ARCH-PIPE-046#CASE-3
        self.assertEqual(R._run_cli(lambda: 3), 3)
        self.assertEqual(R._run_cli(lambda: None), 0)


class SpecLevel(unittest.TestCase):  # tested-by: ARCH-LEVEL-051  # tested-by: REQ-LEVEL-862
    """The `level:` axis: validated, optional, and granting no exemption."""

    def _check(self, files):
        with tempfile.TemporaryDirectory() as d:
            for name, body in files.items():
                _write(os.path.join(d, name), body)
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = R.cmd_check(R.Workspace(reqs, members, d, d), False)
            return code, buf.getvalue()

    def test_a_known_level_is_accepted(self):  # verifies: ARCH-LEVEL-051#CASE-1  # verifies: REQ-LEVEL-862#CASE-1
        for level in ("system", "architecture", "code"):
            code, out = self._check({"A-FOO-001.md": REQ.format(
                id="A-FOO-001", status="baseline", layer="feature",
                extra="level: {}\n".format(level), title="T")})
            self.assertNotIn("invalid level", out)
            self.assertEqual(code, 0, out)

    def test_an_unknown_level_is_an_error(self):  # verifies: ARCH-LEVEL-051#CASE-2  # verifies: REQ-LEVEL-862#CASE-6
        code, out = self._check({"A-FOO-001.md": REQ.format(
            id="A-FOO-001", status="baseline", layer="feature",
            extra="level: detailed\n", title="T")})
        self.assertIn("invalid level", out)
        self.assertEqual(code, 1)

    def test_a_list_where_one_word_belongs_is_an_error_not_a_crash(self):
        # verifies: REQ-LEVEL-862#CASE-6
        good = {"status": "baseline", "layer": "feature", "level": "code"}
        for key in good:
            meta = dict(good, **{key: "[code, bus]"})
            code, out = self._check({"A-FOO-001.md": REQ.format(
                id="A-FOO-001", status=meta["status"], layer=meta["layer"],
                extra="level: {}\n".format(meta["level"]), title="T")})
            self.assertIn("invalid {} '[code, bus]'".format(key), out)
            self.assertEqual(code, 1)

    def test_absent_level_says_nothing(self):  # verifies: ARCH-LEVEL-051#CASE-3  # verifies: REQ-LEVEL-862#CASE-2
        _, out = self._check({"A-FOO-001.md": REQ.format(
            id="A-FOO-001", status="baseline", layer="feature", extra="", title="T")})
        self.assertNotIn("level", out.replace("levels", ""))

    def test_no_level_is_tied_to_a_layer(self):  # verifies: REQ-LEVEL-862#CASE-3
        for layer in sorted(R.VALID_LAYER):
            for level in sorted(R.VALID_LEVEL):
                code, out = self._check({"A-FOO-001.md": REQ.format(
                    id="A-FOO-001", status="baseline", layer=layer,
                    extra="level: {}\n".format(level), title="T")})
                self.assertEqual((0, 0), (code, out.count("ERROR")), out)

    def test_a_level_grants_no_implementation_exemption(self):  # verifies: ARCH-LEVEL-051#CASE-4  # verifies: REQ-LEVEL-862#CASE-4
        # architecture owns code, unlike `aggregate` — the whole reason the two axes stay
        # separate. A level must never remove a requirement from the confirmed-code rule.
        code, out = self._check({"A-FOO-001.md": REQ.format(
            id="A-FOO-001", status="confirmed", layer="feature",
            extra="level: architecture\n", title="T")})
        self.assertIn("no implements", out)
        self.assertEqual(code, 1)
        self.assertNotIn("architecture", str(R.IMPL_EXEMPT_LAYERS))


class VRungs(unittest.TestCase):  # tested-by: REQ-VRUNGS-054
    """Each specification level answered by the verification level that discharges it."""

    def _check(self, files, levels):
        with tempfile.TemporaryDirectory() as d:
            for name, body in files.items():
                _write(os.path.join(d, name), body)
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                R.cmd_check(R.Workspace(reqs, members, d, d, None, levels), False)
            return buf.getvalue()

    def _req(self, rid, level):
        return REQ.format(id=rid, status="confirmed", layer="feature",
                          extra="level: %s\n" % level, title="T")

    def test_a_level_verified_at_the_wrong_depth_warns(self):  # verifies: REQ-VRUNGS-054#CASE-1
        out = self._check({"A-SYS-001.md": self._req("A-SYS-001", "system")},
                          {"A-SYS-001": {"unit": [("t.py", 1)]}})
        self.assertIn("not @system", out)

    def test_the_paired_level_is_silent(self):  # verifies: REQ-VRUNGS-054#CASE-2
        out = self._check({"A-ARCH-001.md": self._req("A-ARCH-001", "architecture")},
                          {"A-ARCH-001": {"integration": [("t.py", 1)]}})
        self.assertNotIn("not @integration", out)

    def test_no_levelled_link_is_never_judged(self):  # verifies: REQ-VRUNGS-054#CASE-3
        out = self._check({"A-SYS-001.md": self._req("A-SYS-001", "system")}, {})
        self.assertNotIn("not @system", out)

    def test_no_declared_level_is_never_judged(self):  # verifies: REQ-VRUNGS-054#CASE-3
        out = self._check({"A-FOO-001.md": REQ.format(
            id="A-FOO-001", status="confirmed", layer="feature", extra="", title="T")},
            {"A-FOO-001": {"unit": [("t.py", 1)]}})
        self.assertNotIn("not @", out)

    def test_a_draft_is_never_judged_by_its_test_levels(self):
        # Both level rules read confirmed requirements only.
        draft = REQ.format(id="A-SYS-001", status="draft", layer="bus",
                           extra="level: code\n", title="T")
        for text, judged in ((draft, False), (draft.replace("draft", "confirmed"), True)):
            out = self._check({"A-SYS-001.md": text}, {"A-SYS-001": {"system": [("t.py", 1)]}})
            self.assertEqual(judged, "not @unit" in out, out)
            self.assertEqual(judged, "verified only at @system" in out, out)

    def test_the_pairing_is_the_v(self):
        self.assertEqual(R.LEVEL_TEST_PAIR,
                         {"system": "system", "architecture": "integration", "code": "unit"})


# collected instead of 494, 16 silently skipped in the invocation
# CLAUDE.md documents. CI runs `-m unittest`, which imports the whole
# module first, so CI never saw the gap.


class GateRules(unittest.TestCase):  # tested-by: ARCH-RULES-059  # tested-by: REQ-RULES-947  # tested-by: REQ-RULES-948
    """The gate rule registry: one bus every consumer of 'what is wrong' reads."""

    def _run(self, files, **kw):
        with tempfile.TemporaryDirectory() as d:
            for name, text in files.items():
                _write(os.path.join(d, name), text)
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = R.cmd_check(R.Workspace(reqs, members, d, d), False, **kw)
            return code, buf.getvalue()

    def test_codes_are_unique_and_severities_valid(self):  # verifies: REQ-RULES-947#CASE-1  # verifies: ARCH-RULES-059#CASE-1
        ids = [r.id for r in R.GATE_RULES]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(r.severity in ("error", "warn") for r in R.GATE_RULES))
        self.assertTrue(all(re.fullmatch(r"RM\d{3}", i) for i in ids))

    def test_duplicate_code_is_refused(self):  # verifies: REQ-RULES-947#CASE-2
        with self.assertRaises(ValueError):
            R.gate_rule("RM001", "warn")(lambda ctx: iter(()))
        self.assertEqual(sum(1 for r in R.GATE_RULES if r.id == "RM001"), 1)

    def test_strict_promotes_only_strict_rules(self):  # verifies: REQ-RULES-947#CASE-3
        with tempfile.TemporaryDirectory() as d:
            body = REQ.format(id="AREA-A-001", status="confirmed", layer="feature",
                              extra="milestone: nope\n", title="T") + "## Description\n- x\n## Cases\n- y\n"
            _write(os.path.join(d, "AREA-A-001.md"), body)
            _write(os.path.join(d, "impl.py"), tag("AREA-A-001") + "\n")
            R.save_lock(d, {"AREA-A-001": "0000deadbeef"})
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            ctx = R.GateContext(R.Workspace(reqs, members, d, d))
            ctx.full_member_hashes = None
            errors, warns = R.run_gate_rules(ctx, strict=True)
        self.assertIn("RM018", [e["rule"] for e in errors])          # DRIFT promoted
        self.assertIn("RM004", [w["rule"] for w in warns])           # milestone stays a warn
        self.assertNotIn("RM004", [e["rule"] for e in errors])

    def test_health_and_gate_agree_on_link_sync(self):  # verifies: REQ-RULES-947#CASE-4  # verifies: ARCH-RULES-059#CASE-2
        reqs = {"AREA-A-001": R.Requirement(meta={"id": "AREA-A-001", "status": "confirmed", "layer": "feature"},
                                            body="", path="x", block=0)}
        members = {"AREA-Z-999": [("implements", "z.py", 1)]}
        errs = R._link_sync_errors(reqs, members)
        self.assertEqual(len(errs), 2)
        self.assertTrue(any("dangling tag" in e for e in errs))
        self.assertTrue(any("no implements: tag" in e for e in errs))

    def test_code_is_printed_with_severity(self):  # verifies: REQ-RULES-948#CASE-1
        files = {"AREA-A-001.md": REQ.format(id="AREA-A-001", status="baseline", layer="feature",
                                             extra="milestone: nope\n", title="T")}
        _code, out = self._run(files)
        self.assertIn("WARN  RM004 AREA-A-001: milestone 'nope' is malformed", out)

    def test_json_carries_findings_records(self):  # verifies: REQ-RULES-948#CASE-2
        files = {"AREA-A-001.md": REQ.format(id="AREA-A-001", status="baseline", layer="feature",
                                             extra="milestone: nope\n", title="T")}
        _code, out = self._run(files, mode=R.GateMode(as_json=True))
        data = json.loads(out)
        f = [x for x in data["findings"] if x["rule"] == "RM004"]
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0]["severity"], "warn")
        self.assertEqual(f[0]["rid"], "AREA-A-001")
        self.assertTrue(any("malformed" in w for w in data["warnings"]))

    def test_gate_exempt_silences_one_rule_for_one_requirement(self):  # verifies: REQ-RULES-948#CASE-3  # verifies: ARCH-RULES-059#CASE-3
        files = {
            "AREA-A-001.md": REQ.format(id="AREA-A-001", status="baseline", layer="feature",
                                        extra="milestone: nope\ngate_exempt: [RM004]\n", title="A"),
            "AREA-B-002.md": REQ.format(id="AREA-B-002", status="baseline", layer="feature",
                                        extra="milestone: nope\n", title="B"),
        }
        _code, out = self._run(files)
        self.assertNotIn("AREA-A-001: milestone", out)
        self.assertIn("RM004 AREA-B-002: milestone", out)

    def test_exemption_does_not_reach_another_rule(self):  # verifies: REQ-RULES-948#CASE-4
        files = {
            "AREA-A-001.md": REQ.format(id="AREA-A-001", status="confirmed", layer="feature",
                                        extra="milestone: nope\ngate_exempt: [RM004]\n", title="A")
                             + "## Description\n- x\n## Cases\n- y\n",
            "impl.py": tag("AREA-A-001") + "\n",
        }
        _code, out = self._run(files)
        # the RULE must not fire; a bare substring search would also match RM030 quoting
        # the exempted code back in its own message ("`gate_exempt: [RM004]` silences...")
        self.assertNotIn("RM004 AREA-A-001", out)
        self.assertIn("RM007 AREA-A-001: confirmed but no tested-by", out)


class MemberHashPerDefinition(unittest.TestCase):  # tested-by: REQ-MEMBERDRIFT-982
    """The hash keys on the definition a tag sits in, so a shared file stays attributable."""

    TWO_OWNERS = ('def alpha():\n    """A."""\n    # implements: REQ-A-001\n    return 1\n'
                  '\n\ndef beta():\n    """B."""\n    # implements: REQ-B-001\n    return 2\n')

    def _hashes(self, d, src, name="mod.py"):
        _write(os.path.join(d, "src", name), src)
        members = R.scan_members(d, os.path.join(d, "requirements"))
        return R.compute_member_hashes(d, members), members

    def test_one_file_two_owners_two_keys(self):  # verifies: REQ-MEMBERDRIFT-982#CASE-1
        """Per file this recorded nothing at all: two owners meant the file was dropped."""
        with tempfile.TemporaryDirectory() as d:
            h, _ = self._hashes(d, self.TWO_OWNERS)
        self.assertEqual(sorted(h), ["REQ-A-001", "REQ-B-001"])
        self.assertEqual(list(h["REQ-A-001"]), ["src/mod.py#alpha"])
        self.assertEqual(list(h["REQ-B-001"]), ["src/mod.py#beta"])

    def test_drift_names_only_the_changed_definition(self):  # verifies: REQ-MEMBERDRIFT-982#CASE-2
        with tempfile.TemporaryDirectory() as d:
            rq = os.path.join(d, "requirements")
            for rid in ("REQ-A-001", "REQ-B-001"):
                _write(os.path.join(rq, rid + ".md"),
                       REQ.format(id=rid, status="confirmed", layer="feature",
                                  extra="", title=rid))
            baseline, _ = self._hashes(d, self.TWO_OWNERS)
            changed = self.TWO_OWNERS.replace("return 2", "return 999")
            current, members = self._hashes(d, changed)
            reqs = R.load_requirements(rq)
            lock = {rid: R.binding_hash(r["body"]) for rid, r in reqs.items()}
            drift = R.member_drift(reqs, members, lock, baseline, d, current=current)
        self.assertEqual(drift, [("REQ-B-001", "src/mod.py#beta")])

    def test_a_shared_definition_is_still_dropped(self):  # verifies: REQ-MEMBERDRIFT-982#CASE-3
        """Sharing a file is no longer sharing a key; sharing a DEFINITION still is."""
        src = ('def both():\n    """X."""\n'
               '    # implements: REQ-A-001\n    # implements: REQ-B-001\n    return 1\n')
        with tempfile.TemporaryDirectory() as d:
            h, _ = self._hashes(d, src)
        self.assertEqual(h, {})

    def test_a_parent_beside_its_child_is_not_a_second_owner(self):  # verifies: REQ-MEMBERDRIFT-982#CASE-7
        src = ('def f():\n    # implements: ARCH-P-001\n    # implements: REQ-A-001\n'
               '    return 1\n')

        def req(*up):
            return {"meta": {"satisfies": list(up)}, "body": ""}
        with tempfile.TemporaryDirectory() as d:
            _, members = self._hashes(d, src)
            chain = {"ARCH-P-001": req(), "MID-M-001": req("ARCH-P-001"),
                     "REQ-A-001": req("MID-M-001")}
            h = R.compute_member_hashes(d, members, chain)
            unrelated = R.compute_member_hashes(
                d, members, {"ARCH-P-001": req(), "REQ-A-001": req()})
            cycle = R.compute_member_hashes(
                d, members, {"ARCH-P-001": req("REQ-A-001"), "REQ-A-001": req("ARCH-P-001")})
        self.assertEqual({k: list(v) for k, v in h.items()}, {"REQ-A-001": ["src/mod.py#f"]})
        self.assertEqual(unrelated, {})
        self.assertEqual(cycle, {})

    def test_a_non_python_member_keeps_the_plain_path(self):  # verifies: REQ-MEMBERDRIFT-982#CASE-4
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "notes.md"), "# doc\n\n<!-- implements: REQ-A-001 -->\n")
            members = R.scan_members(d, os.path.join(d, "requirements"))
            h = R.compute_member_hashes(d, members)
        self.assertEqual(list(h.get("REQ-A-001", {})), ["notes.md"])

    def test_a_module_level_tag_keeps_the_whole_file_key(self):  # verifies: REQ-MEMBERDRIFT-982#CASE-4
        with tempfile.TemporaryDirectory() as d:
            h, _ = self._hashes(d, "# implements: REQ-A-001\nVALUE = 1\n")
        self.assertEqual(list(h.get("REQ-A-001", {})), ["src/mod.py"])

    def test_crlf_does_not_read_as_drift(self):  # verifies: REQ-MEMBERDRIFT-982#CASE-5
        """The span hash normalises line endings, as the whole-file hash already did —
        otherwise a Windows checkout reports every member as drifted."""
        with tempfile.TemporaryDirectory() as d:
            pass
        def write_bytes(root, data):
            p = os.path.join(root, "src", "mod.py")
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "wb") as f:      # bytes: text mode would re-translate them
                f.write(data)
            members = R.scan_members(root, os.path.join(root, "requirements"))
            return R.compute_member_hashes(root, members)
        body = self.TWO_OWNERS.encode("utf-8")
        with tempfile.TemporaryDirectory() as d:
            lf = write_bytes(d, body)
        with tempfile.TemporaryDirectory() as d:
            crlf = write_bytes(d, body.replace(b"\n", b"\r\n"))
        self.assertEqual(lf, crlf)


class CasesDrift(unittest.TestCase):  # tested-by: ARCH-DRIFT-003  # tested-by: REQ-DRIFT-841  # tested-by: REQ-DRIFT-842
    def test_binding_hash_returns_fixed_length_hex(self):  # verifies: REQ-DRIFT-841#CASE-1
        body = "# T\n\n## Description\n- shall do X.\n\n## Cases\nCASE-1\n  Then X holds\n"
        h = R.binding_hash(body)
        self.assertEqual(len(h), 12)
        int(h, 16)  # must parse as hex
        self.assertEqual(h, h.lower())

    def test_legacy_output_heading_is_normative(self):  # verifies: REQ-DRIFT-841#CASE-2
        a = "# T\n\n## Output\n- shall do X.\n"
        b = "# T\n\n## Output\n- shall do Y.\n"
        self.assertNotEqual(R.binding_hash(a), R.binding_hash(b))

    def test_binding_hash_deterministic_across_calls(self):  # verifies: REQ-DRIFT-841#CASE-4
        body = "# T\n\n## Description\n- shall do X.\n"
        first, second = _in_two_processes(
            "import sys, reqmap as R; print(R.binding_hash(sys.argv[1]))", body)
        self.assertEqual(first, second)
        self.assertEqual(first.strip(), R.binding_hash(body))
        self.assertEqual(12, len(first.strip()))

    def test_no_normative_section_hashes_and_filling_it_drifts(self):  # verifies: REQ-DRIFT-841#CASE-5
        empty = "# T\n\n## Context\n- a note.\n"
        self.assertEqual(R.binding_hash(empty), R.binding_hash("# Other\n"))
        filled = empty + "\n## Description\n- `gate` writes the lock.\n"
        self.assertNotEqual(R.binding_hash(empty), R.binding_hash(filled))

    def test_save_lock_writes_sorted_indented_json(self):  # verifies: REQ-DRIFT-842#CASE-4
        with tempfile.TemporaryDirectory() as d:
            R.save_lock(d, {"Z-9": "aaaaaaaaaaaa", "A-1": "bbbbbbbbbbbb"})
            with open(os.path.join(d, "_reqlock.json"), encoding="utf-8") as f:
                text = f.read()
            self.assertGreater(text.count("\n"), 1)  # multi-line, indented
            data = json.loads(text)
            self.assertEqual(list(data.keys()), sorted(data.keys()))
            self.assertLess(text.index('"A-1"'), text.index('"Z-9"'))




class CasesTestlink018(unittest.TestCase):  # tested-by: ARCH-TESTLINK-018  # tested-by: REQ-TESTLINK-931  # tested-by: REQ-TESTLINK-933
    def test_test_shaped_string_in_docstring_still_passes(self):  # verifies: REQ-TESTLINK-931#CASE-1
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "notest.py")
            _write(p, '"""This module explains: def test_foo():  pass -- for illustration '
                      'only."""\n')
            self.assertEqual(R._test_link_problem(p), "")

    def test_each_named_shape_passes(self):
        # verifies: REQ-TESTLINK-931#CASE-3  # verifies: REQ-TESTLINK-931#CASE-4
        # verifies: REQ-TESTLINK-931#CASE-5  # verifies: REQ-TESTLINK-932#CASE-3
        with tempfile.TemporaryDirectory() as d:
            for name, body in (
                    ("a.ts", "function testAdd() { assert(1 + 1 === 2); }\n"),
                    ("a.test.js", "test('adds', () => {});\n"),
                    ("b_test.go", "func BenchmarkAdd(b *testing.B) {}\n"),
                    ("e_test.go", "func ExampleAdd() {}\n"),
                    ("f_test.go", "func FuzzAdd(f *testing.F) {}\n"),
                    ("checks.sh", "function test_restore {\n  :\n}\n")):
                p = os.path.join(d, name)
                _write(p, body)
                self.assertEqual(R._test_link_problem(p), "", name)

    def test_valid_tested_by_produces_no_warning(self):  # verifies: REQ-TESTLINK-933#CASE-4  # verifies: ARCH-TESTLINK-018#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "A-FOO-001.md"),
                   "---\nid: A-FOO-001\nstatus: confirmed\nlayer: bus\n---\n\n" + _ac_body())
            _write(os.path.join(d, "a.py"), tag("A-FOO-001") + "\n" + tb_tag("A-FOO-001")
                   + "\ndef test_it():\n    pass\n")
            reqs, members = R.load_requirements(d), R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf), redirect_stderr(io.StringIO()):
                R.cmd_check(R.Workspace(reqs, members, d, d), False)
            self.assertNotIn("tested-by", buf.getvalue())


class CasesLevel051(unittest.TestCase):  # tested-by: ARCH-LEVEL-051  # tested-by: REQ-LEVEL-862
    def test_aggregate_layer_stays_exempt_regardless_of_level(self):  # verifies: REQ-LEVEL-862#CASE-5
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "A-FOO-001.md"), REQ.format(
                id="A-FOO-001", status="confirmed", layer="aggregate",
                extra="level: architecture\ndepends_on: []\n", title="T"))
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                _code = R.cmd_check(R.Workspace(reqs, members, d, d), False)
            self.assertNotIn("no implements", buf.getvalue())


class CasesPyfloor040(unittest.TestCase):  # tested-by: ARCH-PYFLOOR-040  # tested-by: REQ-PYFLOOR-902
    def test_min_python_is_a_concrete_version_tuple(self):  # verifies: REQ-PYFLOOR-902#CASE-1
        self.assertIsInstance(R.MIN_PYTHON, tuple)
        self.assertGreaterEqual(len(R.MIN_PYTHON), 2)
        self.assertTrue(all(isinstance(p, int) for p in R.MIN_PYTHON))
        self.assertNotEqual(R.MIN_PYTHON, (0, 0))


class CasesCheck(unittest.TestCase):  # tested-by: ARCH-CHECK-006  # tested-by: REQ-CHECK-829  # tested-by: REQ-CHECK-832
    def test_confirmed_no_tested_by_warns_not_errors(self):  # verifies: REQ-CHECK-829#CASE-3
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "A-FOO-001.md"), REQ.format(
                id="A-FOO-001", status="confirmed", layer="bus", extra="", title="T"))
            _write(os.path.join(d, "mod.py"), tag("A-FOO-001") + "\n")
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = R.cmd_check(R.Workspace(reqs, members, d, d), False)
            self.assertIn("confirmed but no tested-by", buf.getvalue())
            self.assertEqual(code, 0)

    def test_open_verify_intent_finding_keeps_exit_zero(self):  # verifies: REQ-CHECK-832#CASE-2  # verifies: ARCH-FINDINGS-010#CASE-5
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "requirements", "AREA-X-001.md"),
                   _req_with_verify("AREA-X-001", ["magic 1.05, bug?"]))
            reqs = R.load_requirements(os.path.join(d, "requirements"))
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = R.cmd_check(R.Workspace(reqs, {}, os.path.join(d, "requirements")), False)
            self.assertIn("1 open verify-intent finding(s)", buf.getvalue())
            self.assertEqual(code, 0)


class CasesOrphanCode(unittest.TestCase):  # tested-by: ARCH-ORPHANCODE-034  # tested-by: REQ-ORPHANCODE-888
    def test_only_program_extensions_considered(self):  # verifies: REQ-ORPHANCODE-888#CASE-2
        with tempfile.TemporaryDirectory() as d:
            exts = (".py .js .ts .tsx .jsx .c .cc .cpp .h .hpp .java .go .rs .mjs .cjs .mts "
                    ".cts .vue .svelte .cs .php .rb .kt .kts .swift .scala .ex .exs .dart").split()
            for ext in exts + [".txt"]:
                _write(os.path.join(d, "big_" + ext[1:] + ext), _BIG_PY + "int f() {\n}\n")
            result = R.orphan_code_files(d, set())
            self.assertEqual({"big_" + e[1:] + e for e in exts}, set(result))


class CasesVlevel037(unittest.TestCase):  # tested-by: REQ-VLEVEL-946
    def _check(self, files):
        with tempfile.TemporaryDirectory() as d:
            for name, body in files.items():
                _write(os.path.join(d, name), body)
            reqs = R.load_requirements(d)
            members = R.scan_members(d, d)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = R.cmd_check(R.Workspace(reqs, members, d, d), False)
            return code, buf.getvalue()

    def test_unvalidated_need_never_bumps_exit_code(self):  # verifies: REQ-VLEVEL-946#CASE-6
        files = {
            "NEED-A-001.md": REQ.format(id="NEED-A-001", status="confirmed", layer="need",
                                        extra="", title="Validated need"),
            "NEED-B-002.md": REQ.format(id="NEED-B-002", status="confirmed", layer="need",
                                        extra="", title="Unvalidated need"),
            "t_probe.py": "# validated-against: NEED-A-001\ndef test_x():\n    pass\n",
        }
        code, out = self._check(files)
        self.assertEqual(code, 0)
        self.assertIn("validated-against", out)

    def test_system_only_bus_never_bumps_exit_code(self):  # verifies: REQ-VLEVEL-946#CASE-6
        files = {
            "CORE-X-001.md": REQ.format(id="CORE-X-001", status="confirmed", layer="bus",
                                        extra="", title="Foundation"),
            "impl.py": "# implements: CORE-X-001\ndef go():\n    return 1\n",
            "t_sys.py": "# tested-by: CORE-X-001 @system\ndef test_e2e():\n    pass\n",
        }
        code, out = self._check(files)
        self.assertEqual(code, 0)
        self.assertIn("@system", out)


class DriftReason(unittest.TestCase):  # tested-by: ARCH-DRIFT-003  # tested-by: REQ-DRIFT-988
    """`--accept-drift` is the one escape hatch in the gate. It must leave a trace."""

    def _confirmed_repo(self, d, body_tail=""):
        rdir = os.path.join(d, "requirements")
        _write(os.path.join(rdir, "REQ-A-001.md"),
               _spec("REQ-A-001", ["`gate` writes the lock file."]) + body_tail)
        _write(os.path.join(d, "impl.py"), "x = 1  " + tag("REQ-A-001"))
        _write(os.path.join(d, "test_impl.py"),
               "def test_a():" + "\n" + "    assert True  " + tb_tag("REQ-A-001"))
        return rdir

    def _drift(self, d, **kw):
        """Seed a lock, edit the contract, re-check with `kw`. Returns (rdir, output)."""
        rdir = self._confirmed_repo(d)
        reqs, members = R.load_requirements(rdir), R.scan_members(d, rdir)
        with redirect_stdout(io.StringIO()):
            R.cmd_check(R.Workspace(reqs, members, rdir, d), True)
        self._confirmed_repo(d, body_tail="\n" + "Text that changes the hash." + "\n")
        buf = io.StringIO()
        with redirect_stdout(buf):
            R.cmd_check(R.Workspace(R.load_requirements(rdir), members, rdir, d), True, **kw)
        return rdir, buf.getvalue()

    def test_a_reason_is_recorded_where_a_reviewer_reads_it(self):  # verifies: ARCH-DRIFT-003#CASE-5  # verifies: REQ-DRIFT-988#CASE-1
        with tempfile.TemporaryDirectory() as d:
            rdir, _out = self._drift(d, accept_drift="renamed the flag")
            log = R.load_driftlog(rdir)
        self.assertIn("REQ-A-001", log)
        self.assertEqual("renamed the flag", log["REQ-A-001"]["reason"])
        self.assertTrue(log["REQ-A-001"]["hash"])

    def test_a_bare_waiver_is_recorded_with_no_reason(self):  # verifies: REQ-DRIFT-988#CASE-2
        # Silence is a legible answer. Recording only the explained waivers would make
        # the UNexplained one the invisible one, which is backwards.
        with tempfile.TemporaryDirectory() as d:
            rdir, _out = self._drift(d, accept_drift=True)
            log = R.load_driftlog(rdir)
        self.assertIn("REQ-A-001", log)
        self.assertIsNone(log["REQ-A-001"]["reason"])

    def test_a_demotion_records_nothing(self):  # verifies: REQ-DRIFT-988#CASE-3
        with tempfile.TemporaryDirectory() as d:
            rdir, out = self._drift(d, accept_drift=False)
            self.assertIn("demoted:", out)
            self.assertFalse(os.path.exists(R._driftlog_path(rdir)))

    def test_a_retired_id_is_pruned_from_the_log(self):  # verifies: REQ-DRIFT-988#CASE-4
        with tempfile.TemporaryDirectory() as d:
            rdir, _out = self._drift(d, accept_drift="first")
            R.save_driftlog(rdir, dict(R.load_driftlog(rdir),
                                       **{"GONE-X-999": {"hash": "abc", "reason": "old"}}))
            self._confirmed_repo(d, body_tail="\n" + "Changed again." + "\n")
            members = R.scan_members(d, rdir)
            with redirect_stdout(io.StringIO()):
                R.cmd_check(R.Workspace(R.load_requirements(rdir), members, rdir, d), True,
                            accept_drift="second")
            log = R.load_driftlog(rdir)
        self.assertNotIn("GONE-X-999", log)
        self.assertEqual("second", log["REQ-A-001"]["reason"])

    def test_a_forward_schema_fails_open(self):  # verifies: REQ-DRIFT-988#CASE-5
        with tempfile.TemporaryDirectory() as d:
            rdir = os.path.join(d, "requirements")
            os.makedirs(rdir)
            _write(R._driftlog_path(rdir),
                   json.dumps({"_schema": R.DRIFTLOG_SCHEMA + 1, "accepted": {"A-1": {}}}))
            self.assertEqual({}, R.load_driftlog(rdir))

    def test_the_flag_takes_a_reason_and_still_works_bare(self):  # verifies: ARCH-DRIFT-003#CASE-6
        # `nargs="?"` must not swallow the flag that follows it: `--accept-drift --code ..`
        # was the shape that would have silently eaten the code root.
        p = R._build_parser()
        self.assertIs(False, p.parse_args(["sync"]).accept_drift)
        self.assertIs(True, p.parse_args(["sync", "--accept-drift"]).accept_drift)
        self.assertEqual("why", p.parse_args(["sync", "--accept-drift", "why"]).accept_drift)
        a = p.parse_args(["sync", "--accept-drift", "--code", ".."])
        self.assertIs(True, a.accept_drift)
        self.assertEqual("..", a.code)


class DriftSeverityConfig(unittest.TestCase):  # tested-by: ARCH-RULES-059  # tested-by: REQ-RULES-989
    """A repo may promote drift for ITSELF. The default never moves."""

    def setUp(self):
        self._saved = R.DRIFT_SEVERITY

    def tearDown(self):
        R.config.DRIFT_SEVERITY = self._saved

    def _drifted_ctx(self, d, exempt=""):
        rdir = os.path.join(d, "requirements")
        _write(os.path.join(rdir, "REQ-A-001.md"),
               _spec("REQ-A-001", ["`gate` writes the lock file."], extra=exempt))
        _write(os.path.join(d, "impl.py"), "x = 1  " + tag("REQ-A-001"))
        reqs, members = R.load_requirements(rdir), R.scan_members(d, rdir)
        R.save_lock(rdir, {"REQ-A-001": "stale-hash-from-an-older-contract"})
        return R.GateContext(R.Workspace(reqs, members, rdir, d))

    def _codes(self, ctx):
        errors, warns = R.run_gate_rules(ctx)
        return ([f["rule"] for f in errors], [f["rule"] for f in warns])

    def test_the_default_is_still_warn(self):  # verifies: ARCH-RULES-059#CASE-4  # verifies: REQ-RULES-989#CASE-1
        with tempfile.TemporaryDirectory() as d:
            errs, warns = self._codes(self._drifted_ctx(d))
        self.assertNotIn("RM018", errs)
        self.assertIn("RM018", warns)

    def test_config_promotes_drift_for_this_repo_only(self):  # verifies: ARCH-RULES-059#CASE-5  # verifies: REQ-RULES-989#CASE-2
        with tempfile.TemporaryDirectory() as d:
            ctx = self._drifted_ctx(d)
            R.apply_config({"DRIFT_SEVERITY": "error"}, out=io.StringIO())
            errs, _warns = self._codes(ctx)
        self.assertIn("RM018", errs)

    def test_a_requirements_own_exemption_still_wins(self):  # verifies: ARCH-RULES-059#CASE-6  # verifies: REQ-RULES-989#CASE-3
        # A repo-wide dial must not overrule a decision written down per requirement.
        with tempfile.TemporaryDirectory() as d:
            ctx = self._drifted_ctx(d, exempt="gate_exempt: [RM018]" + "\n")
            R.apply_config({"DRIFT_SEVERITY": "error"}, out=io.StringIO())
            errs, warns = self._codes(ctx)
        self.assertNotIn("RM018", errs)
        self.assertNotIn("RM018", warns)

    def test_a_mistyped_value_is_reported_not_silently_ignored(self):  # verifies: REQ-RULES-989#CASE-4
        # apply_config's numeric branch would have rejected every string outright, so a
        # repo could never set this at all; a typo must be loud, not a silent default.
        out = io.StringIO()
        self.assertEqual([], R.apply_config({"DRIFT_SEVERITY": "eror"}, out=out))
        self.assertEqual("warn", R.DRIFT_SEVERITY)
        self.assertIn("DRIFT_SEVERITY", out.getvalue())

    def test_the_registry_is_not_mutated(self):  # verifies: REQ-RULES-989#CASE-5
        # `audit` runs cmd_check twice over the same module-level GATE_RULES; a promotion
        # written back onto the Rule would leak from the first run into the second.
        before = {r.id: r.severity for r in R.GATE_RULES}
        with tempfile.TemporaryDirectory() as d:
            ctx = self._drifted_ctx(d)
            R.apply_config({"DRIFT_SEVERITY": "error"}, out=io.StringIO())
            self._codes(ctx)
        self.assertEqual(before, {r.id: r.severity for r in R.GATE_RULES})


class SinceScopesNotFacts(unittest.TestCase):  # tested-by: ARCH-CHECK-006  # tested-by: REQ-CHECK-831
    """--since says which requirements are reported on, never what a rule may read."""

    BODY = "## Description\n- x\n\n## Cases\nCASE-1 x\n"

    def _ctx(self, narrowed, full):
        reqs = {rid: {"meta": {"id": rid, "layer": "need", "status": "confirmed"},
                      "body": self.BODY} for rid in full}
        ws = R.Workspace(reqs, narrowed, "requirements", ".", {}, {})
        return R.GateContext(ws, since="HEAD~1", full_members=full)

    def test_a_validated_need_outside_the_diff_is_not_warned_about(self):  # verifies: REQ-CHECK-831#CASE-5
        full = {"SYS-A-001": [("validated-against", "a.md", 1)],
                "SYS-B-002": [("validated-against", "b.md", 1)]}
        ctx = self._ctx({"SYS-A-001": full["SYS-A-001"]}, full)
        self.assertEqual(list(R._need_not_validated_rule(ctx)), [])

    def test_a_genuinely_unvalidated_need_in_the_diff_still_warns(self):  # verifies: REQ-CHECK-831#CASE-5
        full = {"SYS-A-001": [("validated-against", "a.md", 1)],
                "SYS-B-002": [("implements", "b.py", 1)]}
        ctx = self._ctx({"SYS-B-002": full["SYS-B-002"]}, full)
        self.assertEqual([rid for rid, _ in R._need_not_validated_rule(ctx)], ["SYS-B-002"])

    def test_drift_outside_the_diff_still_names_its_members(self):  # verifies: REQ-CHECK-829#CASE-2
        # A diff that touches none of the drifted requirement's files narrows `members`
        # to nothing; the warning must still name `impl.py:1`, not "no members tagged".
        with tempfile.TemporaryDirectory() as d:
            rdir = os.path.join(d, "requirements")
            _write(os.path.join(rdir, "REQ-A-001.md"),
                   _spec("REQ-A-001", ["`gate` writes the lock file."]))
            _write(os.path.join(d, "impl.py"), "x = 1  " + tag("REQ-A-001"))
            reqs, full = R.load_requirements(rdir), R.scan_members(d, rdir)
            R.save_lock(rdir, {"REQ-A-001": "stale-hash-from-an-older-contract"})
            ctx = R.GateContext(R.Workspace(reqs, {}, rdir, d),
                                since="HEAD~1", full_members=full)
            msgs = [m for _rid, m in R._drift_rule(ctx)]
        self.assertEqual(len(msgs), 1)
        self.assertIn("re-check 1 member(s): impl.py:1", msgs[0])
        self.assertNotIn("no members tagged", msgs[0])

    def test_the_opt_in_is_read_from_the_whole_tree(self):
        full = {"SYS-A-001": [("validated-against", "a.md", 1)]}
        self.assertTrue(self._ctx({}, full).any_validation)
        self.assertFalse(self._ctx({}, {"SYS-A-001": [("implements", "a.py", 1)]}).any_validation)


class DanglingVerifies(unittest.TestCase):  # tested-by: REQ-DANGLINGVERIFY-1009 @unit
    """RM013 read one direction only. A `# verifies: <id>#CASE-N` naming a case that does
    not exist was accepted in silence — and it is the very thing that flips RM013 on, so a
    typo produced `0/2 criteria carry a tag` for a file that plainly carries one."""

    CASES = ("CASE-1 - real\n  Given x\n  When y\n  Then z",
             "CASE-2 - also real\n  Given x\n  When y\n  Then z")

    def _gate(self, tags):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        _write(os.path.join(d, "ARCH-FOO-001.md"),
               _spec("ARCH-FOO-001", ["does a thing"], cases=self.CASES))
        _write(os.path.join(d, "test_foo.py"),
               tb_tag("ARCH-FOO-001") + "\n" + tags + "\ndef test_a(): pass\n")
        buf = io.StringIO()
        with redirect_stdout(buf), redirect_stderr(buf):
            code = R.cmd_check(R.Workspace(R.load_requirements(d), R.scan_members(d, d), d, d),
                               False)
        return code, buf.getvalue()

    def test_a_case_that_does_not_exist_is_named(self):  # verifies: REQ-DANGLINGVERIFY-1009#CASE-1
        code, out = self._gate("# verifies: ARCH-FOO-001#CASE-99")
        self.assertIn("RM034", out)
        self.assertIn("CASE-99", out)
        self.assertIn("names no such case", out)
        self.assertIn("CASE-1, CASE-2", out)      # the labels that DO exist are listed
        self.assertEqual(code, 1)                  # warn-only: the 1 is RM006/RM013, not us

    def test_a_real_case_label_is_silent(self):  # verifies: REQ-DANGLINGVERIFY-1009#CASE-2
        _code, out = self._gate("# verifies: ARCH-FOO-001#CASE-1\n# verifies: ARCH-FOO-001#CASE-2")
        self.assertNotIn("RM034", out)

    def test_the_warning_names_the_file_and_line(self):  # verifies: REQ-DANGLINGVERIFY-1009#CASE-3
        _code, out = self._gate("# verifies: ARCH-FOO-001#CASE-99")
        line = next(l for l in out.splitlines() if "RM034" in l)
        self.assertIn("test_foo.py:2", line)

    def test_an_unlabelled_requirement_is_exempt(self):  # verifies: REQ-DANGLINGVERIFY-1009#CASE-4
        # per-case coverage only applies to requirements that label their criteria, so an
        # unlabelled one cannot dangle — the same exemption RM013 makes.
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        _write(os.path.join(d, "AREA-FOO-001.md"),
               REQ.format(id="AREA-FOO-001", status="confirmed", layer="bus", extra="", title="Foo")
               + "\n## Description\nEvery bullet below is binding.\n- does a thing\n"
                 "\n## Cases\n- an unlabelled bullet criterion\n")
        _write(os.path.join(d, "test_foo.py"),
               tb_tag("AREA-FOO-001") + "\n# verifies: AREA-FOO-001#CASE-3\ndef test_a(): pass\n")
        buf = io.StringIO()
        with redirect_stdout(buf), redirect_stderr(buf):
            R.cmd_check(R.Workspace(R.load_requirements(d), R.scan_members(d, d), d, d), False)
        self.assertNotIn("RM034", buf.getvalue())

    def test_a_tag_naming_no_requirement_is_reported_too(self):  # verifies: REQ-DANGLINGVERIFY-1009#CASE-5
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        _write(os.path.join(d, "ARCH-FOO-001.md"),
               _spec("ARCH-FOO-001", ["does a thing"], cases=self.CASES))
        _write(os.path.join(d, "test_foo.py"),
               tb_tag("ARCH-FOO-001") + "\n# verifies: ARCH-NOSUCH-404#CASE-1\ndef test_a(): pass\n")
        buf = io.StringIO()
        with redirect_stdout(buf), redirect_stderr(buf):
            R.cmd_check(R.Workspace(R.load_requirements(d), R.scan_members(d, d), d, d), False)
        out = buf.getvalue()
        # RM001 reads `members` only and never `ac_cover`, so before RM034 this was silent
        # in BOTH rules — the assumption that RM001 covered it was wrong.
        self.assertIn("RM034", out)
        self.assertIn("ARCH-NOSUCH-404", out)
        self.assertIn("names no such requirement", out)


class DanglingWikiLink(unittest.TestCase):  # tested-by: REQ-CHECK-1035
    """RM036: an `[[ID]]` in a Description whose target no requirement defines."""

    def _rm036(self, parent_clauses, others=(), tail=""):
        with tempfile.TemporaryDirectory() as d:
            rdir = os.path.join(d, "requirements")
            _write(os.path.join(rdir, "ARCH-P-001.md"),
                   _spec("ARCH-P-001", parent_clauses) + tail)
            for rid in others:
                _write(os.path.join(rdir, rid + ".md"), _spec(rid, ["`gate` writes the lock."]))
            reqs, members = R.load_requirements(rdir), R.scan_members(d, rdir)
            _e, warns = R.run_gate_rules(R.GateContext(R.Workspace(reqs, members, rdir, d)))
        return [str(w) for w in warns if w["rule"] == "RM036"]

    def test_a_pointer_to_a_deleted_child_warns(self):  # verifies: REQ-CHECK-1035#CASE-1
        found = self._rm036(["Loading — see [[REQ-P-LOAD]].", "Probing — see [[REQ-P-PROBE]]."],
                            others=["REQ-P-PROBE"])
        self.assertEqual(1, len(found), found)
        self.assertIn("[[REQ-P-LOAD]]", found[0])
        self.assertNotIn("REQ-P-PROBE", found[0])

    def test_a_pointer_to_an_existing_requirement_is_silent(self):  # verifies: REQ-CHECK-1035#CASE-2
        self.assertEqual([], self._rm036(["Probing — see [[REQ-P-PROBE]]."],
                                         others=["REQ-P-PROBE"]))

    def test_examples_and_prose_links_are_not_links(self):  # verifies: REQ-CHECK-1035#CASE-3
        # A code span is an example; `[[child]]` is not id-shaped. Both are prose.
        self.assertEqual([], self._rm036(["Write `see [[REQ-X-001]]` to point at a child.",
                                          "Each group becomes one [[child]] line."]))

    def test_every_shape_of_code_span_is_an_example(self):  # verifies: REQ-CHECK-1035#CASE-3
        self.assertEqual([], self._rm036(["Write ``see `[[REQ-X-001]]` `` for a child.",
                                          "Write `see\n  [[REQ-X-002]]` across two lines."]))

    def test_a_stray_backtick_hides_no_link_of_the_next_clause(self):
        found = self._rm036(["A stray ` mark.", "See [[REQ-P-GONE]].", "Another ` mark."])
        self.assertEqual(1, len(found), found)

    def test_a_link_outside_the_description_is_not_checked(self):  # verifies: REQ-CHECK-1035#CASE-4
        self.assertEqual([], self._rm036(["`gate` writes the lock."],
                                         tail="\n## Context\n- Replaced [[REQ-P-GONE]].\n"))


class DocClaims(unittest.TestCase):  # tested-by: ARCH-DOCCLAIMS-071  # tested-by: REQ-DOCCLAIMS-1012
    """RM035: a number a prose document states about the corpus, re-measured.

    This repo's own CLAUDE.md claimed 68 architecture requirements against 63 and 236
    total against 263 while the gate reported zero errors — the tool's thesis failing on
    the tool's own front page, found by an outside reader rather than by a check."""

    def setUp(self):
        self._saved = R.config.DOC_CLAIM_FILES
        R.config.DOC_CLAIM_FILES = ["DOC.md"]

    def tearDown(self):
        R.config.DOC_CLAIM_FILES = self._saved

    def _rm035(self, d, doc_body, n=3):
        rdir = os.path.join(d, "requirements")
        for i in range(n):
            rid = "REQ-{}-00{}".format("ABCDE"[i], i + 1)
            _write(os.path.join(rdir, rid + ".md"),
                   _spec(rid, ["`gate` writes the lock file."]))
        _write(os.path.join(d, "DOC.md"), doc_body)
        reqs, members = R.load_requirements(rdir), R.scan_members(d, rdir)
        _errors, warns = R.run_gate_rules(R.GateContext(R.Workspace(reqs, members, rdir, d)))
        return [str(w) for w in warns if w["rule"] == "RM035"]

    def test_a_stale_marked_count_warns_with_both_numbers(self):  # verifies: REQ-DOCCLAIMS-1012#CASE-1  # verifies: ARCH-DOCCLAIMS-071#CASE-1
        with tempfile.TemporaryDirectory() as d:
            found = self._rm035(d, "This repo has <!--reqmap:total-->5 requirements.\n")
        self.assertEqual(1, len(found), found)
        self.assertIn("5", found[0])
        self.assertIn("3", found[0])
        self.assertIn("DOC.md:1", found[0])

    def test_a_current_marked_count_is_silent(self):  # verifies: REQ-DOCCLAIMS-1012#CASE-2
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(
                [], self._rm035(d, "This repo has <!--reqmap:total-->3 requirements.\n"))

    def test_an_unknown_claim_kind_is_named_not_skipped(self):  # verifies: REQ-DOCCLAIMS-1012#CASE-3
        # A mistyped kind that quietly checked nothing would be this rule's own failure mode.
        with tempfile.TemporaryDirectory() as d:
            found = self._rm035(d, "This repo has <!--reqmap:totl-->3 requirements.\n")
        self.assertEqual(1, len(found), found)
        self.assertIn("unknown claim kind", found[0])
        self.assertIn("total", found[0])
        for kind in ("Total", "level", "level:sub_system", "l2"):
            with tempfile.TemporaryDirectory() as d:
                found = self._rm035(d, "It has <!--reqmap:{}-->3 of them.\n".format(kind))
            self.assertEqual(1, len(found), kind)

    def test_a_document_with_no_marker_produces_nothing(self):  # verifies: REQ-DOCCLAIMS-1012#CASE-4  # verifies: ARCH-DOCCLAIMS-071#CASE-2
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual([], self._rm035(d, "This repo has 5 requirements, unmarked.\n"))

    def test_a_document_the_config_does_not_name_is_not_read(self):  # verifies: ARCH-DOCCLAIMS-071#CASE-3
        R.config.DOC_CLAIM_FILES = ["OTHER.md"]
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual([], self._rm035(d, "This repo has <!--reqmap:total-->5 requirements.\n"))

    def test_a_missing_document_is_skipped_without_a_finding(self):  # verifies: REQ-DOCCLAIMS-1012#CASE-4
        with tempfile.TemporaryDirectory() as d:
            rdir = os.path.join(d, "requirements")
            _write(os.path.join(rdir, "REQ-A-001.md"),
                   _spec("REQ-A-001", ["`gate` writes the lock file."]))
            reqs, members = R.load_requirements(rdir), R.scan_members(d, rdir)
            _e, warns = R.run_gate_rules(R.GateContext(R.Workspace(reqs, members, rdir, d)))
        self.assertEqual([], [w for w in warns if w["rule"] == "RM035"])

    def test_the_file_count_is_the_parsers_not_the_globs(self):  # verifies: REQ-DOCCLAIMS-1012#CASE-5
        # `requirements/` also holds _map.md, _findings.md and _ai_review.md. A glob counts
        # them; the first draft of this very rule was written from the glob number and was
        # wrong by three.
        with tempfile.TemporaryDirectory() as d:
            rdir = os.path.join(d, "requirements")
            for rid in ("REQ-A-001", "REQ-B-002"):
                _write(os.path.join(rdir, rid + ".md"),
                       _spec(rid, ["`gate` writes the lock file."]))
            _write(os.path.join(rdir, "_map.md"), "# generated, holds no requirement\n")
            counts = R.corpus_counts(R.load_requirements(rdir))
        self.assertEqual(2, counts["files"])

    def test_a_requirement_with_no_path_does_not_crash_the_count(self):  # verifies: REQ-DOCCLAIMS-1012#CASE-5
        # A requirement assembled in memory carries no `path`, and `corpus_counts` runs on
        # every gate pass. Reading the key directly raised KeyError and took the whole gate
        # down with it — three suite errors on the first full run.
        counts = R.corpus_counts({"REQ-A-001": {"meta": {"level": "code"}}})
        self.assertEqual(1, counts["total"])
        self.assertEqual(0, counts["files"])
        self.assertEqual(1, counts["level:code"])

    def test_an_axis_value_with_no_members_measures_zero(self):  # verifies: REQ-DOCCLAIMS-1012#CASE-3
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual([], self._rm035(d, "<!--reqmap:level:system-->0 needs.\n"))


class GateVerdictIsLast(unittest.TestCase):  # tested-by: ARCH-CHECK-006
    """The last line of a gate run is the gate's own verdict.

    `cmd_check` prints its counts where it runs, which is FIRST; on this repo the
    readability sub-report's count was a hundred lines below it and therefore the number
    a reader finished on. An auditor read that as the gate under-reporting itself by 32."""

    def _run(self, *args, cwd):
        reqmap = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reqmap.py")
        return subprocess.run([sys.executable, "-X", "utf8", reqmap, *args],
                              cwd=cwd, capture_output=True, text=True)

    def _seeded(self, d):
        rdir = os.path.join(d, "requirements")
        _write(os.path.join(rdir, "REQ-A-001.md"),
               _spec("REQ-A-001", ["`gate` writes the lock file."]))
        _write(os.path.join(d, "impl.py"), "x = 1  " + tag("REQ-A-001"))
        return self._run("gate", cwd=d)

    def test_nothing_prints_below_the_verdict(self):
        # verifies: REQ-CHECK-1036#CASE-4
        with tempfile.TemporaryDirectory() as d:
            out = self._seeded(d)
        lines = [l for l in out.stdout.strip().splitlines() if l.strip()]
        self.assertTrue(lines[-1].startswith("gate: "), out.stdout)
        self.assertIn("readability", lines[-1])
        self.assertIn("map freshness", lines[-1])

    def test_each_sub_report_says_which_check_it_belongs_to(self):  # verifies: ARCH-LINT-014#CASE-1
        with tempfile.TemporaryDirectory() as d:
            out = self._seeded(d)
        self.assertIn("readability: 1 non-draft requirement(s) linted", out.stdout)


class TemporalVagueTerms(unittest.TestCase):  # tested-by: ARCH-LINT-014  # tested-by: REQ-LINT-863
    """The eight temporal terms added 2026-09-15, and the three deliberately left out."""

    def _vague(self, clause):
        with tempfile.TemporaryDirectory() as d:
            rdir = os.path.join(d, "requirements")
            _write(os.path.join(rdir, "REQ-A-001.md"), _spec("REQ-A-001", [clause]))
            reqs = R.load_requirements(rdir)
            fs = R.lint_requirement("REQ-A-001", reqs["REQ-A-001"], reqs)
        return [f["detail"] for f in fs if f["check"] == "vague-term"]

    def test_a_deadline_with_no_unit_is_flagged(self):  # verifies: REQ-LINT-863#CASE-1
        self.assertTrue(any("promptly" in x for x in
                            self._vague("The broker is notified promptly.")))

    def test_positional_immediately_is_not_flagged(self):  # verifies: REQ-LINT-863#CASE-1
        # Measured over this corpus, `immediately`, `later` and `recent` scored 12 hits
        # and 12 false positives, every one positional rather than temporal. They are
        # excluded on that evidence, and this test is what records it.
        self.assertEqual([], self._vague(
            "A block starts at a line immediately followed by an id."))
        self.assertEqual([], self._vague("A later block keeps its own id."))
        self.assertEqual([], self._vague("The most recent commit wins."))


class AskVerb(unittest.TestCase):  # tested-by: REQ-CMDREGISTRY-1031 @integration
    """ADR-0044: the questions left `gate` for `ask`; since v8.0.0 the old spellings are
    refused, and every verb refuses what it does not own."""

    MOVED = (("--search", "t"), ("--dupes",), ("--review", "REQ-A-001"),
             ("--search", "t", "--top", "1"), ("--dupes", "--threshold", "0.5"))

    def _run(self, *args, cwd):
        reqmap = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reqmap.py")
        return subprocess.run([sys.executable, "-X", "utf8", reqmap, *args, "--root", cwd],
                              cwd=cwd, capture_output=True, text=True, encoding="utf-8")

    def _seed(self, d):
        _write(os.path.join(d, "requirements", "REQ-A-001.md"),
               REQ.format(id="REQ-A-001", status="draft", layer="feature", extra="", title="T"))

    def test_a_flag_v9_removed_is_refused(self):  # verifies: REQ-CMDREGISTRY-1031#CASE-6
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            def tree():
                return {os.path.join(p, n): open(os.path.join(p, n), "rb").read()
                        for p, _dirs, names in os.walk(d) for n in names}
            before = tree()
            for args in (("ask", "--i18n"), ("ask", "--design"), ("ask", "--mutation", "X"), ("sync", "--strict"),
                         ("sync", "--retire", "X"), ("sync", "--attach", "X"),
                         ("sync", "--audit-plan"), ("gate", "--badge"),
                         ("init", "--watch", "HEAD")):
                r = self._run(*args, cwd=d)
                self.assertEqual(2, r.returncode, (args, r.stdout, r.stderr))
                self.assertEqual(before, tree(), args)

    def test_old_spelling_is_refused_and_names_ask(self):  # verifies: REQ-CMDREGISTRY-1031#CASE-2
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            for args in self.MOVED:
                r = self._run("gate", *args, cwd=d)
                self.assertEqual(2, r.returncode, (args, r.stdout, r.stderr))
                self.assertIn("`ask`'s", r.stderr, args)
                self.assertNotIn("gate: PASS", r.stdout)
                self.assertNotIn("gate: FAIL", r.stdout)

    def test_every_verb_refuses_a_flag_another_verb_owns(self):  # verifies: REQ-CMDREGISTRY-1031#CASE-5
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            for verb, flag, owner in (("gate", "--no-site", "init"), ("sync", "--levels", "clarify"),
                                      ("gate", "--release", "sync"), ("init", "--strict", "gate"),
                                      ("clarify", "--risk", "gate"), ("sync", "--search", "ask")):
                r = self._run(verb, flag, cwd=d)
                self.assertEqual(2, r.returncode, (verb, flag, r.stdout, r.stderr))
                self.assertIn("`{}`".format(owner), r.stderr, (verb, flag))
            self.assertFalse(os.path.exists(os.path.join(d, "requirements", "_reqlock.json")))
            r = self._run("gate", "--no-lint", "--no-map-check", cwd=d)   # its own: accepted
            self.assertNotIn("not a `gate` flag", r.stderr)
            self.assertIn("gate: ", r.stdout, r.stderr)

    def test_ask_refuses_a_foreign_flag_and_a_missing_mode(self):  # verifies: REQ-CMDREGISTRY-1031#CASE-3
        with tempfile.TemporaryDirectory() as d:
            self._seed(d)
            for args in ((), ("--strict",), ("--risk",), ("--since", "HEAD", "--search", "t"),
                         ("--dupes", "--show", "REQ-A-001")):
                r = self._run("ask", *args, cwd=d)
                self.assertEqual(2, r.returncode, (args, r.stdout, r.stderr))
                self.assertNotIn("gate: PASS", r.stdout)
            r = self._run("gate", cwd=d)       # the verdict itself says nothing of `ask`
            self.assertNotIn("moved to `ask", r.stderr)


class AskVerbRegistry(unittest.TestCase):  # tested-by: REQ-CMDREGISTRY-1031 @unit
    """ADR-0044, read from the tables alone: the registry split and the MCP tool argv."""

    MOVED = {"--search", "--dupes", "--review", "--top", "--threshold"}

    def test_gate_owns_fourteen_flags_and_ask_the_questions(self):  # verifies: REQ-CMDREGISTRY-1031#CASE-1
        gate = {p["flag"] for p in R.COMMANDS["gate"]["params"]}
        ask = {p["flag"] for p in R.COMMANDS["ask"]["params"]}
        self.assertEqual(14, len(R.COMMANDS["gate"]["params"]))
        self.assertEqual(set(), gate & self.MOVED)
        self.assertLessEqual(self.MOVED, ask)
        self.assertIn("ask", dict(R.COMMAND_GROUPS)["read"])

    def test_no_mcp_tool_asks_gate_a_question(self):  # verifies: REQ-CMDREGISTRY-1031#CASE-4
        moved = self.MOVED
        for tool in R.mcp.MCP_TOOLS:
            flags = set(tool["argv"][1:]) | {p["flag"] for p in tool["params"] if p["flag"]}
            if tool["argv"][0] == "gate":
                self.assertEqual(set(), flags & moved, tool["name"])


class NewIsGone(unittest.TestCase):  # tested-by: REQ-NEWGONE-1034 @integration
    """ADR-0045: `new` and `new --from-todo` are removed in v8.0.0. Six verbs remain."""

    def _run(self, *args, cwd):
        reqmap = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reqmap.py")
        return subprocess.run([sys.executable, "-X", "utf8", reqmap, *args, "--root", cwd],
                              cwd=cwd, capture_output=True, text=True, encoding="utf-8")

    def test_the_verb_is_refused_and_writes_nothing(self):  # verifies: REQ-NEWGONE-1034#CASE-2
        with tempfile.TemporaryDirectory() as d:
            r = self._run("new", "AREA-GONE-001", cwd=d)
            self.assertEqual(2, r.returncode)
            self.assertFalse(os.path.exists(os.path.join(d, "requirements", "AREA-GONE-001.md")))
            self.assertIn("init", r.stderr)          # the usage line names the verbs that remain
            self.assertNotIn("AREA-GONE-001.md", r.stdout)

    def test_from_todo_is_refused_too(self):  # verifies: REQ-NEWGONE-1034#CASE-2
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "TODO.md"), "# TODO\n\n## v1.0\n- [ ] Make widget\n")
            r = self._run("new", "--from-todo", "Make widget", "--id", "REQ-W-001", cwd=d)
            self.assertEqual(2, r.returncode)
            self.assertFalse(os.path.exists(os.path.join(d, "requirements", "REQ-W-001.md")))

    def test_six_verbs_remain_and_none_is_new(self):  # verifies: REQ-NEWGONE-1034#CASE-1
        self.assertNotIn("new", R.COMMANDS)
        self.assertEqual({"init", "gate", "ask", "sync", "clarify", "mcp"}, set(R.COMMANDS))
        self.assertEqual(("init", "clarify"), dict(R.COMMAND_GROUPS)["author"])

    def test_no_mcp_tool_scaffolds(self):  # verifies: REQ-NEWGONE-1034#CASE-3
        names = {tool["name"] for tool in R.mcp.MCP_TOOLS}
        self.assertNotIn("reqmap_new", names)
        self.assertEqual([], [t for t in R.mcp.MCP_TOOLS if t["argv"][0] == "new"])

class QuietGate(unittest.TestCase):  # tested-by: REQ-CHECK-1036
    """ADR-0125: `gate` runs every rule, prints what is broken and counts the advice."""

    def _gate(self, d, *flags):
        old = sys.argv
        sys.argv = ["reqmap", "gate", "--root", d, "--code", d, "--no-map-check"] + list(flags)
        out = io.StringIO()
        try:
            with redirect_stdout(out), redirect_stderr(io.StringIO()):
                rc = R.main()
        finally:
            sys.argv = old
        return rc, out.getvalue()

    def _corpus(self, d, extra=""):
        rd = os.path.join(d, "requirements")
        _write(os.path.join(rd, "REQ-A-001.md"),
               _spec("REQ-A-001", ["`gate` writes the lock file."], extra=extra))
        _write(os.path.join(d, "a.py"), "# implements: REQ-A-001\ndef f():\n    return 1\n")

    def test_the_default_set_is_exactly_the_listed_rules(self):  # verifies: REQ-CHECK-1036#CASE-1
        self.assertEqual(R.gate.DEFAULT_RULES, frozenset((
            "RM001", "RM002", "RM003", "RM006",
            "RM005", "RM012", "RM023", "RM033", "RM034", "RM036",
            "RM016", "RM018", "RM019", "RM020",
            "RM022", "RM027", "RM037", "RM039")))
        errors = {r.id for r in R.GATE_RULES if r.severity == "error"}
        self.assertLessEqual(errors, R.gate.DEFAULT_RULES)

    def test_a_readability_warning_is_counted(self):
        # tested-by: REQ-CHECK-1036 @unit
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "requirements", "REQ-A-001.md"),
                   _spec("REQ-A-001", ["The lock is written quickly."]))
            _write(os.path.join(d, "a.py"), tag("REQ-A-001") + "\ndef f():\n    return 1\n")
            self.assertNotIn("quickly", self._gate(d)[1])
            self.assertIn("quickly", self._gate(d, "--audit")[1])

    def test_an_empty_confirmed_requirement_is_named(self):  # verifies: REQ-CHECK-1036#CASE-7
        with tempfile.TemporaryDirectory() as d:
            self._corpus(d)
            path = os.path.join(d, "requirements", "REQ-A-001.md")
            with open(path, encoding="utf-8") as f:
                text = f.read()
            _write(path, text.replace("- `gate` writes the lock file.\n", ""))
            for flags in ((), ("--strict",)):
                rc, out = self._gate(d, *flags)
                self.assertEqual(0, rc, out)
                self.assertIn("has no clauses", out)
                self.assertNotIn("All clean", out)

    def test_breakage_still_fails_a_bare_gate(self):  # verifies: REQ-CHECK-1036#CASE-2
        with tempfile.TemporaryDirectory() as d:
            self._corpus(d, extra="depends_on: [REQ-GONE-009]\n")
            rc, out = self._gate(d)
        self.assertEqual(1, rc, out)
        self.assertIn("RM003", out)

    def test_advice_is_counted_not_printed(self):  # verifies: REQ-CHECK-1036#CASE-3
        with tempfile.TemporaryDirectory() as d:
            self._corpus(d)
            rc, bare = self._gate(d)
            _, full = self._gate(d, "--full")
            _, machine = self._gate(d, "--json")
        self.assertEqual(0, rc, bare)
        self.assertEqual(bare, full)
        self.assertNotIn("RM007", bare)
        count = json.loads(machine)["advice"]
        self.assertGreater(count, 0)
        self.assertTrue(bare.rstrip().endswith("({} advice: `gate --risk`).".format(count)), bare)

    def test_the_config_and_the_flag_give_one_verdict(self):  # verifies: REQ-RULES-989#CASE-6
        with tempfile.TemporaryDirectory() as d:
            self._corpus(d)
            _write(os.path.join(d, "test_a.py"), tb_tag("REQ-A-001") + "\nx = 1\n")
            saved = R.DRIFT_SEVERITY
            try:
                plain, strict = self._gate(d), self._gate(d, "--strict")
                _write(os.path.join(d, "requirements", "_config.json"),
                       '{"DRIFT_SEVERITY": "error"}')
                config = self._gate(d)
            finally:
                R.config.DRIFT_SEVERITY = saved
        self.assertEqual((0, 1), (plain[0], strict[0]), plain[1])
        self.assertIn("ERROR RM012", strict[1])
        self.assertEqual(strict, config)


class AdviceBucket(unittest.TestCase):  # tested-by: REQ-NEXT-1220 @unit
    """`gate --risk` lists what `gate` counts."""

    _gate = QuietGate._gate
    CASES = tuple("CASE-%d — c\n  Given x\n  When y\n  Then z" % i for i in (1, 2, 3))

    def _run(self, d, *flags):
        rc, out = self._gate(d, "--risk", *flags)
        self.assertEqual(0, rc)
        return out.split("\nAdvice (", 1)[1] if "\nAdvice (" in out else ""

    def test_the_two_counts_agree(self):  # verifies: REQ-NEXT-1220#CASE-1
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "requirements", "REQ-A-001.md"),
                   _spec("REQ-A-001", ["The lock is written quickly."]))
            _write(os.path.join(d, "a.py"), tag("REQ-A-001") + "\nx = 1\n")
            count = json.loads(self._gate(d, "--json")[1])["advice"]
            self.assertIn("({} advice: `gate --risk`)".format(count), self._gate(d)[1])
            bucket = self._run(d, "--all")
        self.assertTrue(bucket.startswith("{})\n".format(count)), bucket)
        for name in ("RM007 (1)", "LINT:vague-term (1)", "REQ-A-001: "):
            self.assertIn(name, bucket)

    def test_cut_then_expanded(self):  # verifies: REQ-NEXT-1220#CASE-2
        with tempfile.TemporaryDirectory() as d:
            for rid in ("REQ-A-001", "REQ-B-002"):
                _write(os.path.join(d, "requirements", rid + ".md"),
                       _spec(rid, ["The lock of {} must be written quickly.".format(rid)]))
                _write(os.path.join(d, rid[4] + ".py"), tag(rid) + "\nx = 1\n")
            count = json.loads(self._gate(d, "--json")[1])["advice"]
            cut, whole = self._run(d), self._run(d, "--all")
        self.assertEqual(3, len(re.findall(r"^    \S", cut, re.M)), cut)
        self.assertIn("gate --risk --all", cut)
        self.assertEqual(count, len(re.findall(r"^    \S", whole, re.M)), whole)

    def test_nothing_to_advise(self):  # verifies: REQ-NEXT-1220#CASE-3
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "requirements", "REQ-A-001.md"),
                   _spec("REQ-A-001", ["`gate` writes the lock file."], self.CASES, extra="owner: Ana\n")
                   .replace("level: code\n", ""))
            _write(os.path.join(d, "a.py"), tag("REQ-A-001") + "\nx = 1\n")
            _write(os.path.join(d, "test_a.py"), "".join(
                "def test_{0}():  {1}\n    assert {0}\n".format(
                    i, "# verifies: " + "REQ-A-001#CASE-{}".format(i)) for i in (1, 2, 3))
                + tb_tag("REQ-A-001") + "\n")
            self.assertEqual("", self._run(d, "--all"))
            self.assertEqual(0, json.loads(self._gate(d, "--json")[1])["advice"])
            self.assertEqual("", self._run(d))



class PlanInput(unittest.TestCase):  # tested-by: REQ-PLANINPUT-1086
    """RM037: plan input the engine drops, repairs or cannot use."""

    BROKEN = {
        "lanes": ["Feature"],
        "cadence": {"every": "fortnight"},
        "milestones": {"v1.3.0": {"due": "soon"}, "Phase one": {"due": "2026-10-09"}},
        "bars": [
            {"title": "Bad start", "start": "tomorrow"},
            {"title": "Bad end", "start": "2026-09-20", "end": "10/05"},
            {"title": "Backwards", "start": "2026-10-05", "end": "2026-09-20"},
            {"title": "Typo lane", "lane": "Feture", "start": "2026-09-20"},
            {"title": "Ghost", "start": "2026-09-20", "req": "REQ-NOPE-009"},
            {"title": "Retired", "start": "2026-09-20", "req": "REQ-OLD-002"},
            {"title": "Fine", "start": "2026-09-20", "req": "REQ-A-001",
             "milestone": "Phase one", "items": ["read by nothing"]},
        ],
    }

    def _repo(self, d, plan):
        rd = os.path.join(d, "requirements")
        _write(os.path.join(rd, "REQ-A-001.md"), _spec("REQ-A-001", ["`gate` writes a lock."]))
        _write(os.path.join(rd, "REQ-OLD-002.md"),
               _spec("REQ-OLD-002", ["Retired."], status="deprecated"))
        _write(os.path.join(d, "a.py"), tag("REQ-A-001") + "\ndef f():\n    return 1\n")
        if plan is not None:
            _write(os.path.join(rd, "_planning.json"),
                   plan if isinstance(plan, str) else json.dumps(plan))

    def _gate(self, root, *flags):
        return subprocess.run([sys.executable,
            os.path.join(os.path.dirname(__file__), "reqmap.py"),
            "gate", *flags], cwd=root, capture_output=True, text=True)

    def _rm037(self, root, *flags):
        r = self._gate(root, "--json", *flags)
        return r.returncode, [f for f in json.loads(r.stdout)["findings"]
                              if f["rule"] == "RM037"]

    def test_every_dropped_or_misread_value_is_named(self):
        # verifies: REQ-PLANINPUT-1086#CASE-1
        with tempfile.TemporaryDirectory() as d:
            self._repo(d, self.BROKEN)
            _rc, found = self._rm037(d)
        text = "\n".join(str(f) for f in found)
        for needle in ("'Bad start': dropped", "'Bad end': `end` '10/05'",
                       "'Backwards': ends 2026-09-20 before it starts",
                       "'Typo lane': lane 'Feture'", "milestone 'v1.3.0' has no",
                       "`cadence` is not understood", "REQ-NOPE-009 - no such",
                       "REQ-OLD-002 - a deprecated"):
            self.assertIn(needle, text)
        self.assertEqual(8, len(found), text)
        # a phase name is a legitimate milestone, and an ignored key is advice
        self.assertNotIn("Phase one", text)
        self.assertNotIn("items", text)

    def test_an_impossible_date_or_wrong_container_is_named(self):
        # verifies: REQ-PLANINPUT-1086#CASE-7
        self.assertIsNone(R._parse_bar({"title": "T", "start": "2026-04-31"}))
        self.assertEqual("2026-04-30", R._parse_bar(
            {"title": "T", "start": "2026-04-30", "end": "2026-02-30"})["end"])
        for plan in ({"bars": {"title": "T", "start": "2026-09-20"}},
                     {"milestones": [{"due": "2026-09-20"}]},
                     {"bars": 5, "lanes": 3},
                     {"bars": [{"title": "T", "start": "2026-04-31"}]}):
            with tempfile.TemporaryDirectory() as d:
                self._repo(d, plan)
                rc, found = self._rm037(d)
            text = "\n".join(str(f) for f in found)
            self.assertEqual(0, rc, text)
            self.assertEqual(len(plan), len(found), text)
            self.assertNotIn("needs a title", text if "bars" in plan and
                             not isinstance(plan["bars"], list) else "")

    def test_a_boolean_progress_is_not_one_percent(self):
        # `bool` is an `int`, so `progress: true` used to render as 1%.
        dropped = R._parse_bar({"title": "T", "start": "2026-09-20", "progress": True})
        kept = R._parse_bar({"title": "T", "start": "2026-09-20", "progress": 40})
        self.assertNotIn("progress", dropped)
        self.assertEqual(40, kept["progress"])

    def test_the_bare_gate_warns_and_strict_fails(self):
        # verifies: REQ-PLANINPUT-1086#CASE-2
        with tempfile.TemporaryDirectory() as d:
            self._repo(d, self.BROKEN)
            bare_rc, bare = self._rm037(d)
            strict_rc, strict = self._rm037(d, "--strict")
            plain = self._gate(d)
        self.assertEqual((0, 1), (bare_rc, strict_rc))
        self.assertEqual({"warn"}, {f["severity"] for f in bare})
        self.assertEqual({"error"}, {f["severity"] for f in strict})
        self.assertIn("RM037", plain.stdout)

    def test_invalid_json_is_one_warning_and_never_a_crash(self):
        # verifies: REQ-PLANINPUT-1086#CASE-3
        with tempfile.TemporaryDirectory() as d:
            self._repo(d, '{"bars": [],}')
            rc, found = self._rm037(d)
        self.assertEqual(0, rc)
        self.assertEqual(1, len(found))
        self.assertIn("not valid JSON", str(found[0]))

    def test_a_clean_plan_and_no_plan_are_silent(self):
        # verifies: REQ-PLANINPUT-1086#CASE-4
        clean = {"lanes": ["Feature"], "milestones": {"v1.3.0": {"due": "2026-10-09"}},
                 "bars": [{"title": "Fine", "lane": "Feature", "start": "2026-09-20",
                           "end": "2026-09-25", "req": "REQ-A-001"}]}
        for plan in (clean, None):
            with tempfile.TemporaryDirectory() as d:
                self._repo(d, plan)
                self.assertEqual((0, []), self._rm037(d))

    def test_an_ignored_key_is_advice_outside_the_gate(self):
        # verifies: REQ-PLANINPUT-1086#CASE-5
        with tempfile.TemporaryDirectory() as d:
            self._repo(d, {"milestones": {"v1": {"due": "2026-10-09", "items": []},
                                          "v2": {"due": "2026-10-16", "items": []}},
                           "bars": []})
            lines = R.plan_ignored_key_lines(os.path.join(d, "requirements"))
            _rc, found = self._rm037(d)
        self.assertEqual(1, len(lines), lines)
        self.assertIn("key 'items' is read by nothing (milestone v1, v2)", lines[0])
        self.assertEqual([], found)

    def test_a_roadmap_link_to_no_item_is_named(self):
        # verifies: REQ-PLANINPUT-1086#CASE-6
        plan = {"bars": [{"title": "Linked", "start": "2026-09-20", "roadmap": "CSV writer"},
                         {"title": "Lost", "start": "2026-09-20", "roadmap": "Gone item"}]}
        with tempfile.TemporaryDirectory() as d:
            self._repo(d, plan)
            _write(os.path.join(d, "ROADMAP.md"), "## Now\n- [ ] CSV writer\n")
            _rc, found = self._rm037(d)
            lines = R.plan_ignored_key_lines(os.path.join(d, "requirements"))
        self.assertEqual(1, len(found), found)
        self.assertIn("bar 'Lost' links ROADMAP item 'Gone item' - no such item",
                      str(found[0]))
        self.assertEqual([], lines)


class RuleOrderIsStable(unittest.TestCase):  # tested-by: ARCH-RULES-059
    """GATE_RULES order is output order. It must not depend on which module
    a caller happens to import first: a split once let RM032 register
    before RM001, and no other test noticed."""

    ENTRIES = ("axis", "docclaims", "wikilinks", "planinput", "specvalues", "proofgaps",
               "rulesrepo",
               "rules", "gate", "audit", "audittail", "relevel", "health")

    def _order_after(self, first):
        code = ("import reqmap_engine.{}; import reqmap as R; "
                "print(' '.join(r.id for r in R.GATE_RULES))".format(first))
        here = os.path.dirname(os.path.abspath(__file__))
        out = subprocess.run([sys.executable, "-c", code], cwd=here,
                             capture_output=True, text=True, check=True)
        return out.stdout.split()

    def test_every_import_entry_yields_one_order(self):
        orders = {m: self._order_after(m) for m in self.ENTRIES}
        first = orders["gate"]
        self.assertEqual(first[:3], ["RM001", "RM002", "RM031"])
        self.assertEqual(first[-6:],
                         ["RM032", "RM035", "RM036", "RM037", "RM038", "RM039"])
        for m, order in orders.items():
            self.assertEqual(order, first, m)


class GateSkipsTheTraceBlock(unittest.TestCase):  # tested-by: ARCH-MAP-007
    """The freshness check strips the advisory trace block before it
    compares, so the gate must never compute one: that is time spent on a
    result thrown away. `sync` still writes it."""

    def _repo(self, d):
        rq = os.path.join(d, "requirements")
        _write(os.path.join(rq, "REQ-A-001.md"),
               REQ.format(id="REQ-A-001", status="confirmed",
                          layer="feature", extra="", title="T"))
        _write(os.path.join(d, "impl.py"),
               "def f(a, b, c, d, e, f, g):\n    return a\n  "
               + tag("REQ-A-001") + "\n")
        return rq

    def test_gate_never_builds_the_trace_block(self):  # verifies: REQ-MAP-871#CASE-6
        with tempfile.TemporaryDirectory() as d:
            rq = self._repo(d)
            ws = R.Workspace.load(rq, d)
            with redirect_stdout(io.StringIO()):
                R.cmd_map(ws, d)                     # a committed map
            from reqmap_engine import tracecover
            boom = mock.Mock(side_effect=AssertionError("trace ran"))
            with mock.patch.object(tracecover, "trace_block", boom):
                ws = R.Workspace.load(rq, d)
                with redirect_stdout(io.StringIO()):
                    rc = R.cmd_check(ws, False)
                    rc = R.cmd_map(ws, d, True) or rc
            self.assertEqual(boom.call_count, 0)
            self.assertEqual(rc, 0)

    def test_the_gate_map_matches_the_written_one(self):
        # verifies: ARCH-MAP-007#CASE-6
        with tempfile.TemporaryDirectory() as d:
            rq = self._repo(d)
            ws = R.Workspace.load(rq, d)
            with redirect_stdout(io.StringIO()):
                R.cmd_map(ws, d)
            fresh = R.Workspace.load(rq, d).map_data(d, with_advice=False)
            for name, text in (("_map.json", R._build_json_text(fresh)),
                               ("_map.md", R._build_md_text(fresh))):
                with open(os.path.join(rq, name), encoding="utf-8") as f:
                    written = f.read()
                self.assertEqual(R._strip_generated(written),
                                 R._strip_generated(text), name)

    def test_a_probe_that_cannot_run_says_so(self):
        # tested-by: REQ-MAP-871
        # verifies: REQ-MAP-871#CASE-7
        with tempfile.TemporaryDirectory() as d:
            rq = self._repo(d)
            ws = R.Workspace.load(rq, d)
            with redirect_stdout(io.StringIO()):
                R.cmd_map(ws, d)
            broken = mock.Mock(side_effect=OSError("disk gone"))
            with mock.patch.object(R.workspace, "_assemble_map_data",
                                   broken):
                ws = R.Workspace.load(rq, d)
                with redirect_stdout(io.StringIO()) as out:
                    rc = R.cmd_check(ws, False)
            self.assertEqual(rc, 0)
            self.assertIn("RM027", out.getvalue())
            self.assertIn("freshness probe failed (OSError: disk gone)",
                          out.getvalue())

    def test_a_write_after_a_check_still_carries_the_trace(self):
        with tempfile.TemporaryDirectory() as d:
            rq = self._repo(d)
            ws = R.Workspace.load(rq, d)
            with redirect_stdout(io.StringIO()):
                R.cmd_map(ws, d, True)               # check first: no trace
                R.cmd_map(ws, d)                     # then write
            with open(os.path.join(rq, "_map.json"), encoding="utf-8") as f:
                self.assertIn("trace", json.load(f))


class GateNeverImportsTheTraceBlock(unittest.TestCase):
    # tested-by: ARCH-MAP-007
    """`gate` must not even LOAD the trace block: its module is imported on
    first use, and the gate never uses it. Run in a fresh interpreter,
    because this one has imported it already."""

    _PROBE = "\n".join((
        "import json, sys",
        "sys.path.insert(0, sys.argv[1])",
        "import reqmap as R",
        "sys.argv = ['reqmap.py', 'gate', '--full', '--root', sys.argv[2]]",
        "rc = R.main()",
        "loaded = sorted(m for m in sys.modules",
        "                if m.startswith('reqmap_engine.tracecover'))",
        "from reqmap_engine.tracecover import trace_block",
        "ok = callable(trace_block)",
        "sys.stdout.write('\\nPROBE ' + json.dumps([rc, loaded, ok]))",
    ))

    def test_gate_loads_no_trace_module(self):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "requirements", "REQ-A-001.md"),
                   REQ.format(id="REQ-A-001", status="confirmed",
                              layer="feature", extra="", title="T"))
            _write(os.path.join(d, "impl.py"),
                   "def f(a):\n    return a\n  " + tag("REQ-A-001") + "\n")
            here = os.path.dirname(os.path.abspath(__file__))
            p = subprocess.run(
                [sys.executable, "-X", "utf8", "-c", self._PROBE, here, d],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                universal_newlines=True, encoding="utf-8")
            line = p.stdout.rpartition("PROBE ")[2]
            self.assertTrue(line, p.stdout + p.stderr)
            rc, loaded, ok = json.loads(line)
            self.assertIn("gate:", p.stdout)
            self.assertEqual(loaded, [])
            self.assertTrue(ok)


class GateFormatParity(unittest.TestCase):
    # tested-by: REQ-CHECK-1036
    def _run(self, root, *args):
        engine = os.path.join(os.path.dirname(__file__), "reqmap.py")
        return subprocess.run([sys.executable, engine, "gate", *args],
                              cwd=root, capture_output=True, text=True)

    def test_lint_failure_is_identical_in_json_and_text(self):
        # verifies: REQ-CHECK-1036#CASE-5
        with tempfile.TemporaryDirectory() as root:
            cases = ["CASE-%d\n  Given x\n  When y\n  Then z" % i
                     for i in range(1, 9)]
            _write(os.path.join(root, "requirements", "REQ-A-001.md"),
                   _spec("REQ-A-001", ["The function returns 1."], cases))
            _write(os.path.join(root, "a.py"), tag("REQ-A-001") + "\nx = 1\n")
            before = {p: open(os.path.join(d, p), "rb").read()
                      for d, _, fs in os.walk(root) for p in fs}
            for options in ([], ["--strict"], ["--full"]):
                plain = self._run(root, *options)
                machine = self._run(root, *options, "--json")
                self.assertEqual(plain.returncode, 1, plain.stdout)
                self.assertEqual(machine.returncode, plain.returncode)
                payload = json.loads(machine.stdout)
                self.assertFalse(payload["ok"])
                self.assertTrue(any(f["rule"] == "LINT:ac-count-high"
                                    for f in payload["findings"]))
            clean = self._run(root, "--json", "--no-lint")
            self.assertEqual(clean.returncode, 0, clean.stdout)
            after = {p: open(os.path.join(d, p), "rb").read()
                     for d, _, fs in os.walk(root) for p in fs}
            self.assertEqual(before, after)

    def test_map_failure_and_opt_out_match_in_both_formats(self):
        # verifies: REQ-CHECK-1036#CASE-6
        with tempfile.TemporaryDirectory() as root:
            _write(os.path.join(root, "requirements", "_map.md"), "stale\n")
            for options, expected in (([], 1), (["--no-map-check"], 0)):
                plain = self._run(root, *options)
                machine = self._run(root, *options, "--json")
                payload = json.loads(machine.stdout)
                self.assertEqual(plain.returncode, expected, plain.stdout)
                self.assertEqual(machine.returncode, expected, machine.stdout)
                self.assertEqual(payload["ok"], expected == 0)
                if expected:
                    self.assertIn("MAP:stale", [f["rule"] for f in payload["findings"]])

    def test_a_stage_that_raises_keeps_the_report_printed_before_it(self):
        # The text report is buffered until every stage ran; a crash in the
        # last stage must still show what the first one printed.
        probe = ("import sys; sys.path.insert(0, %r); import reqmap\n"
                 "def boom(*a, **k): raise RuntimeError('boom')\n"
                 "reqmap.cmd_map = boom\n"
                 "sys.argv = ['reqmap.py', 'gate']\n"
                 "sys.exit(reqmap.main())\n"
                 % os.path.dirname(os.path.abspath(__file__)))
        with tempfile.TemporaryDirectory() as root:
            _write(os.path.join(root, "requirements", "REQ-A-001.md"),
                   _spec("REQ-A-001", ["The function returns 1."],
                         ["CASE-1\n  Given x\n  When y\n  Then z"]))
            _write(os.path.join(root, "a.py"), tag("REQ-A-001") + "\nx = 1\n")
            p = subprocess.run([sys.executable, "-X", "utf8", "-c", probe],
                               cwd=root, capture_output=True, text=True,
                               encoding="utf-8")
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("boom", p.stderr)
            self.assertIn("1 requirements", p.stdout)

    def test_mcp_is_not_imported_by_the_cli_until_requested(self):
        # tested-by: ARCH-MCP-073
        scripts = os.path.dirname(os.path.abspath(__file__))
        p = subprocess.run([sys.executable, "-c",
            "import sys, reqmap; assert 'reqmap_engine.mcp' not in sys.modules; "
            "assert reqmap.mcp.MCP_TOOLS"], cwd=scripts,
            capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)


class InputIntegrity(unittest.TestCase):
    # tested-by: REQ-PARSE-890
    # tested-by: REQ-CONFIG-949
    # tested-by: REQ-CHECK-830
    def _gate(self, root, *flags):
        return subprocess.run([sys.executable,
            os.path.join(os.path.dirname(__file__), "reqmap.py"),
            "gate", *flags], cwd=root, capture_output=True, text=True)

    def test_duplicate_id_is_a_structured_error_in_both_formats(self):
        with tempfile.TemporaryDirectory() as d:
            for name in ("a.md", "b.md"):
                _write(os.path.join(d, "requirements", name),
                       _spec("REQ-A-001", ["A contract."], status="draft"))
            plain, machine = self._gate(d), self._gate(d, "--json")
            self.assertEqual((plain.returncode, machine.returncode), (1, 1))
            fs = json.loads(machine.stdout)["findings"]
            self.assertIn("INPUT:requirements", [f["rule"] for f in fs])
            self.assertIn("duplicate requirement id", str(fs))
            ws = R.Workspace.load(os.path.join(d, "requirements"), d)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(1, R.cmd_check(ws, True))
            self.assertFalse(os.path.exists(os.path.join(d, "requirements", "_reqlock.json")))

    def test_an_id_that_is_a_list_and_an_unreadable_file_are_errors(self):
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "requirements", "a.md"), "---\nid: [A, B]\n---\n# T\n")
            with open(os.path.join(d, "requirements", "b.md"), "wb") as f:
                f.write(b"---\nid: B\n---\ncaf\xe9\n")
            r = self._gate(d, "--json")
        msgs = [f["msg"] for f in json.loads(r.stdout)["findings"]
                if f["rule"] == "INPUT:requirements"]
        self.assertEqual(1, r.returncode)
        self.assertEqual(2, len(msgs), msgs)
        self.assertIn("invalid requirement id", msgs[0])
        self.assertIn("unreadable", msgs[1])

    def test_bad_config_is_reported_and_fails_only_strict(self):  # verifies: ARCH-CONFIG-060#CASE-2
        # verifies: REQ-CONFIG-949#CASE-5
        with tempfile.TemporaryDirectory() as d:
            for text in ('{broken', '[]', '{"DRIFT_SEVERITY":"eror"}',
                         '{"LINT_AC_MAX":"seven"}', '{"MAP_PROFIL":1}'):
                _write(os.path.join(d, "requirements", "_config.json"), text)
                for flags, rc in (([], 0), (["--strict"], 1)):
                    plain = self._gate(d, *flags)
                    machine = self._gate(d, *flags, "--json")
                    self.assertEqual((plain.returncode, machine.returncode),
                                     (rc, rc), text + plain.stdout)
                    self.assertIn("INPUT:config", plain.stdout)
                    self.assertIn("config:", plain.stderr)
                    payload = json.loads(machine.stdout)
                    self.assertEqual(payload["ok"], rc == 0)
                    self.assertIn("INPUT:config",
                                  [f["rule"] for f in payload["findings"]])
                ask = subprocess.run([sys.executable,
                    os.path.join(os.path.dirname(__file__), "reqmap.py"),
                    "ask", "--search", "x"], cwd=d, capture_output=True,
                    text=True)
                self.assertEqual(ask.returncode, 0, ask.stderr)

    def test_absent_baseline_is_allowed_but_corrupt_strict_baseline_fails(self):
        # verifies: REQ-CHECK-830#CASE-4
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self._gate(d, "--strict").returncode, 0)
            _write(os.path.join(d, "requirements", "_reqlock.json"), '{broken')
            self.assertEqual(self._gate(d).returncode, 0)
            for flags in (["--strict"], ["--strict", "--json"]):
                r = self._gate(d, *flags)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("RM016", r.stdout)

    def test_unreadable_requirement_is_not_a_clean_corpus(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "requirements", "REQ-BAD-001.md")
            os.makedirs(os.path.dirname(path))
            with open(path, "wb") as f:
                f.write(b"\xff\xfe\xff")
            r = self._gate(d, "--json")
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("INPUT:requirements", r.stdout)

    def test_an_unknown_key_is_named_and_a_retired_one_stays_silent(self):  # verifies: ARCH-CONFIG-060#CASE-3
        with tempfile.TemporaryDirectory() as d:
            cfg = os.path.join(d, "requirements", "_config.json")
            _write(cfg, '{"NOT_A_KEY": 1}')
            plain, strict = self._gate(d), self._gate(d, "--strict")
            self.assertIn("NOT_A_KEY", plain.stderr)
            self.assertEqual(0, plain.returncode, plain.stdout)
            self.assertIn("INPUT:config", plain.stdout)
            self.assertEqual(1, strict.returncode, strict.stdout)
            _write(cfg, '{"LANGUAGE": "ro", "DESIGN_RFC_MAX": 10}')
            plain, strict = self._gate(d), self._gate(d, "--strict")
            self.assertNotIn("LANGUAGE", plain.stderr)
            self.assertNotIn("DESIGN_RFC_MAX", plain.stderr)
            self.assertNotIn("INPUT:config", plain.stdout)
            self.assertEqual((0, 0), (plain.returncode, strict.returncode), strict.stdout)


class MemberKeyEdges(unittest.TestCase):  # tested-by: REQ-MEMBERDRIFT-982
    def _hashes(self, d, src, name="mod.py"):
        _write(os.path.join(d, "src", name), src)
        members = R.scan_members(d, os.path.join(d, "requirements"))
        return R.compute_member_hashes(d, members)

    def test_a_form_feed_does_not_shift_the_lead_comment(self):  # verifies: REQ-MEMBERDRIFT-982#CASE-1
        src = ("X = 1\n\x0c\n" + tag("REQ-A-001") + "\ndef alpha():\n    return 1\n\n\n"
               + tag("REQ-B-001") + "\ndef beta():\n    return 2\n")
        with tempfile.TemporaryDirectory() as d:
            h = self._hashes(d, src)
        self.assertEqual(sorted(h), ["REQ-A-001", "REQ-B-001"])
        self.assertEqual(list(h["REQ-A-001"]), ["src/mod.py#alpha"])

    def test_a_class_an_async_def_and_a_tag_on_the_last_line_key_the_definition(self):
        src = ("class A:\n    x = 1  " + tag("REQ-A-001") + "\n\n\n"
               "async def b():\n    " + tag("REQ-B-001") + "\n    return 1\n")
        with tempfile.TemporaryDirectory() as d:
            h = self._hashes(d, src)
        self.assertEqual({"REQ-A-001": ["src/mod.py#A"], "REQ-B-001": ["src/mod.py#b"]},
                         {rid: list(keys) for rid, keys in h.items()})

    def test_every_definition_of_one_key_is_hashed(self):  # verifies: REQ-MEMBERDRIFT-982#CASE-2
        one = tag("REQ-A-001") + "\ndef _(x):\n    return {}\n"
        cpp = ("struct S;\n// {0}\nint S::get() {{ return {1}; }}\n\n"
               "// {0}\nint S::get() const {{ return 2; }}\n")
        role = tag("REQ-A-001")[2:]
        for name, a, b in (
                ("mod.py", one.format(1) + "\n\n" + one.format(2),
                 one.format(9) + "\n\n" + one.format(2)),
                ("m.cpp", cpp.format(role, 1), cpp.format(role, 9))):
            with tempfile.TemporaryDirectory() as d:
                before = self._hashes(d, a, name)
                after = self._hashes(d, b, name)
            self.assertNotEqual(before, after, name)

    def test_a_key_with_one_definition_keeps_its_span_hash(self):  # verifies: REQ-MEMBERDRIFT-982#CASE-1
        src = tag("REQ-A-001") + "\ndef alpha():\n    return 1\n"
        with tempfile.TemporaryDirectory() as d:
            h = self._hashes(d, src)
        want = hashlib.sha256(b"def alpha():\n    return 1").hexdigest()
        self.assertEqual(h["REQ-A-001"], {"src/mod.py#alpha": want})


class SyncSitePageHash(unittest.TestCase):  # tested-by: REQ-MEMBERDRIFT-880
    def test_sync_leaves_no_drift_on_the_page_it_refreshed(self):  # verifies: REQ-MEMBERDRIFT-880#CASE-5
        with tempfile.TemporaryDirectory() as d:
            _write(os.path.join(d, "requirements", "A-001.md"),
                   _spec("A-001", ["Greet the user."]))
            _write(os.path.join(d, "a.py"), tag("A-001") + "\n")
            page = os.path.join(d, "docs", "architecture.html")
            _write(page, "<body>\n" + gtag_html("A-001")
                   + "\n<!--##REQMAP:STATS##-->\nold\n<!--##/REQMAP:STATS##-->\n</body>\n")

            def run(*args):
                return subprocess.run(
                    [sys.executable, "-X", "utf8", os.path.abspath(R.__file__), *args],
                    cwd=d, encoding="utf-8", capture_output=True)

            first = run("sync")
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            gate = run("gate", "--strict")
            self.assertNotIn("RM019", gate.stdout)
            self.assertNotIn("RM027", gate.stdout)
            members = R.scan_members(d, os.path.join(d, "requirements"))
            with open(os.path.join(d, "requirements", "_map.json"), encoding="utf-8") as f:
                mapped = json.load(f)
            line = [ln for _r, fp, ln in members["A-001"] if fp.endswith(".html")][0]
            self.assertIn('"docs/architecture.html:{}"'.format(line), json.dumps(mapped))


class SinceUtf16(unittest.TestCase):  # tested-by: REQ-CHECK-828
    def test_since_sees_a_tag_removed_from_a_utf16_file(self):  # verifies: REQ-CHECK-828#CASE-4
        with tempfile.TemporaryDirectory() as d:
            def git(*args):
                subprocess.run(["git", "-C", d, "-c", "user.email=t@t", "-c", "user.name=t",
                                *args], check=True, capture_output=True)
            git("init")
            source = os.path.join(d, "a.py")
            _write(source, tag("A-001") + "\npass\n", encoding="utf-16")
            git("add", "-A")
            git("commit", "-m", "one")
            _write(source, "pass\n", encoding="utf-16")
            git("commit", "-am", "two")
            previous = set()
            R.mapjson._since_changed_files("HEAD~1", d, previous)
            self.assertEqual(previous, {"A-001"})
