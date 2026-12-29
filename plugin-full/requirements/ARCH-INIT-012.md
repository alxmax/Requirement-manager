---
id: ARCH-INIT-012
status: confirmed
level: architecture
layer: feature
owner: Alex
milestone: v1.10
depends_on: [ARCH-EXTRACT-008, ARCH-CHECK-006, ARCH-MAP-007]
satisfies: [SYS-SHIP-108]
---

# First-use bootstrap

## Description
> Setting up requirement tracking on a fresh project means doing five fiddly steps in the right order.
> This is the single "get started" command that does all of them for you: it makes the folder, reads
> your existing code and drafts requirements from it, records a baseline, builds the navigable map, and
> tells you the one next thing to do. Without it, a newcomer has to learn and chain those steps by hand,
> and most give up before the project is in a usable state.

Every bullet below is binding.
- `init` creates the requirements folder and a starter `.reqmapignore` when either is missing, never overwriting one that already exists. [[REQ-INIT-860]]
- `init` drafts requirements from untagged code, writes the lock, then builds the map, in that order, and ends with a short summary pointing at the one next command. [[REQ-INIT-861]]
- `init` has one form, and adds no plan, release, MCP or site file. [[REQ-INIT-861]]
- `init` prints the instructions an assistant that does not load the skill needs, and writes no instructions file. [[REQ-INIT-1132]]

## Cases
CASE-1
  Given  a repo with no `requirements/`
  When   `init` runs
  Then   it creates the directory and a `.reqmapignore` containing `scripts/reqmap.py`

CASE-2
  Given  a self-hosting repo (an existing requirement whose id is tagged inside `scripts/reqmap.py`)
  When   `init` runs
  Then   the written `.reqmapignore` does **not** ignore `scripts/reqmap.py`, so the engine
         stays scanned and its members are not orphaned

CASE-3
  Given  a repo that already has a `.reqmapignore`
  When   `init` runs
  Then   that file is left unchanged

CASE-4
  Given  a completed `init`
  When   the requirements directory is inspected
  Then   `requirements/_map.html`, `requirements/_map.md` and the drift lock exist

CASE-5
  Given  existing untagged code
  When   `init` runs
  Then   it drafts at least one requirement, reports the tracked count, and its summary
         points at `reqmap.py gate --risk`

CASE-6
  Given  a repo with no extractable code
  When   `init` runs
  Then   it prints the distinct "no requirements were extracted" message (not a tracked-count summary)

CASE-7
  Given  a repo with no `.reqmapignore` and a tagged file copied into `.worktrees/` and
         into `.claude/worktrees/` (what an isolated subagent leaves behind)
  When   `init` runs and the repo is then scanned
  Then   the seeded `.reqmapignore` lists both globs and neither copy is scanned as a member

## Context
**Terms**
- .reqmapignore  the list of files the scan skips.
- the lock       requirements/_reqlock.json — the saved fingerprint of every contract.
- the map        requirements/_map.* — the generated diagrams and graph.
- self-hosting   a repo where reqmap.py describes ITSELF: the engine file carries
- tags pointing at requirements that already live in this same repo.

**Notes**
- The starter `.reqmapignore` assumes the engine sits at `scripts/reqmap.py` — the documented
  place to vendor it. The self-hosting exception looks at that same path.
- Self-hosting can only be detected if requirements already exist when `.reqmapignore` is first
  written. Bootstrapping a self-hosting repo from an empty `requirements/` folder cannot be
  detected — there is nothing for the tags to match yet — so the engine line does get written.
  Re-running later does not rewrite the file, so that repo has to delete the line by hand.
  Known and accepted.
- On a repo with no extractable code `init` still succeeds: the lock and map are empty but valid.
- `init` performs no analysis of its own. It only calls capabilities that already exist
  (draft, gate, map) in a fixed order.

**Example**
<!-- Plain-language story; the Contract + Acceptance above are the precise version. -->
- Ana inherits a codebase with no requirements at all. She runs `reqmap.py init` once: it creates the `requirements/` folder, seeds a `.reqmapignore`, drafts requirements from her untagged code, builds the drift lock and the map, then prints a short summary that ends with "now run `reqmap.py gate --risk`". In one command her repo went from untracked to gate-passing and navigable, and she knows exactly where to go next.

**Current implementation**
- `cmd_init` in `reqmap.py` — creates `requirements/`, conditionally seeds `.reqmapignore` via `_reqmapignore_seed` (which applies the self-hosting exception), then calls `cmd_extract` → `cmd_check(update_lock=True)` → `cmd_map`, and prints the guided summary.


--------------------


---
id: REQ-INIT-860
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-INIT-012]
---

# Scaffolding the requirements folder and a starter .reqmapignore

## Description
> A fresh repo has neither a `requirements/` folder nor a `.reqmapignore`, and both are needed
> before any other command can run cleanly. `init` writes them once and never again: a second
> run must not clobber a `.reqmapignore` a human has since edited by hand. The starter file also
> excludes the vendored engine and isolated-agent-worktree copies, or the gate would immediately
> flag their tags as dangling.

Every bullet below is binding.
- `init` creates the requirements folder if it is missing.
- `init` writes a starter `.reqmapignore` only if the repo has none. It never overwrites one
  that is already there.
- The starter file lists the vendored engine: `scripts/reqmap.py` and
  `scripts/reqmap_engine/**`. Without those lines, the engine's own tags look like they point
  at requirements that do not exist.
- The starter file also lists `.worktrees/**` and `.claude/worktrees/**` — the two places an
  isolated agent worktree is created. Each holds a full second copy of the repo, so without
  those lines every member is counted twice and the copies' tags read as dangling refs:
  errors that are not in the code, in files a clean CI checkout never has.
- One exception: if the engine describes itself in this repo, `init` leaves both engine lines
  out and writes a comment saying why. There the engine is ordinary tracked code, so the scan keeps
  reading it.
- "Describes itself" means `scripts/reqmap.py` carries tags whose ids match requirements
  already in the repo.
- `init` adds the generated map, `_map.html`, `_map.json` and `_map.md` under the
  requirements folder, to `.gitignore` once, creating the file if needed. It appends and
  never rewrites a line already there, and it leaves out a map file git already tracks
  ([[REQ-MAPUNTRACKED-1175]]).
- A `.gitignore` that is not UTF-8 never stops `init`: its bytes are kept and the line is
  appended, except to a UTF-16 file, which is left as it is and named in one printed line.
- The starter file lists `ROADMAP.md`, `CHANGELOG.md` and
  `.github/workflows/reqmap-release.yml`, so a later `init` drafts no requirement for them.

## Cases
CASE-1 — init creates a missing requirements directory
  Given  a repo with no `requirements/` folder
  When   `cmd_init` runs
  Then   `requirements/` exists afterward

CASE-2 — an existing .reqmapignore is left byte-for-byte
  Given  a repo with `.reqmapignore` already containing `my-custom-glob/**`
  When   `cmd_init` runs
  Then   `.reqmapignore`'s content is unchanged

CASE-3 — the seeded ignore lists the engine, the plan and the CHANGELOG
  Given  a repo with no `.reqmapignore` and no self-hosting requirements, holding a `ROADMAP.md`,
         a `CHANGELOG.md`, a release workflow and one source file
  When   `cmd_init` runs
  Then   the written `.reqmapignore` contains the line `scripts/reqmap.py`, the source file is the
         only one that gets a draft, and `ROADMAP.md` is unchanged

CASE-4 — the seeded ignore prunes both worktree-copy locations
  Given  a fresh repo with no `.reqmapignore`, after `cmd_init` runs
  When   a tagged file is then copied into `.worktrees/wt1/` and `.claude/worktrees/wt1/`
  Then   `scan_members` counts neither copy — only the original file — as a member

CASE-5 — a self-hosting repo's seeded ignore does not ignore the engine
  Given  `requirements/CORE-X-001.md` exists and `scripts/reqmap.py` carries `# implements: CORE-X-001`
  When   `cmd_init` runs
  Then   the written `.reqmapignore` has no live (uncommented) `scripts/reqmap.py` glob, and `scan_members` still counts the engine as a member of `CORE-X-001`

CASE-6 — a tag pointing at no local requirement is not self-hosting
  Given  `requirements/CORE-Y-002.md` exists and `scripts/reqmap.py` carries `# implements: CORE-GHOST-999` (an id with no matching file)
  When   `cmd_init` runs
  Then   the self-hosting exception does not fire: the written `.reqmapignore` still ignores `scripts/reqmap.py`

CASE-7 — the generated map is gitignored once
  Given  a repo whose `.gitignore` holds `node_modules/`, separately one holding a Latin-1 byte,
         and one in UTF-16
  When   `cmd_init` runs twice on the first and once on the others
  Then   the first still starts with `node_modules/` and lists each map file once; the
         Latin-1 file keeps its bytes and gains the line; the UTF-16 file is unchanged and one
         printed line names it


--------------------


---
id: REQ-INIT-861
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-INIT-012]
---

# Running draft, lock, and map in a fixed order

## Description
> `init` chains capabilities that already exist — `draft`, the gate's lock write, `map` — in the
> one order that leaves a repo gate-passing and navigable in a single command. It ends with one
> named next step rather than a menu, because a newcomer facing five options after already
> running one command is exactly the friction `init` exists to remove.

Every bullet below is binding.
- `init` drafts requirements from untagged code, writes the lock, then builds the map, in that
  order. When it finishes, the repo passes the gate and has a map.
- `init` ends with a short summary naming one next command: `reqmap.py gate --risk`. Not a list of
  every option.
- If nothing was drafted, `init` says so in plain words and points at writing the first
  requirement by hand. It never prints a count summary that hides an empty result.
- Running `init` twice is safe. The second run refreshes the lock and the map, then prints the
  summary again.
- A second run never deletes a requirement someone wrote, and never edits an existing
  `.reqmapignore`.
- `init` has one form. Besides drafts and tags it writes only `requirements/`, `.reqmapignore` and
  the map's lines in `.gitignore`: no plan, release, MCP or site file.
- `--minimal` and `--no-site` are accepted and change nothing, so an older script still runs.
- `--plan`, `--wipe`, `--dry-run` and `--apply` are refused with exit 2, and nothing is written.

## Cases
CASE-1 — the lock and map cover the requirements init just drafted
  Given  an untagged `app.py` in a repo with no `requirements/`
  When   `cmd_init` runs
  Then   `_reqlock.json` carries a hash for the newly drafted `DRAFT-*` requirement, proving draft ran before the lock was written

CASE-2 — the summary names next, not the full command list
  Given  a repo with extractable code
  When   `cmd_init` runs
  Then   its output contains "reqmap.py gate --risk" but names none of "confirm", "dupes", "search" or "coverage"

CASE-3 — an extraction-free repo gets a distinct empty-result message
  Given  a repo containing only `README.txt` (no extractable code)
  When   `cmd_init` runs
  Then   its output says "no requirements were extracted" and points at writing `requirements/AREA-NAME-NNN.md`, never "0 requirement(s) tracked"

CASE-4 — a second init run exits clean and reprints the summary
  Given  a repo already initialized by one `cmd_init` run
  When   `cmd_init` runs again
  Then   it exits 0 and its output again contains "reqmap.py gate --risk"

CASE-5 — a hand-authored requirement and .reqmapignore survive a re-run
  Given  a hand-written `requirements/CORE-FOO-001.md` and an existing `.reqmapignore`
  When   `cmd_init` runs
  Then   `CORE-FOO-001.md` and `.reqmapignore` are unchanged

CASE-6 — no optional file is written
  Given  a repository with one source file, a `docs/` folder and a `.github/` folder
  When   `init` runs
  Then   the only new entries at its root are `requirements/`, `.reqmapignore` and `.gitignore`,
         nothing is added to `docs/` or `.github/`, and there is no `_planning.json`

CASE-7 — a kept flag changes nothing, a removed one is refused
  Given  copies of one repository
  When   `init` runs bare, with `--minimal`, with `--no-site`, and with both; and separately with
         `--plan`, `--wipe`, `--wipe --apply`, `--dry-run` or `--apply`
  Then   each of the first four exits 0 and their results are byte-identical; each of the others
         exits 2, names the flag on stderr, and leaves every file byte-identical


--------------------


---
id: REQ-INIT-1132
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-INIT-012]
---

# An assistant without the skill still learns the gate

## Description
> Copilot's chat in an IDE or on github.com reads `.github/copilot-instructions.md`, and its
> agents read `AGENTS.md`; neither loads this skill, and a cloud agent runs no git hook. The
> few rules that keep a repository in step have to reach that file, and it belongs to the
> repository. See [ADR-0084](../../docs/adr/0084-init-prints-what-an-assistant-reads.md).

Every bullet below is binding.
- After a run that tracks at least one requirement, `init` prints a block of four rules under
  one line that names `.github/copilot-instructions.md` and `AGENTS.md`.
- The rules say to run `gate` before finishing, to read a requirement with
  `gate --show` before changing its code, to tag code and tests, and that a person confirms.
- Each command names the engine path the repository runs, relative to its root, or a bare
  `reqmap.py` when the engine is outside it.
- No rule reads as a membership tag, so the block can be pasted into a scanned file.
- `init` writes neither file.

## Cases
CASE-1 — printed, not written
  Given  a repository with one source file and no instructions file
  When   `init` runs and its block is pasted into `.github/copilot-instructions.md`
  Then   the output carries the four rules, `init` wrote neither file, and the next gate exits 0

CASE-2 — no line is a tag
  Given  the four rules
  When   the tag pattern reads each one
  Then   it finds nothing

CASE-3 — the engine path is the repository's own
  Given  an engine inside the repository under `scripts/`, then one outside it
  When   the block is printed
  Then   the first names `python scripts/reqmap.py gate`, the second
         `python reqmap.py gate`

--------------------


---
id: REQ-INIT-1161
status: deprecated
level: code
layer: feature
owner: Alex
satisfies: [ARCH-INIT-012]
---

# A wipe can be previewed, and a failed one stops

## Description
> Removed in v10.0.0, with the wipe itself: see [ADR-0124](../../docs/adr/0124-init-has-one-form.md).
>
> `init --wipe` deletes every requirement a team wrote and strips every membership tag. Before
> this, nobody could see what it would remove without running it, and a file it could not
> delete was skipped in silence, after which `init` drafted a new corpus over what was left.
> See [ADR-0101](../../docs/adr/0101-a-wipe-is-previewed-before-it-runs.md).

Every bullet below is binding.
- `init --wipe --dry-run` lists every requirement file the wipe would delete and every source
  file it would strip tags from, then a count, and writes nothing: no requirement or source
  file, no `.reqmapignore`, no plan files, no lock and no map.
- `--dry-run` or `--apply` without `--wipe`, and `--dry-run` with `--apply`, are refused with
  exit 2, and nothing is written.
- `init --wipe --apply` performs the wipe. A bare `init --wipe` prints the same list as
  `--dry-run`, writes nothing, names `--apply` on stderr and exits 1.
- A wipe names every path it could not read, delete or rewrite, with the error, and its count
  line says how many failed.
- The wipe cuts every tag the scanner reads: one on an inner line of a multi-line comment,
  and several tags sharing one comment. A tag inside a string the scanner masks, or in a
  fenced block, is kept, and so is a mention in the middle of a comment that opens on the line.
- When any path failed, `init --wipe --apply` exits 1 before drafting, so no draft is written over a
  half-wiped corpus. A dry run that could not read a path also exits 1.

## Cases
CASE-1 — a dry run writes nothing
  Given  a repository with a requirement file and a source file tagged to it
  When   `init --wipe --dry-run` runs
  Then   it exits 0, names both files, prints `would delete 1 requirement file(s)`, and every
         file under the repository is byte-identical afterwards

CASE-2 — the preview and apply flags need a wipe, and only one of them
  Given  any repository
  When   `init --dry-run` runs without `--wipe`, or `init --wipe --dry-run --apply` runs
  Then   it exits 2 and every file is byte-identical afterwards

CASE-3 — a failed delete stops the wipe
  Given  a requirement file the wipe cannot delete
  When   `init --wipe --apply` runs
  Then   it names that file with the error, its count line says `1 failed`, it exits 1, the
         file is still there and no draft requirement was written

CASE-4 — --apply deletes
  Given  a requirement file
  When   `init --wipe --apply` runs through the command line
  Then   it exits 0, the file is gone, and stderr does not name `--apply`

CASE-5 — a bare wipe only previews
  Given  a requirement file
  When   `init --wipe` runs through the command line
  Then   it exits 1, stdout names the file, stderr names `--apply`, and every file under the
         repository is byte-identical afterwards

CASE-6 — no tag is left for the gate to report
  Given  tags on inner lines of JS, C and HTML multi-line comments, and two tags in one comment
  When   `init --wipe --apply` runs
  Then   each tag is gone, the comment delimiters and the code are kept, and a comment that
         held only tags is removed
