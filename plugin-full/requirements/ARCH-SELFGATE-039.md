---
id: ARCH-SELFGATE-039
status: confirmed
level: architecture
layer: feature
owner: Alex
milestone: v2.17
depends_on: [ARCH-CHECK-006]
satisfies: [SYS-SHIP-108]
---

# This repo's own gate wiring

## Description
> `reqmap.py` ships a gate other repos vendor and run — but until now, none of the files
> that actually WIRE the gate into this repo (CI, the GitHub Action, the git hooks, the
> cache-sync script) carried a single tag pointing back at the capability they invoke.
> "Tag your own pipeline" (v2.9 TODO.md) closes that gap.

Every bullet below is binding.
- The CI workflow runs the one verdict after the version checks on every push or pull request, then re-points the published Action's major alias on each push to `main`. [[REQ-SELFGATE-916]]
- The dev git hooks run the same checks in the same order before a commit is created, and refuse a direct push to `main`. [[REQ-SELFGATE-1070]]
- The published Action runs a consumer's vendored engine through the same `gate` this repo runs on itself. [[REQ-SELFGATE-1071]]
- The cache-sync script refreshes the engine in the full edition's local plugin cache and in every consumer repo that already vendors one, and never replaces a newer engine with an older one. [[REQ-SELFGATE-1072]]
- The directory edition in `plugin/` holds only files the plugin directory accepts from an organization that is not Verified. [[REQ-SELFGATE-1130]]
- The Action's `check@vN` alias is named identically in every file that documents it and equals the full edition's major; `scripts/check_versions.py` refuses a tree where either is untrue.
- `scripts/check_versions.py --fix` keeps each rewritten file's own line endings.
- The repo's own documentation is checked against the code it describes, because a drift detector whose own front page has drifted is an argument against itself. [[REQ-SELFGATE-990]]
- A live instruction that tells a reader to type a CLI name the engine no longer has is found at merge time, read from the engine's own surface rather than from a list kept beside it. [[REQ-SELFGATE-1011]]

## Cases
CASE-1 — one verdict at every entry point
  Given  `ci.yml`'s `gate-and-tests` job, the dev `.githooks/pre-commit` and the published
         `check/action.yml`
  When   each one's gate invocation is read
  Then   all three run `reqmap.py gate`, the one verdict, with no second copy of its logic

CASE-2 — a documented alias that disagrees is refused
  Given  `check/action.yml`, `README.md` and `CLAUDE.md` do not all name the same `check@vN`
  When   `scripts/check_versions.py` runs in the `gate-and-tests` job
  Then   it exits 1 and names the file that disagrees, before the alias can be published

CASE-3 — the alias tracks the full edition's major
  Given  every documented `check@vN` agrees, but names a major other than the one in
         `plugin-full/.claude-plugin/plugin.json`
  When   `scripts/check_versions.py` runs in the `gate-and-tests` job
  Then   it exits 1 and says the alias must track the plugin's major, so `v4.0.0` cannot
         ship advertised as `@v3`

CASE-4 — a version fix keeps line endings
  Given  version files with LF, or CRLF, line endings and a stale version
  When   `scripts/check_versions.py --fix` rewrites them
  Then   each holds the new version with the line endings it had

## Context
**Notes**
- This requirement does not re-describe `gate`'s own behavior — that contract lives in
  [[ARCH-CHECK-006]]. It says where this repo runs it, and each place is its own child.

**Example**
- A contributor enables `git config core.hooksPath .githooks`, edits a requirement with a typo,
  and `git commit` fails locally with the same error CI would have caught later.

**Current implementation**
- The wiring: `.github/workflows/ci.yml` ([[REQ-SELFGATE-916]]), `.githooks/`
  ([[REQ-SELFGATE-1070]]), `check/action.yml` ([[REQ-SELFGATE-1071]]), `sync_reqmap.sh`
  ([[REQ-SELFGATE-1072]]); `scripts/test_pipeline_wiring.py` reads each one.
- The directory edition's file rules: `scripts/check_directory_edition.py`
  ([[REQ-SELFGATE-1130]]), run in `gate-and-tests`.
- The alias axis is asserted by `scripts/check_versions.py` (`ACTION_REF_FILES`), covered by
  `scripts/test_check_versions.py`.


--------------------


---
id: REQ-SELFGATE-916
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-SELFGATE-039]
---

# The CI workflow runs the one verdict and moves the Action's alias

## Description
> `reqmap.py` ships a gate other repos vendor and run, but until "tag your own pipeline"
> (v2.9 TODO.md), the workflow that runs it here carried no tag back to that fact. Without
> it, a change to `ci.yml` could silently stop enforcing the gate, or stop moving the
> alias consumers pin, and nothing in the requirement graph would show it.

Every bullet below is binding.
- `.github/workflows/ci.yml` triggers on every push to `main` and on every pull request.
- Its `gate-and-tests` job runs `reqmap.py gate --full --code ..` from `plugin-full/`, the one
  verdict that since `v4.0.0` carries the lint and the map-freshness check itself.
- The same job runs `check_versions.py`, `check_engine_bump.py` and
  `check_retired_verbs.py` before that verdict, in that order.
- Its `release` job force-moves the action's major-alias tag — the `@vN` named by the
  `uses:` reference in `check/action.yml` — onto the commit the current `plugin.json` version
  is tagged at, on every push to `main`.
- Its `published-action` job runs this repository's gate through `./check`, the Action at
  this commit, and the `release` job needs it, so a red smoke test never becomes a tag.
- The release step runs with `pipefail`, so an engine over its line budget cuts no release.
- The alias step leaves the alias alone when it points at a commit tagged with a higher
  version, and `release` runs one at a time without cancelling a run in progress.

## Cases
CASE-1 — the CI job runs the one verdict on both triggers
  Given  `.github/workflows/ci.yml`
  When   its triggers and its `gate-and-tests` job are read
  Then   the workflow triggers on both push and pull_request, and the job runs
         `reqmap.py gate --full --code ..` from `plugin-full/`

CASE-2 — the version and engine checks run before the verdict
  Given  `ci.yml`'s `gate-and-tests` job
  When   its steps are read top to bottom
  Then   `check_versions.py`, `check_engine_bump.py --base HEAD~1` and
         `check_retired_verbs.py` run in that order, all before the gate

CASE-3 — the release job moves the action's major-alias tag on every push to main
  Given  a push to `main`, whether or not `plugin-full/.claude-plugin/plugin.json`'s version
         changed
  When   `ci.yml`'s `release` job's alias step runs
  Then   the `@vN` tag named in `check/action.yml`'s `uses:` reference is force-moved onto the
         commit tagged with that file's current version

CASE-4 — a red published-action smoke test holds the release
  Given  `ci.yml`'s `published-action` job, which runs the gate through `./check`
  When   the `release` job's `needs:` list is read
  Then   it names `published-action`, so `release` does not run while that job is red

CASE-5 — an over-budget engine cuts no release
  Given  an untagged version and `check_engine_budget.py` exiting non-zero
  When   the release step runs, its output piped to the job summary
  Then   the step fails and no release is created

CASE-6 — an older run never moves the alias back
  Given  the alias on a commit tagged with a higher version than this run's
  When   the alias step runs
  Then   it exits 0 and the alias stays where it was


---
id: REQ-SELFGATE-1070
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-SELFGATE-039]
---

# The dev git hooks run CI's checks before a commit and guard `main`

## Description
> CI is the verdict, but it answers after a push. The dev hooks give the same answer
> before a commit exists, and refuse the one push the branch model forbids. A hook that
> drifted from CI's order would pass a commit CI then rejects.

Every bullet below is binding.
- `.githooks/pre-commit` runs `check_versions.py`, `check_engine_bump.py --staged`,
  `check_retired_verbs.py` and `reqmap.py gate --full` over the repo root, in the order
  `ci.yml`'s `gate-and-tests` job runs them.
- The first check that fails stops the hook with exit 1, so the commit is not created.
- The hook uses `python3` only when it runs, else `python`.
- `.githooks/pre-push` refuses a push whose target is `main` or `master`, and lets every
  other push through.

## Cases
CASE-1 — the pre-commit hook runs CI's checks in CI's order
  Given  `.githooks/pre-commit` and `ci.yml`'s `gate-and-tests` job
  When   both are read top to bottom
  Then   the hook runs `check_versions.py`, `check_engine_bump.py --staged`,
         `check_retired_verbs.py` and `reqmap.py gate --full` in the same relative order
         as the job

CASE-2 — a failing check refuses the commit
  Given  `.githooks/pre-commit`
  When   any one of its checks exits non-zero
  Then   the hook exits 1 at that check, before the commit is created

CASE-3 — the pre-push hook blocks a direct push to main
  Given  `.githooks/pre-push` enabled and a local push whose target branch is `main`
  When   `git push` runs
  Then   the hook exits 1 before the push reaches the remote; a push to any other branch
         exits 0

CASE-4 — a `python3` that does not run is not used
  Given  a `python3` on `PATH` that exits non-zero
  When   `.githooks/pre-commit` runs
  Then   its checks run with `python`


---
id: REQ-SELFGATE-1071
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-SELFGATE-039]
---

# The published Action runs the consumer's engine through the same gate

## Description
> A consumer adopts the gate by adding one `uses:` line. What that line runs has to be the
> verdict this repo runs on itself, not a second, lighter check, and the two halves a
> consumer may not be ready for have to stay switchable without forking the Action.

Every bullet below is binding.
- `check/action.yml` is a composite action whose gate step runs the consumer's vendored
  `reqmap.py` (`scripts/reqmap.py` by default) as `gate`, the command `ci.yml` runs here.
- Its `lint` and `freshness` inputs default to `'true'`; any other value passes
  `--no-lint` or `--no-map-check` to that gate.
- Its `code` input defaults to empty; a non-empty value is passed to that gate as
  `--code`, so tagged code outside `working-directory` is scanned.
- Its header carries the `uses: alxmax/requirement-manager/check@vN` reference the release
  job derives the alias tag from.

## Cases
CASE-1 — the composite action runs the same verdict
  Given  `check/action.yml`
  When   its `runs.steps` are read
  Then   it is a composite action whose gate step runs the vendored `reqmap.py gate`

CASE-2 — the lint and freshness inputs switch their halves off
  Given  the `lint` and `freshness` inputs of `check/action.yml`
  When   the inputs and the gate step are read
  Then   both default to `'true'`, and a value other than `true` adds `--no-lint` or
         `--no-map-check` to the gate's flags

CASE-3 — the file names the alias the release job moves
  Given  `check/action.yml`
  When   it is searched the way the `release` job's alias step searches it
  Then   it yields one `requirement-manager/check@vN` reference

CASE-4 — the code input widens the scan
  Given  the `code` input of `check/action.yml`
  When   the input and the gate step are read
  Then   it defaults to empty, and a non-empty value is passed to the gate as `--code`


---
id: REQ-SELFGATE-1072
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-SELFGATE-039]
---

# The cache-sync script refreshes an engine, never seeds one

## Description
> A change to the engine reaches this machine's installed full edition and the consumer repos it
> works on only when someone copies it there. `sync_reqmap.sh` is that copy. It must
> carry the whole engine, the CLI and its package, and it must never plant an engine in a
> repo that did not ask for one.

Every bullet below is binding.
- `sync_reqmap.sh` copies `plugin-full/scripts/reqmap.py` and the `reqmap_engine/` package, less
  `__pycache__`, into the full edition's plugin cache, with the viewer template when it exists.
- That cache directory is `requirement-manager-full/<version>`, the version read from
  `plugin-full/.claude-plugin/plugin.json`.
- For each consumer repo passed as an argument it refreshes an engine already vendored
  there, wherever it is located, and skips a repo that has none rather than seeding one.
- `sync_reqmap.sh` refreshes a consumer's viewer template only where that repo already has
  one.
- A cache or consumer whose engine is newer than this checkout's (`MAP_ENGINE_VERSION`: the
  date, then the `.N` suffix as a number) is skipped with a warning and left untouched;
  `--force` copies anyway.
- After the copy it runs `sync` without `--accept-drift`, and only in a consumer whose gate,
  read with its previous engine, reports no RM018; otherwise it names the drifted ids and leaves
  the sync to that repo.
- `sync_reqmap.sh` uses `python3` only when it runs, else `python`, and reads a repo argument with a
  trailing slash as the same repo.

## Cases
CASE-1 — the full edition's plugin cache gets the whole engine
  Given  `sync_reqmap.sh`
  When   its cache step is read
  Then   the cache directory is `requirement-manager-full` at the version in
         `plugin-full/.claude-plugin/plugin.json`, and `reqmap.py`, the
         `reqmap_engine/` package without `__pycache__` and the viewer template are copied
         into it

CASE-2 — a consumer with no engine is skipped, not seeded
  Given  a consumer-repo argument where no vendored `reqmap.py` is found
  When   the consumer loop reaches it
  Then   the script warns and moves to the next repo before anything is copied

CASE-3 — a viewer template is refreshed only where one exists
  Given  a consumer repo whose vendored engine has no `_map_viewer.html` beside it
  When   the script refreshes that repo
  Then   no viewer template is copied into it

CASE-4 — an engine vendored off the documented path is found and refreshed in place
  Given  a consumer repo whose `reqmap.py` is not at `scripts/reqmap.py`
  When   the consumer loop locates it
  Then   the known layouts are tried first and a bounded search after them, and
         `reqmap.py` and the `reqmap_engine/` package without `__pycache__` are copied
         into the directory where it was found

CASE-5 — a newer engine is skipped, not downgraded
  Given  a plugin cache or a consumer repo whose engine is newer than this checkout's
  When   the script reaches it without `--force`
  Then   it warns, names both versions and copies nothing into it

CASE-6 — unreviewed drift is never accepted for a consumer
  Given  a consumer whose confirmed contract was edited since its lock
  When   the script refreshes its engine
  Then   the drift is read before the copy, `sync` is not run there, and the warning
         names the drifted id; no `sync --accept-drift` appears in the script

CASE-7 — a `python3` that does not run is not used
  Given  a `python3` on `PATH` that exits non-zero and a consumer repo with an engine
  When   the script refreshes it
  Then   the consumer's gate and `sync` run with `python`, and the run finishes


---
id: REQ-SELFGATE-990
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v6.3
satisfies: [ARCH-SELFGATE-039]
---

# The repo's own documentation is checked, not trusted

## Description
> This tool exists because a claim about code decays the moment the code moves. Its own front
> page asserted an engine line count that was wrong by 843 lines, and an ADR index that named
> a decision count fixed eight records earlier; one ADR sat on disk for nine days in no index
> at all. Nothing noticed, because nothing read them. A drift detector whose own documents
> drift is an argument against itself.

Every bullet below is binding.
- The engine line count stated in `README.md` is asserted against the file, and a stale number
  fails the suite.
- Every ADR file on disk has a row in the ADR index, and one that does not fails the suite.
- The ADR index states no decision count, because a hand-maintained total is one more claim to
  keep true; the index itself is the count.
- The engine module count and the marked corpus counts `CLAUDE.md` states are asserted
  against the package and the corpus, and a mismatch fails the suite naming both numbers.
- The engine shape `CLAUDE.md` states — the most lines in a file and columns in a line of
  `reqmap.py` and `reqmap_engine/` — is read from that sentence and asserted, and a file or a
  line past it fails the suite naming it.
- The copy commands under "Plain CLI" in `docs/integrations.md` leave an engine that runs.
- These checks are skipped, not failed, when the suite runs from a seeded copy that has no
  repo root to read.

## Cases
CASE-1 — a stale line count fails
  Given  a README whose stated engine line count differs from the file
  When   the suite runs in the source repo
  Then   it fails and names both numbers

CASE-2 — an unindexed ADR fails
  Given  an ADR file with no row in the index
  When   the suite runs in the source repo
  Then   it fails and names the file

CASE-3 — the index carries no count to maintain
  Given  the ADR index
  When   its prose above the table is read
  Then   it states no number of decisions

CASE-4 — a stale count in CLAUDE.md fails
  Given  `CLAUDE.md` stating a module count or a marked corpus count the repo no longer has
  When   the suite runs in the source repo
  Then   it fails and names both numbers

CASE-5 — a seeded copy skips the checks
  Given  the suite running where no repo root with `docs/adr/` and `README.md` is found
  When   these checks run
  Then   each one is skipped, and none fails or errors

CASE-6 — the engine shape CLAUDE.md states holds
  Given  `CLAUDE.md` stating no file over N lines and no line over M columns
  When   the suite runs in the source repo
  Then   every file of `reqmap.py` and `reqmap_engine/` is within both, or the suite fails
         naming each file or `file:line` past them

CASE-7 — the documented plain-CLI copy runs
  Given  an empty repo and the copy commands under "Plain CLI" in `docs/integrations.md`
  When   they are run and then `python scripts/reqmap.py --help`
  Then   both exit 0

--------------------


---
id: REQ-SELFGATE-1011
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v7.14
satisfies: [ARCH-SELFGATE-039]
---

# A live instruction never names a CLI name the engine dropped

## Description
> Folding one verb into another has happened four times here, and three of those left an
> instruction telling a reader to type a command that no longer resolves: `map --check` in
> three places of a consumer's CLAUDE.md, a script telling the reader to run the `findings`
> verb after it was folded into `sync`, and a SKILL contract that documented `scan` (gone)
> while omitting five verbs that existed.
> None failed at merge. None failed in CI. Each failed later, at the moment a human followed
> a written line. The guard moves that failure to merge time, and it reads the engine rather
> than a second list, because a list of what is live is one more claim to keep true.

Every bullet below is binding.
- The live surface is read from the engine itself: the verbs from the `COMMANDS` registry,
  the flags from the `add_argument` calls the parser is built from, across every file that
  holds them.
- A flag the parser still accepts but that moved to another verb is named in one table beside
  the guard, verb by verb, and reported when a line passes it to its old verb. The parser is
  flat, so it accepts `gate --search` for as long as `ask --search` exists.
- A retired name is reported only where a line instructs a reader to type it — an invocation
  inside backticks, inside a quoted string, or after `python`/`$PY` — so prose that merely
  mentions the name is not a finding. A retired verb is also reported right after a bare
  `reqmap` or `reqmap.py`, because only a verb already retired can match there; a flag is not,
  because any `--word` in prose after "reqmap" would.
- A line that states the name is gone is skipped whole, in English and in Romanian, because a
  migration note is the reason a reader stops calling the old name and reporting it would
  retract the retraction.
- A flag belongs to the call it follows and to nothing after a backtick, a quote, `&&`, `||`
  or `;`, so a second command on the same line never hands its flags to `reqmap`.
- When the engine's flags cannot be read the flag half is skipped rather than reported, so a
  guard that cannot read the engine fails open instead of accusing every flag at once.
- Positional arguments are extra consumer roots, scanned against THIS repo's live surface; a
  root that does not exist ends the run with exit 2 rather than a pass.
- A finding ends the run with exit 1 and names the file, the line number, whether it was a
  verb, a flag or a moved flag, and the line itself.
- The top-level Markdown pages of `app/` and `docs/` are scanned; `docs/adr/` is history
  and is not.

## Cases
CASE-1 — the live surface comes from the engine, both halves
  Given  the engine's `COMMANDS` registry and the `add_argument` calls of its parser
  When   the guard reads its live surface
  Then   it holds every registered verb and every long flag the parser accepts, including
         flags the registry itself omits

CASE-2 — an instruction to type a retired name is reported
  Given  a line instructing a reader to run a retired verb, to pass a flag the parser does
         not accept, or to pass a moved flag to its old verb, in any of the delimited or bare
         invocation forms
  When   the guard scans it
  Then   it reports the name with its file, line number, kind and the line itself, and the
         run exits 1; the top-level pages of `app/` and `docs/` are among the files read,
         the records under `docs/adr/` are not

CASE-3 — a live name, an unrelated word and a prose mention are not findings
  Given  a line naming a verb the engine still has, another naming a word that was never
         a verb, and a third mentioning an unknown flag after `reqmap.py gate` with no
         backtick, quote or `python` before the call
  When   the guard scans them
  Then   none is reported

CASE-4 — a removal note retracts the instruction it describes
  Given  a line saying the name was folded, renamed or removed, written in English or in
         Romanian
  When   the guard scans it
  Then   the whole line is skipped and nothing is reported

CASE-5 — a neighbour command keeps its own flags
  Given  a line carrying a `reqmap` call followed by a second command with its own flags,
         separated by a backtick, a quote or a shell operator
  When   the guard attributes flags
  Then   only the flags before that separator are read against the engine

CASE-6 — a guard that cannot read fails open, a missing root does not
  Given  an engine whose flags cannot be read, and separately an extra root that is not a
         directory
  When   the guard runs
  Then   the first reports no flag at all, and the second exits 2 rather than reporting a pass

CASE-7 — an extra root is read against this repo's engine
  Given  a consumer root whose instructions name a retired verb and a flag this engine's
         parser does not accept, beside a vendored `scripts/reqmap.py` that still has both
  When   the guard runs with that root as a positional argument
  Then   both are reported under the consumer's path, and the vendored copy is not read

--------------------


---
id: REQ-SELFGATE-1130
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-SELFGATE-039]
---

# The directory edition holds only files the plugin directory accepts

## Description
> The plugin directory accepts scripts, hooks and local MCP servers only from Verified
> organizations, and its submission reads `plugin/`. One engine file copied there by habit
> gets every later version refused. CI must say so first, naming the file.

Every bullet below is binding.
- `scripts/check_directory_edition.py` fails when a file under `plugin/` is not Markdown,
  text, JSON, YAML, or a PNG, JPEG, GIF, WebP or ICO image.
- `scripts/check_directory_edition.py` fails on any file under `plugin/` that starts with `#!`,
  is not UTF-8, or holds a NUL byte.
- `scripts/check_directory_edition.py` fails on a `.mcp.json`, `hooks.json`, `.lsp.json` or
  `monitors.json`, and on a `hooks/` folder.
- `scripts/check_directory_edition.py` fails on a file in `.claude-plugin/` other than
  `plugin.json` or an image.
- `scripts/check_directory_edition.py` fails on a package manager configuration file such as
  `package.json` or `pnpm-workspace.yaml`.
- `scripts/check_directory_edition.py` fails on a file inside `output-styles/`,
  `.claude/skills/`, a nested `.claude-plugin/`, or JSON or YAML inside `egress/`.
- `scripts/check_directory_edition.py` fails on an image whose bytes do not match its extension.
- `scripts/check_directory_edition.py` fails on a text file over 100 KB, and on a path
  character outside letters, digits, `.`, `_`, `-`, `/` and space.
- Each failure names the file and the rule it breaks.
- The `gate-and-tests` CI job runs `scripts/check_directory_edition.py`.

## Cases
CASE-1 — a script dropped into the edition fails
  Given  a `plugin/` tree holding `scripts/reqmap.py`
  When   `scripts/check_directory_edition.py` runs
  Then   it exits 1 and names `scripts/reqmap.py` as a disallowed file type

CASE-2 — a file that starts with `#!`, holds a NUL or is not UTF-8 fails whatever its name
  Given  a `plugin/` tree holding `hooks/pre-commit.md` whose first line is `#!/bin/sh`, and
         separately an `a.md` holding a NUL byte and a `b.txt` that is not UTF-8
  When   `scripts/check_directory_edition.py` runs
  Then   it exits 1 and names each file with the rule it breaks

CASE-3 — runnable configuration fails
  Given  a `plugin/` tree holding `.mcp.json`, `hooks.json`, `.lsp.json` and `monitors.json`
  When   `scripts/check_directory_edition.py` runs
  Then   it exits 1 and names each of them as runnable configuration

CASE-4 — only the manifest and images live in `.claude-plugin/`
  Given  a `plugin/` tree whose `.claude-plugin/` holds `plugin.json`, `icon.png` and `notes.md`
  When   `scripts/check_directory_edition.py` runs
  Then   it exits 1 and names `notes.md` only

CASE-5 — the committed edition passes, and CI checks it
  Given  this repository's `plugin/`
  When   `scripts/check_directory_edition.py` runs
  Then   it exits 0, and `ci.yml`'s `gate-and-tests` job has a step that runs it

CASE-6 — package manager files and misplaced folders fail
  Given  a `plugin/` tree holding `package.json` and `output-styles/terse.md`
  When   `scripts/check_directory_edition.py` runs
  Then   it exits 1 and names both files

CASE-7 — a disguised image, an unsafe path or an oversized text file fails
  Given  a `plugin/` tree holding an `icon.png` with JPEG bytes, a `notes:draft.md`
         and a `references/big.md` just over 100 KB
  When   `scripts/check_directory_edition.py` runs
  Then   it exits 1 and names each of those files

## Context
- The rules restate the directory's refusal `LOCAL_CODE_FILE_TYPE`; `LOCAL_CODE_MCP_SERVER`
  is the `.mcp.json` case. Both apply only to an organization that is not Verified.
- The full edition lives in `plugin-full/` and is listed as `requirement-manager-full`.
