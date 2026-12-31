"""`RM039`: a confirmed requirement has no test, or a case has no test that can
fail, and that was not so when the gaps of this repository were recorded.

`_prooflock.json` holds the gaps there were at the first `sync`, so an old
corpus is not reported line by line. `sync` takes a closed gap out of it and
never puts a new one in: a gap that appears later stays reported until there is
a test, or a `test_exempt:` with its reason (ADR-0131).
"""
# implements: REQ-RULES-1228
import json
import os

from . import specvalues  # noqa: F401 - RM039 registers after RM038
from .locks import _read_json
from .model import _impl_exempt, gate_rule

PROOFLOCK_SCHEMA = 1
NO_TEST = "no test"
SHOWN = 5


def prooflock_path(reqs_dir):
    return os.path.join(reqs_dir, "_prooflock.json")


def load_prooflock(reqs_dir):  # implements: REQ-RULES-1228
    """({rid: [gap]}, None), (None, None) before the first `sync`, or
    (None, why) for a record that this engine cannot use."""
    data, why = _read_json(prooflock_path(reqs_dir))
    if why or data is None:
        return None, why
    known = data.get("known") if isinstance(data, dict) else None
    if not isinstance(known, dict) or data.get("_schema") != PROOFLOCK_SCHEMA \
            or not all(isinstance(gaps, list) for gaps in known.values()):
        return None, "is not a record this engine reads"
    return known, None


def proof_gaps(ctx):  # implements: REQ-RULES-1228
    """{rid: {gap: text}} for every confirmed requirement that owes a test. A
    gap is `no test`, or a case whose every tagged test cannot fail."""
    owing = {rid: r for rid, r in ((rid, ctx.req(rid)) for rid in ctx.reqs)
             if r["meta"].get("status") == "confirmed" and not r["meta"].get("test_exempt")
             and not _impl_exempt(r["meta"]) and not r.exempt_from("RM039")}
    out = {rid: {NO_TEST: ""} for rid, r in owing.items()
           if "tested-by" not in ctx.roles(rid) and not r.exempt_from("RM007")}
    owed = {rid: cases for rid, cases in ctx.ac_cover.items() if rid in owing}
    if not owed:
        return out
    from .vacuoustests import vacuous_tests
    for test in vacuous_tests(ctx.code_root, owed):
        for rid, case in (c.split("#", 1) for c in test["cases"]):
            places = owed[rid][case]
            if len(places) == 1 or all(vacuous_tests(
                    ctx.code_root, {rid: {case: [at]}}) for at in places):
                out.setdefault(rid, {})[case] = "{file}:{line} {test} ({kind})".format(**test)
    return out


def record_proof_gaps(ctx):  # implements: REQ-RULES-1228
    """What `sync` writes: every gap the first time, then only the known ones
    that are still open. A record that cannot be read is left as it is."""
    known, why = load_prooflock(ctx.reqs_dir)
    if why:
        return
    gaps = {rid: sorted(open_) for rid, open_ in proof_gaps(ctx).items()}
    if known is not None:
        gaps = {rid: [g for g in open_ if g in known.get(rid, ())]
                for rid, open_ in gaps.items()}
    with open(prooflock_path(ctx.reqs_dir), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"_schema": PROOFLOCK_SCHEMA,
                   "known": {rid: open_ for rid, open_ in gaps.items() if open_}},
                  f, indent=2, sort_keys=True)


@gate_rule("RM039", "warn", strict=True)
def _new_proof_gap_rule(ctx):  # implements: REQ-RULES-1228
    known, why = load_prooflock(ctx.reqs_dir)
    if why:
        yield None, ("_prooflock.json {}, so a new requirement with no test is not "
                     "reported; restore it from version control".format(why))
    if known is None:
        return
    untested = []
    for rid, gaps in sorted(proof_gaps(ctx).items()):
        if not ctx.in_scope(rid):
            continue
        for gap, text in sorted(gaps.items()):
            if gap in known.get(rid, ()):
                continue
            if gap == NO_TEST:
                untested.append(rid)
            else:
                yield rid, "{}: no test of {} can fail: {}".format(rid, gap, text)
    # One line however many: a list of these on every commit is read by nobody (ADR-0049).
    if untested:
        yield None, ("{} confirmed requirement(s) have no test: {}{}; tag one `tested-by: <id>`, "
                     "or give `test_exempt:` a reason".format(
                         len(untested), ", ".join(untested[:SHOWN]),
                         "" if len(untested) <= SHOWN else ", …"))
