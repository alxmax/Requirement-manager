"""Design review: shapes in the code worth a look, grouped by pillar.

    python design_review.py [FOLDER] [--json]

Reads only, and always exits 0 on a folder it can open. Standard library only.
"""
import argparse
import json
import os
import sys

import thresholds
from brace_side import _design_brace
from python_side import _python_findings
from shapes import DESIGN_BRACE_EXTS, DESIGN_PILLARS, _DESIGN_ADVICE, writing_standards
from sources import program_files


def _design_file(rel, src):
    # implements: ARCH-DESIGN-061  # implements: REQ-DESIGN-952
    # implements: REQ-DESIGN-953  # implements: REQ-DESIGN-955
    """All findings for one source file, in source order: Python through
    `ast`, a brace language through masked text, anything else the writing
    standards only. None for a Python file that does not parse: the
    review did not read it, so it is neither clean nor a finding."""
    low = rel.lower()
    try:
        if low.endswith(".py"):
            out = _python_findings(rel, src)
            if out is None:
                return None
        elif low.endswith(DESIGN_BRACE_EXTS):
            out = _design_brace(rel, src)
        else:
            out = []
    except RecursionError:
        # `ast.dump` on a pathological class body is recursive too. This
        # review is advisory; a file it cannot measure has no candidates.
        return []
    out = out + writing_standards(rel, src)
    out.sort(key=lambda f: (f["line"], f["kind"]))
    return out


def _design_findings(root):  # implements: REQ-DESIGN-952
    """(file count, findings, unparsed paths) over the program files of `root`.
    A file that does not parse is named, and left out of the count."""
    n_files, findings, unparsed = 0, [], []
    for rel, src in program_files(root):
        found = _design_file(rel, src)
        if found is None:
            unparsed.append(rel)
            continue
        n_files += 1
        findings.extend(found)
    return n_files, findings, unparsed


def review(root, as_json=False):
    # implements: ARCH-DESIGN-061  # implements: REQ-DESIGN-952
    """Print (or emit as JSON) the design candidates, grouped by pillar.
    Read-only, always exit 0: advice a reader weighs, never a gate."""
    n_files, findings, unparsed = _design_findings(root)
    if as_json:
        print(json.dumps({"files": n_files, "unparsed": unparsed,
                          "findings": findings}, indent=2, ensure_ascii=False))
        return 0
    if unparsed:
        print("{} file(s) did not parse as Python and are left out: {}\n"
              .format(len(unparsed), ", ".join(unparsed)))
    if not findings:
        print("No design candidates in {} source file(s) at the current "
              "thresholds.".format(n_files))
        return 0
    for pillar in DESIGN_PILLARS:
        mine = [f for f in findings if f["pillar"] == pillar]
        if not mine:
            continue
        print("{} ({})".format(pillar.capitalize(), len(mine)))
        for f in mine:
            print("  {}:{}  {:<20} {}".format(f["file"], f["line"],
                                              f["kind"], f["detail"]))
        advice = dict.fromkeys(_DESIGN_ADVICE[f["kind"]] for f in mine)
        print("  -> " + "; ".join(advice))
        print("")
    print("{} candidate(s) in {} source file(s). Advisory only: a candidate "
          "is a shape worth a look, never a defect."
          .format(len(findings), n_files))
    return 0


def main(argv=None):  # implements: REQ-DESIGN-952
    ap = argparse.ArgumentParser(description="Design review of the code in a folder.")
    ap.add_argument("folder", nargs="?", default=".")
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)
    if not os.path.isdir(args.folder):
        ap.error("no such folder: " + args.folder)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for key in thresholds.load(args.folder):
        print("ignored {}: expected a whole number above 0".format(key), file=sys.stderr)
    return review(args.folder, args.as_json)


if __name__ == "__main__":
    sys.exit(main())
