"""`gate --show`: one requirement's consolidated dossier."""
import json

from .acceptance import _automatable_acs
from .model import _as_list, _impl_exempt, risk_advice
from .risk import _risk_signals
from .scan import scan_ac_verifies
from .sections import CONTRACT_LABELS, _from_any
from .text import _bullets, _distinct_intent, _req_title, _verify_bullets


def _case_count(ws, cap_id, r):  # implements: REQ-SHOW-1201
    """How many of the cases a test can check are named by one, at any
    status: `{"total", "tested", "missing"}`. None where no code is owed."""
    if _impl_exempt(r["meta"]):
        return None
    cover = ws.ac_cover if ws.ac_cover is not None else (scan_ac_verifies(
        ws.code_root, ws.reqs_dir) if ws.code_root else {})
    labels = _automatable_acs(r["body"])
    missing = [ac for ac in labels if ac not in cover.get(cap_id, {})]
    return {"total": len(labels), "tested": len(labels) - len(missing),
            "missing": missing}


def show_record(ws, cap_id, levels=None):
    # implements: ARCH-SHOW-015  # implements: ARCH-VLEVEL-037
    # implements: REQ-SHOW-917  # implements: REQ-SHOW-918
    # implements: REQ-SHOW-919  # implements: REQ-TRACE-935
    # implements: REQ-VLEVEL-946
    """The dossier as data, or None for an unknown id: what `gate --show`
    prints, plus the requirement's frontmatter and body for a reader
    that wants the whole file."""
    reqs, members = ws.reqs, ws.members
    r = reqs.get(cap_id)
    if not r:
        return None
    m, body = r["meta"], r["body"]
    # {(file, line): level} for this requirement, so a levelled
    # tested-by link shows the level it asserts rather than leaving the
    # reader to open the file.
    at = {}
    for lvl, hits in (levels or {}).get(cap_id, {}).items():
        for hit in hits:
            at[hit] = lvl
    mem = members.get(cap_id, [])
    tested = any(role == "tested-by" for role, *_ in mem)
    node = {"status": m.get("status", "draft"),
            "layer": m.get("layer", "feature"),
            "members": mem, "verify": _verify_bullets(body),
            "test_exempt": m.get("test_exempt")}
    rec = {
        "id": cap_id, "status": m.get("status", "draft"),
        "layer": m.get("layer", "?"),
        "priority": m.get("priority"), "milestone": m.get("milestone"),
        "title": _req_title(body, cap_id),
        # "" when it would just repeat the Contract
        "intent": _distinct_intent(body),
        "contract": _from_any(_bullets, body, CONTRACT_LABELS),
        "depends_on": _as_list(m.get("depends_on")),
        "depended_on_by": sorted(
            rid for rid, rr in reqs.items()
            if cap_id in _as_list(rr["meta"].get("depends_on"))),
        # implements: ARCH-TRACE-020
        "satisfies": _as_list(m.get("satisfies")),
        "satisfied_by": sorted(
            rid for rid, rr in reqs.items()
            if cap_id in _as_list(rr["meta"].get("satisfies"))),
        "members": [
            {"role": role, "file": fp, "line": ln, "level": at.get((fp, ln))}
            for role, fp, ln in sorted(mem)],
        "open_verify": [
            b for b in _verify_bullets(body)
            if b and not b.lstrip("*_ ").lower().startswith("none")],
        "cases": _case_count(ws, cap_id, r),
        # implements: REQ-SHOW-1201
        "exempt_yet_tested": bool(tested and m.get("test_exempt")),
        "risk": [{"signal": s, "advice": risk_advice(
            s, tested, bool(m.get("test_exempt")))}
                 for s in _risk_signals(node)],
        "path": r.get("path"), "frontmatter": m, "body": body,
    }
    from .bugreqs import attach  # implements: REQ-BUGS-1131
    return attach(rec, ws)


def _print_cases(rec):  # implements: REQ-SHOW-1201
    """The case count, then the exemption a linked test contradicts."""
    cases, linked = rec["cases"], [
        mb for mb in rec["members"] if mb["role"] == "tested-by"]
    if cases:
        print("\nCases with a test: {} of {}, for {} rule(s)".format(
            cases["tested"], cases["total"], len(rec["contract"])))
        if cases["missing"]:
            print("  without: " + ", ".join(cases["missing"]))
        if linked and cases["missing"] and not cases["tested"]:
            print("  The linked test names no case: tag each test `# verifies: "
                  "{}#{}`.".format(rec["id"], cases["missing"][0]))
    if rec["exempt_yet_tested"]:
        print("\nExempt, yet tested: {} test(s) linked, while `test_exempt` says: {}\n"
              "  Narrow the reason to the part no test reaches, or delete the key.".format(
                  len(linked), rec["frontmatter"]["test_exempt"]))


def _print_show(rec):  # implements: REQ-SHOW-917  # implements: REQ-SHOW-918
    """The human-readable dossier, printed from the record."""
    head = "{} · {} · {}".format(rec["id"], rec["status"], rec["layer"])
    for extra in (rec["priority"], rec["milestone"]):
        head += " · " + extra if extra else ""
    print(head)
    print(rec["title"])
    if rec["intent"]:
        print("  " + rec["intent"])
    print("\nContract:")
    for b in rec["contract"]:
        print("  - " + b)
    if not rec["contract"]:
        print("  (none — no '## Description' section)")
    print("\nDepends on: " + (", ".join(rec["depends_on"]) or "(none)"))
    print("Depended on by: " + (", ".join(rec["depended_on_by"]) or "(none)"))
    # upstream traceability: only shown when the requirement participates in it,
    # so requirements that don't use `satisfies` get no extra noise.
    if rec["satisfies"] or rec["satisfied_by"]:
        print("Satisfies (upstream): "
              + (", ".join(rec["satisfies"]) or "(none)"))
        print("Satisfied by: " + (", ".join(rec["satisfied_by"]) or "(none)"))
    print("\nMembers in code ({}):".format(len(rec["members"])))
    for mb in rec["members"]:
        print("  {:18} {}:{}{}".format(
            mb["role"], mb["file"], mb["line"],
            " @" + mb["level"] if mb["level"] else ""))
    if not rec["members"]:
        print("  (none tagged)")
    _print_cases(rec)
    if rec["open_verify"]:
        print("\nOpen verify-intent:")
        for b in rec["open_verify"]:
            print("  - " + b)
    if rec["risk"]:
        print("\nRisk signals:")
        for s in rec["risk"]:
            print("  [{}] {}".format(s["signal"], s["advice"]))
    from .bugreqs import print_open  # implements: REQ-BUGS-1131
    print_open(rec.get("bugs"))
    print("\n{}".format(rec["path"]))


def cmd_show(ws, cap_id, levels=None, as_json=False):
    # implements: ARCH-SHOW-015  # implements: REQ-SHOW-919
    """Print one consolidated dossier for a single requirement: its
    status/layer/intent, contract, dependencies (both directions),
    members grouped by role, open verify-intent questions, and risk
    signals — the 'what does this do / where is X' view in one command.
    Read-only; returns 1 on an unknown id so a typo is visible to a
    caller or CI. `as_json` prints the record, or `{"error": ...}` for
    an unknown id."""
    rec = show_record(ws, cap_id, levels)
    if rec is None:
        msg = "no requirement with id {} (expected requirements/{}.md)".format(
            cap_id, cap_id)
        print(json.dumps({"id": cap_id, "error": msg}) if as_json else msg)
        return 1
    if as_json:
        print(json.dumps(rec, indent=2, ensure_ascii=False, default=str))
    else:
        _print_show(rec)
    return 0
