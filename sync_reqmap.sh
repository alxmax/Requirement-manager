#!/usr/bin/env bash
# implements: REQ-SELFGATE-1072
# sync_reqmap.sh — propagate plugin-full/scripts/reqmap.py to the plugin cache
# and any registered consumer repos.
#
# Usage:
#   ./sync_reqmap.sh                   # sync cache only
#   ./sync_reqmap.sh /path/to/repo     # sync cache + one consumer repo
#   ./sync_reqmap.sh repo1 repo2 ...   # sync cache + multiple consumer repos
#   ./sync_reqmap.sh --force repo      # copy even onto a newer engine
#
# A target whose engine is already NEWER than this checkout's is skipped with a WARN:
# a run from a stale branch would otherwise downgrade the cache or a consumer that
# took a later release. --force copies anyway.
#
# The vendored engine is LOCATED, not assumed: `scripts/reqmap.py` is the documented
# path, but a repo may keep it elsewhere (e.g. `requirements/reqmap.py`). A hard-coded
# path made such a repo skip with "not found — run init first", which reads like a
# never-seeded repo rather than a wrong guess, so the sync silently did nothing.
# Only an EXISTING copy is refreshed — this never seeds a repo that has no engine.
#
# The post-copy `sync` never accepts drift: a confirmed contract whose text was
# edited and not yet reviewed is that repo's call, so the script copies the engine,
# skips the sync and names the drifted ids (see the loop below).
#
# The post-copy `sync` runs with the environment it inherits. A repo
# that needs extra scannable extensions must pass them, or the rescan drops those
# members from the lock and map:
#   REQMAP_EXTRA_CODE_EXTS=.mq4,.mqh ./sync_reqmap.sh /path/to/that/repo
set -euo pipefail

# Echo the repo-relative path of an already-vendored reqmap.py, or nothing.
# Known layouts first (cheap, deterministic), then a bounded search so an
# unusual layout is found rather than silently skipped.
find_engine() {
  local repo="$1" p hit
  for p in scripts/reqmap.py requirements/reqmap.py reqmap.py; do
    if [[ -f "$repo/$p" ]]; then printf '%s\n' "$p"; return 0; fi
  done
  hit=$(find "$repo" -maxdepth 3 -name reqmap.py \
          -not -path '*/.git/*' -not -path '*/node_modules/*' \
          -not -path '*/.worktrees/*' -not -path '*/__pycache__/*' \
          2>/dev/null | head -1)
  [[ -n "$hit" ]] && printf '%s\n' "${hit#"$repo"/}"
  # Always succeed: under `set -e` a non-zero return here would abort the whole
  # run at `REL=$(find_engine ...)`, killing the sync instead of warning and
  # moving to the next repo. "Not found" is reported by the empty stdout.
  return 0
}

# Echo the MAP_ENGINE_VERSION of the engine in directory $1, or nothing. The
# package holds it since v7; a copy seeded before that keeps it in reqmap.py.
engine_version() {
  local dir="$1" f v
  for f in "$dir/reqmap_engine/__init__.py" "$dir/reqmap.py"; do
    [[ -f "$f" ]] || continue
    v=$(grep -m1 '^MAP_ENGINE_VERSION' "$f" | sed 's/.*"\([^"]*\)".*/\1/' || true)
    if [[ -n "$v" ]]; then printf '%s\n' "$v"; return 0; fi
  done
  return 0
}

# True when version $1 is newer than this checkout's $VERSION. `sort -V` orders
# the date, then the .N suffix as a number (.10 after .9; no suffix first).
newer_than_source() {
  [[ -n "$1" && "$1" != "$VERSION" &&
     "$(printf '%s\n%s\n' "$VERSION" "$1" | sort -V | tail -1)" == "$1" ]]
}

FORCE=0
for ARG in "$@"; do [[ "$ARG" == --force ]] && FORCE=1; done

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SRC="$SCRIPT_DIR/plugin-full/scripts/reqmap.py"
# The engine is the CLI module plus the reqmap_engine/ package beside it (v7.0.0);
# the two travel together, and the version line lives in the package.
PKG_SRC="$SCRIPT_DIR/plugin-full/scripts/reqmap_engine"
# The pre-built single-file viewer ships beside the engine; propagate it too so
# `map` can emit the self-contained _map.html wherever the engine lands.
VIEWER_SRC="$SCRIPT_DIR/plugin-full/scripts/_map_viewer.html"
# Derive the cache path from the plugin's declared version (NOT a hard-coded one,
# which silently no-ops once the published version moves on). Fall back to whatever
# version dir is actually installed if that exact one is absent.
# One Claude account per folder root means the config dir is not always ~/.claude:
# CLAUDE_CONFIG_DIR names the one the running session actually loads plugins from.
# Backslashes are folded to forward slashes so a Windows-style value still tests.
CLAUDE_DIR=$(printf %s "${CLAUDE_CONFIG_DIR:-$HOME/.claude}" | tr '\134' '/')
# The cache dir is <marketplace>/<plugin>; the engine ships only in the full edition.
CACHE_BASE="$CLAUDE_DIR/plugins/cache/requirement-manager/requirement-manager-full"
PLUGIN_VERSION=$(grep -m1 '"version"' "$SCRIPT_DIR/plugin-full/.claude-plugin/plugin.json" \
  | sed 's/.*:[[:space:]]*"\([^"]*\)".*/\1/')
CACHE="$CACHE_BASE/$PLUGIN_VERSION"
if [[ ! -d "$CACHE" ]]; then
  # `|| true`: with no version dir at all `ls` exits 2, and under `pipefail` + `-e`
  # that killed the script here with no output — nothing synced, nothing said.
  CACHE="$(ls -d "$CACHE_BASE"/*/ 2>/dev/null | sort -V | tail -1 || true)"
  CACHE="${CACHE%/}"
fi

# ── 1. source must exist ────────────────────────────────────────────────────
if [[ ! -f "$SRC" ]]; then
  echo "ERROR: source not found: $SRC" >&2; exit 1
fi

VERSION=$(grep -m1 '^MAP_ENGINE_VERSION' "$PKG_SRC/__init__.py" | sed 's/.*"\([^"]*\)".*/\1/')
echo "syncing reqmap.py  version=$VERSION"

# ── 2. push to plugin cache ─────────────────────────────────────────────────
CACHE_SKIP=""
if [[ -d "$CACHE" && $FORCE == 0 ]]; then
  OLD=$(engine_version "$CACHE/scripts")
  if newer_than_source "$OLD"; then CACHE_SKIP="$OLD"; fi
fi
if [[ -n "$CACHE_SKIP" ]]; then
  echo "  WARN: plugin cache has engine $CACHE_SKIP, newer than $VERSION — skipping (--force copies)"
elif [[ -d "$CACHE" ]]; then
  cp "$SRC" "$CACHE/scripts/reqmap.py"
  rm -rf "$CACHE/scripts/reqmap_engine" && cp -r "$PKG_SRC" "$CACHE/scripts/reqmap_engine"
  rm -rf "$CACHE/scripts/reqmap_engine/__pycache__"
  [[ -f "$VIEWER_SRC" ]] && cp "$VIEWER_SRC" "$CACHE/scripts/_map_viewer.html" && echo "  → viewer template updated"
  echo "  → plugin cache updated"
  # No map regeneration in the cache. The step used to call `map`, which folded into
  # `sync` in v4.0.0, so every run since printed an argparse error here after the copy
  # had already succeeded. Swapping the verb does not bring it back: the cache is not a
  # checkout - half of this corpus's members live in app/ and .github/, which the
  # plugin does not ship - so its gate can never pass, and `sync` refuses to write a
  # map behind a failing gate. `map` wrote it anyway, which is the only reason the
  # step ever looked like it worked. The engine and the viewer template are what the
  # cache needs from this script; the map it carries is whatever the release shipped.
else
  echo "  WARN: plugin cache not found at ${CACHE:-$CACHE_BASE} — skipping"
fi

# ── 3. push to consumer repos (optional args) ────────────────────────────────
for REPO in "$@"; do
  [[ "$REPO" == --force ]] && continue
  # find_engine strips "$repo/", which a trailing slash would turn into "//".
  REPO="${REPO%/}"
  if [[ ! -d "$REPO" ]]; then
    echo "  WARN: repo not found: $REPO — skipping"; continue
  fi
  REL=$(find_engine "$REPO")
  if [[ -z "$REL" ]]; then
    echo "  WARN: no vendored reqmap.py under $REPO — skipping (run init first)"; continue
  fi
  ENGINE_DIR=$(dirname "$REL")
  OLD=$(engine_version "$REPO/$ENGINE_DIR")
  if [[ $FORCE == 0 ]] && newer_than_source "$OLD"; then
    echo "  WARN: $REPO has engine $OLD, newer than $VERSION — skipping (--force copies)"
    continue
  fi
  # Run it, not `command -v`: the Windows Store alias is on PATH and exits 49.
  if python3 -c "" >/dev/null 2>&1; then PY=python3; else PY=python; fi
  # Read the drift BEFORE the copy, with the engine that wrote this repo's lock: there
  # RM018 means a confirmed contract's text changed. After the copy a new engine's
  # hash change would raise RM018 on unchanged text too, which plain `sync` already
  # re-baselines on its own. This used to run `sync --accept-drift`, which turned
  # any unreviewed edit into the new confirmed contract with no reason recorded.
  # "?" = the gate could not be read; treated as drift, so nothing is accepted blind.
  DRIFTED=$( { (cd "$REPO" && "$PY" -X utf8 "$REL" gate --json 2>/dev/null) || true; } \
    | "$PY" -c 'import json, sys
try:
    found = json.load(sys.stdin)["findings"]
except Exception:
    print("?"); sys.exit(0)
print(" ".join(sorted({f["rid"] for f in found
                       if f.get("rule") == "RM018" and f.get("rid")})))')
  cp "$SRC" "$REPO/$REL"
  rm -rf "$REPO/$ENGINE_DIR/reqmap_engine" && cp -r "$PKG_SRC" "$REPO/$ENGINE_DIR/reqmap_engine"
  rm -rf "$REPO/$ENGINE_DIR/reqmap_engine/__pycache__"
  # Refresh the viewer template only where the repo already has one. Dropping a new
  # one in would make `map` start emitting _map.html in a repo that never tracked it.
  if [[ -f "$VIEWER_SRC" && -f "$REPO/$ENGINE_DIR/_map_viewer.html" ]]; then
    cp "$VIEWER_SRC" "$REPO/$ENGINE_DIR/_map_viewer.html"
  fi
  echo "  → $REPO engine copied ($REL, ${OLD:-unknown} → $VERSION)"
  if [[ -n "$DRIFTED" ]]; then
    if [[ "$DRIFTED" == "?" ]]; then WHY="its gate could not be read"
    else WHY="unreviewed drift on: $DRIFTED"; fi
    echo "  WARN: $REPO — engine copied, sync NOT run ($WHY);"
    echo "        review, then run sync there (--accept-drift \"reason\" for an edit that stands)"
    continue
  fi
  # A failing consumer sync must not abort the loop: the engine is already copied,
  # so stopping here would leave THIS repo with a new engine and an old lock and
  # skip every repo after it. Warn and move on, as the header promises.
  (cd "$REPO" && "$PY" -X utf8 "$REL" sync 2>&1 | sed 's/^/     /') \
    || echo "  WARN: sync failed in $REPO — engine copied, lock/map NOT refreshed"
done

echo "done."
