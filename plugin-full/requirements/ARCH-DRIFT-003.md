---
id: ARCH-DRIFT-003
status: draft
level: architecture
layer: bus
owner: Alex
milestone: v1.00
satisfies: [SYS-DRIFT-109]
---

# Contract hashing & lock

## Description
> A requirement file has a "binding" part — the precise promise of what the code must do.
> This takes a tiny fingerprint of just that part and remembers it. The next time anyone
> runs the tool, it can tell whether that promise changed since the code was last checked.
> Without it, someone could quietly rewrite what a capability is supposed to do and no one
> would be told the existing code may no longer match.

Every bullet below is binding.
- `binding_hash` computes a stable 12-character hex content hash over only the normative sections of a requirement body. [[REQ-DRIFT-841]]
- `load_lock`/`save_lock` read and write the per-id hash baseline at `requirements/_reqlock.json`, failing open to `{}` on a missing or corrupt file. [[REQ-DRIFT-842]]
- Waiving the drift check records who was waived and why, in a versioned sidecar the diff shows, so the one escape hatch in the gate is not also the one thing nobody reviews. [[REQ-DRIFT-988]]
- A waiver can be limited to the requirements it names, so accepting one change does not accept the others. [[REQ-DRIFT-1226]]
- A baseline that exists and cannot be used is named, and a waiver is not recorded over a log this engine cannot keep. [[REQ-DRIFT-1103]] [[REQ-DRIFT-1104]]

## Cases
CASE-1
  Given  a requirement body
  When   only its Description/Notes section is edited
  Then   the binding hash does not change

CASE-2
  Given  a requirement body
  When   its Output (or Contract) section is edited
  Then   the binding hash changes

CASE-3
  Given  a missing or corrupt lock file
  When   `load_lock` runs
  Then   it returns an empty dict (no crash)

CASE-4
  Given  a hash mapping
  When   `save_lock` then `load_lock` run
  Then   the same mapping round-trips

CASE-5
  Given  a confirmed contract that changed
  When   the drift is waived with a reason
  Then   the reason is recorded beside the hash it excuses

CASE-6
  Given  the flag that waives drift
  When   it is followed by another flag rather than a reason
  Then   it reads as a bare waiver and the following flag keeps its own value

## Context
**Terms**
- the normative sections  the parts of a requirement that promise something, as
- opposed to the parts that explain it.
- the binding hash        the short fingerprint taken over those sections.
- the lock                requirements/_reqlock.json — one saved fingerprint
- per requirement id.
- drift                   the fingerprint no longer matching the lock, meaning
- the promise changed since the code was last checked.

**Notes**
- A heading is matched by its label (anchored): only a `## …` heading whose label —
  optionally after a `WHAT`/`HOW` prefix — starts with "Contract", "Acceptance",
  "Input" or "Output" contributes to the hash; a commentary heading such as
  `## Notes — contract caveats` does not.
- The lock distinguishes "absent" from "corrupt" only at the gate (the gate warns on a
  present-but-unreadable lock); `load_lock` itself fails open to `{}`.
  (The `gate` command surfaces this warning; `check` is its deprecated alias.)

**Example**
<!-- Plain-language story; the Contract + Acceptance above are the precise version. -->
- Ana tightens the promise on a login requirement, changing "must reject empty passwords"
  to "must reject empty or whitespace-only passwords." The fingerprint of that requirement
  no longer matches the one saved in the lock file, so when she runs the gate it flags that
  capability as drifted — a reminder to revisit the code before committing.

**Current implementation**
- `binding_hash`, `lock_path`, `load_lock`, `save_lock` in `reqmap.py`.


--------------------


---
id: REQ-DRIFT-841
status: confirmed
level: code
layer: bus
owner: Alex
milestone: v3.2
satisfies: [ARCH-DRIFT-003]
---

# Hashing only the normative sections

## Description
> A requirement file mixes a binding promise with prose that explains it — rationale, open
> questions, the member list. Hashing the whole file would report drift every time someone
> improved a sentence of explanation, training everyone to ignore the warning. Hashing only
> the Contract and Acceptance means the fingerprint changes exactly when the promise does.

Every bullet below is binding.
- `binding_hash` computes a stable 12-character hex content hash over only the
  normative sections of a requirement body.
- The normative sections are the `Contract` and `Acceptance` headings, plus the legacy
  `Input`/`Output`/`Acceptance` headings kept for back-compat.
- Rationale, notes, verify-intent, links and the member list stay outside the hash, so
  they may change without tripping drift.
- The hash is deterministic for identical normative content.

## Cases
CASE-1 — binding_hash returns a fixed-length hex digest
  Given  a requirement body with a `## Description` and `## Cases` section
  When   `binding_hash` runs on that body
  Then   it returns a 12-character lowercase hex string

CASE-2 — the legacy Output heading is still treated as normative
  Given  a requirement body using the legacy `## Output` heading instead of `## Contract`
  When   the clause under `## Output` is edited
  Then   `binding_hash` changes, proving the legacy heading feeds the hash

CASE-3 — editing Notes and the member list leaves the hash unchanged
  Given  a requirement body with `## Notes & known limitations` and `## Members in code` sections
  When   only the text under those sections is edited
  Then   `binding_hash` returns the same value before and after the edit

CASE-4 — binding_hash is deterministic across repeated calls
  Given  the same requirement body
  When   `binding_hash` runs on it twice, independently
  Then   both calls return the identical 12-character hash

CASE-5 — a body with no normative section still hashes, and filling it drifts
  Given  a requirement body holding only a title and a `## Context` section
  When   `binding_hash` runs on it, then on the same body with a Description clause added
  Then   the first is the hash of empty normative text, and the second differs from it


--------------------


---
id: REQ-DRIFT-842
status: confirmed
level: code
layer: bus
owner: Alex
milestone: v3.2
satisfies: [ARCH-DRIFT-003]
---

# Reading and writing the drift baseline

## Description
> A fingerprint is only useful stored next to the last one seen. `_reqlock.json` is that
> memory: one hash per requirement id, so the next run can tell which contracts changed since
> the code was last checked. It fails open rather than crashing, because a corrupt or missing
> lock should degrade to "nothing recorded yet," not stop the tool from running at all.

Every bullet below is binding.
- `load_lock` and `save_lock` read and write the per-id hash baseline at
  `requirements/_reqlock.json`.
- A missing, empty or unparseable lock loads as an empty mapping, never a crash.
- `save_lock` creates the requirements directory if it is absent.
- `save_lock` writes sorted, indented JSON, so the lock file is diff-stable.

## Cases
CASE-1 — save_lock then load_lock round-trips through _reqlock.json
  Given  the hash mapping `{"A-B-001": "abc123def456", "C-D-002": "0123456789ab"}`
  When   `save_lock` writes it to a directory and `load_lock` reads that same directory
  Then   `load_lock` returns the identical mapping, read from `_reqlock.json`

CASE-2 — a missing or corrupt lock file loads as an empty dict
  Given  a directory with no `_reqlock.json`, and separately one holding non-UTF-8 bytes as `_reqlock.json`
  When   `load_lock` runs on each directory
  Then   both calls return `{}` and neither raises an exception

CASE-3 — save_lock creates a missing requirements directory
  Given  a target path whose parent directories (`does/not/exist`) do not exist yet
  When   `save_lock` writes a mapping to that path
  Then   the directory tree is created and `_reqlock.json` exists inside it

CASE-4 — save_lock writes sorted, indented JSON
  Given  a hash mapping with out-of-order keys (e.g. `{"Z-9": "..", "A-1": ".."}`)
  When   `save_lock` writes it to disk
  Then   the written `_reqlock.json` lists keys alphabetically and spans multiple indented lines



---
id: REQ-DRIFT-988
status: draft
level: code
layer: feature
owner: Alex
milestone: v6.3
satisfies: [ARCH-DRIFT-003]
---

# The waiver leaves a trace

## Description
> `--accept-drift` advances the baseline on a contract, or on code, nobody re-validated. It is the one
> escape hatch in the gate, and it used to leave nothing behind: the lock hash moved, and
> why it was allowed to move lived in someone's head. A waiver a reviewer cannot see is a
> waiver nobody reviews.

Every bullet below is binding.
- `--accept-drift` takes an optional reason, and the reason is written to
  `requirements/_driftlog.json` beside the hash it excuses, so both land in the diff.
- A bare `--accept-drift` is recorded too, with a null reason. Recording only the explained
  waivers would make the unexplained one the invisible one.
- A waiver for changed code is recorded in the same entry, under `code`: each member key with
  its new hash and the reason. It leaves the reason of the contract's own waiver in place.
- A demotion writes no entry: nothing was waived, so there is nothing to justify.
- Entries for requirements that have left the corpus are dropped, the way the lock prunes
  its own.
- The record is a versioned sidecar, never a new key in `_reqlock.json` — that file is the
  byte-stable cross-repo contract an older seeded engine still reads.
- A sidecar written by a newer schema, or unreadable, loads as no reasons on record rather
  than failing the run.

## Cases
CASE-1 — the reason is recorded beside the hash
  Given  a confirmed contract that changed
  When   `sync --accept-drift "renamed the flag"` runs
  Then   `_driftlog.json` holds that requirement's new hash and that reason

CASE-2 — a bare waiver is recorded with no reason
  Given  the same contract
  When   `sync --accept-drift` runs with no reason
  Then   the entry exists and its reason is null

CASE-3 — a demotion records nothing
  Given  the same contract
  When   `sync` runs without `--accept-drift`
  Then   the requirement is demoted to draft and no `_driftlog.json` is written

CASE-4 — a retired id is pruned
  Given  a drift log holding an id no longer in the corpus
  When   a later waiver is recorded
  Then   that id is gone from the log

CASE-5 — a forward schema fails open
  Given  a `_driftlog.json` whose `_schema` is newer than this engine's
  When   it is loaded
  Then   it reads as an empty record and nothing raises

CASE-6 — accepted code is recorded beside the contract's waiver
  Given  a requirement whose contract was accepted with one reason, and whose code changed since
  When   `sync --accept-drift "same limit, clearer name"` runs
  Then   its entry keeps the contract's hash and reason, and its `code` holds the member key with
         the new hash and the new reason

--------------------


---
id: REQ-DRIFT-1226
status: draft
level: code
layer: feature
owner: Alex
satisfies: [ARCH-DRIFT-003]
---

# A waiver names its requirements

## Description
> One `sync --accept-drift` accepted every changed contract in the repository. Now that it
> accepts changed code too, a reason written for one requirement would also cover changes its
> author never looked at.

Every bullet below is binding.
- `sync --accept-drift REASON --only ID[,ID]` accepts the changed contract and the changed code
  of the requirements it names.
- Any other changed requirement is treated as by a plain `sync`: a changed contract goes back
  to draft, and changed code keeps its baseline.
- `--only` without `--accept-drift`, without an id, or with an id no requirement has exits 2 with
  the reason and writes nothing.
- The Next block and the RM019 message name `--only` with the id.

## Cases
CASE-1 — only the named requirement is accepted
  Given  two confirmed requirements whose code changed
  When   `sync --accept-drift "read" --only A` runs, then `gate --strict`
  Then   the gate reports RM019 for the other requirement and not for A

CASE-2 — an unnamed contract is not accepted
  Given  two confirmed requirements whose contracts changed
  When   `sync --accept-drift "read" --only A` runs
  Then   A stays confirmed and the other goes back to draft

CASE-3 — a wrong call writes nothing
  Given  a requirement whose code changed
  When   `sync --only A` runs, then `sync --accept-drift "read" --only NOPE-X-001`
  Then   both exit 2 with the reason on stderr, and no file under `requirements/` changes

--------------------


---
id: REQ-DRIFT-1103
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-DRIFT-003]
---

# A baseline that exists and cannot be used is named

## Description
> Reading a baseline fails open, so that a repository with none still gates. The same rule
> hid the other case: a baseline that is there and unusable reads as empty, and the drift
> signal it carries is off with nothing saying so. A `null` where a hash belongs was enough
> to turn an edited contract into a pass under `--strict`.
> See [ADR-0074](../../docs/adr/0074-a-baseline-is-checked-and-a-waiver-is-kept.md).

Every bullet below is binding.
- RM016 names a `_reqlock.json` that cannot be read as an object, and one that holds an id
  with no hash: a value that is not text, or is empty.
- RM016 names a `_memberlock.json` that cannot be read as an object, carries another
  schema than this engine reads, or holds anything but `{id: {file: hash}}`.
- A baseline that is absent is first use, and says nothing; reading both still fails open.

## Cases
CASE-1 — a lock entry with no hash is named, and strict fails on it
  Given  a baselined confirmed requirement whose `_reqlock.json` entry is `null`, an empty
         string, a number or a list, and whose contract is then edited
  When   `gate --strict` runs
  Then   it reports RM016 naming the id, as an error, where a real hash reports RM018

CASE-2 — a member lock that cannot be used is named
  Given  a `_memberlock.json` of schema 99, schema 1, none, not JSON, not an object, with
         `members` not an object, with a record that is not an object, or with a hash that
         is not text
  When   `gate --strict` runs
  Then   each reports one RM016 naming `_memberlock.json`, as an error

CASE-3 — an absent or valid baseline says nothing
  Given  a repository with no baseline yet, and then one synced once
  When   `gate --strict` runs on each
  Then   neither reports RM016

CASE-4 — a valid baseline still catches member drift
  Given  a synced requirement whose member file is then edited, its contract untouched
  When   `gate --strict` runs
  Then   it reports RM019


--------------------


---
id: REQ-DRIFT-1104
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-DRIFT-003]
---

# A waiver is not recorded over a log this engine cannot keep

## Description
> Reading the drift log fails open, which is right for a gate. Writing it back from what
> that read returned is not: a log this engine does not understand reads as empty, and the
> next waiver rewrites the file with only itself in it, in an older schema. Every waiver
> already on record, and the reason given for it, is gone.

Every bullet below is binding.
- Before it records a waiver, whether from `--accept-drift` or from an unchanged file under a
  new engine, `sync` and `init` check that `_driftlog.json` can be rewritten without losing
  what it holds. One that is not valid JSON, not an object, of a newer schema than the engine
  writes, or whose `accepted` is not an object cannot.
- When it cannot, nothing is advanced: the run prints the reason, reports it as an
  `INPUT:driftlog` error, exits 1, and leaves `_driftlog.json`, `_reqlock.json` and
  `_memberlock.json` byte for byte as they were, and the requirement's status unchanged.
- An absent log, and one of the schema the engine writes, take the waiver as before; reading
  the log still fails open.

## Cases
CASE-1 — a log this engine cannot keep is not overwritten
  Given  a baselined confirmed requirement with an edited contract, and a `_driftlog.json`
         of schema 2, not JSON, a list, or with `accepted` a list
  When   `sync --accept-drift why` runs
  Then   it exits 1 with `INPUT:driftlog`, the three baseline files are byte for byte what
         they were, and the requirement is still `confirmed`

CASE-2 — an upgrade waiver is refused the same way
  Given  a committed lock holding an older hash for unchanged text, from an older engine, and
         a `_driftlog.json` of schema 2
  When   `sync` runs
  Then   it exits 1 with `INPUT:driftlog` and `_reqlock.json` is unchanged

CASE-3 — an absent or valid log takes the waiver
  Given  an edited confirmed contract, with no `_driftlog.json` and then with one of schema 1
  When   `sync --accept-drift why` runs
  Then   it exits 0, says it accepted the drift, and the log carries the reason `why`
