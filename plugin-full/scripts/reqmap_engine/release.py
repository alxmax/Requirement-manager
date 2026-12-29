# implements: ARCH-RELEASE-072
"""`sync --release`: cut the next planned version from the plan, in one
step.

The number comes from the plan: the lowest planned milestone above what
has already been declared (ADR-0040). The run writes nothing without
`--apply`; with it, the version files are bumped, the CHANGELOG gains
the dated entry listing the work planned on that version, and the plan
drops the milestone and its bars — a plan that keeps a shipped version
is a plan describing the past. Tagging is left to CI, which reads the
declared version back."""
import datetime
import json
import os
import re

from .gate import run_gate_rules
from .git import _git, _git_remote_url
from .history import (
    _ENTRY_RE, changelog_style, entry_body, parse_changelog, release_heading,
    unfenced
)
from .author import _parse_todos
from .mapdata import _read_roadmap
from .targets import PLANNING_FILES, _parse_milestone_entry, load_targets
from .versions import (
    newest_tag, next_planned_version, semver3,
    shipped_baseline, tag_form, version_files, write_version_file
)
from .workspace import GateContext

CHANGELOG = "CHANGELOG.md"


def _changelog_path(code_root):
    """The CHANGELOG `read_history` reads — the code root's, else its
    parent's — or the code root's path when there is none yet."""
    root = os.path.abspath(code_root)
    for base in dict.fromkeys([root, os.path.dirname(root)]):
        if os.path.isfile(os.path.join(base, CHANGELOG)):
            return os.path.join(base, CHANGELOG)
    return os.path.join(root, CHANGELOG)


def _read(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            return f.read()
    except OSError:
        return ""
    except UnicodeDecodeError:
        return None         # there, but not UTF-8: never rewritten


def _planning_path(reqs_dir):
    for name in PLANNING_FILES:
        path = os.path.join(reqs_dir, name)
        if os.path.isfile(path):
            return path
    return None


def _released_work(reqs_dir, key):
    # implements: REQ-PLANADVANCE-1020
    """(raw plan, milestone name, label, [bar]) for the planned version
    equal to `key`."""
    path = _planning_path(reqs_dir)
    try:
        raw = json.loads((path and _read(path)) or "{}")
    except ValueError:
        raw = {}
    raw = raw if isinstance(raw, dict) else {}
    milestones = (raw.get("milestones")
                  if isinstance(raw.get("milestones"), dict) else {})
    name = next((n for n in milestones if semver3(n) == key), None)
    # the plan reader's own label: `note` is one, a number is not
    label = (_parse_milestone_entry(milestones.get(name)) or {}).get("label")
    raw["bars"] = raw["bars"] if isinstance(raw.get("bars"), list) else []
    bars = [b for b in raw["bars"] if isinstance(b, dict)
            and semver3(b.get("milestone")) == key]
    return raw, name, label, bars


def _bar_line(bar, items):
    # implements: REQ-RELEASECMD-1018
    """A bar's CHANGELOG text: the ROADMAP item its `roadmap:` links,
    whose wording is not cut to the bar's width, else its title."""
    from .plandrift import bar_item_name  # only on a release (ADR-0057)
    if bar.get("roadmap"):
        for it in items or ():
            if it["name"].strip().lower() == bar_item_name(bar):
                return it["name"].strip()
    return bar.get("title", "")


def _changelog_entry(style, version, date, label, bars, items=()):
    # implements: REQ-RELEASECMD-1018
    """The dated entry for one release: a bold headline, then one bullet
    per planned bar."""
    lines = [release_heading(style, version, date), "",
             "**{}.**".format((label or "Release " + version).rstrip("."))]
    if bars:
        lines.append("")
        for bar in bars:
            req = bar.get("req")
            lines.append("- {}{}".format(
                _bar_line(bar, items), " ({})".format(req) if req else ""))
    return "\n".join(lines) + "\n"


def _insert_entry(text, entry):
    # implements: REQ-RELEASECMD-1018
    """`text` with `entry` placed newest-first: directly under
    `## [Unreleased]` when the file keeps one, so what was collected
    there becomes this release's notes; otherwise above the newest
    release, or the first `## ` heading; otherwise at the end."""
    lines = text.split("\n") if text else ["# Changelog", ""]
    heads = unfenced("\n".join(lines)).split("\n")
    for i, line in enumerate(heads):
        if re.match(r"##\s+\[?unreleased\b", line.strip(), re.I):
            return "\n".join(
                lines[:i + 1] + ["", entry.rstrip("\n")] + lines[i + 1:])
    releases = any(_ENTRY_RE.match(line) for line in heads)
    for i, line in enumerate(heads):
        if _ENTRY_RE.match(line) if releases else line.startswith("## "):
            return "\n".join(lines[:i] + [entry.rstrip("\n"), ""] + lines[i:])
    return "\n".join(lines).rstrip("\n") + "\n\n" + entry


def _declared(reqs_dir, code_root):
    # implements: REQ-RELEASEWORKFLOW-1019
    """What CI releases: the declared version, whether its tag exists,
    and its notes."""
    keys = [semver3(v) for _, v in version_files(reqs_dir, code_root)]
    tag = newest_tag(code_root)
    key = max(keys) if keys else (tag[0] if tag else None)
    if key is None:
        return {"declared": None, "tag_exists": False, "notes": ""}
    name = tag_form(key)
    exists = bool((_git(["-C", code_root, "tag", "-l", name],
                        timeout=5) or "").strip())
    return {"declared": name, "tag_exists": exists,
            "notes": entry_body(_read(_changelog_path(code_root)) or "", name)}


def _release_notices(code_root, files, problems):
    # implements: REQ-RELEASECMD-1018  # implements: REQ-RELEASEWORKFLOW-1019
    """What stands between this release and a tag. With neither a version
    file nor a tag, CI could never tag it: refused. The rest are notes."""
    notices = []
    if not files and newest_tag(code_root) is None:
        problems.append("no version file to bump and no tag to follow - "
                        "create a `VERSION` file holding the version already "
                        "shipped, or name the file in `VERSION_FILES`")
    elif not files:
        notices.append("no version file: nothing is bumped - tag this "
                       "release by hand")
    workflow = os.path.join(code_root, *WORKFLOW_PATH.split("/"))
    if _uses_github(code_root) and not os.path.exists(workflow):
        notices.append("no {}: nothing tags this release unless another "
                       "workflow does - ask your assistant for the release "
                       "workflow".format(WORKFLOW_PATH))
    return notices


def _not_ready(name, reqs_dir, code_root, base):
    # implements: REQ-RELEASEREADY-1176
    """Why the milestone the plan would release next is not ready, or
    None: its `due` is still ahead, or TODO.md holds open items under it.
    Taking it anyway would name a hotfix after a version months away."""
    # A bar may say `v2.0` where the plan dates `v2.0.0`: same version.
    due, why = max([e.get("due") or "" for n, e in load_targets(
        reqs_dir).get("milestones", {}).items()
        if semver3(n) == semver3(name)], default=""), []
    if due > datetime.date.today().isoformat():
        why.append("due " + due)
    left = sum(1 for it in _parse_todos(code_root) if not it.get("done")
               and semver3(it.get("milestone")) == semver3(name))
    if left:
        why.append("{} open item(s) in TODO.md".format(left))
    if not why:
        return None
    patch = base[0][:2] + (base[0][2] + 1,) if base else semver3(name)
    return ("the next planned milestone is {} ({}) - name the version you "
            "are releasing: sync --release {}".format(
                name, ", ".join(why), tag_form(patch)))


def release_plan(ws, code_root, reqs_dir, version=True):
    # implements: ARCH-RELEASE-072  # implements: REQ-RELEASECMD-1018
    # implements: REQ-NEXTVERSION-1017
    """Everything `--apply` would do, as data. Writes nothing."""
    plan = dict(_declared(reqs_dir, code_root))
    base = shipped_baseline(reqs_dir, code_root)
    plan["baseline"] = base[1] if base else None
    wanted = (version if isinstance(version, str)
              else next_planned_version(reqs_dir, code_root))
    key = semver3(wanted) if wanted else None
    problems = []
    if key is None and wanted:
        problems.append("{!r} is not a version - write vX.Y.Z".format(wanted))
    elif key is None:
        problems.append(
            "no planned milestone above {} - plan one in "
            "_planning.json, or name "
            "the version: sync --release vX.Y.Z".format(
                plan["baseline"] or "v0.0.0"))
    elif base and key <= base[0]:
        problems.append("{} is not above {} ({})".format(
            tag_form(key), base[1], base[2]))
    errs, _ = run_gate_rules(
        GateContext(ws, full_members=ws.members, update_lock=False),
        strict=False)
    if errs:
        problems.append(
            "gate reports {} error(s) - fix them before a release"
            .format(len(errs)))
    files = version_files(reqs_dir, code_root)
    # `notes` is taken: it is the CHANGELOG text CI publishes.
    notices = _release_notices(code_root, files, problems)
    plan.update({"target": tag_form(key) if key else None,
                 "problems": problems, "notices": notices,
                 "date": datetime.date.today().isoformat()})
    text = _read(_changelog_path(code_root))
    if text is None:
        problems.append("CHANGELOG.md is not UTF-8 - convert it first")
    if key is None:
        return plan
    _, name, label, bars = _released_work(reqs_dir, key)
    if not isinstance(version, str):
        late = _not_ready(wanted, reqs_dir, code_root, base)
        problems.extend([late] if late else [])
    # The aliases the plan reader accepts, on a copy the plan never sees
    bars = [dict(b, title=b.get("title") or b.get("name") or "",
                 req=b.get("req") or b.get("reqId")) for b in bars]
    items = _read_roadmap(code_root)
    plan["files"] = [{"path": p, "from": v, "to": tag_form(key).lstrip("v")}
                     for p, v in files]
    plan["changelog"] = _changelog_entry(
        changelog_style(text or ""), tag_form(key), plan["date"], label, bars,
        items)
    plan["plan"] = {"milestone": name,
                     "bars": [b.get("title") for b in bars]}
    # Suggested, never written: ticking an item is the author's
    # statement that it is done.
    from .plandrift import items_for_bars  # only on a release (ADR-0057)
    plan["roadmap"] = [
        it["name"]
        for it in items_for_bars(items, bars)]
    return plan


def apply_release(plan, code_root, reqs_dir):
    # implements: REQ-RELEASECMD-1018  # implements: REQ-PLANADVANCE-1020
    """Carry out a problem-free plan: bump the files, write the entry,
    advance the plan."""
    root = os.path.abspath(code_root)
    for change in plan["files"]:
        write_version_file(os.path.join(root, change["path"]), change["to"])
    from .bugs import write_text  # keeps the file's line ending and BOM
    path = _changelog_path(code_root)
    text = _read(path)
    if not any(semver3(e["version"]) == semver3(plan["target"])
               for e in parse_changelog(text)):
        write_text(path, _insert_entry(text, plan["changelog"]))
    key = semver3(plan["target"])
    raw, name, _, bars = _released_work(reqs_dir, key)
    if name or bars:
        if name:
            # every spelling of the version: `v1.1` and `v1.1.0` are one
            raw["milestones"] = {n: e for n, e in raw["milestones"].items()
                                 if semver3(n) != key}
        raw["bars"] = [b for b in raw["bars"] if b not in bars]
        write_text(_planning_path(reqs_dir),
                   json.dumps(raw, ensure_ascii=False, indent=2) + "\n")


def _print_plan(plan, applied):
    print("release {} (declared {}, baseline {})".format(
        plan["target"] or "-", plan["declared"] or "-",
        plan["baseline"] or "-"))
    for problem in plan["problems"]:
        print("  BLOCKED  " + problem)
    for notice in plan.get("notices", []):
        print("  note     " + notice)
    for change in plan.get("files", []):
        print("  bump     {}: {} -> {}".format(
            change["path"], change["from"], change["to"]))
    if plan.get("changelog"):
        print("  write    CHANGELOG.md entry:")
        for line in plan["changelog"].rstrip("\n").split("\n"):
            print("             " + line)
    advanced = plan.get("plan") or {}
    if advanced.get("milestone") or advanced.get("bars"):
        print("  advance  _planning.json: drop {} and {} bar(s)".format(
            advanced.get("milestone") or "-", len(advanced.get("bars", []))))
    for name in plan.get("roadmap", []):
        print("  tick     ROADMAP.md (by hand, if it is done): " + name)
    print("applied." if applied else
          "dry run - nothing written; add --apply to release. Tagging "
          "is CI's job.")


def cmd_release(ws, code_root, reqs_dir, version=True, apply_it=False,
                 as_json=False):
    # implements: ARCH-RELEASE-072  # implements: REQ-RELEASECMD-1018
    """Print the release plan; with `apply_it`, carry it out. Exit 2
    when blocked."""
    plan = release_plan(ws, code_root, reqs_dir, version)
    applied = bool(apply_it and not plan["problems"])
    if applied:
        apply_release(plan, code_root, reqs_dir)
    plan["applied"] = applied
    if as_json:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
    else:
        _print_plan(plan, applied)
    return 2 if apply_it and plan["problems"] else 0


WORKFLOW_PATH = ".github/workflows/reqmap-release.yml"


def _uses_github(code_root):
    return (os.path.isdir(os.path.join(code_root, ".github"))
            or "github.com" in _git_remote_url(code_root))
