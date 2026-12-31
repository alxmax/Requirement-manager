"""Answers to `## Verify intent` questions, given on the page `sync --open`
serves: one dated line written under the question, which closes it (ADR-0058),
marked until somebody has written what it decides into the requirement."""
import datetime
import re

from . import config as cfg
from .lintquestions import _decision_parts, _label
from .parse import split_requirement_blocks
from .text import _NONE_RE, _ellipsis, _req_file, _section_raw, _verify_bullets

APPLY = "<!-- reqmap:apply -->"
MAX_ANSWER = 2000
_LINE_RE = re.compile(r"^\s+\*Answer \(\d{4}-\d{2}-\d{2}\):\* (.+?) " + APPLY + "$")
_BULLET_RE = re.compile(r"^(\s*)[-*]\s")


def _open_in(lines):
    return _verify_bullets("## Verify intent\n" + "\n".join(lines))


def ask_rows(body):  # implements: REQ-EVIDENCE-1195
    """`[{"q", "lines"}]` for each open question: its text as every reader has
    it, and the lines of the file that hold it. A question that an answer under
    those lines would not close is left out, so no answer can be lost. `source`
    is where its recommendation comes from, "" when the question does not say."""
    lines = [s.rstrip() for s in (_section_raw(body, "verify intent") or "").split("\n")]
    starts = [i for i, s in enumerate(lines) if _BULLET_RE.match(s)] + [len(lines)]
    asked, out, at = _open_in(lines), [], 0
    for n, start in enumerate(starts[:-1]):
        if start < at:
            continue
        for stop in starts[n + 1:]:
            held = "\n".join(lines[start:stop]).rstrip("\n").split("\n")
            found = _open_in(held)
            if len(found) == 1 and found[0] in asked:
                if not _open_in(held + [_answer_line(held, "x", "2026-01-01")]):
                    out.append({"q": found[0], "lines": held, "source": _label(
                        (_decision_parts(found[0]) or ({},))[-1], cfg.LINT_QUESTION_SOURCE_LABELS)})
                    at = stop
                break
    return out


def _answer_line(lines, text, day):
    return "{}  *Answer ({}):* {} {}".format(
        _BULLET_RE.match(lines[0]).group(1), day, text, APPLY)


def write_answer(r, lines, text=None, line=None):  # implements: REQ-OPENPAGE-1194
    """Put an answer under the question `lines` hold in the file of `r`, or take
    the answer `line` away again. Returns `(line, why)`, `why` being "" when
    the file was changed."""
    with open(r["path"], encoding="utf-8", newline="") as f:
        raw = f.read().split("\n")
    blocks = split_requirement_blocks("\n".join(s.rstrip("\r") for s in raw))
    index = r.get("block", 0) if len(blocks) > 1 else 0
    # counted from the end: a blank start of the file is in no block
    last = len(raw) - sum(b.count("\n") for b in blocks[index + 1:])
    first = last - 1 - blocks[index].count("\n")
    bare = [s.rstrip() for s in raw[:last]]
    spots = [i for i in range(first, last - len(lines) + 1)
             if bare[i:i + len(lines)] == lines] if lines else []
    if len(spots) != 1:
        return "", "The question is no longer in the file as this page shows it."
    after = spots[0] + len(lines)
    if line is not None:
        if after >= last or bare[after] != line or not _LINE_RE.match(line):
            return "", "The answer is no longer in the file as this page wrote it."
        del raw[after]
        if after == len(raw):           # the file did not end in a line break
            raw[-1] = raw[-1].rstrip("\r")
    else:
        said = " ".join(re.sub(r"<!--|-->", " ", text or "").split())[:MAX_ANSWER]
        if not said:
            return "", "The answer is empty."
        if after < last and re.match(r"^\s+(?:-\s+)?\*Answer \(", bare[after]):
            return "", "The question already has an answer in the file."
        line = _answer_line(lines, said, datetime.date.today().isoformat())
        crlf = "\r" if raw[after - 1].endswith("\r") or (
            after == len(raw) and raw[0].endswith("\r")) else ""
        if after == len(raw) and crlf:
            raw[after - 1] += crlf      # the file did not end in a line break
            crlf = ""
        raw.insert(after, line + crlf)
    data = "\n".join(raw).encode("utf-8")    # may raise: before the file is emptied
    with open(r["path"], "wb") as f:
        f.write(data)
    return line, ""


def waiting_answers(reqs):  # implements: REQ-ANSWERS-1196
    """`[(id, path, question, answer)]`: answered, not written into the
    requirement yet."""
    out = []
    for rid, r in sorted(reqs.items()):
        if APPLY not in r["body"]:
            continue
        lines = (_section_raw(r["body"], "verify intent") or "").split("\n")
        for i, s in enumerate(lines):
            said = _LINE_RE.match(s.rstrip())
            if said:
                deep = len(s) - len(s.lstrip())     # an option in a list is no question
                asked = next((x for x in reversed(lines[:i]) if _BULLET_RE.match(x)
                              and len(x) - len(x.lstrip()) < deep), "")
                out.append((rid, r["path"], asked.strip(" -*"), said.group(1)))
    return out


def unsorted_questions(reqs):  # implements: REQ-ANSWERS-1199
    """`[(id, path, question)]` for each open question with no line that says
    what stays in force meanwhile: it was written before that was asked of a
    question (ADR-0114). What `init` observed in the code is not one."""
    marks = tuple("*{}:*".format(n.lower()) for n in cfg.LINT_QUESTION_DEFAULT_LABELS)
    if not marks:
        return []
    out = []
    for rid, r in sorted(reqs.items()):
        if r["meta"].get("status") == "deprecated":
            continue
        for q in _verify_bullets(r["body"]):
            if _NONE_RE.match(q) or q.lstrip("*_ ").lower().startswith("observed"):
                continue
            if not any(s.lower().startswith(marks) for s in q.split("\n")):
                out.append((rid, r["path"], q))
    return out


def print_waiting(reqs):  # implements: REQ-ANSWERS-1196  # implements: REQ-ANSWERS-1199
    """What `sync` says about them: sorting a question, or writing an answer
    into the rules, takes somebody who reads it, so the engine names them and
    changes nothing."""
    old = unsorted_questions(reqs)
    if old:
        print("\nquestions  {} written before the current rule for questions. The assistant sorts "
              "them\n           (assistant-steps.md, Sorting old questions):".format(len(old)))
        for rid, _path, q in old:
            print("  {}  {}\n    ? {}".format(rid, _req_file(reqs, rid), _ellipsis(q, 110)))
    rows = waiting_answers(reqs)
    if not rows:
        return
    print("\nanswers  {} given, not in the requirement yet. For each: write what it decides "
          "into the rules\n         and cases, then delete the question with its answer."
          .format(len(rows)))
    for rid, _path, asked, said in rows:
        print("  {}  {}\n    ? {}\n    > {}".format(
            rid, _req_file(reqs, rid), _ellipsis(asked, 110), said))
