"""`sync --evidence`: what a reader needs beside a requirement to answer "does
the code still do this?" - excerpts of the code that implements it and the
test behind each case. For `_map.html` only: the committed map never carries
source, and a page that does should be published on purpose.
"""
import hashlib
import os
import re

from . import ENGINE_DIR
from .answers import ask_rows
from .lint import lint_requirement
from .lintrules import LINT_STRICT_PROMOTE
from .model import _as_list, _impl_exempt
from .scan import read_source_lines

EXCERPT_LINES = 60        # lines one excerpt shows
EXCERPTS = 4              # excerpts per requirement
_WIDTH = 160              # a longer line is cut, so one minified line is not a page

_DEF_RE = re.compile(
    r"^\s*(?:export\s+(?:default\s+)?)?(?:async\s+)?"
    r"(?:(?:def|class|function\*?|fn|func)\s+(\w+)"
    r"|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?(?:function|\(|\w+\s*=>)"
    r"|(?:static\s+)?(?:void|int|bool|double|float|string|long|char|datetime)\s+(\w+)\s*\()")
_TEST_CALL_RE = re.compile(
    r"\b(?:it|test|check|step|ok)\(\s*(?P<q>[\"'`])(?P<name>.+?)(?P=q)")
_COMMENT_RE = re.compile(r"^\s*(?:#(?!include|define|property|if|endif)|//|/\*|\*|<!--)")
_TAG_TAIL_RE = re.compile(
    r"\s*(?:#|//)\s*(?:implements|tested-by|verifies|generated-from)\s*:.*$")
_IMPORT_RE = re.compile(r"^\s*(?:import\b|from\s+\S+\s+import\b|sys\.path\.|#include\b|\)$)")
_NAME_RE = re.compile(r"`[^`]*?(?<!\w)([A-Za-z_]\w*)(?:\([^`]*\))?`")


def _indent(line):
    return len(line) - len(line.lstrip())


def _def_name(line):
    m = _DEF_RE.match(line)
    return next((g for g in m.groups() if g), None) if m else None


def _defs(lines):
    """[(index, indent, name)] of every definition line, in file order."""
    return [(i, _indent(s), n) for i, s in enumerate(lines)
            for n in [_def_name(s)] if n]


def _definition_at(lines, defs, at):  # implements: REQ-EVIDENCE-1179
    """Index of the definition the tag on line index `at` speaks for: the one
    it sits on or right above, else the one around it. None for a tag at the
    top of a file, which speaks for the whole file."""
    j, opened = at, 0
    while j < len(lines):       # comments, and decorators over any number of lines
        s = lines[j]
        if opened or s.lstrip().startswith("@"):
            opened += sum(map(s.count, "([{")) - sum(map(s.count, ")]}"))
        elif s.strip() and not _COMMENT_RE.match(s):
            break
        j += 1
    if j < len(lines) and _def_name(lines[j]):
        return j
    if j > at:
        return None if not any(i < at for i, _d, _n in defs) else _around(lines, defs, at)
    return _around(lines, defs, at)


def _around(lines, defs, at):
    inner = _indent(lines[at]) if lines[at].strip() else 0
    for i, depth, _name in reversed([d for d in defs if d[0] <= at]):
        if i == at or depth < max(inner, 1):
            return i
    return None


def _end(lines, start):
    """Index after the last line of the definition at `start`, read from its
    indentation: the first later line that is no deeper and closes nothing."""
    depth = _indent(lines[start])
    if lines[start].rstrip().endswith(";"):
        return start + 1
    i, opened = start + 1, lines[start].rstrip().endswith((":", "{"))
    while i < len(lines):
        s = lines[i]
        if s.strip() and _indent(s) <= depth:
            if s.lstrip()[:1] not in ")}]{":
                if opened or _def_name(s):      # a one-line body opens nothing
                    return i
            elif s.lstrip()[0] == "}":
                return i + 1
        opened = opened or s.rstrip().endswith((":", "{"))
        i += 1
    return len(lines)


def _docstring_next(out):  # implements: REQ-EVIDENCE-1179
    """Whether a string on the next line is a docstring: the last line opens a body, and
    every bracket since the last definition is closed (a dict's value is code)."""
    last = next((s for s in reversed(out) if s), "")
    at = next((i for i in reversed(range(len(out))) if _def_name(out[i])), 0)
    code = "\n".join(out[at:])
    return bool(re.search(r":\s*(?:#.*)?$", last)) and (
        sum(map(code.count, "([{")) <= sum(map(code.count, ")]}")))


def _excerpt(lines, start):  # implements: REQ-EVIDENCE-1179
    """The definition at `start` without its comments and docstring, cut at
    EXCERPT_LINES, and how many of its lines are left out by the cut."""
    out, until, keep = [], None, False      # inside a string or a comment `until` its end
    stop = _end(lines, start) if _def_name(lines[start]) else len(lines)
    for s in lines[start:stop]:
        s = s.rstrip("\n")
        if until:
            out += [s[:_WIDTH]] if keep else []
            until = None if until in s else until
            continue
        keep = False
        head = re.match(r"^\s*[rRfF]?(\"\"\"|''')(.*)$", s)
        if head and (_docstring_next(out) if any(out) else stop == len(lines)):
            until = None if head.group(1) in head.group(2) else head.group(1)
            continue
        if s.lstrip().startswith("/*") and "*/" not in s:
            until = "*/"
            continue
        # a line that starts with `*` is a comment only in a block opened above the excerpt
        star = s.lstrip().startswith("*") and any(out)
        if _COMMENT_RE.match(s) and not star or (stop == len(lines) and _IMPORT_RE.match(s)):
            continue
        s = _TAG_TAIL_RE.sub("", s).rstrip().replace("\t", "    ")
        if s or (out and out[-1]):
            out.append(s[:_WIDTH])
        marks = re.findall(r"\"{3}|'{3}", s)
        until, keep = marks[0] if len(marks) == 1 else None, True
    while out and not out[-1]:
        out.pop()
    pad = min([_indent(s) for s in out if s] or [0])
    out = [s[pad:] for s in out]
    return "\n".join(out[:EXCERPT_LINES]), max(0, len(out) - EXCERPT_LINES)


def _code(hits, contract, read):  # implements: REQ-EVIDENCE-1179
    """Excerpts for one requirement. A tag on a definition shows it; a tag at
    the top of a file shows the definitions there that the contract names."""
    named = list(dict.fromkeys(_NAME_RE.findall(" ".join(contract))))
    named.sort(key=lambda n: n == "main")       # an entry point says the least
    spots = []
    for path, ln in hits:
        lines, defs = read(path)
        if not lines or ln > len(lines):
            continue
        at = _definition_at(lines, defs, ln - 1)
        if at is not None:
            spots.append((0, path, at))
            continue
        where = {n: i for i, _d, n in reversed(defs)}
        found = [(1 + k, path, where[n]) for k, n in enumerate(named) if n in where]
        spots += found or [(999, path, ln - 1)]     # the file itself, from the tag on
    out, seen = [], set()
    for rank, path, at in sorted(spots, key=lambda s: s[0]):
        if (path, at) in seen or len(out) == EXCERPTS:
            continue
        seen.add((path, at))
        text, more = _excerpt(read(path)[0], at)
        if text:
            out.append({"loc": "{}:{}".format(path, at + 1), "text": text, "more": more,
                        "name": _def_name(read(path)[0][at]) or "",
                        "whole": rank == 999})
    return out


def _test_name(lines, defs, ln):  # implements: REQ-EVIDENCE-1180
    """The name of the test a `verifies:` tag on line `ln` belongs to."""
    at = _definition_at(lines, defs, ln - 1)
    name = _def_name(lines[at]) if at is not None else None
    if name and name.lower().startswith("test"):
        return name
    for s in lines[ln - 1:ln + 7]:
        call = _TEST_CALL_RE.search(s)
        if call:
            return call.group("name")
    return ""       # a helper around the tag is not a test: the file is named alone


def text_hash(body):  # implements: REQ-EVIDENCE-1189
    """What the page compares before it writes to the file: the text a reader
    was shown, whatever the line endings."""
    text = body.replace("\r\n", "\n").strip()
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def gate_stops(rid, r, coded):  # implements: REQ-REVIEWUI-1204
    """Why the draft `r` cannot be confirmed: the gate would refuse it, or it is empty."""
    meta = r.get("meta") or {}
    if meta.get("status") != "draft":
        return []
    free = coded or _impl_exempt(meta) or "RM006" in _as_list(meta.get("gate_exempt"))
    said = lint_requirement(rid, dict(r, meta=dict(meta, status="confirmed")))
    return ([] if free else ["No code points to it."]) + [
        f["detail"] for f in said
        if f["severity"] == "error" or f["check"] in LINT_STRICT_PROMOTE
        or f["check"] == "empty-section"]    # implements: REQ-REVIEWUI-1206


def evidence_block(code_root, reqs, members, ac_cover, source=True):
    # implements: ARCH-EVIDENCE-081
    """{id: {"file", "hash", "code": [{loc, name, text, more, whole}],
    "tests": {case: [{name, loc}]}, "asks": [{q, lines}], "stops": [why]}},
    `asks` only where a question is open, `stops` where the gate would refuse a
    yes. Without `source`, only what the page needs to write: no code, no test."""
    cache = {}

    def read(path):
        if path not in cache:
            lines, _problem = read_source_lines(os.path.join(code_root, path))
            cache[path] = (lines or [], _defs(lines or []))
        return cache[path]

    out = {}
    for rid, r in reqs.items():
        try:
            file = os.path.relpath(r["path"], code_root)
        except ValueError:      # Windows: another drive has no relative form
            file = os.path.abspath(r["path"])
        out[rid] = {"file": file.replace(os.sep, "/"), "hash": text_hash(r["body"])}
        asks = ask_rows(r["body"])
        if asks:
            out[rid]["asks"] = asks
        hits = [(p, ln) for role, p, ln in members.get(rid, []) if role == "implements"]
        stops = gate_stops(rid, r, hits)
        if stops:
            out[rid]["stops"] = stops
        if not source:
            continue
        tests = {}
        for case, found in ac_cover.get(rid, {}).items():
            for path, ln in found:
                lines, defs = read(path)
                row = {"name": _test_name(lines, defs, ln) if lines else "",
                       "loc": "{}:{}".format(path, ln)}
                if row not in tests.setdefault(case, []):
                    tests[case].append(row)
        out[rid].update(code=_code(hits, [r["body"]], read), tests=tests)
    return out


def engine_place(reqs_dir, code_root):  # implements: REQ-REVIEWUI-1203
    """Where the engine lies as `{"reqs", "root"}`, relative to the requirements
    and to the code root, for the command the page shows. None for an engine
    outside the repository, whose path is nobody else's business."""
    engine = os.path.join(ENGINE_DIR, "reqmap.py")
    try:
        root = os.path.relpath(engine, os.path.abspath(code_root))
        reqs = os.path.relpath(engine, os.path.abspath(reqs_dir))
    except ValueError:          # Windows: another drive has no relative form
        return None
    if root.startswith(".."):
        return None
    return {"reqs": reqs.replace(os.sep, "/"), "root": root.replace(os.sep, "/")}
