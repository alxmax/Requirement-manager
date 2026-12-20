"""Differential checks for the optional wheel. Run after installing ./native."""
# tested-by: ARCH-SCAN-002
# tested-by: ARCH-SIMILAR-016
# tested-by: ARCH-SECTIONS-068
import os
from pathlib import Path
import random
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugin-full" / "scripts"))
from reqmap_engine import acceptance, design_brace, native, scan, search, sections, similar, tags

EXT = native.core


def run(core, function, *args, **kwargs):
    # A cache hit from the other backend would make parity meaningless.
    with patch.object(native, "core", core):
        sections._cached_lines.cache_clear()
        acceptance._cached_blocks.cache_clear()
        return function(*args, **kwargs)


class Backend(unittest.TestCase):
    def test_missing_and_incompatible_wheel(self):
        for module in (None, object()):
            with patch.dict(sys.modules, {"_reqmap_native": module}), patch.dict(os.environ):
                for mode in ("python", "auto"):
                    os.environ["REQMAP_BACKEND"] = mode
                    self.assertIsNone(native._load())
                os.environ["REQMAP_BACKEND"] = "rust"
                with self.assertRaises(ImportError):
                    native._load()

    def test_cache_isolation(self):
        body = "## Cases\nCASE-1 example"
        acceptance._acc_blocks(body)[0]["text"] = "changed"
        self.assertEqual(acceptance._acc_blocks(body)[0]["text"], "example")


@unittest.skipUnless(EXT, "install ./native to compare backends")
class Differential(unittest.TestCase):
    def compare(self, function, *args, **kwargs):
        self.assertEqual(run(None, function, *args, **kwargs),
                         run(EXT, function, *args, **kwargs))

    def test_masking(self):
        rng = random.Random(42)
        chars = "αü漢/{}*[]:xyz#\x60'\"\\ \t\n"
        for _ in range(150):
            src = "".join(rng.choices(chars, k=200))
            lines = src.splitlines(True)
            for path in ("a.py", "a.ts"):
                self.compare(lambda: list(tags._visible_lines(path, lines)))
            self.compare(design_brace._design_mask, src)

    def test_scan_and_cache_interchange(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            reqs = root / "requirements"
            reqs.mkdir()
            (root / "a.py").write_text('"""\n# implements: X-1\n""" # implements: Y-1, Z-1\n'
                                        '# verifies: Y-1#CASE-2\n', encoding="utf-16")
            (root / "b.js").write_text("return /[x/]/; /*\n tested-by: Y-1 @unit */", encoding="utf8")
            (root / "c.cpp").write_text('auto x = R"(implements: X-1)"; // implements: Y-1', encoding="utf8")
            args = (str(root), str(reqs))
            self.compare(scan.scan_all, *args)
            expected = run(None, scan.scan_all, *args, cache=True)
            self.assertEqual(expected, run(EXT, scan.scan_all, *args, cache=True))
            self.assertEqual(set(expected[0]), {"Y-1", "Z-1"})
            (root / "a.py").write_text("# implements: NEW-2", encoding="utf8")
            self.assertEqual(run(EXT, scan.scan_all, *args, cache=True),
                             run(None, scan.scan_all, *args))

    def test_sections_and_cases(self):
        for body in ["## Cases\nCASE-1 — title\n Given x\n Then y\nAC-2\n- demo",
                     "~~~x\n## Cases\n~~~~ lang\n~~~\n## Acceptance\nAC-٣ valid",
                     "## Cases\nCASE-1a\nCASE-2\n<!-- verifiable by: manual -->",
                     "## Cases\nCASE-3é\n- text\n---\n\x1c## Header\r\n",
                     "> A story\nScenario: test\n  Then abc"]:
            self.compare(lambda: list(sections._body_lines(body)))
            self.compare(acceptance._acc_blocks, body)

    def test_similarity_parallel_and_threshold_ties(self):
        # Exercise Rayon, empty rows, exact boundaries and multiple batches.
        vectors = [{"shared": 2., str(i % 23): 3.} for i in range(520)] + [{}]
        index = EXT.Index(vectors)
        for floor in (0., 1., similar._cosine(vectors[0], vectors[1])):
            for i, row in enumerate(index.candidates(0, 64, floor)):
                actual = [j for j in row if similar._cosine(vectors[i], vectors[j]) >= floor]
                expected = [j for j in range(i+1, len(vectors))
                            if similar._cosine(vectors[i], vectors[j]) >= floor]
                self.assertEqual(expected, actual)

    def test_real_corpus(self):
        from reqmap_engine.workspace import Workspace
        ws = Workspace.load(str(ROOT / "plugin-full" / "requirements"), str(ROOT))
        self.compare(similar.similar_record, ws.reqs, members=ws.members)
        for query in ("drift", "nonsensewordxyz", "ARCH-SCAN-002"):
            self.compare(search.search_record, ws.reqs, query)


if __name__ == "__main__":
    unittest.main()
