---
id: ARCH-CHECK-006
status: confirmed
level: architecture
layer: feature
owner: Alex
milestone: v1.02
depends_on: [ARCH-PARSE-001, ARCH-SCAN-002, ARCH-DRIFT-003]
satisfies: [SYS-GATE-102]
---

# The gate

## Description
> Specs rot when the code moves on and nobody updates the file that describes it.
> This is the guard that catches that: run before every commit, it fails the build when
> code and requirements no longer match. The whole tool exists so this check can run.

Every bullet below is binding.
- `gate` reports an `ERROR` and exits non-zero for a dangling tag, an invalid status/layer/form/level, a missing `depends_on` target, or an enforced requirement with no `implements:` member. [[REQ-CHECK-828]] details the behaviour.
- `gate` warns (not errors) on contract drift against the lock or a confirmed requirement with no `tested-by:` link; `--strict` promotes these to errors. [[REQ-CHECK-829]] details the behaviour.
- `gate` warns, without affecting the exit code, on a confirmed requirement missing its `## Description` or `## Cases` section. [[REQ-CHECK-1040]] details the behaviour.
- `gate` warns on a malformed `milestone:` value, and on a corrupt or git-untracked lock file; a corrupt lock is an error under `--strict`. [[REQ-CHECK-830]] details the behaviour.
- `gate` counts legacy-schema requirements in its summary and warns, without affecting the exit code, on a `depends_on` cycle; under `--since` it reads the level warnings' facts from the whole tree. [[REQ-CHECK-831]] details the behaviour.
- `gate` prints the open verify-intent finding count and a summary of requirements, members, errors and warnings; neither affects the exit code. [[REQ-CHECK-832]] details the behaviour.
- With `--update-lock` — always passed by `sync` — `gate` writes the current binding hashes to `requirements/_reqlock.json`; the bare `gate` verb is otherwise report-only. [[REQ-CHECK-833]] details the behaviour.
- `sync` writes the map whatever the gate's verdict, with the gate's errors in it, and keeps the gate's exit code. [[REQ-CHECK-1133]] details the behaviour.
- A changed requirement that `sync` cannot set back to draft keeps its baseline, so its drift stays reported until it is accepted. [[REQ-CHECK-1135]] details the behaviour.
- `gate` warns on a Description link `[[ID]]` whose target no requirement defines, without affecting the exit code. [[REQ-CHECK-1035]] details the behaviour.
- `gate` has one form: it runs every rule, prints what says a link, the drift baseline or the committed map is broken, and counts the rest as advice on its last line. [[REQ-CHECK-1036]] details the behaviour.
- The shipped pre-commit hook runs `gate` with a Python it has run, not one it only found on `PATH`, and before the gate it names on stderr the tracked files with unstaged changes, generated files under `requirements/` first, without blocking the commit or touching the index.

## Cases
CASE-1
  Given  a tag referencing a non-existent capability
  When   `gate` runs
  Then   it produces an `ERROR` and exit 1

CASE-2
  Given  a `confirmed` requirement with no `implements` member
  When   `gate` runs
  Then   it produces an `ERROR`

CASE-3
  Given  an invalid status or layer, or a `depends_on` pointing at a missing id
  When   `gate` runs
  Then   each produces an `ERROR`

CASE-4
  Given  a `confirmed` requirement whose binding hash differs from the lock
  When   `gate` runs
  Then   it produces a `WARN` (not an error) naming the member `file:line` locations

CASE-5
  Given  a present-but-corrupt lock file
  When   `gate` runs
  Then   it produces a `WARN`; `--strict` promotes it to an error

CASE-6
  Given  two requirements whose `depends_on` fields point at each other
  When   the gate runs
  Then   it warns once, naming the chain, and the exit code stays 0

CASE-7 — the shipped hook runs a working Python and names unstaged changes
  Given  a `python3` on `PATH` that exits non-zero, such as the Windows Store alias, or
         tracked files with unstaged changes
  When   the shipped pre-commit hook runs
  Then   it runs the gate with `python`; it warns on stderr that the gate read the working
         tree, naming the generated files first, and leaves the index as it was; a tree
         with no unstaged change draws no warning

## Context
**Terms**
- the binding hash  the fingerprint of a requirement's normative sections; when it
- stops matching the lock, the contract has changed.
- drift             a contract whose text has moved on since the lock was written.
- the lock          requirements/_reqlock.json — the saved fingerprint of every
- contract. `_memberlock.json` is its sidecar.
- a need            a `layer: need` requirement: a stakeholder need other
- requirements fulfil, rather than code.

**Notes**
- This requirement is the gate's severity table, not a bundle of checks. Each individual
  check the gate runs already has its own requirement ([[ARCH-TESTLINK-018]],
  [[ARCH-ACVERIFY-019]], [[ARCH-MEMBERDRIFT-027]], [[ARCH-DOCBUNDLE-026]],
  [[ARCH-ORPHANCODE-034]], [[ARCH-DRIFTIMPACT-035]]). Its cases exercise the gate end to end
  for one condition per severity; the remaining conditions are cases of the children.
- Errors stop CI (exit 1); warnings do not. Intent sync (promote `baseline → confirmed`)
  is not automatable and surfaces at human review.
- When `CLAUDE_PLUGIN_ROOT` is set and the vendored engine's version differs from the installed
  plugin's copy, `gate` prints an advisory notice (`warn_if_stale`): re-seed
  when the vendored engine is the older one, update the plugin and do not re-seed from it when
  the plugin is; the variable is unset in CI, so the notice is silent and exit-neutral there.
  The CI half of that signal cannot live here — a stale engine does not contain the check
  that reports it stale — so it ships with the published action instead ([[ARCH-STALEENGINE-043]]).
- The dev-CI version-coherence script `scripts/check_versions.py` (repo root, never seeded
  into consumer repos) enforces plugin manifest alignment as the first step in this repo's
  own CI pipeline (`check_versions.py → gate → map --check → test_reqmap.py`). It is
  outside the plugin scan root and has no requirement of its own; its invariant (semver
  consistency across `plugin.json` + `marketplace.json`) is documented in `CLAUDE.md`.

**Example**
<!-- Plain-language story; the Contract + Acceptance above are the precise version. -->
- Ana tags a function `# implements: AUTH-LOGIN-001`, but there is no such requirement
  file. She commits. The gate prints `ERROR: dangling tag` and exits non-zero, so the
  commit is blocked until she either fixes the typo or writes the requirement.
- Later she edits a confirmed requirement's contract text. Next commit, the gate warns
  `DRIFT — contract changed since lock`, reminding her to re-check the linked code.

**Current implementation**
- `cmd_check`, `warn_if_stale` in `reqmap.py`.


--------------------


---
id: REQ-CHECK-828
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-CHECK-006]
---

# Gate errors that block a commit

## Description
> An `ERROR` is the gate's hard-stop signal: it exits the process non-zero and blocks CI.
> It is reserved for problems a human must fix before the requirement corpus can be
> trusted at all — a broken tag, an invalid enum value, or a requirement claiming code
> exists when no tag proves it.

Every bullet below is binding.
- `gate` reports an `ERROR` and exits non-zero for every condition in this group.
- A dangling tag — a code tag referencing a capability no requirement defines — is
  such a condition.
- An invalid `status` or an invalid `layer` is such a condition.
- A `depends_on` pointing at a missing id is such a condition.
- An enforced requirement with no `implements:` member is such a condition.
- A requirement is enforced when its status is `implemented` or `confirmed`.
- A `layer: need` requirement is exempt from that `implements:` rule — see
  [[ARCH-TRACE-020]].

## Cases
CASE-1 — a dangling tag is a gate ERROR
  Given  `mod.py` carrying `# implements: GHOST-CAP-001` and no such requirement
  When   `gate` runs
  Then   its output contains "dangling tag" and it exits 1

CASE-2 — an invalid status or layer is a gate ERROR
  Given  a requirement with `status: bogus`, and separately one with `layer: bogus`
  When   `gate` runs on each
  Then   each output contains "invalid status" or "invalid layer" respectively, and each
         exits 1

CASE-3 — a depends_on target that does not exist is a gate ERROR
  Given  a requirement with `depends_on: [GHOST-X-999]` and no such requirement
  When   `gate` runs
  Then   its output contains "depends_on missing GHOST-X-999" and it exits 1

CASE-4 — a confirmed requirement with no implements tag is a gate ERROR
  Given  a `status: confirmed` requirement with no `# implements:` tag anywhere
  When   `gate` runs
  Then   its output contains "no implements" and it exits 1

CASE-5 — ENFORCED names exactly the two enforced statuses
  Given  the module-level `R.ENFORCED` set
  When   it is inspected
  Then   it equals `{"implemented", "confirmed"}`, and `"draft"` is absent

CASE-6 — a confirmed need with no implements tag raises no gate error
  Given  a confirmed `layer: need` requirement with no `implements:` tag, satisfied by
         another requirement
  When   `gate` runs
  Then   `_link_sync_errors` reports no missing-implements error for that need


--------------------


---
id: REQ-CHECK-829
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-CHECK-006]
distinct_from: [REQ-MEMBERDRIFT-880]
---

# Contract drift and missing-coverage warnings

## Description
> A `WARN` never blocks a commit on its own, but each one names a real gap: a confirmed
> contract that moved since its lock, or a requirement with no test coverage linked.
> `--strict` turns these into hard failures once a team is ready to enforce them.

Every bullet below is binding.
- `gate` reports drift as a `WARN` under plain `gate`: a `confirmed` requirement whose
  binding hash differs from the lock.
- The drift warning names the member `file:line` locations to re-check.
- `gate --strict` promotes drift (and the no-`tested-by:` warning below, and member
  drift) to an `ERROR`. The `depends_on`-cycle warning and the legacy-schema warning
  are the two exceptions — they stay warnings even under `--strict`.
- A `confirmed` requirement with no `tested-by:` member is a `WARN`.
- A requirement carrying a `test_exempt: <reason>` opt-out in its frontmatter is exempt
  from that test warning.
- A `layer: need` requirement is exempt from it too.

## Cases
CASE-1 — a confirmed requirement's changed contract warns DRIFT, prefixed WARN not ERROR under plain gate
  Given  a confirmed requirement locked at an old hash, whose Description text has since
         changed
  When   plain `gate` runs (no `--strict`)
  Then   its output contains "DRIFT" on a line printed with the "WARN" prefix, never
         "ERROR"

CASE-2 — the drift warning names the member's file and line
  Given  a confirmed, drifted requirement with one member tagged at `mod.py:1`
  When   `gate` runs
  Then   its output contains "re-check 1 member" and "mod.py:1"

CASE-3 — a confirmed requirement with no tested-by tag warns, not errors
  Given  a confirmed requirement with an `implements:` tag but no `tested-by:` tag
         anywhere, and no `test_exempt` field
  When   `gate` runs
  Then   its output contains "confirmed but no tested-by" and it exits 0

CASE-4 — test_exempt suppresses the no-tested-by warning
  Given  a confirmed requirement with `test_exempt: covered by manual QA` and an
         `implements:` tag but no `tested-by:` tag
  When   `gate` runs
  Then   its output contains no "tested-by" finding and it exits 0

CASE-5 — a confirmed need with no tested-by tag raises no test warning
  Given  a confirmed `layer: need` requirement with no `implements:` or `tested-by:` tag,
         satisfied by another requirement
  When   `gate` runs
  Then   its output contains no missing-tested-by warning for that need

## Context
**Notes**
- `distinct_from: REQ-MEMBERDRIFT-880` - `REQ-MEMBERDRIFT-880` is member drift, code ahead of its spec; this is contract drift, the spec ahead of its code.

--------------------


---
id: REQ-CHECK-1040
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-CHECK-006]
distinct_from: [REQ-DESCRIPTION-057]
---

# A confirmed requirement missing its Description or Cases

## Description
> A confirmed requirement is a promise that someone read its contract and its cases. One
> with no `## Description` binds nothing, and one with no `## Cases` has nothing a test can
> point at, so the gate names the missing section. It stays a warning: the fix is an edit
> to prose, and dropping the status back is always an equally valid answer.

Every bullet below is binding.
- A `confirmed` requirement missing a `## Description` section is a `WARN`, in both
  the `bus` and `feature` layers. It does not affect the exit code.
- A `confirmed` requirement missing a `## Cases` section is a `WARN`, in both
  the `bus` and `feature` layers. It does not affect the exit code.
- A legacy heading (`## Contract`, `## Acceptance`) satisfies the check for its section.

## Cases
CASE-1 — a confirmed requirement missing Description warns and exits 0
  Given  a confirmed `layer: bus` requirement whose body has no `## Description`/
         `## Contract` section
  When   `gate` runs
  Then   its output contains "missing '## Description'" and it exits 0

CASE-2 — a confirmed requirement missing Cases warns and exits 0
  Given  a confirmed `layer: bus` requirement whose body has a Description but no
         `## Cases`/`## Acceptance` section
  When   `gate` runs
  Then   its output contains "missing '## Cases'" and it exits 0

CASE-3 — a confirmed requirement with both sections draws no section warning
  Given  a confirmed requirement whose body has both sections, in the legacy
         `## WHAT — Contract` / `## HOW — Acceptance` spelling
  When   `gate` runs
  Then   its output contains neither "missing '## Description'" nor "missing '## Cases'"

## Context
**Notes**
- `distinct_from: REQ-DESCRIPTION-057` - `REQ-DESCRIPTION-057` names the sections and keeps the old spellings parsing; this is the gate rule that errors when a confirmed requirement lacks one.

--------------------


---
id: REQ-CHECK-830
status: draft
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-CHECK-006]
---

# Milestone shape and lock-file warnings

## Description
> Milestone typos and lock-file problems are roadmap or bookkeeping issues, not contract
> breaks, so they warn instead of failing the build. A corrupt or git-untracked lock is
> worth flagging anyway — silently disabling drift detection on a fresh checkout is worse
> than a loud warning.

Every bullet below is binding.
- The requirement `milestone:` field is optional. When present it matches the version
  shape `v<digits>[.<digits>…]`, for example `v1.14`.
- A malformed `milestone:` value is a `WARN`, because that field is roadmap-only
  metadata and never build-critical.
- A `deprecated` requirement is exempt from the `milestone:` shape check.
- A present-but-unreadable `_reqlock.json` is a `WARN`, promoted to an error by `--strict`. An absent initial baseline is allowed. Drift is skipped for that run
  rather than crashing.
- A lock sidecar (`_reqlock.json`, `_memberlock.json` or `_prooflock.json`) that exists on disk but is
  **not git-tracked** is a `WARN` naming the file.
- An uncommitted lock silently disables drift detection on a fresh CI checkout, which
  has no baseline to compare against.
- That git-tracking check is fail-open: `gate` stays silent when git is unavailable or
  the tree is not a work tree.
- `gate` names every sectioned-form requirement whose body lacks a `## Verify intent`
  section in one aggregated legacy-schema `WARN`. Atomic-form requirements (`form:
  atomic`) carry no such heading by design and are excluded from this check.

## Cases
CASE-1 — a well-shaped milestone value is silent
  Given  a confirmed requirement with `milestone: v1.14` (also tried: `v1.04`, `v2`)
  When   `gate` runs
  Then   its output contains no "malformed" finding

CASE-2 — a malformed milestone value warns
  Given  a confirmed requirement with `milestone: next` (also tried: `1.14`, `V1.0`,
         `v1.14-beta`)
  When   `gate` runs
  Then   its output contains "malformed"

CASE-3 — a deprecated requirement's malformed milestone is silent
  Given  a `status: deprecated` requirement with `milestone: next` (malformed shape)
  When   `gate` runs
  Then   its output contains no "malformed" finding

CASE-4 — a corrupt _reqlock.json warns normally and fails strict mode
  Given  a `_reqlock.json` containing invalid JSON ("{ not json")
  When   `gate` runs
  Then   its output contains "unreadable" and it exits 0 normally, or 1 with --strict

CASE-5 — an untracked lock file is flagged, then clears once tracked
  Given  a git work tree with `_reqlock.json` written to disk but never `git add`ed
  When   `untracked_locks(reqs_dir)` runs before and after `git add -A`
  Then   it names `_reqlock.json` before the add and returns `[]` after it, closing the gap
         where a fresh CI checkout would otherwise have no baseline for drift detection

CASE-6 — the untracked-lock check is silent outside a git work tree
  Given  a `_reqlock.json` written to a plain directory that is not yet a git repository
  When   `untracked_locks(reqs_dir)` runs
  Then   it returns `[]`, not an error

CASE-7 — a sectioned-form requirement missing Verify intent is named in the legacy-schema warning
  Given  a sectioned-form requirement whose body has no `## Verify intent` section
  When   `gate` runs
  Then   its output contains "legacy schema" naming that requirement's id, and "findings`
         is inactive"


--------------------


---
id: REQ-CHECK-831
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-CHECK-006]
---

# Corpus-health warnings: legacy schema and cycles

## Description
> These warnings are signals about corpus health rather than individual contract breaks:
> a requirement still in the legacy schema, or a `depends_on` cycle that makes build order
> ambiguous. They stay warnings even under `--strict` so upgrading the engine never flips a
> green build red. The two level warnings are [[REQ-VLEVEL-946]]'s; this requirement once
> restated them word for word.

Every bullet below is binding.
- `gate` counts those legacy-schema requirements in the summary.
- The legacy-schema warning does not affect the exit code.
- Under `--since`, whether the repo carries a `validated-against:` tag, and whether a given
  need carries one, are read from the whole tree. `--since` narrows which requirements are
  REPORTED on, never the facts a rule reads: half a tag pair inside a diff never warns about
  the half outside it.
- A `depends_on` cycle is a `WARN` naming the whole chain, once per distinct cycle.
- The cycle warning stays a warning under `--strict`, so an existing corpus keeps its
  exit code when the engine is upgraded.

## Cases
CASE-1 — the summary line reports the legacy-schema count
  Given  one requirement whose body has no `## Verify intent` section
  When   `gate` runs
  Then   its final summary line contains "1 legacy-schema"

CASE-2 — a legacy-schema requirement warns but the gate exits 0
  Given  a `status: baseline` requirement with no `## Verify intent` section
  When   `gate` runs
  Then   its output contains "legacy schema" and it exits 0

CASE-3 — a depends_on cycle warns once, naming the whole chain
  Given  two requirements whose `depends_on` fields point at each other
  When   `gate` runs
  Then   its output contains "depends_on cycle" and "A-X-001 -> A-X-002 -> A-X-001", and
         it exits 0

CASE-4 — --strict does not promote the cycle warning to an error
  Given  two requirements whose `depends_on` fields point at each other
  When   `gate --strict` runs
  Then   it still exits 0

CASE-5 — --since narrows the scope, not the facts
  Given  two confirmed needs, each with a `validated-against:` member, and a `--since` diff
         touching only the first one's member file; and separately an unvalidated need
         inside the diff
  When   `gate --since` runs
  Then   neither validated need is warned about, and the unvalidated one still is


--------------------


---
id: REQ-CHECK-832
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-CHECK-006]
---

# What the gate prints beyond pass or fail

## Description
> Besides an exit code, `gate` reports what it saw: how many verify-intent questions are
> still open, and a one-line summary of requirements, members, errors and warnings.
> Neither line changes the exit code — they are for the person reading the terminal, not
> for CI.

Every bullet below is binding.
- `gate` prints an advisory line carrying the open verify-intent finding count when that
  count is above zero.
- That advisory line does not affect the exit code.
- `gate` prints a summary of requirements, members, errors and warnings.

## Cases
CASE-1 — gate reports the open verify-intent finding count
  Given  a requirement with one open `## Verify intent` question
  When   `gate` runs
  Then   its output contains "1 open verify-intent finding(s)"

CASE-2 — an open verify-intent finding does not change an otherwise-clean exit code
  Given  a `baseline` requirement with one open `## Verify intent` question and no other
         gate finding
  When   `gate` runs
  Then   it prints the finding count and returns exit code 0

CASE-3 — the summary line reports the confirmed and legacy-schema counts
  Given  one confirmed requirement (implemented) and one baseline requirement, both in
         the current schema
  When   `gate` runs
  Then   its final line contains "1 confirmed" and "0 legacy-schema"


--------------------


---
id: REQ-CHECK-833
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-CHECK-006]
distinct_from: [REQ-DRIFT-842]
---

# Advancing the lock file

## Description
> The lock file (`_reqlock.json`) only advances when explicitly told to — plain `gate` is
> read-only so a developer can check the corpus without accidentally re-baselining a
> drifted contract. `sync` always passes `--update-lock`; the deprecated `check` alias
> does not, matching its older, more cautious default.

Every bullet below is binding.
- With `--update-lock`, `gate` writes the current binding hashes to
  `requirements/_reqlock.json`.
- `sync` always passes `--update-lock`. The deprecated `check` alias does not — it
  only advances the lock when the caller explicitly passes `--update-lock`.
- The `gate` verb itself is report-only.

## Cases
CASE-1 — --update-lock writes the requirement's hash into the lock
  Given  a `baseline` requirement with no existing lock entry
  When   `cmd_check(..., update_lock=True)` runs
  Then   `load_lock(d)` afterward contains that requirement's id

CASE-2 — a clean sync run advances the lock and regenerates the map
  Given  a clean corpus (no gate errors)
  When   `reqmap sync --root <d> --code <d>` runs
  Then   it exits 0 and `requirements/_map.json` exists, confirming the full
         check-with-lock-then-map pipeline ran

CASE-3 — the gate verb never writes lock updated
  Given  a plain draft requirement, no `--update-lock` flag
  When   `reqmap.py gate --root <d>` runs
  Then   it exits 0 and its stdout contains no "lock updated" line

## Context
**Notes**
- `distinct_from: REQ-DRIFT-842` - `REQ-DRIFT-842` is the lock file's read and write layer; this is when `gate` and `sync` advance it.


---
id: REQ-CHECK-1035
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-CHECK-006]
---

# A Description link to a requirement that does not exist

## Description
> A clause that reads `see [[REQ-X-012]]` hands its obligation to another file. Delete
> that file and the clause still reads as a contract while binding nothing, and the gate
> used to pass: it checked `depends_on:` targets and code tags, never the links in prose.
> A rejected split once destroyed nine confirmed contracts exactly this way.

Every bullet below is binding.
- `gate` warns (RM036) once per requirement whose Description links an id-shaped
  `[[ID]]` that no requirement defines, naming every such target.
- A link inside an inline code span, a link outside the Description, and a target that is
  not id-shaped (such as `[[child]]`) are not links for this rule.
- The warning never affects the exit code unless `--strict` promotes it.

## Cases
CASE-1 — a pointer to a deleted child warns
  Given  a Description with one `[[ID]]` naming an existing requirement and one naming none
  When   `gate` runs
  Then   one RM036 warning names the missing target and not the existing one

CASE-2 — a pointer to an existing requirement is silent
  Given  a Description whose every `[[ID]]` names a requirement in the corpus
  When   `gate` runs
  Then   no RM036 warning is reported

CASE-3 — examples and prose links are not links
  Given  a Description holding `[[REQ-X-001]]` inside backticks and a bare `[[child]]`
  When   `gate` runs
  Then   no RM036 warning is reported

CASE-4 — a link outside the Description is not checked
  Given  a requirement whose Context names `[[REQ-P-GONE]]`, which no requirement defines
  When   `gate` runs
  Then   no RM036 warning is reported, because Context records history, not structure

## Context
**Notes**
- Measured before shipping, 2026-09-22: 0 requirements fire on this corpus (292), on two
  consumer corpora (191 and 21) and on a third consumer's corpus as it stood before it was
  removed (96). A broken link is wrong by construction, so a fire rate of zero is the
  expected state, not a signal below ADR-0016's floor.

---
id: REQ-CHECK-1036
status: draft
level: code
layer: feature
owner: Alex
satisfies: [ARCH-CHECK-006]
---

# A bare gate says only what is broken

## Description
> A gate that prints advice on every commit teaches its reader to stop reading it. One
> consumer carried eighteen warnings a commit for three weeks, sixteen of them the same
> "confirmed but no tested-by", and removed the tool. Measured over four corpora, no rule
> fired on more than half of the confirmed requirements in two of them. The noise was the
> mix of advice and breakage on one screen, not any single rule firing too often.

Every bullet below is binding.
- `gate` runs every registered rule and prints the findings of the rules in `DEFAULT_RULES`: every
  error-severity rule, the
  warnings that say a link is broken (RM005, RM012, RM023, RM033, RM034, RM036), the
  warnings about the drift baseline (RM016, RM018, RM019, RM020), the committed map
  (RM022, RM027), plan input the engine cannot use (RM037), and a confirmed requirement that
  lost its proof (RM039).
- `gate` prints a requirement's readability errors, and one warning: that its Description has no
  clause.
- Every other finding is advice. It never changes the exit code, `--strict` included. The last line
  gives how many there are and names `gate --risk`, which lists them; with none it says nothing.
- `--full` is accepted and changes nothing, so an older script still runs.
- `gate --audit`, `sync` and `init` print every finding of every rule.
- Text and `--json` derive their exit code from one structured result. Both formats execute every enabled stage, honoring explicit opt-outs. JSON holds the printed findings and, under `advice`, the count; formatting never disables a check.
- The verdict is the last line a text `gate` prints, and it names each check the run covered.

## Cases
CASE-1 — the default set is exactly the listed rules
  Given  the rule registry
  When   `DEFAULT_RULES` is read
  Then   it equals the listed codes, and every error-severity rule is in it

CASE-2 — breakage still fails a bare gate
  Given  a corpus with a `depends_on` naming no requirement
  When   `gate` runs bare
  Then   it exits 1 and names RM003

CASE-3 — advice is counted, not printed
  Given  a confirmed requirement with an implements member and no `tested-by:` link
  When   `gate` runs bare, with `--full`, and with `--json`
  Then   the first two print the same text, with no RM007 and with the count beside `gate --risk` on
         the last line; the JSON gives the same count under `advice`

CASE-4 — the verdict is the last line
  Given  a repository with one confirmed, implemented requirement
  When   a bare `gate` runs
  Then   its last line is the `gate:` verdict, naming readability and map freshness


CASE-5 — formatting does not bypass lint
  Given  an implemented requirement with eight acceptance criteria
  When   text and JSON gates run, including strict and full modes
  Then   both fail with the lint finding; both honor `--no-lint` and write nothing

CASE-6 — formatting does not bypass map freshness
  Given  a stale generated map
  When   text and JSON gates run
  Then   both fail and identify the stale map; both honor `--no-map-check`

CASE-7 — an empty confirmed requirement is named
  Given  a `confirmed` requirement whose Description has no clause
  When   a bare `gate` runs, also with `--strict`
  Then   it names the requirement as a warning, does not print `All clean`, and exits 0

--------------------


---
id: REQ-CHECK-1133
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-CHECK-006]
lint_exempt: [file-spread]
---

# The map is written when the gate fails

## Description
> A first check of an existing repository fails: tags that name no requirement, requirements
> with no code. That is when its map is read, and `sync` wrote none, with a message naming a
> `map` verb that no longer exists. A map written then must say what failed, and a tag that
> names no requirement has no requirement to show it on.

Every bullet below is binding.
- `sync` writes the map whatever the gate's verdict, and exits with the gate's code.
- `sync` writes nothing and exits 1 when it finds tags, no requirement file, and a corpus up to
  two directories below. It names the command for that corpus on stderr.
- On a failing gate, `sync` writes only the map: the site page and the
  advisories wait for a passing one. It says so on stderr and names no verb that does not exist.
- The map's health record carries the gate's error lines (RM001, RM002, RM003, RM006), empty
  when there are none.
- The banner's verdict and count are that record's; a map with no health record counts the
  page's own error rows.
- The map's Problems page shows a tag that names no requirement as an error, which counts
  toward the build-blocking banner.
- The map viewer opens a map that has no requirement when its gate failed, on the Problems
  page, instead of saying there is no map.

## Cases
CASE-1 — a failing sync writes the map and keeps the exit code
  Given  a corpus with a tag that names no requirement
  When   `sync` runs
  Then   it exits 1, `_map.json` exists, and the message says the map was written

CASE-2 — the map carries the gate's lines
  Given  the same corpus
  When   `sync` runs
  Then   the map's health record has one error and its line names the dangling id

CASE-3 — only the map is rebuilt on failure
  Given  the same corpus and a `docs/architecture.html` with an old `stats` region
  When   `sync` runs
  Then   `_map.json` exists and the page is byte-identical

CASE-4 — a clean map lists no gate error
  Given  a corpus whose gate passes
  When   `sync` runs
  Then   it exits 0 and the map's error lines are empty

CASE-5 — the page shows the dangling tag
  Given  a map whose gate lines name one dangling tag and one requirement with no code
  When   the Problems page renders
  Then   the dangling id is one error row, the other is not repeated, and the banner says the
         gate blocks the build

CASE-6 — a first check with no requirement opens on Problems
  Given  a map with no requirement whose gate lines name a dangling tag
  When   the viewer loads it
  Then   it opens on the Problems page and shows the dangling id, and a map with no
         requirement and no gate error still reads as no map

CASE-7 — the banner is the gate's verdict
  Given  a map whose record holds a missing `depends_on` error and no error row, and one whose
         record holds no error beside a requirement with no code that `gate_exempt:` waives
  When   the Problems page renders each
  Then   the first says the gate blocks the build and the record carries the frontmatter and
         `depends_on` lines, and the second says the gate passes

## Context
**Notes**
- `lint_exempt: file-spread` — writing the map on a failing gate is one obligation met in three places: `sync` in the CLI and the engine writes the map, and the viewer opens a map whose gate failed on its Problems page.

--------------------


---
id: REQ-CHECK-1135
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-CHECK-006]
---

# A drift the engine cannot demote is kept

## Description
> A confirmed requirement whose text changed is set back to draft by `sync`, so a person
> re-reads it. One read from a file the engine never writes, a text or HTML source, has no
> `status:` line to change: `sync` said so, advanced the lock anyway, and the change vanished
> from the next gate. See [ADR-0085](../../docs/adr/0085-drift-holds-on-an-existing-corpus.md).

Every bullet below is binding.
- When `sync` cannot set a drifted confirmed requirement back to draft, its lock entry keeps
  the hash it was confirmed at, and it says so.
- The gate keeps reporting that drift until `sync --accept-drift` runs, which records the reason.
- A requirement `sync` can demote is handled as before.

## Cases
CASE-1 — the drift survives a plain sync
  Given  a confirmed requirement read from a text source, baselined, then edited
  When   `sync` runs without `--accept-drift`
  Then   it says the baseline is kept, and the next gate reports RM018 for it

CASE-2 — accepting clears it and records why
  Given  the same requirement after that sync
  When   `sync --accept-drift REASON` runs
  Then   the gate reports no RM018 and `_driftlog.json` holds the reason

CASE-3 — a requirement sync can write is demoted as before
  Given  two drifted confirmed requirements, one in a file sync can write and one not
  When   sync demotes them
  Then   the first is set back to draft, and only the second keeps its baseline

