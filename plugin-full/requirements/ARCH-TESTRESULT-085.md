---
id: ARCH-TESTRESULT-085
status: confirmed
level: architecture
layer: feature
owner: Alex
depends_on: [ARCH-ACVERIFY-019, ARCH-CHECK-006]
satisfies: [SYS-GATE-102]
---

# The last test run is read case by case

## Description
> A tag shows that a test is linked to a case. It does not show that the test ran, that it
> passed, or that it ran on this code. The CI already knows; the gate only has to read it.

Every bullet below is binding.
- `gate --results PATH` reads the JUnit XML another tool wrote, and runs no test. [[REQ-TESTRESULT-1217]]
- Each case gets the result of the tests its `verifies:` tags are on, and never a guessed one. [[REQ-TESTRESULT-1218]]
- The output says whether the results are for the code that is checked out. [[REQ-TESTRESULT-1219]]

## Cases
CASE-1 — a linked test that fails
  Given  a confirmed requirement whose CASE-1 has a tagged test, and a report where it failed
  When   `gate --results` runs
  Then   the case is listed as `failed` with the test's file and line, and the exit code is 0

---
id: REQ-TESTRESULT-1217
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-TESTRESULT-085]
---

# A report is read or refused

## Description
> A report that was named and could not be read must not look like a run with nothing to say.

Every bullet below is binding.
- PATH is one JUnit XML file, or a folder whose `.xml` reports are read together.
- In a folder, an XML file that is not a test report is skipped.
- A named file that is missing, is not a test report or declares a document type stops the command
  with exit 2 and a message; so does a PATH with no test case in it.
- `--results-commit` without `--results`, and `--results` with `--audit`, `--risk` or `--show`, exit 2.
- The verdict and its exit code are the same as without the flag.
- With `--json`, the same facts are under `results`.

## Cases
CASE-1 — a folder of reports
  Given  a folder with two reports and an XML file of another kind
  When   `gate --results` reads it
  Then   the tests of both reports are counted and the other file is skipped

CASE-2 — a report that cannot be read
  Given  a missing file, a broken file, a report with a document type and a report with no test
  When   `gate --results` reads each
  Then   each exits 2 with a message on stderr and no verdict

CASE-3 — flags that do not go together
  Given  `--results-commit` alone, and `--results` with `--risk`
  When   `gate` runs
  Then   both exit 2

CASE-4 — machine-readable
  Given  a report with one failed test
  When   `gate --results --json` runs
  Then   `results` holds the counts and the case, and `ok` is true

---
id: REQ-TESTRESULT-1218
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-TESTRESULT-085]
---

# A case gets the result of its own tests

## Description
> A wrong match is worse than none: it would call a case proved by a test of something else.

Every bullet below is binding.
- Every case of a `confirmed` requirement is counted, except one marked for inspection.
- A tag on a test, or inside it, speaks for that test; a tag on a Python test class speaks for all
  its tests.
- Python tests, GoogleTest macros, and `test(` or `it(` calls in JavaScript and TypeScript are read.
- A case with several tests, or a test with several parameters, has the worst of their results, in
  the order `failed`, `unclear`, `not in the report`, `skipped`, `passed`.
- A test of the same name in another file is not a match.
- `unclear` is a tag that is on no test, or a tag that fits two reported tests equally well.
- A case with no `verifies:` tag is counted as `no test`.

## Cases
CASE-1 — passed, failed, skipped and missing
  Given  four tagged Python tests, and a report where one passed, one failed, one was skipped and one
         is absent
  When   `gate --results` runs
  Then   the four cases are `passed`, `failed`, `skipped` and `not in the report`

CASE-2 — one failing parameter fails the case
  Given  a parameterized test reported as `test_p[1]` passed and `test_p[2]` failed
  When   `gate --results` runs
  Then   the case is `failed`

CASE-3 — the same name in another file
  Given  a tagged `test_a` in one file, and a report that holds only `test_a` of another file
  When   `gate --results` runs
  Then   the case is `not in the report`

CASE-4 — two tests that fit
  Given  a tagged test in class `T`, and a report with that name in class `T` of two suites, with no
         file named
  When   `gate --results` runs
  Then   the case is `unclear`

CASE-5 — GoogleTest and JavaScript
  Given  a tagged `TEST(Delay, Edge)` and a tagged `test("opens late", …)`, both passed
  When   `gate --results` runs
  Then   both cases are `passed`

CASE-6 — a tag inside a test
  Given  a tag in the body of a JavaScript test that failed, above another test that passed
  When   `gate --results` runs
  Then   the case is `failed`

---
id: REQ-TESTRESULT-1219
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-TESTRESULT-085]
---

# Old results are called old

## Description
> A green report from last week looks exactly like one from this commit.

Every bullet below is binding.
- With `--results-commit REF`, the output names the commit and says whether it is the one checked out.
- Results for another commit are called `OLD`.
- Results for the commit checked out, with changes to tracked files since, are said to be from before
  those changes.
- A commit this clone does not have is named as such.
- Without `--results-commit`, the output says that the commit is not stated.
- At most 10 cases that did not pass are listed, worst first, then the count of the rest.

## Cases
CASE-1 — current, then edited, then old
  Given  a report made at the commit checked out
  When   `gate --results` runs, then again after an edit, then again after a new commit
  Then   the output says `the code here`, then `Files changed since`, then `OLD`

CASE-2 — no commit, and an unknown one
  Given  the same report
  When   `gate --results` runs without `--results-commit`, and with a commit that does not exist
  Then   the first says `commit not stated` and the second `this clone does not have`

CASE-3 — a long list is cut
  Given  twelve cases whose tests failed
  When   `gate --results` runs
  Then   ten are listed, then `... 2 more`
