---
id: ARCH-SHOW-015
status: confirmed
level: architecture
layer: feature
owner: Alex
milestone: v1.14
depends_on: [ARCH-PARSE-001, ARCH-SCAN-002]
satisfies: [SYS-REPORT-105]
---

# Single-requirement dossier

## Description
> To understand one requirement today you open its file, then hunt through other files to
> see what depends on it and which code carries it out. This gathers all of that onto one
> screen: the title and intent, what it promises, what it depends on and what depends on it,
> where it lives in the code, any open questions, and any risk signals. Without it, answering
> "what does this do and where is it?" means cross-referencing several files by hand.

Every bullet below is binding.
- `show <ID>` prints one consolidated, read-only, human-readable view of a single requirement: a header, the full intent, and the contract bullets. [[REQ-SHOW-917]]
- `show` prints dependencies in both directions (the `depends_on` ids and the reverse edges) and the code members grouped by role with their `file:line`. [[REQ-SHOW-918]]
- `show` lists the open `## Verify intent` questions and the risk signals with their advice, reusing the same sources as `findings` and `next`. [[REQ-SHOW-919]]
- `show` returns zero for a known id and a non-zero code with a clear message for an unknown one. [[REQ-SHOW-919]]
- `show --history` adds the requirement's contract revisions, read from git and never stored, each with the clauses and cases it changed. [[REQ-REVISION-1157]]
- `show --history` says where git cannot answer, instead of printing a shorter list that looks complete. [[REQ-REVISION-1158]]
- `sync --history` puts every requirement's revisions in `_map.html` only, and the viewer shows them under the requirement. [[REQ-REVISION-1159]]
- `show` says how many of the requirement's cases have a test, and which have none. [[REQ-SHOW-1201]]

## Cases
CASE-1
  Given  a known id
  When   `show` runs
  Then   it prints the id, status, and layer on the header line and returns zero

CASE-2
  Given  a requirement with a `priority` field
  When   `show` runs
  Then   the priority value appears on the header line; given none, the header carries no
         empty priority segment

CASE-3
  Given  an unknown id
  When   `show` runs
  Then   it prints a "no requirement with id" message and returns a non-zero code

CASE-4
  Given  a requirement that another requirement depends on
  When   `show` runs
  Then   the depender's id appears under "Depended on by"

CASE-5
  Given  a requirement with a tagged member
  When   `show` runs
  Then   the member's role and `file:line` appear under members

CASE-6
  Given  a requirement with an open verify-intent bullet
  When   `show` runs
  Then   that bullet appears and a "None" placeholder bullet does not

## Context
**Terms**
- the intent    the first blockquote in a requirement's body — its WHY.
- a member      a place in the code tagged as belonging to this requirement.
- reverse edge  a requirement that names this one in its own `depends_on`.
- risk signal   a warning the engine derives about a requirement, such as
- "no test links to it", each paired with advice on what to do.

**Notes**
- The view is read-only and never edits the requirement. To change a status, use `confirm`; to change the contract, edit the file.
- The reverse-dependency list is computed by scanning every requirement's `depends_on` on each call. The corpus is small, so this is not cached.

**Example**
<!-- Plain-language story; the Contract + Acceptance above are the precise version. -->
- Ana picks up a ticket touching `ARCH-SCAN-002` and runs `reqmap.py gate --show ARCH-SCAN-002`.
  One screen tells her its status and layer, what it promises, that three other requirements
  depend on it, and exactly which functions and `file:line` locations implement it — so she
  knows what she will affect before changing a thing. When she fat-fingers the id, `show`
  prints "no requirement with id" and exits non-zero, so the typo is caught, not silently passed.

**Current implementation**
- `cmd_show` in `reqmap.py` — looks the id up in the loaded requirements, then prints the header, intent, contract, both dependency directions, members, open verify-intent, and risk signals. It reuses `_bullets`, `_req_title`, `_as_list`, `_risk_signals` and `RISK_ADVICE`, so the view agrees with `next`, `findings`, and the map.


--------------------


---
id: REQ-SHOW-917
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-SHOW-015]
---

# A one-screen header, intent and contract

## Description
> Understanding one requirement used to mean opening its file, then hunting through other
> files for what depends on it and what code carries it out. `show <ID>` is read-only and
> puts the header (id, status, layer and optional fields), the full multi-line intent, and
> the contract bullets on one screen — or says plainly that no such requirement exists.

Every bullet below is binding.
- `show <ID>` prints one consolidated, human-readable view of a single requirement.
- `show` writes nothing. It only reads and prints.
- `show` prints a header line carrying the id, the status and the layer.
- The header appends `priority` after the layer when that field is present, then `milestone`.
- An absent optional field adds no empty segment to the header.
- `show` prints the title and the intent. A WHY spanning several `>` lines is gathered whole,
  never truncated to its first line.
- `show` lists the Contract bullets. When the requirement has no `## Description` section,
  `show` says so instead.

## Cases
CASE-1 — one show call surfaces header, contract, deps, and members together
  Given  a requirement with a Contract bullet, a `depends_on` target, and a tagged member
  When   `show <ID>` runs once
  Then   the single output contains the header, "Contract:", "Depends on:", and "Members
         in code" — no second command needed

CASE-2 — show leaves the requirement file byte-identical on disk
  Given  a requirement file with known content, loaded and passed to `cmd_show`
  When   `show <ID>` runs
  Then   the file's on-disk bytes are unchanged afterward

CASE-3 — the header line carries id, status, and layer
  Given  a known requirement `REQ-X-001` with status `confirmed` and layer `feature`
  When   `show REQ-X-001` runs
  Then   its output contains "REQ-X-001", "confirmed", and "feature", and it returns 0

CASE-4 — a set priority appears on the header line
  Given  a requirement with `priority: must-have`
  When   `show` runs
  Then   "must-have" appears in the first line of the output

CASE-5 — no priority leaves no blank header segment
  Given  a requirement with no `priority` field
  When   `show` runs
  Then   the header line contains no empty "·  ·" segment

CASE-6 — a multi-line WHY blockquote prints in full, not just its first line
  Given  a requirement whose intent is three consecutive `>` lines
  When   `_first_quote` (called by `show`) gathers the intent
  Then   it returns all three lines joined, not only the first

CASE-7 — a requirement with no Description section says so instead of listing bullets
  Given  a requirement body with no `## Description`/`## Contract` section
  When   `show` runs
  Then   under "Contract:" it prints "(none — no '## Description' section)"


--------------------


---
id: REQ-SHOW-918
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-SHOW-015]
---

# Dependencies both ways, and the code members

## Description
> Knowing what a requirement will affect means seeing both what it depends on and what
> depends on it, plus exactly which code implements it. `show` computes the reverse edges by
> scanning every requirement's `depends_on` on each call — the corpus is small enough that
> this needs no cache — and lists members with their verification level when their
> `tested-by:` tag carries one.

Every bullet below is binding.
- `show` prints dependencies in both directions: the `depends_on` ids, and the reverse edges.
- `show` lists the code members grouped by role, each with its `file:line`. When no member is
  tagged, `show` says so.
- `show` prints the verification level beside a member whose `tested-by:` tag carries one.

## Cases
CASE-1 — show lists a reverse dependency under Depended on by
  Given  `REQ-B-002` with `depends_on: [CORE-A-001]`
  When   `show CORE-A-001` runs
  Then   its output contains "Depended on by" and "REQ-B-002"

CASE-2 — a tagged member prints its role and file:line
  Given  a member `("implements", "src/foo.py", 42)` for `REQ-X-001`
  When   `show REQ-X-001` runs
  Then   its output contains "implements" and "src/foo.py:42"

CASE-3 — a levelled tested-by member is annotated with its level
  Given  a `tested-by` member at `t.py:2` whose `levels` mapping marks it `integration`
  When   `show REQ-X-001` runs with that level data
  Then   its output contains "@integration"

CASE-4 — a requirement with no tagged member says so
  Given  `REQ-X-001` with no member in code
  When   `show REQ-X-001` runs
  Then   its output reads "Members in code (0):" followed by "(none tagged)"


--------------------


---
id: REQ-SHOW-919
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-SHOW-015]
---

# Open questions, risk signals, and a caller-visible exit code

## Description
> A dossier is more useful when it also flags what still needs attention: open verify-intent
> questions and risk signals, both drawn from the same source `findings` and `next` use so
> the views can never disagree. And a typo'd id must be caught rather than silently produce
> an empty-looking report, so `show` exits non-zero with a clear message when the id does
> not exist.

Every bullet below is binding.
- `show` lists the open `## Verify intent` questions, using the same filter as
  `findings`, so the "None" placeholder is skipped.
- `show` lists the risk signals with their advice, reusing the same `_risk_signals` source as
  `next` and the Risk tab, so the three never disagree.
- `show --json` prints the same dossier as one JSON object, adding the requirement's
  frontmatter and body; for an unknown id it prints an object carrying `error`.
- `show` returns zero for a known id and a non-zero code for an unknown one, so a typo is
  visible to a caller or to CI.

## Cases
CASE-1 — an open verify-intent bullet shows; the None placeholder does not
  Given  a body with one real verify-intent question and one "None — doc is unambiguous"
         placeholder bullet
  When   `show` runs
  Then   its output contains the real question and omits the placeholder bullet

CASE-2 — show prints a risk signal alongside its advice text
  Given  a requirement whose `_risk_signals(node)` yields at least one signal (e.g.
         `untested`)
  When   `show` runs
  Then   its output contains "Risk signals:" followed by that signal name and the matching
         `RISK_ADVICE` text

CASE-3 — exit code distinguishes a known id from an unknown one
  Given  a known id `REQ-X-001` and an unknown id `NOPE-000`
  When   `show` runs on each
  Then   the known id returns 0 and the unknown id returns 1 with "no requirement with id
         NOPE-000"

CASE-4 — --json carries the dossier and the file
  Given  a known id with a dependency and a member, and an unknown id
  When   `show --json` runs on each
  Then   the first prints one JSON object with its contract, members, frontmatter and body,
         exit 0; the second prints an object with `error`, exit 1

---
id: REQ-REVISION-1157
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-SHOW-015]
---

# A revision is a contract change, read from git

## Description
> Today you edit a requirement, tomorrow someone asks what it used to say. The answer is
> already in git; what is missing is a way to read it as the requirement's own history
> rather than as the file's. Counting only contract changes keeps a reworded explanation
> or a neighbour's edit from looking like a new version.

Every bullet below is binding.
- A revision is a change of the requirement's `binding_hash` along the first-parent
  history of its file. An edit to the intent quote, the Context, the frontmatter or
  another block in the same file is not one.
- A contract that returns to an earlier wording is a new revision, not the old one again.
- Each revision lists the units it removed and added against the revision before it. A
  unit is one clause bullet, one bold group label or one case, its continuation lines
  joined.
- The file is followed across renames and moves.
- Nothing is stored: no lock, map, sidecar or frontmatter field is written.

## Cases
CASE-1 — an edit outside the contract is not a revision
  Given  a committed requirement, then a commit changing only its intent quote and one
         changing another block in the same file
  When   its history is read
  Then   it has one revision

CASE-2 — a contract that returns to an earlier wording counts again
  Given  commits whose contracts read A, A, B, A
  When   its history is read
  Then   it has three revisions

CASE-3 — a revision names the clause it changed
  Given  a committed requirement whose one clause is then reworded
  When   its history is read
  Then   the second revision removes the old wording and adds the new one

CASE-4 — a moved file keeps its earlier revisions
  Given  a requirement with two contract revisions whose file is then moved to another
         directory
  When   its history is read
  Then   it still has two revisions

CASE-5 — reading the history writes nothing
  Given  a repository with committed requirement, lock and map files
  When   `gate --show ID --history` runs
  Then   `git status --porcelain` prints the same before and after

---
id: REQ-REVISION-1158
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-SHOW-015]
---

# The history says where git cannot answer

## Description
> A history that silently starts late is worse than none: the reader takes the first
> entry as the requirement's birth. A shallow CI clone, an id renamed inside a file and a
> file born while its predecessors were deleted all look like a short, complete list
> unless the tool says otherwise.

Every bullet below is binding.
- `gate --show ID --history` prints the dossier, then the revisions newest first, each
  with its date, commit, subject (a merge's pull request title instead of its merge
  line), status and removed/added units.
- In a shallow clone, outside a git work tree, or for a file with no commit, it prints
  `History: unavailable (<reason>)` and numbers no revision.
- When the id first appears in a file that already existed, it prints
  `trail ends at <sha>: <id> is not in this file before it`, with the ids gone from the
  file in that commit.
- When the file was created in a commit that deleted requirement files beside it, it
  prints `trail ends at <sha>: the file was created here`, with those files, ones sharing
  the requirement's trailing number first.
- When the working tree's contract differs from the last revision, it says so.
- `--json` carries the same history under `history`. The exit code is the one `--show`
  returns: what git cannot answer never changes it.

## Cases
CASE-1 — a shallow clone is named, not numbered
  Given  a depth-1 clone of a repository whose requirement has two revisions
  When   `gate --show ID --history` runs
  Then   it prints `History: unavailable (shallow clone)`, no `r1`, and exits 0

CASE-2 — an id renamed inside its file ends the trail visibly
  Given  a file whose block was committed as `REQ-X-001`, then renamed to `ARCH-X-001`
  When   the history of `ARCH-X-001` is printed
  Then   it shows `trail ends at` that commit and names `REQ-X-001`

CASE-3 — a file born beside deleted ones names them
  Given  a commit that deletes `requirements/REQ-Y-002.md` and creates
         `requirements/ARCH-Y-002.md`, with contents git does not pair as a rename
  When   the history of `ARCH-Y-002` is printed
  Then   it shows `the file was created here` and names `REQ-Y-002`

CASE-4 — an uncommitted contract edit is reported
  Given  a committed requirement whose clause is then edited and not committed
  When   `gate --show ID --history` runs
  Then   it prints that the working tree differs from the last revision

CASE-5 — the JSON form carries the history and keeps the exit code
  Given  a committed requirement and an unknown id
  When   `gate --show ID --history --json` runs on each
  Then   the first prints an object whose `history.revisions` has one entry and exits 0;
         the second prints an object with `error` and exits 1

---
id: REQ-REVISION-1159
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-SHOW-015]
---

# The map shows the history when asked

## Description
> A reader who browses the map should not need a terminal to see how a requirement
> changed. But a history in the committed map would make it stale on every commit that
> touches a contract, and walking git for every id on every `sync` costs half a minute.
> So it is asked for, and it lands only in the page that is never committed.

Every bullet below is binding.
- `sync --history` writes each requirement's history, the same record
  `gate --show ID --history --json` carries, under `revisions` in `_map.html`.
  `_map.json` never carries it, and a `sync` without the flag reads no history.
- The whole corpus is read with one `git log` per requirement file and one
  `git cat-file --batch` for every blob, and each id's history equals the one
  `gate --show ID --history` prints.
- The viewer shows a requirement's history in its spec, newest revision first and open,
  each with the units it removed and added, the trail end with the files or ids that left,
  an uncommitted edit, or why the history is unavailable.
- A page built without `--history` shows no history section.

## Cases
CASE-1 — the history lands in the page, not the committed map
  Given  a committed requirement in a git repository
  When   `sync --history` runs
  Then   `_map.html` carries `revisions` with that id and `_map.json` has no `revisions` key

CASE-2 — a plain sync reads no history
  Given  the same repository
  When   `sync` runs without `--history`
  Then   `_map.html` carries no `revisions`

CASE-3 — the corpus history equals each id's own
  Given  a file holding two requirements with different edits over three commits
  When   the corpus history is read
  Then   each id's record equals the one `requirement_history` returns for it

CASE-4 — the viewer shows the revisions newest first
  Given  a map whose requirement has two revisions, a trail end and an uncommitted edit
  When   its spec renders
  Then   r2 comes before r1 and is open, the removed and added units show, the trail end
         names the file that left, and the uncommitted edit is said

CASE-5 — a page without history shows none
  Given  a map with no `revisions`
  When   a spec renders
  Then   it has no history section

---
id: REQ-SHOW-1201
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-SHOW-015]
---

# The dossier says how much of a requirement is tested

## Description
> `tested-by: file, line 1` reads like a tested requirement when half of its cases have no
> test. The worklist counts cases, but only for confirmed requirements without an exemption, and
> a reader opens the dossier of a draft just when that is unknown.

Every bullet below is binding.
- `gate --show ID` prints how many of the requirement's automatable cases a `# verifies:` tag
  names, of how many, for how many rules, and the labels of the others. It does so at any
  status, with or without `test_exempt`. A requirement that owes no code gets no such line.
- When a test is linked and names no case, it prints the tag to add.
- When `test_exempt` has a value and a test is linked, it says so, with the reason. That is
  advice: no exit code changes.
- The advice for a draft asks to link tests only when none is linked and there is no
  `test_exempt`. The map gives the same advice.
- `--json` carries the count as `cases` and the contradiction as `exempt_yet_tested`.

## Cases
CASE-1 - a draft with one case of three tested
  Given  a draft with three cases, `test_exempt`, and a linked test that names CASE-1
  When   its dossier is printed
  Then   it says 1 of 3, names the other two, and says that it is exempt yet tested

CASE-2 - a linked test that names no case
  Given  a draft with two cases and a `tested-by` line on a file without `verifies:` tags
  When   its dossier is printed
  Then   it says 0 of 2 and prints the tag for the first case

CASE-3 - the advice for a draft
  Given  three drafts: one with a linked test, one with `test_exempt`, one with neither
  When   each dossier is printed
  Then   only the third is told to wire its tests
