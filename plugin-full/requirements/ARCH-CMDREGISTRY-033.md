---
id: ARCH-CMDREGISTRY-033
status: confirmed
level: architecture
layer: feature
owner: Alex
milestone: v2.7
depends_on: [ARCH-PARSE-001]
satisfies: [SYS-SHIP-108]
---

# CLI command registry + generated integration artifacts

## Description
> `tool_definition.json` and the `SKILL.universal.md` command table were
> hand-maintained mirrors of the CLI and silently drifted whenever a command
> was added or renamed. A single declarative `COMMANDS` registry — with
> generation and a gate drift-guard — makes those mirrors impossible to diverge
> undetected.

Every bullet below is binding.
- A `COMMANDS` dict is the single source of truth for the CLI's commands: argparse's choices, the generated `tool_definition.json`, and the `SKILL.universal.md` command table all derive from it, and the gate fails when a generated artifact goes stale. [[REQ-CMDREGISTRY-834]]
- The registry is also emitted as data on the map, so a surface can document the CLI without running it. [[REQ-CMDREGISTRY-963]]
- `gate` owns the verdict and the reports on it, and `ask` owns every other read-only question; `gate`'s old spellings of those questions run the same call with one migration line on stderr until v8.0.0. [[REQ-CMDREGISTRY-1031]]
- The registry holds six verbs: `new` and `new --from-todo` are removed, and the template they stamped stays as the documented shape. [[REQ-NEWGONE-1034]]
- The CLI's help is rendered from the registry: `--help` lists the six verbs, `<verb> --help` that verb's everyday flags and `--help --all` every one, and a call with no verb points to where to start and what to run next, and still fails. [[REQ-CMDREGISTRY-1085]]
- A refused call says what was wrong in at most three lines, and a `gate` that found nothing to check never prints `PASS`. [[REQ-CMDREGISTRY-1169]]
- The verdict line of `gate` counts the confirmed requirements and the drafts, whose text is not enforced. [[REQ-CMDREGISTRY-1174]]

## Cases
CASE-1
  Given  the `COMMANDS` registry and the live argparse parser
  When   `_cli_choices()` is called
  Then   its return value equals `list(COMMANDS)` (insertion order) — no literal choices exist

CASE-2
  Given  a committed `tool_definition.json` whose content differs from a fresh generation
  When   `gate` runs
  Then   the gate exits non-zero (stale artifact is a hard error)

CASE-3
  Given  `gen-integration` is run
  When   `tool_definition.json` and the `SKILL.universal.md` command table are written
  Then   their content is byte-for-byte reproducible on a second run with the same `COMMANDS`

CASE-4
  Given  any existing CLI command (e.g. `init`, `gate`, `sync`)
  When   it is invoked via the standard CLI entry point
  Then   it executes without error — no regression from the registry migration

CASE-5
  Given  the generated artifacts are inspected for imports
  When   the generator code runs
  Then   only stdlib modules are imported; no third-party dependency is present

## Context
**Notes**
- `gen-integration` is the only command that writes generated artifacts; running it is required after any `COMMANDS` change before committing.
- The gate check (`_check_integration_fresh`) re-generates in a temp dir and compares byte-for-byte; it is deterministic because `_generate_schema` sorts JSON object keys and `_generate_command_table` iterates `COMMANDS` in insertion order (which is also the order exposed by `_cli_choices()` and `--help`).

**Current implementation**
- `COMMANDS` dict and `_cli_choices()` in `reqmap.py` (registry + choices derivation).
- `_generate_schema()` and `_generate_command_table()` / `_write_region()` in `reqmap.py` (artifact generators).
- `cmd_gen_integration()` and the `gen-integration` verb in `reqmap.py` (runner).
- `_check_integration_fresh()` wired into `gate` in `reqmap.py` (drift guard).


--------------------


---
id: REQ-CMDREGISTRY-834
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-CMDREGISTRY-033]
---

# One COMMANDS dict drives argparse, schema and docs

## Description
> `tool_definition.json` and the `SKILL.universal.md` command table used to be hand-maintained
> mirrors of the CLI that silently drifted whenever a command was added or renamed. Deriving
> argparse's choices, the generated function-calling schema, and the docs table from one
> `COMMANDS` dict — plus a gate check that fails on staleness — makes that kind of drift
> impossible to miss.

Every bullet below is binding.
- A `COMMANDS` dict is the single source of truth for the CLI command set; no other location may enumerate commands authoritatively.
- Argparse choices are derived from `COMMANDS` at runtime; no hard-coded choices literal is permitted.
- `tool_definition.json` (the function-calling schema) is generated from `COMMANDS` by the `gen-integration` command.
- The `SKILL.universal.md` command table is generated from `COMMANDS` by `gen-integration` and written into the `<!--##REQMAP:COMMANDS##-->` region; prose outside that region is never touched.
- Both skill entry points link to one shared authoring and gate workflow; their setup adapters and generated command regions remain local.
- The `SKILL.md` command list is generated the same way, into the same region marker, as a grouped bullet list. It is the contract an assistant reads on a fresh repo, so a verb that exists is documented there and one that does not, is not.
- Internal commands (e.g. `gen-integration`) are excluded from AI-facing generated artifacts.
- A command marked `tool: False` — `mcp`, a server rather than a function to call — is left out
  of the function-calling schema and still documented in both SKILL command regions.
- The gate fails (exit non-zero) when a committed generated artifact is stale relative to a fresh generation.
- All generators and the gate check are stdlib-only; no third-party imports are permitted.

## Cases
CASE-1 — argparse choices trace back to COMMANDS with no hardcoded list
  Given  the live argparse parser built from `COMMANDS`
  When   `_cli_choices()` is called
  Then   its return value equals `list(COMMANDS)` in insertion order

CASE-2 — gen-integration derives tool_definition.json from COMMANDS
  Given  a `COMMANDS` entry with a summary, a positional arg and a flag
  When   `gen-integration` runs
  Then   `tool_definition.json` carries a matching function-calling schema entry for that command

CASE-3 — gen-integration rewrites only the marked command-table region
  Given  `SKILL.universal.md` with hand-written prose outside `<!--##REQMAP:COMMANDS##-->`
  When   `gen-integration` runs
  Then   the region's table refreshes, the surrounding prose is byte-identical, and the
         written body carries the file's own line endings, so a rerun leaves no diff

CASE-4 — gen-integration omits internal commands from AI-facing output
  Given  `COMMANDS` including the internal `gen-integration` entry itself
  When   `gen-integration` runs
  Then   `tool_definition.json` lists no `gen-integration` function

CASE-5 — gate fails on a stale generated artifact
  Given  a committed `tool_definition.json` that differs from a fresh generation
  When   `gate` runs
  Then   it exits non-zero, naming the stale artifact

CASE-6 — the generator and gate-check code import no third-party module
  Given  the source of `_generate_schema`, `_generate_command_table` and `_check_integration_fresh`
  When   their imports are inspected
  Then   every import resolves to the Python standard library

CASE-7 — skill adapters share policy and document the registry
  Given  the committed `SKILL.md`
  When   its command region is compared with a fresh rendering from `COMMANDS`
  Then   they match, every non-internal verb appears exactly once, and no other verb appears

---
id: REQ-CMDREGISTRY-963
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v4.2
satisfies: [ARCH-CMDREGISTRY-033]
---

# The command registry as data on the map

## Description
> A command reference kept by hand goes stale the first time a verb is renamed — which is exactly
> what `v4.0.0` did to eleven of them. Emitting the registry onto `_map.json` means the reference
> a reader sees was generated from the same table the parser was built from, so a command that
> exists is documented and one that was removed disappears on the next `sync`.

Every bullet below is binding.
- The map payload carries a `commands` list generated from the command registry, one entry per
  user-facing command, with its name, its positional argument, its summary and its flags.
- Each entry names the moment of work it belongs to — authoring, building or reading — from a
  grouping declared once beside the registry rather than restated per surface.
- A command marked internal is absent from the list, exactly as it is absent from the generated
  schema and the command table.
- A map produced before this field existed carries no `commands` key, and every reader treats its
  absence as "no reference available" rather than as an error.

## Cases
CASE-1 — every user-facing command appears
  Given  the command registry
  When   the manifest is generated
  Then   it holds one entry per non-internal command, and none for an internal one

CASE-2 — an entry carries what a reader needs
  Given  a command that takes an argument and two flags
  When   its manifest entry is read
  Then   the entry carries its name, argument, summary and both flags with their help text

CASE-3 — each command is placed in a group
  Given  the manifest
  When   its entries are inspected
  Then   every entry names one of the declared groups

---
id: REQ-CMDREGISTRY-1031
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v7.22.0
satisfies: [ARCH-CMDREGISTRY-033]
---

# `ask` holds the questions, `gate` the verdict

## Description
> `gate` was two things under one name: the commit verdict every hook runs, and every question
> the engine can answer, sixteen flags in all. A reader choosing a flag had to know which of
> them run the verdict and which never do. ADR-0044 moves the questions to their own verb.

Every bullet below is binding.
- The command registry gives `gate` exactly fourteen flags: `--audit`, `--risk`, `--show`,
  `--history`, `--all`, `--untagged`, `--strict`, `--json`, `--since`, `--results`,
  `--results-commit`, `--no-lint`, `--no-map-check` and `--full`.
- `ask` owns `--search`, `--dupes`, `--design`, `--review`, `--top`, `--threshold` and
  `--json`. `ask --review` with no id plans the whole corpus.
- Since v9.0.0 a flag ADR-0109 removes is an unknown flag: the call exits 2 and runs nothing.
- Since v8.0.0, `gate` given one of `ask`'s flags exits 2 with one stderr line naming `ask`, and
  runs nothing.
- Every verb given a flag the registry gives another verb exits 2 with one stderr line naming the
  verb that owns it, and runs nothing. `ask` given no mode at all exits 2 as well.
- No MCP tool invokes `gate` with a flag `ask` owns.

## Cases
CASE-1 — the registry splits the flags
  Given  the command registry
  When   the flags of `gate` and `ask` are read
  Then   `gate` has fourteen, none of them a moved flag, and `ask` has every moved flag

CASE-2 — the old spelling is refused
  Given  a corpus and each moved spelling
  When   it runs as `gate …`
  Then   it exits 2, stderr names `ask`, and no verdict is printed

CASE-3 — `ask` refuses what it does not own
  Given  a corpus
  When   `ask` runs with no mode, or with `--strict`, `--risk`, `--since` or `--show`
  Then   it exits 2 and no verdict is printed

CASE-4 — the MCP tools ask `ask`
  Given  the MCP tool table
  When   each tool's verb and flags are read
  Then   no tool pairs `gate` with a flag `ask` owns

CASE-5 — every verb refuses a flag it does not own
  Given  a corpus
  When   `gate --wipe`, `sync --wipe`, `gate --plan`, `init --strict`, `clarify --risk` or
         `sync --search` runs
  Then   each exits 2, stderr names the verb that owns the flag, and nothing is written

CASE-6 — a flag v9.0.0 removed is refused
  Given  a corpus
  When   `ask --i18n`, `ask --mutation X`, `sync --strict`, `sync --retire X`, `sync --attach X`,
         `sync --audit-plan`, `gate --badge` or `init --watch HEAD` runs
  Then   each exits 2 and every file is byte-identical afterwards

--------------------


---
id: REQ-NEWGONE-1034
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-CMDREGISTRY-033]
---

# `new` is gone; six verbs remain, and the template stays

## Description
> `new` stamped a blank requirement out of the built-in template and `new --from-todo`
> pre-filled one from a `TODO.md` item. Neither was used: this corpus keeps its
> requirements as module files a command cannot write into, and the verb still cost a
> registry entry, a parser branch, an MCP writing tool and about twenty tests. ADR-0045
> deprecated it in v7.22.1 and removes it here. What replaces it is not a command — a
> requirement is a file someone writes, by hand or by asking an assistant.

Every bullet below is binding.
- The command registry holds six verbs — `init`, `gate`, `ask`, `sync`, `clarify`, `mcp` —
  and `new` is not among them. The author group is `init` and `clarify`.
- The verb `new`, with or without `--from-todo`, is refused with exit 2 and writes no
  requirement file. The usage line names the six verbs that remain.
- No MCP tool scaffolds a requirement: `reqmap_new` is gone, and no tool invokes `new`.
- The built-in template stays and keeps the shape it taught: the `Context` section, the
  plain present voice, and a body its own linter does not flag.
- `new` is a retired name, so an instruction that still tells a reader to run it fails
  `check_retired_verbs.py`.

## Cases
CASE-1 — the registry holds six verbs
  Given  the command registry and the command groups
  When   their verbs are read
  Then   they are `init`, `gate`, `ask`, `sync`, `clarify`, `mcp`, and the author group is
         `init` and `clarify`

CASE-2 — the verb is refused and writes nothing
  Given  a repo with a `requirements/` directory and a `TODO.md`
  When   the CLI is called with `new AREA-GONE-001`, and with `new --from-todo … --id …`
  Then   both exit 2 and neither writes a requirement file

CASE-3 — no MCP tool scaffolds
  Given  the MCP tool table
  When   its names and verbs are read
  Then   none is `reqmap_new` and none invokes `new`

CASE-4 — the template outlives the verb
  Given  the built-in requirement template
  When   it is linted the way a requirement is
  Then   it carries the `Context` section, uses no modal in a clause, and its body raises
         none of `anonymous-subject`, `statement-too-long`, `statement-size`

## Context
**Notes**
- The removal is recorded twice on purpose: this requirement says what the CLI is now,
  and ARCH-NEW-004 / ARCH-PROMOTE-TODO-001 stay in the corpus as `deprecated`, so a
  reader who meets an old `# implements:` tag or an old ADR still finds what they named.
- `_warn_number_collision` and the id regex went with the verb — nothing called them once
  `cmd_new` and `cmd_promote_todo` were gone. `_parse_todos`, `_set_frontmatter_status`
  and `_write_frontmatter_status` stay: `gate`, `retire`, `mapcmd` and `mapdata` read them
  (ADR-0045 decision 3).

--------------------


---
id: REQ-CMDREGISTRY-1085
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-CMDREGISTRY-033]
distinct_from: [REQ-SELFGATE-1011]
---

# Help is rendered from the registry, one verb at a time

## Description
> The parser is flat, so `--help` printed 113 lines: every flag of every verb, eight of
> them still described as flags of verbs removed in v4.0.0, and `gate --help` printed the
> same wall. A bare call printed that wall and an argparse error. The registry already
> held each verb's summary and flags, so the help is drawn from it, and a person who typed
> nothing is pointed at where to start instead.

Every bullet below is binding.
- `reqmap.py --help` prints the six verbs grouped as the registry groups them, one headline
  each, marks `ask` and `mcp` as for assistants, names `init --minimal`, `gate`,
  `gate --risk` and `sync` as where to start, and exits 0.
- `reqmap.py <verb> --help` prints that verb's summary, the flags `EVERYDAY` names for it,
  a line counting the rest and naming `--help --all`, and the workspace flags
  `--root --reqs --code --cache`; it exits 0. A verb with no everyday flag prints no empty
  `Flags:` block.
- `reqmap.py <verb> --help --all` prints every flag the registry gives that verb and no flag
  another verb owns; it exits 0.
- A call with no verb prints the same overview and the Next block of REQ-NEXT-1163 on
  stderr, nothing on stdout, writes no file and exits 2, so a script that forgot its verb
  still fails. Without a `requirements/` directory it scans nothing, and when the scan
  fails it prints the overview alone.
- No help text is written twice: the parser's flags carry none, and every flag's help is
  read from the registry.

## Cases
CASE-1 — the overview lists the verbs and where to start
  Given  the command registry
  When   `reqmap.py --help` runs
  Then   it exits 0 and prints the six verbs, `(for assistants)` beside `ask` and `mcp`,
         and `gate --risk`

CASE-2 — a verb's help lists its everyday flags, and --all every flag of its own
  Given  each of the six verbs
  When   `reqmap.py <verb> --help` and `reqmap.py <verb> --help --all` run
  Then   both exit 0 and print the workspace flags; the first lists exactly the flags
         `EVERYDAY` names for the verb and counts the rest; the second lists every flag the
         registry gives that verb and no flag only another verb owns

CASE-3 — a bare call points to where to start and still fails
  Given  an empty directory
  When   `reqmap.py` runs with no arguments
  Then   it exits 2, stderr names the six verbs, `gate --risk` and `init --minimal`, stdout is
         empty and no file is written

CASE-4 — help is written once
  Given  the parser and the registry
  When   their help texts are read
  Then   no parser action carries help text, and no registry help opens with the name of
         a verb the CLI refuses

## Context
**Notes**
- `distinct_from: REQ-SELFGATE-1011` - `REQ-SELFGATE-1011` refuses an instruction that names a retired verb; this renders the help for the live ones.


--------------------


---
id: REQ-CMDREGISTRY-1162
status: deprecated
level: code
layer: feature
owner: Alex
satisfies: [ARCH-CMDREGISTRY-033]
---

# A flag v9.0.0 removes says so on 8.x

## Description
> The v9.0.0 batch removes or changes several spellings in one commit. A consumer whose script
> uses one learns it from the release notes only if they read them; a line on stderr reaches the
> person running it, for the whole window before the batch, without changing what the script
> gets on stdout or as its exit code.

Every bullet below is binding.
- `sync --strict` keeps its behaviour and exit code through v8.x and prints one stderr line that
  names v9.0.0 and `gate --strict`.
- `sync` without `--strict`, and `gate --strict`, print no such line.

## Cases
CASE-1 — sync --strict names v9.0.0 and keeps its exit code
  Given  a repository with one draft requirement
  When   `sync --strict` runs after a plain `sync`
  Then   both exit with the same code, and stderr carries one line naming v9.0.0 and `gate --strict`

CASE-2 — a plain sync says nothing of v9.0.0
  Given  the same repository
  When   `sync` runs
  Then   stderr does not mention v9.0.0

CASE-3 — the replacement is not itself deprecated
  Given  the same repository, synced
  When   `gate --strict` runs
  Then   stderr does not mention v9.0.0

--------------------


---
id: REQ-CMDREGISTRY-1169
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-CMDREGISTRY-033]
---

# A refused call and an empty check say what happened

## Description
> A mistyped verb printed about twenty lines of flags with the error last. A gate run in the
> wrong directory printed PASS over nothing. The bug register's thirteen flags sat among
> `sync`'s own, though none of them syncs.

Every bullet below is binding.
- A call the parser refuses prints at most three lines on stderr and exits 2: the verbs, what
  was wrong, and the nearest verb or flag, or the help to read when none is near.
- A text `gate` that finds no requirement and no error prints `nothing checked` with the path
  it read, never `PASS`, and exits 0.
- A text `gate` that finds tags but no requirement exits 1. Its last line names the path it read
  and the command for a corpus up to two directories below, when there is one. It prints no
  readability or map verdict, since it read no requirement.
- With no requirement loaded, `gate` prints at most three findings of a rule and counts the rest.
- `sync --help --all`, `ask --help --all` and the generated command table list the bug
  register's flags apart from the verb's own, under `bug register (does NOT sync)`.

## Cases
CASE-1 — a mistyped verb and a mistyped flag
  Given  any directory
  When   the CLI gets the verb `snyc`, and then `gate` with "show" misspelled as "shwo"
  Then   each exits 2 with at most three stderr lines, naming `sync` and `--show`

CASE-2 — nothing to check
  Given  a directory with no requirement
  When   `gate` and `gate --full` run
  Then   each exits 0, prints `nothing checked` and does not print `PASS`

CASE-3 — the bug register stands apart
  Given  the command registry
  When   the full help of `sync` and `ask` and the command table are rendered
  Then   each lists the bug flags after the heading and every other flag before it

CASE-4 — the corpus is in another directory
  Given  ten files, each tagged with its own requirement, and the ten under `pkg/requirements/`
  When   `gate` runs from the root, and then the command its last line names
  Then   the first exits 1, prints three dangling tags and counts seven more. The second passes

CASE-5 — no verdict on what was not read
  Given  a tag at the root whose requirement is under `pkg/requirements/`
  When   `gate` runs from the root
  Then   it exits 1 and prints neither `All clean` nor a line about the map

CASE-6 — the requirements are in another folder
  Given  a tag at the root whose requirement is under `pkg/requirements/`
  When   `sync` runs from the root, and then the command it names
  Then   the first exits 1 and creates no file, and the second exits 0

---
id: REQ-CMDREGISTRY-1174
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-CMDREGISTRY-033]
---

# The verdict line says how much it holds the code to

## Description
> A repository whose every requirement was an empty draft got the same PASS as a finished one.

Every bullet below is binding.
- The last line of a text `gate` with at least one requirement gives the number of `confirmed`
  requirements and the number of `draft` ones, and says that a draft's text is not enforced.
- The counts change neither the verdict nor the exit code.

## Cases
CASE-1 — a corpus of drafts
  Given  a repository with 2 draft requirements and no other
  When   `gate` runs
  Then   it exits 0 and its last line holds `PASS` and `0 confirmed, 2 draft`

CASE-2 — a failing gate counts too
  Given  a repository with 1 confirmed requirement that no code implements
  When   `gate` runs
  Then   it exits 1 and its last line holds `FAIL` and `1 confirmed, 0 draft`
