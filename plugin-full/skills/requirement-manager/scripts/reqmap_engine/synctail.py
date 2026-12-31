"""What a passing `sync` rebuilds beside the map: the
site page, and the corpus advisories the gate never prints. Split from
`reqmap.py`, whose job is the command line."""
import os

from .answers import print_waiting
from .audittail import _audit_summary
from .locks import _file_sha, compute_member_hashes, load_memberlock, save_memberlock
from .mapcmd import cmd_map
from .scan import scan_all
from .similar import _redundant_groups
from .site import _site_default_target, cmd_site


def after_passing_sync(a, ws):
    """What a passing `sync` rebuilds beside the map: the
    site page, and the advisories the gate never prints."""
    reqs, members = ws.reqs, ws.members
    code_root, reqs_dir = ws.code_root, ws.reqs_dir
    # Everything derived is rebuilt in one place. Each step is a no-op when its
    # target does not exist; `cmd_map` already refreshed the findings digest.
    # implements: ARCH-SITE-026 — docs/architecture.html, only if it exists
    # and already carries an engine region.
    page = _site_default_target(code_root)
    if page and os.path.isfile(page):
        before = _file_sha(page)
        cmd_site(ws, code_root, page)
        if _file_sha(page) != before:
            _rebaseline_page(a, ws, page, before)
    # Deliberately here and not in cmd_check: `gate` runs on every commit via
    # the hook, and a corpus-shape advisory there is noise on correct work.
    if any(r["meta"].get("level") for r in reqs.values()):
        from .levelshape import note_draft_breadth   # the level axis is opt-in
        note_draft_breadth(reqs)
    # implements: REQ-REDUNDANCY-058
    _dups = _redundant_groups(reqs)
    if _dups:
        print("info  {} group(s) of requirements share an identical "
              "contract ({} could be folded away) — run `reqmap.py "
              "gate --risk` to see them"
              .format(len(_dups), sum(len(g) - 1 for g in _dups)))
    # What the engine can discover beyond the gate, named in one place at the
    # moment the corpus was just rewritten.  # implements: REQ-AUDIT-973
    _audit_summary(reqs, members, reqs_dir, code_root)
    print_waiting(reqs)


def _rebaseline_page(a, ws, page, before):
    # implements: REQ-MEMBERDRIFT-880
    """Take the page's hash and the map again when the rewritten page is a member.
    A recorded hash other than `before`, the page's hash until this rewrite, is a
    baseline `sync` kept for a person to accept, of the page or of other code."""
    rel = os.path.relpath(page, ws.code_root or ".").replace(os.sep, "/")
    if any(fp == rel for hits in ws.members.values() for _role, fp, _ln in hits):
        ws.members = scan_all(ws.code_root, ws.reqs_dir)[0]
        kept = load_memberlock(ws.reqs_dir)
        save_memberlock(ws.reqs_dir, {
            rid: {key: sha if kept.get(rid, {}).get(key, before) == before
                  else kept[rid][key] for key, sha in keys.items()}
            for rid, keys in compute_member_hashes(
                ws.code_root, ws.members, ws.reqs).items()})
        cmd_map(ws, ws.code_root, history=getattr(a, "history", False))
