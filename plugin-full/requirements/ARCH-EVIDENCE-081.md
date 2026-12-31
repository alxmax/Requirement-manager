---
id: ARCH-EVIDENCE-081
status: confirmed
level: architecture
layer: feature
owner: Alex
depends_on: [ARCH-MAP-007, ARCH-VIEWERFILE-074, ARCH-SHOW-015]
satisfies: [SYS-VISUAL-106]
---

# The page can carry the code and the tests behind each requirement

## Description
> Confirming a requirement means answering one question: does the code do this? The map
> gives a file and a line, so the reader leaves the page to find out. When asked, the page
> brings the code and the tests to the reader instead.

Every bullet below is binding.
- `sync --evidence` fills `_map.html` for reviewing, and never the committed map. [[REQ-EVIDENCE-1178]]
- Each requirement carries excerpts of the code that implements it. [[REQ-EVIDENCE-1179]]
- Each case carries the tests that name it. [[REQ-EVIDENCE-1180]]
- Each history names the last revision a person confirmed. [[REQ-EVIDENCE-1181]]
- Each requirement carries its file and a hash of the text it was built from. [[REQ-EVIDENCE-1189]]
- Each open question carries the lines of the file that hold it. [[REQ-EVIDENCE-1195]]

## Cases
CASE-1 - a page for reviewing
  Given  a requirement with one tagged function and one test tagged with its case
  When   `sync --evidence` runs
  Then   `_map.html` carries the function's text and the test's name under that id

---
id: REQ-EVIDENCE-1178
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-EVIDENCE-081]
---

# Source reaches the page only when asked

## Description
> A page with source in it is a different thing to publish than a list of requirements. So
> nobody gets one by running the everyday command.

Every bullet below is binding.
- `sync --evidence` writes `evidence` and `revisions` into `_map.html`.
- A `sync` without the flag writes only each requirement's `file`, `hash`, `asks` and `stops`
  there, which a page needs to put an answer into the file: no code, no test and no history.
- `_map.json` never carries `evidence`.

## Cases
CASE-1 - asked for, it lands in the page and not in the committed map
  Given  a repository with one tagged requirement
  When   `sync --evidence` runs
  Then   `_map.html` has `evidence` and `revisions`, and `_map.json` has neither

CASE-2 - a plain sync carries no source
  Given  the same repository
  When   `sync` runs without the flag
  Then   `_map.html` has the requirement's file and hash, and no `code`, `tests` or `revisions`

---
id: REQ-EVIDENCE-1179
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-EVIDENCE-081]
---

# An excerpt is the code the requirement is about

## Description
> A file and a line are not an answer. The definition the tag sits on usually is; when the
> tag covers a whole file, the definitions the text names are.

Every bullet below is binding.
- A tag on a definition, or on the comment lines right above it, gives that definition.
- A tag at the top of a file gives the definitions in that file that the requirement's text
  names in backticks, and the file's own beginning when it names none.
- An excerpt leaves out comments and the docstring, holds at most 60 lines and says how many
  lines were left out. A requirement has at most 4 excerpts.
- An unreadable file gives no excerpt and does not stop the `sync`.

## Cases
CASE-1 - a tag on a function
  Given  a tag on the line above `def pay`, in a file with a second function
  When   the evidence is built
  Then   the one excerpt is `pay`, without its docstring, and names its file and line

CASE-2 - a tag on the whole file
  Given  a tag on line 1 of a file with `refund` and `pay`, and a text that names `pay`
  When   the evidence is built
  Then   the excerpt is `pay`

CASE-3 - a long function
  Given  a tagged function with 80 lines of code
  When   the evidence is built
  Then   the excerpt has 60 lines and says 20 are left out

CASE-4 - a file that is gone
  Given  a member whose file cannot be read
  When   the evidence is built
  Then   the requirement has no excerpt and nothing is raised

---
id: REQ-EVIDENCE-1180
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-EVIDENCE-081]
---

# A case names its tests

## Description
> "Covered" is a claim. The name of the test is something a reader can go and read.

Every bullet below is binding.
- For each `verifies:` tag, the case lists the test the tag belongs to, with its file and line.
- A test is a function whose name starts with `test`, or the text of a `test(...)`, `it(...)`
  or `check(...)` call within the next 8 lines. Any other function is not named: the case
  then gives only the file and line.

## Cases
CASE-1 - a Python test
  Given  a `verifies:` tag inside `def test_pays_once`
  When   the evidence is built
  Then   the case lists `test_pays_once` with its file and the tag's line

CASE-2 - a JavaScript test
  Given  a `verifies:` tag above `test("pays once", ...)`
  When   the evidence is built
  Then   the case lists `pays once`

CASE-3 - a decorator over several lines
  Given  a `verifies:` tag above a five-line `@parametrize(...)` and `def test_fails`, with a
         helper function defined before it
  When   the evidence is built
  Then   the case lists `test_fails`, not the helper

---
id: REQ-EVIDENCE-1181
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-EVIDENCE-081]
---

# The history knows what was last confirmed

## Description
> "What changed since you confirmed it" needs the revision a person said yes to. The status
> in git answers that; the last revision alone does not.

Every bullet below is binding.
- A history names the newest revision that was `confirmed` at any commit, with its date and
  commit, including one confirmed later without a change to its text.
- A requirement that was never confirmed names none.

## Cases
CASE-1 - edited after it was confirmed
  Given  a text committed as confirmed, then changed and set to draft
  When   its history is read
  Then   it has two revisions and names the first as confirmed

CASE-2 - confirmed later, text unchanged
  Given  a text committed as draft, then set to confirmed without another change
  When   its history is read
  Then   it has one revision, confirmed on the second commit's date

CASE-3 - never confirmed
  Given  a text committed only as draft
  When   its history is read
  Then   it names no confirmed revision

---
id: REQ-EVIDENCE-1189
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-EVIDENCE-081]
---

# The page knows which text it was built from

## Description
> Before the page writes an answer into a file, it has to know the file still says what the
> reader read.

Every bullet below is binding.
- `evidence` gives each requirement's file, relative to the code root, and a hash of its text
  after the frontmatter.
- The hash is the same for Windows and Unix line endings, and changes with any other edit to
  that text. A change of status alone does not move it.

## Cases
CASE-1 - line endings, status and text
  Given  one text with Unix line endings, the same with Windows ones, and one with a word changed
  When   each is hashed
  Then   the first two are equal and the third differs

---
id: REQ-EVIDENCE-1195
status: draft
level: code
layer: feature
owner: Alex
satisfies: [ARCH-EVIDENCE-081]
---

# A question knows where it stands in its file

## Description
> The map holds a question as one folded text. To put an answer under it, a page needs the
> lines as the file has them.

Every bullet below is binding.
- `asks` lists each open `## Verify intent` question of a requirement: `q`, its text as the map
  has it, and `lines`, the lines of the file that hold it.
- `source` is where the question says its recommendation comes from, read under a label of
  `LINT_QUESTION_SOURCE_LABELS`. It is empty when the question does not say.
- A question that an answer under those lines would not close is left out.
- A requirement without open questions has no `asks`.

## Cases
CASE-1 - a decision, a wrapped line and an answered one
  Given  a question with two option lines, one that wraps, and one that has its answer
  When   the lines are read
  Then   the first two are listed with all their lines, and the third is not

CASE-2 - a source under a translated label
  Given  a question whose source stands under `*Sursa:*`
  When   the repository lists that label, and when it does not
  Then   `source` holds that text in the first case, and is empty in the second
