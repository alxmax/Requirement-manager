"""What `sync` does with code that moved ahead of its confirmed requirement:
keep the baseline until a person accepts the change, and record why (ADR-0130).
Loaded only when there is such code, or when `--only` is given."""
import sys

from .locks import load_driftlog, save_driftlog, writable_driftlog


def settle_code_drift(ctx, drifted, recorded, accepts, reason):
    # implements: REQ-MEMBERDRIFT-880  # implements: REQ-DRIFT-988
    """Decide each `(rid, key)` in `drifted`, in `ctx.full_member_hashes`, which
    the caller then saves. An accepted one keeps its new hash and is written to
    the drift log; any other gets its recorded hash back, so every later `gate`
    still reports it. Raises DriftlogUnusable before it changes anything."""
    hashes = ctx.full_member_hashes
    taken = [(rid, key) for rid, key in drifted if accepts(rid)]
    if taken:
        log = writable_driftlog(ctx.reqs_dir, set(ctx.reqs))
        for rid, key in taken:
            entry = log.setdefault(rid, {})
            code = {k: v for k, v in (entry.get("code") or {}).items()
                    if k in hashes[rid]}
            code[key] = {"hash": hashes[rid][key], "reason": reason}
            entry["code"] = code
        save_driftlog(ctx.reqs_dir, log)
        for rid, key in taken:
            print("  accepted changed code: {} ({}), reason: {}".format(
                rid, key, reason or "(none given)"))
    kept = [pair for pair in drifted if pair not in taken]
    for rid, key in kept:
        hashes[rid][key] = recorded[rid][key]
        print("  code changed, baseline kept: {} ({})".format(rid, key))
    if kept:
        print("  Read each one against its requirement, then accept it: "
              "`sync --accept-drift \"why\" --only {}`.".format(kept[0][0]))


def only_ids(a, reqs):  # implements: REQ-DRIFT-1226
    """The ids `--only` names, or None after saying why it is refused."""
    ids = [part.strip() for part in a.only.split(",") if part.strip()]
    unknown = [rid for rid in ids if rid not in reqs]
    if a.accept_drift is False:
        why = "--only needs --accept-drift"
    elif not ids:
        why = "--only needs a requirement id"
    elif unknown:
        why = "no requirement with id " + ", ".join(unknown)
    else:
        return ids
    print("sync: {}; nothing written.".format(why), file=sys.stderr)
    return None
