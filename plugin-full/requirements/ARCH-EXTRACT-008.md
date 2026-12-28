---
id: ARCH-EXTRACT-008
status: confirmed
level: architecture
layer: feature
owner: Alex
milestone: v1.06
depends_on: [ARCH-SCAN-002]
satisfies: [SYS-READ-103]
---

# Legacy extraction

## Description
> When an existing project has lots of code but no requirements written down, this gives you
> a running start: it reads each untagged file and writes a rough draft requirement for it,
> clearly marked as a draft so no one mistakes a guess for a settled decision. Without it,
> someone would have to sit down and describe every existing capability from scratch before
> the tool was useful on an older project. Spec and prompt documents get the same treatment
> from the companion capability [[ARCH-PROSE-024]].

Every bullet below is binding.
- `draft` walks every untagged scannable code file, skipping tests, tagged files and `.reqmapignore`-matched ones. [[REQ-EXTRACT-849]] details the behaviour.
- `draft` proposes one `requirements/DRAFT-*.md` per remaining file, marked `status: draft` with an empty contract for the author to write. [[REQ-EXTRACT-850]] details the behaviour.
- `draft` assigns a cheap risk score from `TODO`/`FIXME`/`HACK`/`XXX` markers, suppressions and file size, and never overwrites an existing draft. [[REQ-EXTRACT-851]] details the behaviour.
- Extraction drafts all three specification rungs and marks every one it invented, so a corpus starts as a pyramid the author corrects rather than a flat list. [[REQ-EXTRACT-981]] details the behaviour.
- Extraction links each source file to the draft it produced by writing that file’s membership tag into it, reversibly, so a stub never ships with zero members. [[REQ-INITTAG-1008]]
- `draft` asks at most one question per file, about the first line where the scan finds a marker, a suppression, a swallowed error, an unnamed number or unreachable code, and lists the other lines as notes. [[REQ-EXTRACT-1099]]
- A C or C++ file gets the same parsed signals as Python, read inside each definition, and a file the reader cannot follow says so. [[REQ-EXTRACT-1142]]
- A Python draft asks which value is meant when one dictionary repeats a key. [[REQ-EXTRACT-1165]]
- A later `init` lists the draft of a new file in its directory's architecture draft, while that parent's Description holds nothing but links. [[REQ-EXTRACT-1216]]

## Cases
CASE-1
  Given  an untagged `.py`/`.js`/`.ts`/`.c`/`.cpp` file
  When   `draft` runs
  Then   it yields one `DRAFT-*` draft

CASE-2
  Given  a file already carrying a member tag
  When   `draft` runs
  Then   the file is skipped

CASE-3
  Given  a file matching a `.reqmapignore` pattern
  When   `draft` runs
  Then   the file is skipped (no draft proposed for it)

CASE-4
  Given  a file containing `TODO`/`FIXME`
  When   `draft` runs
  Then   it scores higher risk and is flagged `REVIEW`

CASE-5
  Given  an existing draft and same-basename files in different dirs
  When   `draft` re-runs
  Then   the draft is not overwritten and the basenames do not collide

CASE-6
  Given  an untagged `.py` file with a module docstring and two top-level functions
  When   `draft` runs
  Then   its proposal's WHERE section names both signatures, and its Contract holds no clause

## Context
**Terms**
- a member tag  a comment naming the requirement a piece of code belongs to.
- a draft       a `requirements/DRAFT-*.md` file: a guess at what a file does,
- marked so nobody mistakes it for a settled decision.
- the risk score  a cheap number saying how suspect a file looks, used only to
- decide whether a human should read the draft first.

**Notes**
- `draft` cannot recover intent; prefer `plan` (read-only plan) before authoring.
  The draft body uses the same Contract/Acceptance section names as a real requirement so a
  promoted draft needs no reshaping.
- Prose (`.md`/`.html`) classification and drafting is a separate capability —
  [[ARCH-PROSE-024]] — running under the same `draft` command.
- The drafted file types (`.py`/`.js`/`.ts`/`.c`/`.cpp`) are deliberately narrower than the
  gate's full scan set (which also enforces tags in `.go`/`.rs`/`.tsx` and more): drafting
  targets mainstream source, while the gate enforces tags wherever they appear.

**Example**
<!-- Plain-language story; the Contract + Acceptance above are the precise version. -->
- Ana runs `draft` on a brownfield repo. For each untagged source file it drops a
  `DRAFT-*.md` capturing what the file appears to do; one file full of `TODO` and `FIXME`
  markers scores higher risk and is flagged `REVIEW`. The engine's own `reqmap.py` is in
  `.reqmapignore`, so it is skipped — leaving Ana a pile of starting points to promote
  into real requirements.

**Current implementation**
- `cmd_extract`, `_draft_id`, `_risk` in `reqmap.py`.


--------------------


---
id: REQ-EXTRACT-849
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-EXTRACT-008]
---

# Which files draft walks

## Description
> Drafting every file in a repo would bury real gaps under noise, so `draft` only walks
> scannable code files that carry no member tag yet and are not excluded by
> `.reqmapignore` — the same ignore file `scan` respects, which is how the engine's own
> vendored `reqmap.py` stays out of its own drafts.

Every bullet below is binding.
- `draft` walks every untagged scannable code file — the extensions and basenames the
  scan reads — plus prose in the capability bucket.
- `draft` skips a file that already carries a member tag.
- `draft` skips a test file. The file names a behaviour some other code has, so a draft of
  its own would describe nothing.
- `draft` honors `.reqmapignore`, the same fnmatch globs `scan` respects.
- A file matching an ignore pattern is never drafted — notably the vendored
  `scripts/reqmap.py` engine itself.

## Cases
CASE-1 — draft proposes a file for every untagged scannable extension
  Given  an untagged `.py` file and an untagged `.rs` file, both scannable extensions
  When   `draft` runs
  Then   it proposes one `DRAFT-*.md` for each

CASE-2 — draft skips a file already carrying a member tag
  Given  a `.py` file carrying `# implements: AUTH-LOGIN-001`
  When   `draft` runs
  Then   no `DRAFT-*.md` is proposed for that file

CASE-3 — draft skips a file matched by .reqmapignore
  Given  an untagged file matching a `.reqmapignore` glob pattern
  When   `draft` runs
  Then   no `DRAFT-*.md` is proposed for that file — notably the vendored
         `scripts/reqmap.py` engine itself

CASE-4 — a test file gets no draft
  Given  an untagged `core/app.py` and an untagged `tests/test_app.py`
  When   `draft` runs
  Then   it proposes one draft, for `core/app.py`, and no architecture draft for `tests/`


--------------------


---
id: REQ-EXTRACT-850
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-EXTRACT-008]
---

# Writing one draft proposal per file

## Description
> A draft must never be mistaken for a settled decision, so each proposal is written
> `status: draft` with an empty contract, opening the same way `new` scaffolds a real
> requirement so promoting it later needs no reshaping. Ids are path-aware, so two files
> sharing a basename in different folders never collide.

Every bullet below is binding.
- `draft` proposes one `requirements/DRAFT-*.md` per remaining file.
- Every proposal carries `status: draft`. Its body holds no placeholder line: a section
  nobody has written is empty, under a comment saying what belongs there.
- A proposal asks at most one question, and only one that names something in the file. It
  captures observed behavior, and never canonizes intent or correctness.
- A proposal's Contract section opens with "Every bullet below is binding.",
  matching what `new` scaffolds, so promoting a draft needs no reshaping.
- `draft` creates the requirements directory if it is absent.
- Draft ids are path-aware, so two files sharing a basename do not collide.

## Cases
CASE-1 — draft writes one proposal file per remaining source file
  Given  two untagged, unignored source files
  When   `draft` runs
  Then   it writes two distinct `requirements/DRAFT-*.md` files

CASE-2 — a fresh proposal is marked draft and holds no placeholder
  Given  an untagged source file, a directory for it and an untagged prompt file
  When   `draft` runs
  Then   every file it writes reads `status: draft`, none contains `TODO`, and none holds
         more than one open question

CASE-3 — a proposal's Contract opens exactly like new's scaffold
  Given  a fresh `draft` proposal and a requirement scaffolded by `new`
  When   both Contract sections are compared
  Then   both open with "Every bullet below is binding."

CASE-4 — draft creates a missing requirements directory
  Given  a repo with no `requirements/` directory yet
  When   `draft` runs
  Then   `requirements/` is created and the proposals are written into it

CASE-5 — draft ids stay unique across same-named files in different folders
  Given  `src/a/util.py` and `src/b/util.py`, both untagged
  When   `draft` runs
  Then   it writes two proposals with distinct ids, one per path


--------------------


---
id: REQ-EXTRACT-851
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-EXTRACT-008]
---

# Scoring risk and capturing an authoring hint

## Description
> Not every draft needs the same scrutiny, so `draft` scores each file cheaply from
> `TODO`/`FIXME`/`HACK`/`XXX` markers, suppressions and size, routing riskier files to
> `REVIEW`. When the language has a parser, it also records the file's docstring and
> top-level signatures under WHERE as a hint for the human — never as a Contract line,
> since the Contract stays empty until a person writes it.

Every bullet below is binding.
- `draft` assigns a cheap risk score from `TODO`/`FIXME`/`HACK`/`XXX` markers,
  suppressions and file size.
- `draft` routes a score of 2 or more to `REVIEW`, and any lower score to
  `auto-baseline`.
- Re-running `draft` never overwrites an existing draft.
- A code proposal's WHERE section lists the file's observed surface — the module
  docstring's first line and its top-level signatures — when the language has a parser.
- That surface is an authoring hint under WHERE, never a Contract line. The Contract
  stays empty until a human writes it.

## Cases
CASE-1 — a marker-heavy file scores as higher risk
  Given  an untagged file containing `TODO`, `FIXME` and a suppression comment
  When   `draft` runs
  Then   its proposal carries a higher risk score than a clean file of the same size

CASE-2 — the risk score routes the proposal's status hint
  Given  one file scoring 2 and one file scoring 0
  When   `draft` runs
  Then   the first proposal is flagged `REVIEW` and the second `auto-baseline`

CASE-3 — re-running draft leaves an existing proposal untouched
  Given  a `DRAFT-*.md` written by an earlier `draft` run, since hand-edited
  When   `draft` runs again over the same file
  Then   the existing proposal's content is unchanged

CASE-4 — a Python proposal's WHERE names the docstring and top-level signatures
  Given  an untagged `.py` file with a module docstring and two top-level functions
  When   `draft` runs
  Then   the proposal's WHERE section names the docstring's first line and both function signatures

CASE-5 — the extracted surface never leaks into the Contract
  Given  the same `.py` file's proposal, whose WHERE lists two function signatures
  When   the proposal's Contract section is inspected
  Then   it holds no clause, unchanged by what WHERE captured

CASE-6 — a language with no parser gets no surface
  Given  an untagged `.go` file, a language the engine has no parser for
  When   `draft` runs
  Then   its proposal carries no observed surface at all, rather than an empty one

---
id: REQ-EXTRACT-981
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v6.3
satisfies: [ARCH-EXTRACT-008]
---

# The three rungs extraction drafts

## Description
> The tool's premise is a pyramid — a need, satisfied by capabilities, satisfied by
> behaviour groups — and extraction produced the opposite: one flat draft per file. The
> three rungs are not equally knowable from source, so the engine asserts the one it can
> know, proposes the one it can only guess from a directory, and refuses to guess the one
> that is not in the code at all. What it invented, it marks. See
> [ADR-0030](../../docs/adr/0030-the-engine-drafts-the-pyramid.md).

Every bullet below is binding.
- A draft extracted from a source file carries `level: code`. A draft describes that file's behaviour, so the rung is asserted rather than inferred.
- Each source directory that produced at least one code draft gets one architecture draft, whose id is built from the last two path segments and whose body states that a directory is not a capability.
- When the earlier drafts of a directory (`level_source: auto`) all satisfy one architecture requirement, a new draft of that directory satisfies it too, whatever its id and whichever file holds it. No other architecture draft is written for the directory.
- When they satisfy several, `init` uses the id built from the directory and prints a note that names the parents it found and the id it used.
- `init` prints the id of each existing parent that gets new drafts.
- Every code draft declares `satisfies:` its directory's architecture draft, and every architecture draft declares `satisfies:` the system placeholder.
- One `level: system`, `layer: need` placeholder is written when the run writes an architecture draft and no requirement holds the placeholder's id, titled so a reader sees it is a hole the engine refused to fill.
- Everything extraction writes about the level axis carries `level_source: auto`, the parallel of `owner: auto`, so a rung the engine invented stays distinguishable from one a human decided.
- Every node extraction mints is `status: draft`, which the gate never enforces, and an existing file of the same id is never overwritten; the one change `init` makes to it is the link [[REQ-EXTRACT-1216]] describes.
- An architecture or system draft given more children than its level's `LINT_FANOUT_BANDS` ceiling is named in one `note:` line that says to split it by area, because the lint never reads a draft.

## Cases
CASE-1 — the asserted rung
  Given  a repo with one untagged source file
  When   `init` runs
  Then   the file's draft carries `level: code` and `level_source: auto`

CASE-2 — the proposed rung
  Given  a repo whose code sits in two directories
  When   `init` runs
  Then   two architecture drafts exist, each satisfied by the code drafts of its own directory

CASE-3 — the refused rung
  Given  the same repo
  When   `init` runs
  Then   exactly one `layer: need` placeholder exists, every architecture draft satisfies it, and its title says a human must name it

CASE-4 — nothing is overwritten
  Given  a corpus already carrying an architecture draft for a directory, and no new file in it
  When   `init` runs again
  Then   that file is left byte-identical and no duplicate is written

CASE-5 — a flat repo is told its one directory is past the band
  Given  31 source files in the repository root, and separately one file in `src/`
  When   `init` extracts drafts from each
  Then   the first names `ARCH-ROOT-001` with 31 children over the architecture ceiling of 30; the second prints no note

CASE-6 — a renamed parent keeps its directory
  Given  `init` drafted `src/a.py`, and the author renamed `ARCH-SRC-001` to `ARCH-TAKE-PAYMENT-001`, in its file and in the draft's `satisfies:`
  When   `src/b.py` is added and `init` runs again
  Then   the new draft satisfies `ARCH-TAKE-PAYMENT-001`, no `ARCH-SRC-001` is written, and `init --plan` had named the same parent

CASE-7 — a directory with two parents
  Given  the two drafts of `src/` satisfy `ARCH-PAY-001` and `ARCH-REFUND-001`
  When   `src/c.py` is added and `init` runs again
  Then   its draft satisfies `ARCH-SRC-001`, and a note names the two parents and that id

## Context
**Notes**
- The directory names will often be wrong: measured on this repo before the decision, directory inference proposes capabilities called `scripts` and `app/src/lib`. That is why the architecture node is a `draft` whose own body tells the reader to rename, merge or delete it. A wrong name that says it is a guess is recoverable; a wrong name that looks decided is not.
- `level_source: auto` is the only part of ADR-0030 that reaches a consumer — the ADR set is not shipped inside `plugin-full/`. It is therefore the load-bearing half of the record, not an annotation on it.


--------------------


---
id: REQ-INITTAG-1008
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v7.10
satisfies: [ARCH-EXTRACT-008]
---

# The draft and its source are linked in the same run

## Description
> `init` wrote the requirement stub and left the source file untagged, so the two never met:
> the stub had zero members, the file stayed in the untagged bucket forever, and
> `gate --risk` kept proposing the `init` that had already run. A consumer deleted eleven
> such orphan stubs by hand, then four more the same day, before anyone noticed the loop.
> The engine already writes into source in the other direction — `init --wipe` strips these
> very tags — so the boundary was never the objection.

Every bullet below is binding.
- For every draft it writes from a source file, `init` inserts that file's membership tag
  into the file, as `implements:`.
- `init` leaves a test file as it is: no draft, no tag. It reports how many it left, and
  that the author adds `tested-by: <ID>` where one verifies a requirement.
- The tag is spelled with the line-comment form of the file's own type, and a file type
  with no known comment form is skipped and reported rather than guessed at.
- A line the language requires first — shebang, XML or HTML preamble, `@charset` — stays
  first, and a UTF-8 BOM stays the file's first bytes.
- The file's own line endings survive the insertion; a CRLF file does not become LF.
- A file that already carries any membership tag is never given a second one, and a file
  the scan cannot decode is never rewritten.
- `init --wipe` removes a tag that was the whole line without leaving a blank line behind,
  so repeating wipe-then-init is a fixed point rather than growing the file a line at a
  time.
- `init` reports how many of the sources it drafted it managed to link.

## Cases
CASE-1 — the drafted source becomes a member
  Given  one untagged source file and no requirements
  When   `init` runs
  Then   the file carries the draft's `implements:` tag, is a member of it, and the untagged
         bucket is empty

CASE-2 — the comment marker matches the language
  Given  untagged `.py`, `.jsx`, `.css` and `.sql` files
  When   `init` runs
  Then   their tags open with `#`, `//`, `/* … */` and `--` respectively

CASE-3 — a required first line stays first
  Given  a source file opening with a shebang, and one opening with `@charset`
  When   `init` runs
  Then   both still open with that line, and the tag sits immediately after it

CASE-4 — a test file is left alone
  Given  an untagged file at a test path beside an untagged source file
  When   `init` runs
  Then   the test file is byte-identical, `init` counts it in its report, and the untagged
         bucket is empty

CASE-5 — line endings survive
  Given  an untagged CRLF source file
  When   `init` runs
  Then   every line in the file, the inserted one included, still ends with CRLF

CASE-6 — wipe then init is a fixed point
  Given  a source file that `init` has tagged
  When   `init --wipe` runs three times
  Then   the file is byte-identical after each run and never gains a line

CASE-7 — an existing tag is left alone
  Given  a source file already carrying `# implements: ARCH-FOO-001`
  When   `init` runs
  Then   the file still carries exactly one membership tag

## Context
**Notes**
- A test file used to get its own draft, tagged `tested-by:`. A requirement whose only
  member is a test can never be confirmed (RM006), so each was a file to delete. See
  [ADR-0107](../../docs/adr/0107-a-draft-holds-no-placeholder-and-a-test-gets-none.md).
- `lint_exempt: file-spread` - the tag spelling, the insertion point, the write and the
  wipe half live in the modules that own each, by design; one file holding all four
  would put source-rewriting logic inside the tag grammar.
- `_strip_line_tag` still blanks the line it strips; that is its own tested contract and the
  right answer for `def f():  # implements: X`. The whole-line case is decided by the wipe
  loop instead, which is the only caller that knows the line was nothing but a tag.
- The insertion rewrites the file with `newline=""` and `errors="surrogateescape"`, the same
  pair `--wipe` already used, so non-UTF-8 bytes elsewhere in the file round-trip verbatim.
  It splits with `splitlines(keepends=True)` rather than the scan's normalising reader,
  because a rewrite must preserve the bytes a line number is measured against.

--------------------


---
id: REQ-EXTRACT-1099
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-EXTRACT-008]
---

# A code draft asks about a line the scan found

## Description
> A draft used to ask every file the same sentence: "anything that looks like an accident
> (swallowed error, magic constant, dead branch), intended, or a bug to fix?". With a
> hundred drafts, `_findings.md` held a hundred copies of it and named no line, while
> the scan had already seen the `TODO`, the `noqa` and the empty `except` and kept only
> a risk score. A question that names its line can be answered; one that names nothing
> is skipped, and eight at once are skipped too.

Every bullet below is binding.
- `draft` writes one Verify-intent question, about the first line where the scan finds a
  signal,
  reading `Observed at `<file>:<line>`: `<code>`` followed by what only the author can
  answer.
- The signals found in every language, by pattern, are a `TODO`/`FIXME`/`HACK`/`XXX`
  marker inside a comment, a suppression (`noqa`, `type: ignore`, `eslint-disable`,
  `@ts-ignore`, `NOLINT`), and an empty `catch` block.
- The signals found in Python only, by parsing, are an `except` whose body only passes,
  continues or returns nothing; a number other than -1, 0, 1 and 2 written into a
  comparison or a keyword argument inside a function; and a statement after an
  unconditional `return`, `raise`, `continue` or `break`.
- A marker in a string literal, or in a file name such as `TODO.md`, is not a signal. In
  Python a marker or suppression counts only in a comment token, and none counts when the
  file does not tokenize; in any other language string literals are blanked before the
  patterns run, and comments too before an empty `catch` is looked for.
- When the Python file does not parse, or no parser reads the language, Context names the
  signals that were not looked for, so a partial scan never reads as a clean one.
- The other lines with a signal are listed under Context, in line order and in the same
  words. At most eight lines are named per file, and Context says how many were left out.
- A file with no signal gets no question and no Verify-intent section.

## Cases
CASE-1 — the first signal is the question and the rest are notes
  Given  an untagged `.py` file with a `TODO` comment, an `except` that returns `None`,
         a comparison against 37, and a statement after a `return`
  When   `draft` runs
  Then   its Verify intent holds one question, starting `Observed at` and naming the
         `TODO` line, and its Context names the other three lines the same way

CASE-2 — a marker outside a comment is not a question
  Given  an untagged `.py` file whose only `TODO` is in a string and whose only comment
         mentions `TODO.md`
  When   `draft` runs
  Then   it asks no question

CASE-3 — a clean file is asked nothing
  Given  an untagged `.py` file with no marker, suppression or swallowed error
  When   `draft` runs
  Then   it has no Verify-intent section

CASE-4 — the named lines stop at eight and the rest are counted
  Given  an untagged `.py` file with eleven suppressed lines
  When   `draft` runs
  Then   its Verify intent holds one question, and its Context names seven more lines and
         says 3 more signals exist

CASE-5 — the pattern signals apply to a language with no parser
  Given  an untagged `.js` file with an empty `catch` block and a `FIXME` comment
  When   `draft` runs
  Then   its Verify intent asks about `app.js:1` and its Context names `app.js:2`

CASE-6 — a signal quoted in a string is not observed
  Given  a `.py` file holding `"# TODO: example"` and `"# noqa"` in strings and one real
         `# TODO` comment; a `.py` file whose only line opens a string it never closes;
         and a `.js` file holding `catch (e) {}` only in strings and comments
  When   `draft` runs
  Then   the first asks only about the comment's line, the second asks nothing and says
         comment markers were not looked for, and the third asks nothing, while a real
         empty `catch` keeps its own line

CASE-7 — a partial scan says what it did not look for
  Given  a `.py` file that does not parse, a `.rs` file, and a clean `.py` file
  When   `draft` runs
  Then   the first two ask nothing and their Context says what was not
         looked for; the clean file's Context says nothing of the kind

## Context
**Notes**
- The questions are built in `draftquestions.py`, which `draft` imports at call time, so
  the module stays out of the core `sync` and `gate --full` load (ADR-0070).
- The engine's own fail-open `except Exception: return None` is asked about like any
  other swallowed error. The scan cannot read intent, and the question says so.

---
id: REQ-EXTRACT-1142
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-EXTRACT-008]
---

# A C or C++ draft asks about the lines that look like accidents

## Description
> A C/C++ file got only the comment markers: no parser read it, so its draft said that
> swallowed errors, unnamed numbers and dead code were not looked for. The brace reader of
> ADR-0089 gives each definition's lines, and inside them the same signals are read, plus a
> return value cast to `void`. See [ADR-0090](../../docs/adr/0090-c-and-cpp-in-an-audit.md).

Every bullet below is binding.
- Inside each top-level C/C++ definition, a number compared with something, other than 0,
  1, 2 and -1, is an unnamed number.
- A call whose result is cast to `(void)` discards a return value.
- A statement after a `return`, `break`, `continue` or `goto` on its own line, in the same
  block, can never run; a closing brace, a `case`, a `default`, an `else` or a label ends the
  block, and an exit under an `if (...)`, `else` or `do` on the line above is not
  unconditional.
- A file whose braces do not balance asks nothing parsed and says its braces do not balance.

## Cases
CASE-1 — each signal names its line
  Given  a C function comparing with 250, casting a call to `(void)`, and a statement after
         its last `return`
  When   its draft questions are computed
  Then   there is one question on each of the three lines, and none says a part was not read

CASE-2 — a guarded exit and a plain number ask nothing
  Given  the same file, with `if (v == 0) return 0;`, an exit under `if (v < LIMIT)` and
         `case 3: return 4;` before `default: break;`
  When   its draft questions are computed
  Then   only the three lines of CASE-1 are asked about

CASE-3 — unbalanced braces are reported as not read
  Given  a C function with no closing brace
  When   its draft questions are computed
  Then   none is asked, and the note says its braces do not balance

---
id: REQ-EXTRACT-1165
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-EXTRACT-008]
---

# Ask which value a repeated Python dictionary key should have

## Description
> A later value silently replaces an earlier entry. A draft can point to that line
> while leaving the intended result to the author.

Every bullet below is binding.
- A Python draft asks about the later occurrence of an equal constant key in one dictionary.
- Each dictionary has its own set of literal keys. Dynamic keys and unpacking add none.
- Python equality decides which literal keys coincide. The draft keeps one question per line.

## Cases
CASE-1 — the second value wins
  Given  a configuration dictionary with a repeated string key on line 2
  When   the engine drafts its requirement
  Then   a question cites line 2 and asks which value the caller should receive

CASE-2 — different dictionaries
  Given  distinct dictionaries using the same key, a computed key and unpacking
  When   the engine reads their signals
  Then   none produces a duplicate-key question

CASE-3 — equal literal values
  Given  a dictionary with keys 1 and True on one line
  When   the engine reads its signals
  Then   exactly one question names the overwrite


--------------------


---
id: REQ-EXTRACT-1216
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v9.8
satisfies: [ARCH-EXTRACT-008]
---

# A new draft is listed in the parent `init` wrote

## Description
> Code grows after the first `init`. The draft of a new file pointed at its directory's parent,
> but the parent did not mention it, so its Description was out of date after one more file.

Every bullet below is binding.
- When `init` drafts a file whose directory already has an architecture draft, it adds one `[[ID]]` bullet for the new draft after the links in that parent's Description.
- A parent is changed only while it is `status: draft`, carries `level_source: auto`, and has nothing but link bullets under the Description's binding line.
- Any other parent is left byte-identical.
- A draft the parent already links is not listed again.
- The added lines keep the file's line endings, and the rest of the file does not change.
- `init` prints one line per changed parent, with its id and the number of drafts added.

## Cases
CASE-1 — two new files in a drafted directory
  Given  `init` ran on `src/a.py`, then `src/b.py` and `src/c.py` were added
  When   `init` runs again
  Then   `ARCH-SRC-001` lists the three drafts, nothing else in it changed, and the output says 2 were listed

CASE-2 — a parent a person wrote in
  Given  the same parent, with an obligation or a paragraph written by hand, confirmed, or without `level_source: auto`
  When   a new file is added and `init` runs again
  Then   the parent is byte-identical and the new draft still satisfies it

CASE-3 — a draft that is written again
  Given  a parent that lists a draft whose file was deleted
  When   `init` writes that draft again
  Then   the parent is byte-identical
