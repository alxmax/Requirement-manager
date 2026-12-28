"""Half-done re-level residue: read-only signals surfaced in `sync`'s tail when a
promotion or demotion along the `level:` axis (ADR-0019) left a footprint behind.
Advice, never a check: no gate rule, no exit code, no write (ADR-0031, ADR-0036).
Silent on a corpus that declares no `level:`: every detector is scoped to one that does.
"""
from collections import Counter

from .axis import _RUNG_ABOVE
from .model import _as_list, _satisfied_by
from .tags import _ID_RE, description_links


def _file_convention_residue(reqs):
    # implements: ARCH-AUDIT-065  # implements: REQ-RELEVEL-997
    """A `level:`-declaring parent whose children are split across files while at
    least one still shares a file with a sibling or the parent: a move that finished
    for part of the group. One file each, or one file for all, is not residue."""
    children = _satisfied_by(reqs)
    out = []
    for parent_id, kids in children.items():
        parent = reqs.get(parent_id)
        if not parent or not parent["meta"].get("level"):
            continue
        kid_reqs = [(k, reqs[k]) for k in kids if k in reqs]
        if len(kid_reqs) < 2:
            continue
        parent_path = parent.get("path", "")
        paths = [parent_path] + [kr.get("path", "") for _, kr in kid_reqs]
        if len(set(paths)) <= 1:
            # the whole group shares one file: no residue
            continue
        counts = Counter(paths)
        common_path, common_n = max(
            counts.items(), key=lambda kv: (kv[1], kv[0] == parent_path))
        if common_n < 2:
            # every path distinct: a pure one-file-per-req corpus
            continue
        odd = sorted(
            k for k, kr in kid_reqs if kr.get("path", "") != common_path)
        if odd:
            out.append({"parent": parent_id, "common_path": common_path,
                       "odd_children": odd,
                       "odd_paths": sorted(
                           {reqs[k].get("path", "") for k in odd})})
    return out


def _missing_obligation_residue(reqs):
    # implements: ARCH-AUDIT-065  # implements: REQ-RELEVEL-997
    """A `level: architecture` parent with `level: code` children (via
    `satisfies:`) whose Description/Contract body never wikilinks a child's id.
    A `deprecated` child is skipped: its obligation sentence SHOULD be gone."""
    children = _satisfied_by(reqs)
    out = []
    for parent_id, kids in children.items():
        parent = reqs.get(parent_id)
        if not parent or parent["meta"].get("level") != "architecture":
            continue
        code_kids = sorted(
            k for k in kids
            if k in reqs and reqs[k]["meta"].get("level") == "code"
            and reqs[k]["meta"].get("status") != "deprecated")
        if not code_kids:
            continue
        linked = description_links(parent["body"])
        missing = [k for k in code_kids if k not in linked]
        if missing:
            out.append({"parent": parent_id, "missing_children": missing,
                        "bare": len(missing) == len(code_kids)})
    return out


def _bare_parent_residue(reqs):  # implements: ARCH-AUDIT-065  # implements: REQ-RELEVEL-1215
    """The parents above that link to none of their children: a group nobody described."""
    return [r for r in _missing_obligation_residue(reqs) if r["bare"]]


def _partly_linked_residue(reqs):  # implements: ARCH-AUDIT-065  # implements: REQ-RELEVEL-997
    return [r for r in _missing_obligation_residue(reqs) if not r["bare"]]


def _stale_sys_mention_residue(reqs):
    # implements: ARCH-AUDIT-065  # implements: REQ-RELEVEL-997
    """A `level: system` requirement whose body still mentions (`[[ID]]` or
    `` `ID` ``, the same id-token grammar `tags.py` uses everywhere else) an id
    whose own `satisfies:` list no longer names this system — prose that
    outlived the edge it once described. A sub-need names its apex and its
    siblings freely: needs nest one deep, so none of them ever satisfied it."""
    out = []
    for rid, r in reqs.items():
        if r["meta"].get("level") != "system":
            continue
        sub_need = any(u in reqs for u in _as_list(r["meta"].get("satisfies")))
        mentioned = sorted(set(_ID_RE.findall(r["body"])) - {rid})
        stale = [
            mid for mid in mentioned
            if mid in reqs
            and not (sub_need and reqs[mid]["meta"].get("level") == "system")
            and rid not in _as_list(reqs[mid]["meta"].get("satisfies"))]
        if stale:
            out.append({"id": rid, "stale_mentions": stale})
    return out


def _redundant_depends_on_residue(reqs):
    # implements: ARCH-AUDIT-065  # implements: REQ-RELEVEL-997
    """A `level:`-declaring requirement whose `satisfies:` and `depends_on:`
    lists share an id — the level axis (`satisfies:`) and the composition
    axis (`depends_on:`) drew the same edge twice, most likely because a
    promotion left the old `depends_on:` entry behind."""
    out = []
    for rid, r in reqs.items():
        if not r["meta"].get("level") or r["meta"].get("status") == "deprecated":
            continue
        redundant = sorted(set(_as_list(r["meta"].get("satisfies")))
                          & set(_as_list(r["meta"].get("depends_on"))))
        if redundant:
            out.append({"id": rid, "redundant_ids": redundant})
    return out


def _wrong_rung_residue(reqs):
    # implements: ARCH-AUDIT-065  # implements: REQ-RELEVEL-997
    """RM032's own adjacency check (`axis._parent_gap`): the `satisfies:` targets
    that declare a level which is not one rung up. One that satisfies nothing is
    RM032's own finding and is not repeated here."""
    out = []
    for rid, r in reqs.items():
        meta = r["meta"]
        level = meta.get("level")
        if level not in _RUNG_ABOVE or meta.get("status") == "deprecated":
            continue
        wrong = {u for u in _as_list(meta.get("satisfies")) if u in reqs
                 and (reqs[u]["meta"].get("level") or _RUNG_ABOVE[level]) != _RUNG_ABOVE[level]}
        if wrong:
            out.append({"id": rid, "level": level, "satisfies": sorted(wrong)})
    return out


def _file_convention_line(records):
    # implements: ARCH-AUDIT-065  # implements: REQ-RELEVEL-997
    detail = "; ".join(
        "{} (shared {}): {}".format(
            r["parent"], r["common_path"], ", ".join(r["odd_children"]))
        for r in records)
    n = sum(len(r["odd_children"]) for r in records)
    return ("{} requirement(s) split off their group's shared file path - {}"
           .format(n, detail))


def _bare_parent_line(records):  # implements: ARCH-AUDIT-065  # implements: REQ-RELEVEL-1215
    return ("{} parent(s) link to none of the requirements they group - {}. Write what each "
            "area is for, then its obligations with their [[ID]] links".format(
                len(records), ", ".join("{} ({})".format(r["parent"], len(r["missing_children"]))
                                        for r in records)))


def _missing_obligation_line(records):
    # implements: ARCH-AUDIT-065  # implements: REQ-RELEVEL-997  # implements: REQ-RELEVEL-1215
    detail = "; ".join("{} misses {}".format(r["parent"], ", ".join(r["missing_children"][:3]))
                       + (" and {} more (`gate --show {}` lists its children)".format(
                           len(r["missing_children"]) - 3, r["parent"])
                          if len(r["missing_children"]) > 3 else "") for r in records)
    return ("{} architecture->code obligation(s) not wikilinked in the parent's Description - {}"
            .format(sum(len(r["missing_children"]) for r in records), detail))


def _stale_sys_mention_line(records):
    # implements: ARCH-AUDIT-065  # implements: REQ-RELEVEL-997
    detail = "; ".join(
        "{} still mentions {}".format(r["id"], ", ".join(r["stale_mentions"]))
        for r in records)
    n = sum(len(r["stale_mentions"]) for r in records)
    return (
        "{} system-level mention(s) of an id that no longer satisfies it - {}"
        .format(n, detail))


def _redundant_depends_on_line(records):
    # implements: ARCH-AUDIT-065  # implements: REQ-RELEVEL-997
    detail = "; ".join("{}: {}".format(r["id"], ", ".join(r["redundant_ids"]))
                       for r in records)
    n = sum(len(r["redundant_ids"]) for r in records)
    return (
        "{} redundant satisfies/depends_on edge(s) naming the same id twice - "
        "{}".format(n, detail))


def _wrong_rung_line(records):
    # implements: ARCH-AUDIT-065  # implements: REQ-RELEVEL-997
    detail = "; ".join("{} satisfies {} at another rung".format(
        r["id"], ", ".join(r["satisfies"])) for r in records)
    return ("{} requirement(s) satisfy a `level:` target at the wrong rung - {}"
           .format(len(records), detail))


_DETECTORS = (
    (_file_convention_residue, _file_convention_line),
    (_bare_parent_residue, _bare_parent_line),
    (_partly_linked_residue, _missing_obligation_line),
    (_stale_sys_mention_residue, _stale_sys_mention_line),
    (_redundant_depends_on_residue, _redundant_depends_on_line),
    (_wrong_rung_residue, _wrong_rung_line),
)


def relevel_residue_lines(reqs):
    # implements: ARCH-AUDIT-065  # implements: REQ-RELEVEL-997
    """One phrased line per non-empty residue signal, in the order above; `[]`
    when every detector comes back empty — which includes a corpus that
    declares no `level:` at all, since each detector above is itself scoped to
    a `level:`-declaring requirement and never fires without one."""
    lines = []
    for detect, phrase in _DETECTORS:
        records = detect(reqs)
        if records:
            lines.append(phrase(records))
    return lines
