---
id: ARCH-MUTATION-080
status: deprecated
level: architecture
layer: feature
owner: Alex
depends_on: [ARCH-ACVERIFY-019, ARCH-MEMBERDRIFT-027]
satisfies: [SYS-REPORT-105]
---

# Requirement-linked mutation testing

## Description
> A traced test proves a case on paper. Whether it would notice the code being wrong is a
> different question, and the trace cannot answer it: ADR-0039 answered it once by hand,
> with a mutation matrix, and found four of four mutants surviving behind a green gate.
> This asks the same question of one requirement on demand, and only reports.

Every bullet below is binding.
- `ask --mutation ID` changes the requirement's own def-level Python code one small piece at a time in a temporary copy of the repository, runs the requirement's traced tests against each change, and reports which changes the tests did not notice, after three guards show the run can be trusted. [[REQ-MUTATION-1160]]

## Cases
CASE-1 — a requirement's weak test is named by its survivors
  Given  a requirement whose traced test only asserts that the result is not None
  When   `ask --mutation` runs for it
  Then   at least one survivor is listed as `file:line:operator` and the exit code is 0

CASE-2 — the working tree is not touched
  Given  any repository
  When   `ask --mutation` runs
  Then   every tracked file is byte-identical afterwards and no `__pycache__` was created


--------------------


---
id: REQ-MUTATION-1160
status: deprecated
level: code
layer: feature
owner: Alex
satisfies: [ARCH-MUTATION-080]
---

# `ask --mutation` scores one requirement's traced tests against small changes to its code

## Description
> A `verifies:` tag closes a case whatever the test under it checks; ADR-0092 names the tests
> whose shape shows they cannot fail, but a test can assert something real and still miss
> the code being wrong. Changing the code and watching the test is the direct measurement.
> It runs tests, so it is a question asked on demand, never part of `sync` or `gate`, and it
> writes only to a temporary copy.

Every bullet below is binding.
- The members mutated are the requirement's `implements:` members that the member-drift
  spans key to a top-level Python definition. A file-level tag and a member in a file that is
  not Python are listed as not mutated (skipped), with the reason, and never changed.
- The traced tests are the test methods a `verifies:` tag of the requirement sits in or
  directly above, and every `test*` method of a class whose `tested-by:` tag names the
  requirement, each run as the unittest id `module.Class.method` from the test file's own
  directory. A test that is not a method of a class with a base, such as a pytest-style
  function, is listed as not runnable and never counted as a survivor.
- A member that is not in the copy, such as a file git does not track yet, is listed as
  skipped and never mutated.
- The git-tracked files are copied once into a temporary directory, every mutant is written
  there, the original bytes are restored after each run, and the directory is removed at the
  end. The working tree is never written.
- Before any mutant is scored, the traced tests must pass on the unchanged copy, pass with
  each mutated module only rewritten by `ast.unparse`, and fail when that module raises on
  import. When any guard fails, the report says which, no mutant is run, and the exit code
  is 0.
- At most five operators are applied, in file, line, column and operator order: a comparison
  flipped, `and`/`or` swapped, `+`/`-` swapped, a numeric constant moved by one, and
  `return X` made `return None`. `--max N` (default 60) caps how many mutants run.
- A mutant whose tests fail is killed; one whose tests pass survived; one that runs past
  three times the baseline plus five seconds is a timeout and one that does not compile is
  a compile error, and neither is ever counted as killed. The score is killed divided by
  killed plus survived.
- The report gives the counts generated, ran, killed, survived, timeout, compile error, not
  run and skipped, the score, and each survivor as `file:line:operator`; `--json` gives the
  same as one record with a record per mutant. The exit code is always 0.

## Cases
CASE-1 — a strong test kills every mutant
  Given  a requirement whose traced test asserts `add(2, 3) == 5` and `add(2, -3) == -1`
  When   `ask --mutation` runs for it
  Then   the guards pass, no mutant survives and the score is 1.0

CASE-2 — a weak test leaves a survivor named by file, line and operator
  Given  the same code with a traced test asserting only `add(2, 3) is not None`
  When   `ask --mutation` runs for it
  Then   at least one survivor is listed, the `+` mutant among them as `calc.py:<line>:plus-minus-swap`

CASE-3 — the working tree is left as it was
  Given  a repository whose files and directory listings are hashed before the run
  When   `ask --mutation` runs from the command line
  Then   every hash and every listing is the same afterwards, and no `__pycache__` exists

CASE-4 — a red baseline refuses to score
  Given  a requirement whose traced test already fails on the unchanged code
  When   `ask --mutation` runs for it
  Then   the report names the baseline guard, no mutant is run, and the exit code is 0

CASE-5 — a hanging mutant is a timeout, not a kill
  Given  a loop whose `-` mutated to `+` never ends
  When   `ask --mutation` runs for it
  Then   that mutant is counted as a timeout, and the killed count does not include it

CASE-6 — a member not in git yet is skipped
  Given  a tagged member file that was never added to git, and then an untracked test folder
  When   `ask --mutation` runs for it
  Then   the member is listed as skipped and the rest is scored; with the untracked test the
         baseline guard refuses, and neither run raises

CASE-7 — tests that do not load the module refuse to score
  Given  a traced test that still passes when the mutated module raises on import
  When   `ask --mutation` runs for it
  Then   the report names the canary guard and the module, and no mutant is run

## Context
**Notes**
- Out of scope on purpose (ADR-0100): a gate rule, a threshold or criticality field,
  suppressing equivalent mutants, external mutation tools, C and C++, incremental runs in CI.
- A mutant is written with `ast.unparse`, which drops comments; the null-mutant guard is what
  shows the traced tests do not depend on them.
