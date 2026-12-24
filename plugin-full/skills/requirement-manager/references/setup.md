# Setup details: `.reqmapignore`, re-seeding, plugin authors

Set `REQMAP_PLUGIN_ROOT` to the installed plugin directory as described in the entry point.

Part of the `requirement-manager` skill; [SKILL.md](../SKILL.md) links here.

**Create `.reqmapignore` immediately after the copy** — `reqmap.py` carries its own
`implements:` self-tags. Without this file the gate fails with dangling-ref errors
on the first run:

```
scripts/reqmap.py
scripts/reqmap_engine/**
.worktrees/**
.claude/worktrees/**
```

The two `worktrees` globs matter the first time you run an isolated subagent: each
worktree is a **full second copy of the repo**, so without them the gate counts every
member twice and reports the copies' tags as dangling refs — errors that do not exist
in your code, in files a clean CI checkout never has. (`.claude/worktrees/` is what
Claude Code creates today; `.worktrees/` is the older parallel-session location.)

Add any other vendored or generated paths that should not be scanned (one fnmatch
glob per line, `#` comments ok). The engine itself is always the first entry.

**Local files you never commit.** A tagged file git does not track (a local notes
folder, a scratch script) is still scanned, so the local map records a member a CI
checkout never has and the hook reports `map is stale`. The gate names it in the same
run (`RM022 … not tracked by git`). Exclude the folder once in `.reqmapignore`
(e.g. `notes/local/**`) rather than stashing it before each commit. An untagged
untracked file changes nothing.

**What to commit.** Commit the lock files and, where it exists, `_findings.md`. The map
(`_map.json`, `_map.md`, `_map.html`) is rebuilt by every `sync` and need not be in git:
`init` adds it to `.gitignore`. After a clone, run `sync` once to have it.

**A repository that already commits its map.** The gate keeps comparing it with a fresh
build. To take it out, run `sync` with engine 2026-12-24 or newer, commit the locks, then:

```bash
git rm --cached requirements/_map.json requirements/_map.md   # and _map.html, if tracked
```

and add the three to `.gitignore`. Do it in that order: from that engine on the lock names
the engine that wrote it, which `sync` used to read from the committed map. First check
whether a script or a test of the repository reads `_map.json`; it has to run `sync` first.

**A merge conflict on generated files.** Two branches that both ran `sync` conflict on
the locks, `_findings.md` and a committed map. Do not merge the hunks by hand:
take either side, run `sync`, commit the result, and `gate` confirms it.

```bash
git checkout --theirs requirements/_memberlock.json requirements/_reqlock.json   # either side
python scripts/reqmap.py sync && git add requirements/
```

From then on every command below runs against the repo's own `scripts/reqmap.py`.
Commit the script, the package and `.reqmapignore` so the gate works in CI without
the plugin present. When the plugin ships a newer engine, re-seed. First compare
`MAP_ENGINE_VERSION` in `${REQMAP_PLUGIN_ROOT}/scripts/reqmap_engine/__init__.py` and in
`scripts/reqmap_engine/__init__.py` (a copy seeded before v7 keeps it in `scripts/reqmap.py`):
the date first, then the `.N` suffix as a number, no suffix counting as 0. Copy the engine only
when the plugin's is newer. When they are equal, refresh only the viewer and run `sync`. When the
plugin's is older, copy nothing and update the plugin first: copying would downgrade the engine.
The copy itself:

```bash
cp "${REQMAP_PLUGIN_ROOT}/scripts/reqmap.py" scripts/reqmap.py
rm -rf scripts/reqmap_engine && cp -r "${REQMAP_PLUGIN_ROOT}/scripts/reqmap_engine" scripts/reqmap_engine
cp "${REQMAP_PLUGIN_ROOT}/scripts/_map_viewer.html" scripts/_map_viewer.html   # if you use the viewer
```

**Plugin authors** — use `sync_reqmap.sh` (in the plugin source repo) to propagate
engine changes to the cache and any registered consumer repos in one command:

```bash
./sync_reqmap.sh /path/to/consumer-repo1 /path/to/consumer-repo2
```
