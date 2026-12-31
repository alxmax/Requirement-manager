---
id: ARCH-MEMBERDRIFT-027
status: confirmed
level: architecture
layer: feature
owner: Alex
priority: should-have
milestone: v1.18
depends_on: [ARCH-DRIFT-003, ARCH-SCAN-002, ARCH-CHECK-006]
satisfies: [SYS-DRIFT-109]
---

# Reverse-direction member drift

## Description
> Drift detection has one eye open. `_reqlock.json` stores one hash per requirement —
> the contract — so it fires when the *prose* moves ahead of the code. The reverse is
> invisible: a member (the code or doc that realises a requirement) can change while the
> contract sits untouched, so behaviour ships and the spec quietly goes stale. This is the
> mechanical half of intent-sync: hash the dedicated members too, and warn when one moves
> while its requirement does not. Without it, "confirmed" can silently mean "confirmed six
> versions ago", and only a human re-reading both sides would ever notice.

Every bullet below is binding.
- Member content hashes live in a separate, versioned sidecar `_memberlock.json` (`{"_schema": N, "members": {id: {relfile: sha}}}`) computed only for members that belong to one requirement, on line-ending-normalized bytes, and it fails open when absent, corrupt or newer-schema. [[REQ-MEMBERDRIFT-879]]
- The gate warns for each confirmed requirement whose dedicated member changed since the sidecar while the requirement's own contract hash did not; a requirement whose contract also drifted is skipped, since forward drift already owns it. [[REQ-MEMBERDRIFT-880]]
- The hash keys on the definition a tag sits in, not the whole file, so a file shared by several requirements is still attributable. [[REQ-MEMBERDRIFT-982]]
- A tag in the comments right above a Python definition owns that definition, so the code most repositories already tag keeps its drift. [[REQ-MEMBERDRIFT-1134]]
- A top-level C or C++ definition keys its tags as a Python one does, read by a reader that falls back to the whole file on any doubt. [[REQ-MEMBERDRIFT-1140]]
- `gate --since REF` lists the confirmed requirements whose code a branch changed, until the branch merges. [[REQ-MEMBERDRIFT-1172]]

## Cases
CASE-1
  Given  a file that is a member of one requirement and a file shared by two
  When   member hashes are computed
  Then   only the dedicated file is recorded
CASE-2
  Given  a sidecar that is absent, corrupt, or of a newer schema
  When   it is loaded
  Then   it reads as empty (fail open)
CASE-3
  Given  a confirmed requirement whose dedicated member changed but whose contract did not
  When   member drift is computed
  Then   that (requirement, file) pair is reported
CASE-4
  Given  a baselined dedicated member that is then edited
  When   the gate runs
  Then   it warns (exit 0) and, under `--strict`, exits non-zero

## Context
**Notes**
- The cases above are the end-to-end path. The suppression rules of the same decision —
  forward drift owns a contract that also moved, a non-confirmed requirement or an
  unbaselined member stays silent, line endings never read as drift — are pinned in
  [[REQ-MEMBERDRIFT-879]] and [[REQ-MEMBERDRIFT-880]].
- File-level granularity with a mono-requirement filter trades reach for silence: drift in
  a file shared by many requirements (e.g. a single engine file) is not attributed, by
  design. Repos with one file per capability get the most value.
- It asserts a member's bytes changed, not that the change is behaviourally meaningful —
  a reformat is reported like any edit. `sync --accept-drift "why"` acknowledges and clears it.

**Example**
<!-- Plain-language story; the Contract + Acceptance above are the precise version. -->
- A team rewrites `modes/trias.md` from a six-step model to a four-step one but never
  re-touches the requirement that owns it. `reqmap.py gate` warns "MEMBER DRIFT —
  modes/trias.md changed since lock but the contract was not re-touched", so the stale
  spec is caught at the next gate run instead of months later during a human review.

**Current implementation**
- `compute_member_hashes`, `member_drift`, `load_memberlock`, `save_memberlock`,
  `_memberlock_path`, `MEMBERLOCK_SCHEMA` in `reqmap.py`, consumed by `cmd_check`
  — `compute_member_hashes` hashes mono-requirement member files, `member_drift` compares
  them to the sidecar while skipping forward-drifted requirements, and `cmd_check` emits a
  strict-promotable warn per result. `settle_code_drift` in `codedrift.py` keeps the
  baseline of changed code on `sync` until it is accepted.


--------------------


---
id: REQ-MEMBERDRIFT-879
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-MEMBERDRIFT-027]
---

# The member-hash sidecar

## Description
> Member hashes are kept in their own file, `_memberlock.json`, rather than folded into
> `_reqlock.json` — that keeps the requirement lock a byte-stable cross-repo contract an older
> seeded engine can still read, while giving reverse-direction drift its own versioned,
> fail-open storage. Only what belongs to one requirement gets a hash, because a change in
> something shared cannot be attributed to any single spec without noise.

Every bullet below is binding.
- Member content hashes live in a separate, versioned sidecar `_memberlock.json`
  (`{"_schema": N, "members": {id: {key: sha}}}`, where a key is `relfile#definition` or
  `relfile`, see [[REQ-MEMBERDRIFT-982]]), so `_reqlock.json` stays a
  byte-stable cross-repo contract that an older seeded engine reads unchanged.
- The sidecar names the engine that wrote it in `engine_version`. An older engine ignores the
  key, so the schema number does not move.
- The sidecar fails open (treated as empty) when absent, corrupt, or written under any
  `_schema` other than the engine's own — degrading to "reverse-drift off this run"
  rather than crashing or mis-comparing.
- Member hashes are recorded only for keys that belong to ONE requirement (an
  `implements:`/`generated-from:` member of one id, its parents aside, see
  [[REQ-MEMBERDRIFT-982]]); a key several requirements share is excluded, because a change
  there cannot be attributed without noise.
- Member hashes are computed on line-ending-normalized bytes (CRLF and lone CR folded
  to LF), so a lock generated on a CRLF working tree (Windows `core.autocrlf=true`) matches
  one verified on LF (Linux/CI). Without this every member shows spurious cross-platform
  drift, which `--strict` escalates to errors — mirrors the contract hash, already
  LF-normalized via the text-mode body parse.

## Cases
CASE-1 — member hashes live in a separate versioned sidecar
  Given  a repo where `sync` has run
  When   the requirements directory is inspected
  Then   `_memberlock.json` exists separately from `_reqlock.json`, holding `{"_schema": N,
         "members": {...}}`

CASE-2 — an absent, corrupt or newer-schema sidecar loads as empty
  Given  `_memberlock.json` is missing, and separately a copy whose `_schema` is above the
         engine's known value
  When   the sidecar is loaded
  Then   both cases yield an empty member map rather than an error

CASE-3 — only single-requirement members get a hash
  Given  a file that is the sole `implements:` member of one requirement, and a file two
         requirements tag outside any definition
  When   member hashes are computed
  Then   the sidecar records the dedicated file's hash and omits the shared file

CASE-4 — member hashes are stable across line-ending styles
  Given  the same member content saved once with LF endings and once with CRLF endings
  When   the member hash is computed for each
  Then   both hashes are identical

CASE-5 — the sidecar names its engine
  Given  a repo with a tagged member
  When   `sync` writes `_memberlock.json`
  Then   its `engine_version` is the running engine's version


--------------------


---
id: REQ-MEMBERDRIFT-880
status: draft
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-MEMBERDRIFT-027]
---

# Warning when code moves ahead of its spec

## Description
> A confirmed requirement's contract can sit untouched while the code implementing it
> quietly changes underneath — "confirmed" then silently means "confirmed several versions
> ago". The gate warns for exactly that case, skipping a requirement whose contract also
> drifted (forward drift already owns that one) and a member with no recorded baseline yet
> (it gets baselined on the next sync instead of nagged on first sight). `sync` used to take
> the changed code as the new baseline, so the warning was gone before anyone read it. See
> [ADR-0130](../../docs/adr/0130-sync-keeps-the-baseline-of-changed-code.md).

Every bullet below is binding.
- The gate warns for each confirmed requirement whose dedicated member changed since
  the sidecar while the requirement's own contract hash did not. A requirement whose
  contract also drifted is skipped (forward drift already owns it).
- A non-confirmed requirement's member drift is never reported; the check only applies once
  a requirement has been confirmed.
- A member with no recorded baseline does not warn, so a freshly-tagged file is baselined
  on the next sync rather than nagged on first sight.
- The check is warn-only by default and is promoted to an error under
  `--strict` (it joins the same strict set as contract drift).
- `sync` keeps the recorded hash of such a member, prints its id and key, and does not fail
  because of it; every other member is re-baselined in lockstep with `_reqlock.json`.
- `sync --accept-drift` takes the changed member as the new baseline.

## Cases
CASE-1 — the gate warns only when the member drifted and the contract did not
  Given  a confirmed requirement whose dedicated member changed while its contract hash is
         unchanged, and a second requirement where both drifted
  When   member drift is computed
  Then   the first pair is reported and the second is skipped

CASE-2 — a non-confirmed requirement's member drift is never reported
  Given  a `baseline` (not yet confirmed) requirement whose dedicated member changed
  When   member drift is computed
  Then   it produces no warning

CASE-3 — a member with no sidecar baseline is silent
  Given  a freshly-tagged member file absent from `_memberlock.json`
  When   member drift is computed
  Then   it produces no warning

CASE-4 — member drift is a warning by default and an error under --strict
  Given  a baselined dedicated member that was then edited
  When   `gate` runs, then `gate --strict` runs
  Then   the first exits 0 with a warning and the second exits non-zero

CASE-5 — sync keeps the baseline of changed code
  Given  a dedicated member edited since the last sidecar baseline
  When   `sync` runs twice, then `gate --strict`
  Then   each `sync` exits 0 and prints `baseline kept` with the id and key, and the gate exits
         non-zero with RM019

CASE-6 — accepting the change clears it
  Given  the same edited member
  When   `sync --accept-drift "read again"` runs, then `gate --strict`
  Then   the sidecar holds the member's current hash and the gate exits 0

CASE-7 — code put back is not drift
  Given  an edited member, and a `sync` that kept its baseline
  When   the edit is undone and `gate --strict` runs
  Then   it exits 0 with no RM019

---
id: REQ-MEMBERDRIFT-982
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v6.3
satisfies: [ARCH-MEMBERDRIFT-027]
---

# The member hash keys on the tagged definition

## Description
> Ownership is what makes a hash attributable, and the unit of ownership is the unit the
> tag sits in. Keyed per file, a file tagged by several requirements had to be dropped
> whole — a change in it names no single contract — which excluded this engine's own file
> and its 205 requirements from reverse drift entirely. Keyed per definition, each
> requirement owns the definitions tagged with it.

Every bullet below is binding.
- `compute_member_hashes` returns keys of the form `relfile#definition` when a membership tag sits inside a Python top-level definition, and `relfile` otherwise.
- A key owned by more than one requirement is dropped, at whatever granularity it was formed. Sharing a file is no longer sharing a key, but sharing a definition still is.
- A requirement that another owner of the same key names in `satisfies:`, directly or through a chain, does not count as an owner of that key: the change belongs to the child.
- `_span_sha` normalises line endings exactly as `_file_sha` does, so a CRLF checkout never reads as drift.
- This requirement reads only Python per definition. C and C++ are [[REQ-MEMBERDRIFT-1140]]'s; every other language keeps the whole-file hash, because a wrong span is a wrong drift signal.
- `_memberlock.json` declares `_schema: 2`. A lock written by an older engine is rejected as unreadable and rebaselined on the next `sync`, never half-read.
- A tag at module level, outside any definition, keeps the whole-file key it had.

## Cases
CASE-1 — one file, two owners, two keys
  Given  a Python file whose two top-level functions carry tags for two different requirements
  When   the member hashes are computed
  Then   each requirement records its own `file#function` key, where the per-file scheme recorded neither

CASE-2 — drift is attributed
  Given  that fixture, baselined
  When   only the second function changes
  Then   member drift names the second requirement and its `file#function`, and says nothing about the first

CASE-3 — a shared definition is still ambiguous
  Given  one function carrying tags for two requirements, neither a parent of the other
  When   the member hashes are computed
  Then   neither requirement records a key for it

CASE-4 — a non-Python member is unchanged
  Given  a `.md` or `.yml` member dedicated to one requirement
  When   the member hashes are computed
  Then   its key is the plain relative path, with no `#`

CASE-5 — line endings are not drift
  Given  one Python member checked out with LF and again with CRLF
  When   the member hashes are computed for both
  Then   they are equal

CASE-6 — an older lock is refused, then rebaselined
  Given  a `_memberlock.json` that declares `_schema: 1`
  When   `gate` runs, then `sync`, then `gate` again
  Then   the first names the file as unusable, `sync` writes `_schema: 2`, and the last is silent

CASE-7 — a parent beside its child is not a second owner
  Given  one function tagged by a requirement and by its grandparent through `satisfies:`
  When   the member hashes are computed
  Then   the requirement records the key and the grandparent records none

## Context
**Notes**
- Measured on this repo before the change: 34 member files, 13 hashed, 21 dropped as shared — and the dropped set included `plugin-full/scripts/reqmap.py`, a member of 205 requirements. After: 53 requirements carry a hash over 113 keys, 99 of them per-definition, and that one file contributes 93 keys where it contributed none.
- The gain is 13 → 53 requirements, not 13 → 205. Most definitions in this engine carry several `implements:` tags, so they remain shared and are still dropped — correctly. A projection made before implementing said 204; it had not applied the shared-definition rule, and is corrected here rather than quietly restated.
- Nesting is not descended on purpose: a tag inside a method belongs to the class a reader opens, and per-method keys would split one contract's implementation across many.

--------------------


---
id: REQ-MEMBERDRIFT-1134
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-MEMBERDRIFT-027]
---

# A tag above a definition owns it

## Description
> Most code puts a tag on the comment line above a function, not inside it. Such a tag fell
> back to the whole file, and a file several requirements share was dropped from member drift:
> on an existing repository, a changed function was never reported. See
> [ADR-0085](../../docs/adr/0085-drift-holds-on-an-existing-corpus.md).

Every bullet below is binding.
- A tag on a comment line in the unbroken block right above a top-level Python definition, or
  above its decorators, keys that definition, as a tag inside it does.
- A blank line ends the block: a tag above it keys the whole file.
- The hash still covers the definition only, from its `def` or `class` line to its end, so
  editing the comments above it is not a change of code.

## Cases
CASE-1 — each definition is keyed to the tag above it
  Given  two functions, each with a tag on the line above, one also under a comment and above a
         decorator
  When   member hashes are computed
  Then   each requirement's key names its own function

CASE-2 — a blank line ends the block
  Given  a tag followed by a blank line, then a function
  When   member hashes are computed
  Then   that requirement's key is the file

CASE-3 — a changed body is drift, a changed comment is not
  Given  the two functions
  When   one body changes, and then only the comment above it
  Then   only that requirement's hash moves, and the comment edit moves none

---
id: REQ-MEMBERDRIFT-1140
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-MEMBERDRIFT-027]
---

# C and C++ definitions key member drift

## Description
> In C and C++ one source file usually implements several requirements, so a hash per file can
> be blamed on none of them and member drift said nothing. A narrow reader gives each top-level
> definition its own span, and steps back to the file whenever it is unsure. See
> [ADR-0089](../../docs/adr/0089-c-and-cpp-definitions-key-member-drift.md).

Every bullet below is binding.
- A tag inside a top-level C/C++ definition, or in the unbroken comment block right above it,
  keys that definition; a blank line ends the block, and the hash covers the definition only.
- Comments, string and character literals and preprocessor lines never move a span;
  `namespace` and `extern "C"` blocks are read through; a `class`, `struct`, `union` or `enum`
  body is one definition; a constructor's brace initializer belongs to its header.
- The key is the name as written, qualified; an overloaded name carries its parameter list.
- A file whose braces do not balance keeps the whole-file key for every member.
- The reader is imported only when a member is a C/C++ file.

## Cases
CASE-1 — definitions are keyed through a namespace
  Given  a `.cpp` file with a class and a constructor inside `namespace app`, each under a tag
  When   member hashes are computed
  Then   their keys are `m.cpp#Widget` and `m.cpp#Foo::Foo`

CASE-2 — overloads and braces in text keep their own span
  Given  two overloads of `add`, one with `}` in a comment and `{` in a string nearby, and a
         macro holding braces
  When   member hashes are computed
  Then   each requirement's key is its overload with its parameter list

CASE-3 — a changed body is drift, a changed comment is not
  Given  the file
  When   one function's body changes, and then only a comment above another
  Then   only that function's requirement's hash moves, and the comment edit moves none

CASE-4 — braces that do not balance key the file
  Given  a `.c` file with an unclosed function under a tag
  When   member hashes are computed
  Then   that requirement's key is the file

CASE-5 — a repository with no C/C++ member never loads the reader
  Given  a repository whose only member is a Python file
  When   member hashes are computed in a fresh interpreter
  Then   `reqmap_engine.bracedefs` is not in `sys.modules`

---
id: REQ-MEMBERDRIFT-1172
status: draft
level: code
layer: feature
owner: Alex
satisfies: [ARCH-MEMBERDRIFT-027]
---

# The code a branch changed is listed until it merges

## Description
> Once changed code is accepted, `gate --strict` passes and says nothing about it. A reviewer
> of the branch still needs to know which requirements to read, whoever accepted the change.

Every bullet below is binding.
- `gate --since REF` lists each `confirmed` requirement with a member whose hash differs from,
  or is missing against, the `_memberlock.json` committed where the branch left REF.
- A `sync` run after the change does not shorten the list, with `--accept-drift` or without.
- The list holds at most 10 requirements, most changed members first, then the count of the rest.
- The list changes neither the verdict nor the exit code, and is not part of `--json`.
- When that commit holds no readable `_memberlock.json`, `gate --since REF` says that it cannot
  list them.
- Code that several requirements tag, one of them `confirmed`, and that differs from the same code
  at that commit is one row under `REVIEW`, with all their ids: at most 10 rows and then the count
  of the rest, also when the first list is empty or cannot be made.
- Shared code that is no longer at its place, and shared code whose earlier version git cannot read,
  is a row that says so.

## Cases
CASE-1 — an accepted change is still listed
  Given  a committed baseline, then a commit on a branch that changes a confirmed requirement's
         function, with `sync` and then `sync --accept-drift` run before it
  When   `gate --strict --since main` runs
  Then   it exits 0 and lists that requirement with `file#function`

CASE-2 — unchanged code is not listed
  Given  the same branch and a second confirmed requirement whose code did not change
  When   `gate --since main` runs
  Then   the second requirement is not in the list

CASE-3 — no baseline at the ref
  Given  a ref whose commit has no `_memberlock.json`
  When   `gate --since` runs against it
  Then   it prints `No member baseline` and the exit code is the verdict's

CASE-4 — changed shared code is one row with every id
  Given  a branch whose only change is in a function that two confirmed requirements tag
  When   `gate --strict --since main` runs after a `sync`
  Then   `REVIEW` holds one row, `file#function` with both ids, and it exits 0

CASE-5 — unchanged shared code is not listed
  Given  a file with two functions, each tagged by two confirmed requirements, and a branch that
         changes one of them
  When   `gate --since main` runs
  Then   the other function is not under `REVIEW`

CASE-6 — renamed shared code is listed
  Given  a branch that renames a function two confirmed requirements tag
  When   `gate --since main` runs
  Then   the old `file#function` is under `REVIEW` with both ids and `removed, renamed or no longer
         tagged`

CASE-7 — an earlier version git cannot read
  Given  a changed file with shared code whose earlier version git cannot read
  When   `gate --since main` runs
  Then   that code is under `REVIEW` with its ids and `git cannot read the earlier version`

## Context (non-binding)
A definition tagged by several requirements has no recorded hash (REQ-MEMBERDRIFT-879), so
`gate` alone says nothing about it. Here the code at the commit is read instead (ADR-0119). A row
asks for a reading; it does not say that a requirement is broken.
