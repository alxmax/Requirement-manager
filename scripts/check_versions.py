#!/usr/bin/env python3
# implements: ARCH-SELFGATE-039
"""Repo-local version-coherence gate (dev/CI tooling — NOT part of the seeded
engine).

The same version string lives in several static manifests that no single process
can derive at load time (Claude Code reads plugin.json / marketplace.json as
data; they cannot import Python). This script is the single point that asserts
they agree, so drift fails the build instead of shipping silently.

Three independent axes are checked:
  - semver  — canonical source is plugin-full/.claude-plugin/plugin.json `version`.
              Every occurrence in .claude-plugin/marketplace.json must equal it
              (top-level `version` + each `plugins[].version`), and so must
              `[project].version` in pyproject.toml, `version:` in
              plugin-full/apm.yml (the APM package manifest, which requires one) and
              `version` in plugin/.claude-plugin/plugin.json (the
              directory edition, which the marketplace's first entry installs).
  - engine  — MAP_ENGINE_VERSION in plugin-full/scripts/reqmap_engine/__init__.py is
              an ISO date with a different purpose (staleness compare); it is
              only sanity-checked for valid YYYY-MM-DD shape, with an optional
              `.N` (N>=1) same-day revision suffix, never compared against the
              semver.
  - action  — the published GitHub Action's major-alias tag (`.../check@vN`). It
              tracks the PLUGIN's major since ADR-0029 (`check@v4` ships with
              plugin 4.x), and the release job force-moves it onto each released
              commit. It was a third, independent axis until then: sound in
              itself, and a third number to hold. The documented `uses:`
              reference IS the source of truth (there is no separate version
              file to fall out of step with the docs), so every occurrence
              across check/action.yml, README.md, CLAUDE.md and the two
              requirement-manager SKILL files must name the same major. This
              axis exists because `@v1` sat frozen 193 commits behind main for
              two months while the README kept advertising it.

This deliberately does NOT live inside reqmap.py's `check` subcommand: reqmap.py
is copied verbatim into consumer repos that have no plugin.json /
marketplace.json, so manifest coherence is this repo's concern, not the portable
engine's.

Exit 0 = aligned. Exit 1 = drift (with a readable diff). Exit 2 = a file/field
is missing or unreadable. stdlib only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PLUGIN_JSON = REPO_ROOT / "plugin-full" / ".claude-plugin" / "plugin.json"
DIRECTORY_PLUGIN_JSON = REPO_ROOT / "plugin" / ".claude-plugin" / "plugin.json"
MARKETPLACE_JSON = REPO_ROOT / ".claude-plugin" / "marketplace.json"
REQMAP_PY = REPO_ROOT / "plugin-full" / "scripts" / "reqmap_engine" / "__init__.py"
APM_YML = REPO_ROOT / "plugin-full" / "apm.yml"
# Files that quote the action's major-alias tag. action.yml is listed first: it
# is the file the tag actually publishes, so it is reported as the canonical one
# on a mismatch.
ACTION_REF_FILES = (
    "check/action.yml", "README.md", "CLAUDE.md",
    # The skill files are what a consumer actually reads when wiring CI — they
    # advertised `@v1` for three releases after the docs above moved to `@v2`.
    "plugin-full/skills/requirement-manager/SKILL.md",
    "plugin-full/skills/requirement-manager/SKILL.universal.md",
)

# line-anchored so a docstring/comment mention before the real assignment can't
# win
MAP_ENGINE_RE = re.compile(r'^MAP_ENGINE_VERSION\s*=\s*"([^"]+)"', re.M)
# `alxmax/requirement-manager/check@v2` — the full published path, so a bare
# `@v1` mentioned in prose (e.g. "`@v1` is frozen") is not mistaken for a live
# reference.
ACTION_REF_RE = re.compile(r'requirement-manager/check@(v\d+)')


def _load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"ERROR  cannot read {path.relative_to(REPO_ROOT)}: {e}")
        raise SystemExit(2)


def _read_raw(path) -> str:
    """The file's text with its own line endings, for a rewrite."""
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read()


def _write_raw(path, text: str) -> None:
    """Write `text` as it stands: Windows must not turn LF into CRLF."""
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def _pyproject_version() -> str:
    """`[project].version` from pyproject.toml. Exits 2 when the file or the
    key is missing: a checkout that installs with pip must not drift silently."""
    path = REPO_ROOT / "pyproject.toml"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as e:
        print(f"ERROR  cannot read pyproject.toml: {e}")
        raise SystemExit(2)
    in_project = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            in_project = stripped == "[project]"
            continue
        if not in_project:
            continue
        matched = re.match(r'version\s*=\s*"([^"]+)"', stripped)
        if matched:
            return matched.group(1)
    print("ERROR  no [project].version in pyproject.toml")
    raise SystemExit(2)


def _fix_pyproject(canonical: str) -> None:
    """Rewrite `[project].version` to `canonical`. Leaves every other line."""
    path = REPO_ROOT / "pyproject.toml"
    lines = _read_raw(path).splitlines(keepends=True)
    in_project = False
    found = False
    rewritten = False
    out = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            in_project = stripped == "[project]"
        matched = re.match(r'(\s*version\s*=\s*")([^"]+)(".*)', line)
        if in_project and matched and not found:
            found = True
            if matched.group(2) != canonical:
                ending = "\n" if line.endswith("\n") else ""
                line = matched.group(1) + canonical + matched.group(3)
                if ending and not line.endswith("\n"):
                    line += ending
                rewritten = True
        out.append(line)
    if rewritten:
        _write_raw(path, "".join(out))
        print(f"fixed  pyproject.toml synced to {canonical!r}.")


APM_VERSION_RE = re.compile(r'^(version:[ \t]*)(\S+)', re.M)


def _apm_version() -> str:
    """`version:` from plugin-full/apm.yml. Exits 2 when the file or the key is
    missing: the APM manifest requires one and must not drift silently."""
    try:
        m = APM_VERSION_RE.search(APM_YML.read_text(encoding="utf-8"))
    except OSError as e:
        print(f"ERROR  cannot read {APM_YML.relative_to(REPO_ROOT)}: {e}")
        raise SystemExit(2)
    if not m:
        print(f"ERROR  no `version:` in {APM_YML.relative_to(REPO_ROOT)}")
        raise SystemExit(2)
    return m.group(2)


def _fix_apm(canonical: str) -> None:
    """Rewrite `version:` in plugin-full/apm.yml to `canonical`; every other byte
    of the file is kept."""
    text = _read_raw(APM_YML)
    new = APM_VERSION_RE.sub(lambda m: m.group(1) + canonical, text, count=1)
    if new != text:
        _write_raw(APM_YML, new)
        print(f"fixed  apm.yml synced to {canonical!r}.")


DIRECTORY_VERSION_RE = re.compile(r'("version"\s*:\s*")([^"]*)(")')


def _fix_directory_plugin(canonical: str) -> None:
    """Rewrite `version` in the directory edition's plugin.json; every other
    byte of the file is kept."""
    text = _read_raw(DIRECTORY_PLUGIN_JSON)
    new = DIRECTORY_VERSION_RE.sub(lambda m: m.group(1) + canonical + m.group(3),
                                   text, count=1)
    if new != text:
        _write_raw(DIRECTORY_PLUGIN_JSON, new)
        print(f"fixed  directory-edition plugin/.claude-plugin/plugin.json synced to {canonical!r}.")


def _fix(canonical: str) -> int:
    """Propagate the canonical plugin.json version into every marketplace.json
    occurrence, pyproject.toml, plugin-full/apm.yml and the directory edition's
    plugin.json, so a bump is one edit + one command instead of hand-edits.
    Rewrites only when something changed; preserves 2-space indent + trailing NL."""
    _fix_pyproject(canonical)
    _fix_apm(canonical)
    _fix_directory_plugin(canonical)
    market = _load_json(MARKETPLACE_JSON)
    before = json.dumps(market, sort_keys=True)
    market["version"] = canonical
    for plug in market.get("plugins", []):
        if isinstance(plug, dict):
            plug["version"] = canonical
    if json.dumps(market, sort_keys=True) == before:
        print(f"OK  marketplace.json already at {canonical!r} — nothing to "
              f"fix.")
        return 0
    eol = "\r\n" if "\r\n" in _read_raw(MARKETPLACE_JSON) else "\n"
    _write_raw(MARKETPLACE_JSON, (json.dumps(market, indent=2) + "\n").replace("\n", eol))
    print(f"fixed  marketplace.json synced to {canonical!r}.")
    return 0


def _marketplace_checks(canonical: str) -> tuple:
    """(occurrences, errors): every semver in marketplace.json against
    plugin.json's."""
    errors: list[str] = []
    market = _load_json(MARKETPLACE_JSON)
    occurrences = [("marketplace.version", market.get("version"))]
    for i, plug in enumerate(market.get("plugins", [])):
        if isinstance(plug, dict):
            occurrences.append((f"marketplace.plugins[{i}].version",
                                plug.get("version")))
        else:
            errors.append(f"  marketplace.plugins[{i}] is not an object: "
                          f"{plug!r}")
    for label, value in occurrences:
        if value != canonical:
            errors.append(f"  {label}: {value!r} != plugin.json version "
                          f"{canonical!r}")
    return occurrences, errors


def _engine_checks(text: str) -> tuple:
    """(engine, errors): MAP_ENGINE_VERSION is present and a real
    `YYYY-MM-DD[.N]`."""
    m = MAP_ENGINE_RE.search(text)
    if not m:
        return None, ["  reqmap_engine/__init__.py: MAP_ENGINE_VERSION not "
                      "found"]
    engine = m.group(1)
    # YYYY-MM-DD with an optional `.N` same-day revision suffix (N a positive
    # integer) — lets a second engine bump on the same calendar day get a
    # distinct, still lexicographically-ordered version.
    base, sep, rev = engine.partition(".")
    # Shape first: on Python 3.11+ `fromisoformat` also accepts `20260906` and
    # `2026-W36-1`, and the staleness probe string-compares this value.
    valid = re.fullmatch(r"\d{4}-\d{2}-\d{2}", base) is not None
    try:
        dt.date.fromisoformat(base)
    except ValueError:
        valid = False
    if sep and not (rev.isdigit() and int(rev) >= 1):
        valid = False
    if not valid:
        return engine, [f"  reqmap_engine/__init__.py: MAP_ENGINE_VERSION "
                        f"{engine!r} is not a valid YYYY-MM-DD date with an "
                        f"optional .N (N>=1) same-day revision"]
    return engine, []


def _action_alias_checks(canonical: str) -> tuple:
    """(action_major, action_refs, errors): every documented `check@vN` names
    one major, and that major is the plugin's (ADR-0029)."""
    errors: list[str] = []
    action_major, action_refs = None, []
    for rel in ACTION_REF_FILES:
        path = REPO_ROOT / rel
        try:
            found = ACTION_REF_RE.findall(path.read_text(encoding="utf-8"))
        except OSError as e:
            errors.append(f"  {rel}: cannot read ({e})")
            continue
        if not found:
            errors.append(f"  {rel}: no `requirement-manager/check@vN` "
                          f"reference found")
            continue
        action_refs.extend((rel, major) for major in found)
    if action_refs:
        action_major = action_refs[0][1]
        for rel, major in action_refs:
            if major != action_major:
                errors.append(f"  {rel}: action alias {major!r} != "
                              f"{action_major!r} in {action_refs[0][0]}")
        # ADR-0029: the alias is the plugin's major. A rule only documented is
        # a rule that drifts — this is what makes `v4.0.0` shipping as `@v3` a
        # failed build rather than something a reader has to notice.
        plugin_major = "v" + canonical.split(".")[0]
        if action_major != plugin_major:
            errors.append(f"  action alias {action_major!r} != plugin major "
                          f"{plugin_major!r} (ADR-0029: the alias tracks the "
                          f"plugin's major)")
    return action_major, action_refs, errors


def main(argv=None) -> int:
    """Assert that every manifest agrees on the version (or rewrite them under
    `--fix`), and return an exit code."""
    ap = argparse.ArgumentParser(
        description="Assert (or --fix) version coherence across the manifests.")
    ap.add_argument("--fix", action="store_true",
                    help="rewrite every other manifest to match plugin.json's "
                        "version, then verify")
    a = ap.parse_args(argv)

    plugin = _load_json(PLUGIN_JSON)
    canonical = plugin.get("version")
    if not canonical:
        print(f"ERROR  no `version` in {PLUGIN_JSON.relative_to(REPO_ROOT)}")
        return 2

    if a.fix:
        rc = _fix(canonical)
        if rc:
            return rc

    # Every semver occurrence in marketplace.json must equal the canonical
    # source.
    occurrences, errors = _marketplace_checks(canonical)
    py_ver = _pyproject_version()
    occurrences.append(("pyproject.version", py_ver))
    if py_ver != canonical:
        errors.append(f"  pyproject.toml [project].version = {py_ver!r} "
                      f"(expected {canonical!r})")
    apm_ver = _apm_version()
    occurrences.append(("apm.version", apm_ver))
    if apm_ver != canonical:
        errors.append(f"  plugin-full/apm.yml version = {apm_ver!r} "
                      f"(expected {canonical!r})")
    dir_ver = _load_json(DIRECTORY_PLUGIN_JSON).get("version")
    occurrences.append(("directory-edition.version", dir_ver))
    if dir_ver != canonical:
        errors.append(f"  plugin/.claude-plugin/plugin.json version = "
                      f"{dir_ver!r} (expected {canonical!r})")

    # Engine version is a separate axis — only validate it is a real ISO date.
    try:
        text = REQMAP_PY.read_text(encoding="utf-8")
    except OSError as e:
        print(f"ERROR  cannot read {REQMAP_PY.relative_to(REPO_ROOT)}: {e}")
        return 2
    engine, engine_errors = _engine_checks(text)
    errors += engine_errors

    # Action alias — tracks the plugin's major (ADR-0029). Every documented
    # `uses:` reference must name one major, and that major must be the
    # plugin's.
    action_major, action_refs, alias_errors = _action_alias_checks(canonical)
    errors += alias_errors

    if errors:
        print("FAIL  version drift detected:")
        print("\n".join(errors))
        print(f"\ncanonical semver (plugin.json) = {canonical!r}")
        return 1

    print(f"OK  semver aligned at {canonical!r} across "
          f"{1 + len(occurrences)} location(s); engine MAP_ENGINE_VERSION = "
          f"{engine!r}; action alias {action_major!r} across "
          f"{len(action_refs)} reference(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
