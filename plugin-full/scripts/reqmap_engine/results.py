"""`gate --results`: what the last test run says about each case. It reads a
JUnit XML report another tool wrote (pytest, GoogleTest, node, Jest), follows
the `verifies:` tags to the tests and only reports: it runs no test, and the
verdict stays the gate's own (ADR-0120).
"""
# implements: ARCH-TESTRESULT-085
import os
import re
import xml.etree.ElementTree as ET

from .acceptance import _automatable_acs
from .evidence import _COMMENT_RE, _definition_at, _defs
from .git import _commit, _git
from .scan import read_source_lines

RESULTS_MAX = 10
# worst first: a case is as good as the worst of its tests
STATUSES = ("failed", "unclear", "not in the report", "skipped", "passed", "no test")

_GTEST_RE = re.compile(r"^\s*(?:TYPED_)?TEST(?:_F|_P)?\s*\(\s*(\w+)\s*,\s*(\w+)\s*\)")
_JS_RE = re.compile(r"\b(?:it|test)(?:\.\w+)*\(\s*([\"'`])(.+?)\1")
_PARAMS_RE = re.compile(r"\s*[\[(].*", re.S)
_C_EXTS = (".cc", ".cpp", ".cxx", ".c++", ".h", ".hpp")
_JS_EXTS = (".js", ".mjs", ".cjs", ".jsx", ".ts", ".mts", ".cts", ".tsx")


class ReportUnusable(Exception):
    """The named report cannot be read as test results."""


def _outcome(node):
    kids = {child.tag for child in node}
    if kids & {"failure", "error"}:
        return "failed"
    if "skipped" in kids or node.get("status") == "notrun" or node.get("result") in (
            "skipped", "suppressed"):
        return "skipped"
    return "passed"


def _read_one(path):
    """[(name, classname, file, outcome)] of one report, None for XML that is
    not a test report."""
    try:
        with open(path, "rb") as f:
            data = f.read()
        # a report declares no document type; an entity bomb needs one
        if b"<!DOCTYPE" in data.replace(b"\0", b"").split(b"<testsuite")[0]:
            raise ReportUnusable("{} declares a document type".format(path))
        root = ET.fromstring(data)
    except (OSError, ET.ParseError, ValueError, LookupError) as e:
        raise ReportUnusable("cannot read {}: {}".format(path, e))
    if root.tag not in ("testsuites", "testsuite"):
        return None
    return [(n.get("name") or "", n.get("classname") or "", n.get("file") or "",
             _outcome(n)) for n in root.iter("testcase")]


def read_report(path):  # implements: REQ-TESTRESULT-1217
    """The test cases of a JUnit XML file, or of every report in a folder."""
    if not os.path.isdir(path):
        rows = _read_one(path)
        if rows is None:
            raise ReportUnusable("{} is not a JUnit XML report".format(path))
    else:
        found = [_read_one(os.path.join(path, n)) for n in sorted(os.listdir(path))
                 if n.lower().endswith(".xml")]
        rows = [row for one in found for row in one or []]
    if not rows:
        raise ReportUnusable("{} holds no test case".format(path))
    return rows


def _nearest(lines, ln, pattern):
    """The match the tag on line `ln` speaks for: on its line or under the
    comments below it, else the last one above it."""
    for s in lines[ln - 1:]:
        m = pattern.search(s)
        if m:
            return m
        if s.strip() and not _COMMENT_RE.match(s):
            break
    return next((m for m in map(pattern.search, reversed(lines[:ln - 1])) if m), None)


def _target(rel, lines, defs, ln):  # implements: REQ-TESTRESULT-1218
    """(suite or class, test name) the tag on line `ln` speaks for. An empty
    name is the whole class; None when the tag is on no test."""
    ext = os.path.splitext(rel)[1].lower()
    if ext in _C_EXTS:
        m = _nearest(lines, ln, _GTEST_RE)
        return m.groups() if m else None
    if ext in _JS_EXTS:
        m = _nearest(lines, ln, _JS_RE)
        return ("", m.group(2)) if m else None
    at = _definition_at(lines, defs, ln - 1)
    if at is None:
        return None
    chain, depth = [], None       # the definition and those around it, inner first
    for i, d, name in reversed([row for row in defs if row[0] <= at]):
        if depth is None or d < depth:
            chain.append(name)
            depth = d
    for k, name in enumerate(chain):       # a helper inside a test is that test
        if name.lower().startswith("test") and not re.match("Test", name):
            return (chain + [""])[k + 1], name
    return (chain[0], "") if re.match(r"\s*class\b", lines[at]) else None


def _by_name(rows):
    """{name: rows}, each under its name as reported and without parameters,
    so that a case is not compared with every test of a long run."""
    out = {}
    for row in rows:
        for name in {row[0].split("/")[0], _PARAMS_RE.sub("", row[0])}:
            out.setdefault(name, []).append(row)
    return out


def _same_test(rel, suite, name, row):
    """Whether a reported case is this test, by name and class alone."""
    said, classname = row[0], row[1]
    ext = os.path.splitext(rel)[1].lower()
    if ext in _C_EXTS:       # Instance/Suite/0 and Name/0 are one parameterized test
        return suite in classname.split("/") and name == said.split("/")[0]
    if ext in _JS_EXTS:      # Jest puts the describe titles in front
        return said == name or said.endswith(" " + name)
    if suite and re.split(r"[.$]", classname)[-1] != suite:
        return False
    return not name or _PARAMS_RE.sub("", said) == name


def _place(rel, suite, row):
    """How many trailing parts of the test file's path the report repeats, or
    None when the report names no place at all."""
    parts = re.split(r"[/\\.]", os.path.splitext(rel)[0])
    if row[2]:
        hay = re.split(r"[/\\.]", os.path.splitext(row[2])[0])
    elif os.path.splitext(rel)[1].lower() == ".py":
        hay = [p for p in row[1].split(".") if p and p != suite]
    else:
        hay = []
    if not hay:
        return None
    text = "\n" + "\n".join(hay) + "\n"
    return next((n for n in range(len(parts), 0, -1)
                 if "\n" + "\n".join(parts[-n:]) + "\n" in text), 0)


def _status_of(rel, target, rows, named):  # implements: REQ-TESTRESULT-1218
    """One test's status. Two different tests that fit equally well are
    `unclear`: a guess would be read as a proof."""
    if not target:
        return "unclear"
    if target[1] and os.path.splitext(rel)[1].lower() not in _JS_EXTS:
        rows = named.get(target[1], [])
    fits = [(_place(rel, target[0], row), row) for row in rows
            if _same_test(rel, target[0], target[1], row)]
    fits = [(-1 if n is None else n, row) for n, row in fits if n != 0]
    if not fits:
        return "not in the report"
    best = max(n for n, _row in fits)
    rows = [row for n, row in fits if n == best]
    whole = best == len(re.split(r"[/\\.]", os.path.splitext(rel)[0]))
    if not whole and len({(row[1], row[2]) for row in rows}) > 1:
        return "unclear"
    return min((row[3] for row in rows), key=STATUSES.index)


def commit_state(code_root, ref):  # implements: REQ-TESTRESULT-1219
    """(state, sha): whether results made at `ref` speak for the code here."""
    if not ref:
        return "unstated", None
    sha, head = _commit(code_root, ref), _commit(code_root, "HEAD")
    if not sha:
        return "unknown", ref
    if sha != head:
        return "old", sha
    clean = _git(["diff", "--quiet", "HEAD"], cwd=code_root) is not None
    return ("current" if clean else "edited"), sha


def results_record(ws, path, ref=None):  # implements: ARCH-TESTRESULT-085
    """{"commit", "state", "tests", "counts", "cases"} for every case of every
    confirmed requirement that a test can prove."""
    rows, files, cases = read_report(path), {}, []
    named = _by_name(rows)
    for rid in sorted(ws.reqs):
        r = ws.reqs[rid]
        if r["meta"].get("status") != "confirmed":
            continue
        for label in _automatable_acs(r["body"]):
            tests = []
            for rel, ln in ws.ac_cover.get(rid, {}).get(label, []):
                if rel not in files:
                    lines = read_source_lines(os.path.join(ws.code_root, rel))[0] or []
                    files[rel] = lines, _defs(lines)
                target = _target(rel, *files[rel], ln)
                tests.append({"loc": "{}:{}".format(rel, ln),
                              "name": ".".join(p for p in target or () if p),
                              "status": _status_of(rel, target, rows, named)})
            cases.append({"id": rid, "case": label, "tests": tests, "status": min(
                (t["status"] for t in tests), key=STATUSES.index, default="no test")})
    state, sha = commit_state(ws.code_root, ref)
    counts = {s: sum(c["status"] == s for c in cases) for s in STATUSES}
    return {"commit": sha, "state": state, "tests": len(rows), "counts": counts,
            "cases": cases}


_STATE = {
    "current": "run on {}, the code here",
    "edited": "run on {}. Files changed since, so a pass may not hold for the code here",
    "old": "OLD: run on {}, not on the commit here. A pass says nothing about the code here",
    "unknown": "run on {}, a commit this clone does not have. A pass says nothing about the "
               "code here",
    "unstated": "commit not stated, so a pass may be from older code: add --results-commit"}


def print_results(rec):  # implements: REQ-TESTRESULT-1219
    """The counts, then the cases a test is tagged for and did not pass."""
    counts = rec["counts"]
    print("\nTest results: {} test(s), {}".format(
        rec["tests"], _STATE[rec["state"]].format((rec["commit"] or "")[:12])))
    print("  {} case(s) of confirmed requirements: {}".format(
        len(rec["cases"]), ", ".join("{} {}".format(counts[s], s)
                                     for s in reversed(STATUSES) if counts[s])))
    rows = sorted((c for c in rec["cases"] if c["status"] not in ("passed", "no test")),
                  key=lambda c: (STATUSES.index(c["status"]), c["id"], c["case"]))
    for c in rows[:RESULTS_MAX]:
        t = next(t for t in c["tests"] if t["status"] == c["status"])
        print("  {}  {}#{}  {}  {}".format(
            c["status"], c["id"], c["case"], t["loc"], t["name"]).rstrip())
    if len(rows) > RESULTS_MAX:
        print("  ... {} more".format(len(rows) - RESULTS_MAX))
