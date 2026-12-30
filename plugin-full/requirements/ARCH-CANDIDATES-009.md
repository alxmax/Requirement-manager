---
id: ARCH-CANDIDATES-009
status: confirmed
level: architecture
layer: feature
owner: Alex
milestone: v1.06
depends_on: [ARCH-SCAN-002]
satisfies: [SYS-READ-103]
---

# What `init` reads before it drafts

## Description
> A codebase with no requirements has no starting map. `init` writes one draft for each file that
> needs one, so it has to know three things first: which files a requirement already covers, which
> are tests, and what a file says about itself. A file read wrongly here becomes a draft somebody
> has to delete.

Every bullet below is binding.
- `init` reads a source file's docstrings, signatures and size, and a file it cannot parse still gets a draft. [[REQ-CANDIDATES-826]]
- A test is known by its path or its name. [[REQ-CANDIDATES-827]]
- A file that carries a membership tag of any role is already covered and gets no draft. [[REQ-PLANTAGGED-1005]]
- A C or C++ test is known by GoogleTest's file names or by the unit-test framework it includes, and is paired with the code it tests. [[REQ-CANDIDATES-1141]]
- A C or C++ file with no function in it gets no draft, and `init` says how many it left. [[REQ-CANDIDATES-1222]]

## Cases
CASE-1
  Given  two source files, one of them listed in `requirements/.reqmapignore`
  When   `init` drafts
  Then   only the other one gets a draft

CASE-2
  Given  one file with an `implements:` tag and one with a `tested-by:` tag
  When   `init` drafts
  Then   neither gets a draft

CASE-3
  Given  a `.go` file, a Python file with a syntax error, and `tests/test_x.py`
  When   `init` drafts
  Then   the first two get a draft and the test gets none

## Context
**Current implementation**
- `_file_facts`, `_py_facts` and `_js_facts` in `candidates.py`; `tagged_files` and
  `_is_test_path` in `tags.py`.

**Notes**
- Until v10.0.0 this capability also printed an extraction plan as JSON (`init --plan`). See
  [ADR-0124](../../docs/adr/0124-init-has-one-form.md).


--------------------


---
id: REQ-CANDIDATES-826
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-CANDIDATES-009]
---

# What is read out of a source file

## Description
> A draft that only names its file tells its author nothing. The docstring and the signatures are
> the cheapest hint of what the file does, and one broken file must not stop the other drafts.

Every bullet below is binding.
- The facts of a file are its docstrings, its top-level signatures and its line count.
- Python signatures come from `ast`: functions, classes and the public methods of each class.
- JS/TS has no parser: a pattern reads the names of `function` declarations and of
  `const`/`let`/`var` bindings anywhere in the file, nested ones included, and the leading
  block comment as the module doc.
- A Python file that cannot be parsed yields no docstring and no signature, and never stops the
  run. A file in a language with no parser does the same.

## Cases
CASE-1 — docstring, signature and size
  Given  a four-line Python file with a module docstring and one function
  When   its facts are read
  Then   they hold the docstring's first line, `def f(a)` and 4 lines

CASE-2 — Python signatures come from ast, JS names from a pattern
  Given  a Python class with one public and one `_private` method, and a JS file opening with a
         block comment, exporting `function foo` with a nested `function inner`, and binding
         `const bar`
  When   their facts are read
  Then   the public method is in the Python signatures and the private one is not; the JS module
         doc is the comment's first line and its signatures are `foo`, `inner` and `bar`

CASE-3 — a broken file yields empty facts
  Given  a Python source with a syntax error
  When   its facts are read
  Then   both signatures and docstrings are empty, and nothing is raised

CASE-4 — a language with no parser yields its size only
  Given  a two-line `.go` file
  When   its facts are read
  Then   signatures and docstrings are empty and the line count is 2

--------------------


---
id: REQ-CANDIDATES-827
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-CANDIDATES-009]
---

# A test file is known by its path or its name

## Description
> A requirement whose only member is a test can never be confirmed, so a draft for a test is a file
> to delete. The path says it is a test before anything opens the file.

Every bullet below is binding.
- A file is a test when a directory above it has a test name (`tests/`, `__tests__/`, `smoke/`
  among them), when its name starts with `test_`, or when it ends in a test suffix such as
  `_test.go` or `.spec.ts`.
- A name that only contains the word is not a test: `attest.py` is code.

## Cases
CASE-1 — the conventions mark a test
  Given  `tests/x.py`, `src/__tests__/a.ts`, `pkg/foo_test.go`, `web/app.spec.ts`, `test_core.py`
         and `scripts/smoke/views.js`
  When   each path is classified
  Then   all six are tests

CASE-2 — a similar name does not
  Given  `src/core.py`, `lib/testing_utils_guide.md` and `attest.py`
  When   each path is classified
  Then   none is a test


--------------------


---
id: REQ-PLANTAGGED-1005
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v7.10
satisfies: [ARCH-CANDIDATES-009]
---

# One definition of "this file is already accounted for"

## Description
> A test file linked by `tested-by:` needs no requirement of its own. Counting only `implements:`
> once reported 123 files as uncovered in a repository where about 120 of them were tests.

Every bullet below is binding.
- `tagged_files` returns `{file: requirement_id}` for every file carrying a membership tag
  of any role, first tag winning per file in scan order.
- `init` writes no draft for a file in that map.

## Cases
CASE-1 — any role is coverage
  Given  one file with an `implements:` tag and one with only a `tested-by:` tag
  When   `init` drafts
  Then   neither gets a draft

CASE-2 — an untagged file beside a tagged one is drafted
  Given  one tagged file and one file with no tag
  When   `init` drafts
  Then   exactly one draft is written, for the untagged file

CASE-3 — the first tag names the requirement
  Given  a file tagged to `A-1` and then to `B-2`
  When   `tagged_files` is asked
  Then   it answers `A-1` for that file


--------------------


---
id: REQ-PLANLEVEL-1006
status: deprecated
level: code
layer: feature
owner: Alex
milestone: v7.10
satisfies: [ARCH-CANDIDATES-009]
---

# The plan carries the pyramid it would write

## Description
> Removed in v10.0.0, with `init --plan`: see [ADR-0124](../../docs/adr/0124-init-has-one-form.md).
>
> `init` writes three rungs (ADR-0030/0036) and the plan named none of them: `plan.json`
> held zero `level` keys. The only way to see what pyramid a run would produce was to let
> it write every file first and read the result — which defeats a dry run. The plan now
> states the rung of each candidate and the upper rungs the same run would mint.

Every bullet below is binding.
- Each candidate the write path would draft carries `level: "code"` and `arch_id`, the
  architecture requirement it would be written under.
- A candidate that is already linked in code carries `level: null` and `arch_id: null` —
  it is not drafted, so no rung is claimed for it.
- The plan carries `pyramid: {architecture: [...], system: <id or null>}`, naming the
  architecture ids one per source directory that would produce drafts, and the system
  placeholder, which is null when no architecture rung would be written.
- The architecture ids in the plan are the ids the write path mints for the same
  directories, minted by the same function.

## Cases
CASE-1 — the plan names the rungs
  Given  two untagged source files in `core/` and `web/`
  When   `init --plan` runs
  Then   `pyramid.architecture` is `["ARCH-CORE-001", "ARCH-WEB-001"]`, `pyramid.system` is
         the placeholder id, and each candidate carries `level: "code"` with its `arch_id`

CASE-2 — the planned pyramid is the written one
  Given  the same repository
  When   `init --plan` runs and then `init` writes
  Then   every id in `pyramid` exists as a requirement at the stated level, and each code
         draft's `satisfies:` is the `arch_id` its candidate named

CASE-3 — nothing to draft means no pyramid
  Given  a repository where every file is already linked in code
  When   `init --plan` runs
  Then   every candidate carries `level: null` and `arch_id: null`, and `pyramid` is
         `{architecture: [], system: null}`

## Context
**Notes**
- The naming helpers (`SYS_PLACEHOLDER_ID`, `_arch_slug`, `_assign_arch_ids`) live in the
  plan module, one layer below the writer, because `draft.py` imports `candidates.py` and
  never the reverse. Naming only: nothing in that block writes a file.
- A candidate group may span directories; its `arch_id` is that of its first file, while
  `pyramid.architecture` covers every directory the run would touch. The set is what the
  write path produces; the per-candidate field is a pointer into it.


--------------------


---
id: REQ-PLANDRAFTID-1010
status: deprecated
level: code
layer: feature
owner: Alex
milestone: v7.11
satisfies: [ARCH-CANDIDATES-009]
---

# The plan states the id the writer will mint

## Description
> Removed in v10.0.0, with `init --plan`: see [ADR-0124](../../docs/adr/0124-init-has-one-form.md).
>
> The plan proposed `CORE-ENGINE-001` and the write path minted `DRAFT-CORE-ENGINE`, so a
> reader who ran `init --plan`, then `init`, and diffed the corpus found different ids
> everywhere. The repair is disclosure, not unification: the two ids are different things.
> `suggested_id` is a group-level name an author may adopt — it can span several files
> under a `_capmap.json` grouping — while the writer mints one id per file, and its
> `DRAFT-` prefix is the marker that a requirement is an unreviewed auto-draft, asserted in
> the confirmed contract of [[ARCH-EXTRACT-008]] and keyed on by `init --wipe` and the risk
> report. Renaming either side would break a live marker to fix a reporting gap; stating
> both closes the gap and breaks nothing.

Every bullet below is binding.
- Each candidate the write path would draft carries `draft_id`, the id `init` will mint for
  that candidate's first file.
- A candidate that is already linked in code carries `draft_id: null`, since no draft is
  written for it and no id would be minted.
- Neither `suggested_id` nor the writer's id changes: the `DRAFT-` prefix stays exactly
  what it was.

## Cases
CASE-1 — the plan predicts the written id
  Given  one untagged source file at `core/engine.py`
  When   `init --plan` runs and then `init` writes
  Then   the candidate's `draft_id` is `DRAFT-CORE-ENGINE`, that id exists in the corpus
         afterwards, and its `suggested_id` `CORE-ENGINE-001` does not

CASE-2 — nothing drafted, nothing claimed
  Given  a repository where every source file already carries a membership tag
  When   `init --plan` runs
  Then   every candidate carries `draft_id: null`

CASE-3 — the marker is untouched
  Given  the id-minting function the write path uses
  When   it mints an id for any path
  Then   the result still begins with `DRAFT-`

## Context
**Notes**
- `_draft_id` moved from `draft.py` into `candidates.py` so the plan can call it: the
  dependency runs `draft.py -> candidates.py` and never the reverse, the same reason
  `SYS_PLACEHOLDER_ID` and `_assign_arch_ids` already live there. The function's behaviour
  is unchanged and the flat `reqmap._draft_id` name still resolves.
- Two files whose paths differ only in extension or case (`a.js`, `a.py`) get `DRAFT-X` and
  `DRAFT-X-2`. The plan and the writer read one list, `_pending_drafts`, so the plan states
  the suffix too. Until v9.8.1 it stated the base id for both.
- Rejected: making `cmd_candidates` emit `DRAFT-*` as its `suggested_id`. It would make an
  authoring suggestion look like the unreviewed-draft marker, and `_minted_groups` can
  group several files under one id while `_draft_id` is per file — they are different
  granularities, not two spellings of one thing.

---
id: REQ-CANDIDATES-1141
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-CANDIDATES-009]
---

# A C or C++ test is known by its name or its framework

## Description
> A C/C++ repository names its tests `foo_test.cc` or `FooTest.cpp`, or keeps them under
> `UnitTests/`. The convention knew none of these, so its tests read as code. A CamelCase
> `*Test` name cannot decide alone: in embedded code `RamTest.c` is often the production RAM
> self-test. See [ADR-0090](../../docs/adr/0090-c-and-cpp-in-an-audit.md).

Every bullet below is binding.
- A file named `*_test`, `*_tests` or `*_unittest` with a C/C++ extension, or under a
  `unittest`, `unittests`, `unit_test` or `unit_tests` directory (any case), is a test.
- A C/C++ file that includes GoogleTest or GoogleMock, CppUTest, Unity, Catch2, Boost.Test,
  cmocka or doctest in its first 16 KB is a test, whatever its name, wherever the caller can
  name the file on disk.
- A test is paired with the code it tests by stem: `test_foo` and `foo_test`, `foo_tests`,
  `foo_unittest` test `foo`; `FooTest` and `FooTests` test `Foo` only when the file includes a
  test framework.

## Cases
CASE-1 — the names mark a test
  Given  `src/brake_test.cc`, `src/brake_unittest.cpp`, `src/brake_tests.c`,
         `UnitTests/brake.cpp`, `unit_tests/brake.c` and `src/RamTest.c`
  When   each is classified by its path
  Then   all are tests but `src/RamTest.c`

CASE-2 — an included framework marks a test
  Given  `BrakeTest.cpp` including `<gtest/gtest.h>`, `BrakeSpec.cpp` including CppUTest,
         `brake_check.c` including `unity.h`, and `RamTest.c` including only `ram.h`
  When   each is classified with its path on disk
  Then   the first three are tests and `RamTest.c` is code

CASE-3 — a test is paired with the code it tests
  Given  `brake.cpp` and a GoogleTest `BrakeTest.cpp`, `pedal.c` and `pedal_test.cc`, `Ram.c`
         and a `RamTest.c` with no framework
  When   the tests are indexed by stem
  Then   `Brake` has `BrakeTest.cpp`, `pedal` has `pedal_test.cc`, and `Ram` has none

---
id: REQ-CANDIDATES-1222
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-CANDIDATES-009]
---

# A C file with no function gets no draft

## Description
> On a C program of 2,401 lines, `init` wrote 71 requirements. 39 of its files held only constants,
> types or data, and 14 were test helpers under `unit-test/`. A file that does nothing has no rule to
> state, so its draft is a file somebody has to delete.

Every bullet below is binding.
- In a directory name, `-` counts as `_`: `unit-test/` is a test directory, as `unit_test/` is.
- `init` writes no draft and no tag for a C or C++ file that holds no function body, no statement,
  no `static_assert` and no `#error` line.
- A C or C++ file that cannot be read as UTF-8 still gets a draft.
- `init` prints how many C and C++ files it left for this reason.
- `init` writes no draft for a file the coverage ratio leaves out by name, such as `SECURITY.md`.
- The untagged list, the coverage ratio and the orphan-code check leave the same C and C++ files out.

## Cases
CASE-1 — a hyphen in a test directory
  Given  `unit-test/stubs/app.c`, `Unit-Tests/util.h` and `unit-testing-guide/app.c`
  When   each path is classified
  Then   the first two are tests and the third is not

CASE-2 — constants, types and data get no draft
  Given  a header of `#define` lines, a header of types and prototypes, a `.c` file with one data
         table, a `.c` file with a function, and a `SECURITY.md`
  When   `init` runs
  Then   only the file with the function gets a draft, and the output says 3 files hold no function

CASE-3 — every form of a function or a build check is drafted
  Given  an old-style C definition, an inline function in a header, a class with a constructor, a
         function with a trailing return type, a header with `#error` and one with `static_assert`
  When   `init` runs
  Then   each of the six files gets a draft

CASE-4 — a file left out is not reported as a gap
  Given  a header with 400 `#define` lines and a `.c` file with a function, neither tagged
  When   the untagged files and the orphan code are listed
  Then   the header is in neither list

## Context
- A header whose only behaviour is a function-like macro gets no draft. Write its requirement by
  hand.
