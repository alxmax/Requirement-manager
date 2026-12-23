---
id: ARCH-RETIRE-064
status: deprecated
level: architecture
layer: feature
owner: Alex
priority: should-have
milestone: v4.0
depends_on: [ARCH-PARSE-001, ARCH-SCAN-002, ARCH-DRIFT-003, REQ-MODULEFILE-056]
satisfies: [SYS-GATE-102]
---

# Taking a requirement out of service

## Description
> Deleting a requirement is the operation nobody documents and everybody does badly: the file
> goes, the tags stay, and the next gate reports dangling tags in code whose purpose is now
> unrecorded. `retire` inverts that order — it states the blast radius first, refuses while
> anything still depends on the requirement, and only then removes what it can remove
> deterministically. Deprecating is the default because it is reversible.

Every bullet below is binding.
- `retire` reports everything that points at the requirement before anything is changed: dependents, children, members, prose references, and the files where it is the only tagged requirement. [[REQ-RETIRE-960]]
- `retire` deprecates by default, refuses while dependents or children exist unless forced, and never writes without `--apply`. [[REQ-RETIRE-961]]
- `retire --delete` removes the requirement block, its lock entries and its membership tags — never a function body. [[REQ-RETIRE-962]]
- `retire` takes a whole class out in one call, ordered from the graph and guarded once; a pointer from a deprecated requirement, or from one retired in the same call, never blocks. [[REQ-RETIRE-963]]
- A retirement that fails says so, and stops the batch, before anything after it is written. [[REQ-RETIRE-1130]]

## Cases
CASE-1 — the plan comes before the change
  Given  a requirement with members
  When   `retire` runs without `--apply`
  Then   the blast radius is printed and no file changes

CASE-2 — a dependent stops the operation
  Given  a requirement another one depends on
  When   `retire --apply` runs without `--force`
  Then   it refuses, names the dependent, and exits 1

CASE-3 — deprecating keeps the code working
  Given  a confirmed requirement with an implementing member and no dependents
  When   `retire --apply` runs
  Then   its status becomes deprecated and its tags are untouched

CASE-4 — a class retires as one operation
  Given  two requirements where the second declares `depends_on` on the first
  When   `retire` runs on both at once
  Then   one plan is printed, the dependent is ordered first, and neither blocks the other


---
id: REQ-RETIRE-960
status: deprecated
level: code
layer: feature
owner: Alex
milestone: v4.2
satisfies: [ARCH-RETIRE-064]
---

# The blast radius of a retirement

## Description
> What makes a deletion safe is knowing, before it happens, what was pointing at the thing.
> The engine can compute every one of those pointers exactly, and separating exclusive files
> from shared ones is what turns "delete the code too" from a guess into a list.

Every bullet below is binding.
- The plan names the requirements that declare `depends_on` on this id, and those that declare
  `satisfies` it.
- The plan lists every member of the requirement with its role and location.
- The plan separates files where this was the only tagged requirement from files shared with
  other requirements.
- The plan names the requirements whose prose carries a `[[<id>]]` reference to it.
- The plan names the dependencies this requirement was the last consumer of, since
  `depends_on` runs consumer to foundation and nothing else reports a capability that
  has just lost its only caller.
- Computing the plan changes nothing.

## Cases
CASE-1 — dependents and children are named
  Given  requirement B depending on A and requirement C satisfying A
  When   the plan for A is computed
  Then   it names B as a dependent and C as a child

CASE-2 — exclusive and shared files are separated
  Given  A tagged in one file alone and in one file it shares with B
  When   the plan for A is computed
  Then   the first file is listed as exclusive and the second as shared

CASE-3 — a prose cross-reference is found
  Given  requirement D whose Description carries `[[A]]`
  When   the plan for A is computed
  Then   D is named as a referencing requirement

CASE-4 — a dependency left with no consumer is named
  Given  A depends on E, and no other requirement depends on E
  When   the plan for A is computed
  Then   E is named as left with no consumer

---
id: REQ-RETIRE-961
status: deprecated
level: code
layer: feature
owner: Alex
milestone: v4.2
satisfies: [ARCH-RETIRE-064]
---

# Deprecating, refusing, and never writing by accident

## Description
> The safe default matters more here than anywhere else in the engine: this is the one
> command whose mistake is measured in lost work. So it reports by default, refuses while
> anything still points at the requirement, and prefers the reversible half of the operation.

Every bullet below is binding.
- Without `--apply` nothing is written, and the output says so.
- With dependents or children present, `retire` refuses and exits 1 unless `--force` is given.
- A dependent or child that is already `deprecated` does not count as a blocker: it is out of
  service and exempt from every gate, so its pointer cannot make a retirement unsafe.
- `--apply` without `--delete` sets the requirement's status to deprecated and leaves its code
  and tags untouched.
- `--apply` refuses on a working tree with uncommitted changes unless `--force`, so the
  retirement is one reviewable diff.
- An unknown id exits 1.
- With `--json`, stdout is one JSON document, a refusal included.

## Cases
CASE-1 — the default run writes nothing
  Given  any requirement
  When   `retire <ID>` runs
  Then   the requirement file is byte-identical afterwards

CASE-2 — force overrides the dependent refusal
  Given  a requirement with one dependent
  When   `retire --apply --force` runs
  Then   the retirement proceeds

CASE-3 — deprecation is a status change and nothing else
  Given  a confirmed requirement with members and no dependents
  When   `retire --apply --force` runs
  Then   its frontmatter reads `status: deprecated` and its member tags are unchanged

CASE-4 — a deprecated dependent does not block
  Given  a requirement whose only dependent already reads `status: deprecated`
  When   `retire --apply` runs without `--force`
  Then   the retirement proceeds

CASE-5 — `--json` keeps stdout one document
  Given  a confirmed requirement, then the same repository with uncommitted changes
  When   `retire --apply --json` runs on each
  Then   stdout parses as JSON both times, the second naming the refusal under `refused`

CASE-6 — a refusal and an unknown id exit 1
  Given  a requirement with one live dependent, and separately an id no requirement has
  When   `retire --apply` runs on each without `--force`
  Then   both exit 1, and the requirement file is unchanged

---
id: REQ-RETIRE-962
status: deprecated
level: code
layer: feature
owner: Alex
milestone: v4.2
satisfies: [ARCH-RETIRE-064]
---

# Deleting a requirement without deleting meaning

## Description
> A deletion that leaves tags behind produces dangling-tag errors; one that rips out code
> destroys work. The engine takes exactly the half it can do without understanding the code:
> the requirement, its baseline, and the tag tokens. The other half is a list, handed over.

Every bullet below is binding.
- `--delete` removes the requirement's block from its file, and removes the file itself when it
  held only that requirement.
- `--delete` removes the requirement's entry from the contract lock and from the member sidecar.
- `--delete` strips `implements:`, `tested-by:` and `verifies:` tokens for that id from the
  files that carry them; a comment line that held only that tag is removed, a line carrying
  other tags keeps them.
- In a tag naming several ids, such as `implements: A, B`, only that id and one comma go;
  the tag keeps the other ids, read with the scanner's own grammar.
- No function body, class or file of source code is removed on the strength of a tag.
- The files where the tag was exclusive are reported as code nothing points at any more.
- `--delete` refuses a requirement read from a `text`, `html`, `csv` or `json` source, naming
  the file, before any tag is stripped, in the plan-only run too; `--force` does not override
  it. An `md` source holds native blocks and is cut like any other.

## Cases
CASE-1 — a module file keeps its other requirements
  Given  a file holding requirements A and B
  When   A is deleted
  Then   the file still holds B, byte-identical, and A is gone

CASE-2 — a tag line goes, a shared line survives
  Given  one line carrying only `# implements: A` and one carrying `# implements: A  # implements: B`
  When   A is deleted
  Then   the first line is removed and the second keeps `# implements: B`

CASE-3 — the lock forgets the requirement
  Given  a lock holding an entry for A
  When   A is deleted
  Then   the lock no longer carries that entry

CASE-4 — code is never removed on the strength of a tag
  Given  a file whose only tag was A's, carrying a function body
  When   A is deleted
  Then   the function body is still there and the file is named as now-unreferenced

CASE-5 — a tag naming several ids keeps the others
  Given  a line carrying `# implements: W, A, Y`
  When   A is deleted, or W, or Y
  Then   the line keeps the tag with the two other ids, and no id but the deleted one is lost

CASE-6 — a source file is never deleted for one requirement
  Given  a CSV source of three requirements, each tagged in code
  When   `retire --delete` runs on one, with and without `--apply`, and with `--force`
  Then   it exits 1 naming the CSV file, and the file and every tag are unchanged


---
id: REQ-RETIRE-963
status: deprecated
level: code
layer: feature
owner: Alex
milestone: v6.3
satisfies: [ARCH-RETIRE-064]
---

# Retiring a class in one operation

## Description
> A class of requirements — twelve test suites that stopped being separate capabilities —
> is one decision, so it should cost one operation. Retired one at a time it cost twelve:
> each step was refused because of the step before it, and the clean-tree guard then asked
> for a commit between every pair. The two safeguards cancelled each other out on exactly
> the case they exist for.

Every bullet below is binding.
- `retire` accepts one id or many, and reports the aggregated blast radius before writing.
- A batch is retired in an order computed from the graph: a requirement goes only after
  everything inside the batch that declares `depends_on` or `satisfies` on it has gone.
- A pointer from another member of the same batch does not block the retirement; the order
  is what makes it safe.
- The working tree is checked once for the whole batch, and one `--apply` performs it.
- The corpus is re-read between steps, so retiring one requirement cannot cut the wrong
  lines out of a module file that holds the next one.
- A cycle inside the batch leaves its members at the end of the order rather than dropping
  them from it.
- A single id behaves exactly as before: the same printed plan and the same `--json` document.

## Cases
CASE-1 — the order puts the consumer first
  Given  requirements A and B, where B declares `depends_on: [A]`
  When   `retire` runs on A and B together
  Then   the printed order names B before A

CASE-2 — batch members do not block each other
  Given  the same pair
  When   `retire --apply` runs on both without `--force`
  Then   both are retired and nothing is refused

CASE-3 — one working-tree check for the batch
  Given  a dirty working tree
  When   `retire --apply` runs on two requirements without `--force`
  Then   it refuses once and neither requirement is changed

CASE-4 — a single id is unchanged
  Given  one requirement nothing points at
  When   `retire` runs on it alone
  Then   the output carries no batch ordering line

CASE-5 — a cycle inside the batch loses no member
  Given  requirements A and B, each declaring `depends_on` on the other
  When   the order of the batch A and B is computed
  Then   it holds both

CASE-6 — two requirements of one module file are both cut, and nothing else
  Given  a module file holding A, B and C, in that order
  When   `retire --delete --apply` runs on A and B together
  Then   the file holds C exactly as it was, and neither A nor B

---
id: REQ-RETIRE-1130
status: deprecated
level: code
layer: feature
owner: Alex
satisfies: [ARCH-RETIRE-064]
---

# A retirement that fails says so and stops

## Description
> `retire --apply` reported a deletion as applied when the requirement's block was still in its
> file, dropped its lock entries anyway, ignored a file it could not write, and went on to the
> next requirement in the batch, which is the base of the one that failed. It also cut a tag's
> text out of a string literal, as if every match were a tag.

Every bullet below is binding.
- `--delete` cuts a tag only where the scanner reads one: a tag's text inside a string literal,
  a fenced example or a backtick span stays as written.
- A member file that cannot be read or written makes the retirement fail; the requirement and
  its lock entries stay.
- A block that cannot be removed makes the retirement fail; its lock entries stay.
- `applied` is true only when the tags, the block and the lock entries are all gone.
- A failed step exits 1 and stops the batch: no later requirement is retired.
- Stripping a tag rewrites a member file that is not UTF-8 with every other byte unchanged.

## Cases
CASE-1 — a string literal survives
  Given  a member line `s = "# implements: X"  # implements: X`, and the same in a `.ts`
         member written `const s = 'implements: X';  // implements: X`
  When   `retire --delete --apply` retires X
  Then   the literal keeps its text and only the comment tag goes

CASE-2 — a block that cannot be removed is not reported as applied
  Given  a requirement whose block removal fails
  When   `retire --delete --apply` runs
  Then   it exits 1, `applied` is not true, and the lock entry is still there

CASE-3 — a file that cannot be written fails the step
  Given  a member file that cannot be written
  When   `retire --delete --apply` runs
  Then   it exits 1 and the requirement block is still in its file

CASE-4 — the batch stops at the first failure
  Given  a batch of two where the first retirement fails
  When   `retire --delete --apply` runs on both
  Then   the second is not attempted and the exit code is 1

CASE-5 — an HTML-comment tag is still cut
  Given  a Markdown member carrying `<!-- implements: X -->` on its own line
  When   `retire --delete --apply` retires X
  Then   the line is gone and the next gate reports no dangling tag

CASE-6 — a member file that is not UTF-8 keeps its bytes
  Given  a tagged member holding the byte `0xE9`
  When   `retire --delete --apply` retires the requirement
  Then   it exits 0, the tag is gone and the byte is still there
