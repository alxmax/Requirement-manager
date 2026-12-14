# ADR-0100 — Requirement-linked mutation testing is a report on `ask`

- **Status:** Proposed.
- **Decided:** 2026-12-14, proposed for the maintainer's review in a draft pull request.
- **Evidence:** [ADR-0039](0039-the-first-recorded-criterion-that-did-not-cover-its-clause.md)'s
  hand-run mutation matrix (0 of 4 mutants killed behind a green gate);
  [ADR-0092](0092-tests-that-cannot-fail.md), which names the tests whose *shape* shows they
  cannot fail and leaves open the ones that assert something and still miss a wrong answer;
  and the first run on this repository, recorded under Consequences.

## Context

A `verifies:` tag says which test proves a case. ADR-0092 reads the test's assertions and
names three shapes that cannot fail. A test can avoid all three and still check too little:
`assert add(2, 3) is not None` asserts, is not a constant, compares no value with itself, and
passes for `a - b`. The only direct measurement is the one ADR-0039 made by hand: change the
code, run the test, see whether it fails.

Two things stood in the way of doing that inside the engine:

- **It runs code.** `i18n.py` records that, since 2026-09-05, "no code path in this engine
  starts a subprocess" for the translation half, and the gate/sync/CI path stays usable on a
  machine that has never heard of an external CLI. Mutation testing has to run the tests.
- **A wrong run looks like a perfect score.** Dotted unittest ids fail to import from the
  repository root on this repository (verified); every mutant then "fails", which reads as
  killed. A wrong working directory or a stray `PYTHONPATH` gives a false 100%.

## Decision

1. **A mode on `ask`, report-only.** `ask --mutation ID [--max N] [--json]` reports on one
   requirement and always exits 0. It is not a verb, not a gate rule, not in `sync`, not in
   the map, and not an MCP tool. Its code is the lazy module `mutation.py`, imported only by
   this flag, so CORE (ADR-0053) does not carry it.
2. **The subprocess policy changes, for this mode only.** `ask --mutation` starts
   `python -m unittest` in a child process; nothing else in `ask`, `gate` or `sync` gains a
   subprocess, and `i18n.py`'s note stays true of the translation code it describes. The
   child runs the current interpreter with `-X utf8 -B`, `PYTHONDONTWRITEBYTECODE=1` and
   `PYTHONUTF8=1`, from the test file's own directory, with a timeout of three times the
   baseline plus five seconds.
3. **Never the working tree.** The git-tracked files are copied once into
   `tempfile.mkdtemp()`. Each mutant rewrites one file there and its original bytes are put
   back after the run; the directory is removed with `shutil.rmtree(..., ignore_errors=True)`
   (`TemporaryDirectory(ignore_cleanup_errors=...)` is 3.10+, above the floor). A directory
   outside a git work tree is refused, not walked.
4. **Three guards before any score.** The traced tests must pass on the unchanged copy
   (baseline); pass with each mutated module only rewritten by `ast.unparse` (null mutant,
   because every mutant is written that way and drops comments); and fail when that module
   raises on import (canary, which proves the tests load the copy). When one fails, the report
   says which and no mutant runs.
5. **What is mutated and what is run is read, never guessed.** Members are the `implements:`
   tags the member-drift spans key to a top-level Python definition; a file-level tag and a
   non-Python file are listed as skipped. Tests are `test*` methods of a class with a base,
   reached by a `verifies:` tag or by a class's `tested-by:` tag; a pytest-style function or
   anything else is listed as not runnable, never as a survivor.
6. **Five operators, one deterministic order:** comparison flip, `and`/`or` swap, `+`/`-`
   swap, numeric constant plus one, `return X` to `return None`, ordered by file, line,
   column and operator; `--max` (default 60) caps the run. A timeout and a mutant that does
   not compile are reported apart and never counted as killed. The score is
   killed / (killed + survived).

**Deliberately out of scope:** any RMnnn rule, a threshold or a criticality field; finding
trace gaps across requirements; suppressing equivalent mutants; adapters to mutmut,
cargo-mutants, Stryker or Mull; C and C++; incremental runs on a diff in CI; a nightly
workflow; an MCP tool; raising `TOTAL_LINE_CEILING`.

## Consequences

- First run, `ask --mutation REQ-BUGS-1116 --code ..` on this repository: 10 traced tests,
  60 mutants, 54 killed, 6 survived, 0 timeouts, score 90%, about 22 seconds. The survivors
  are listed in the pull request that proposes this record.
- Run from `plugin-full/` without `--code ..`, the same command reports that the scan found no
  `implements:` member: ADR-0086 skips the engine's own source in that narrow scan. The
  report says so instead of scoring nothing as a pass.
- CORE's logical lines change only by the dispatch branch in `reqmap.py` and the two flags in
  `cliflags.py`; the physical total gains the module.
- A survivor is a lead, not a verdict: an equivalent mutant (a change no test *could* notice)
  is reported like any other until a reader judges it.

## Revisit when

- A maintainer wants a survivor count in the gate: that needs a threshold, a criticality
  field and an answer to equivalent mutants, each a decision of its own.
- A consumer's tests are pytest functions: the "not runnable" list is then the measure of what
  a pytest runner would add.
- A run on another repository reports a false 100% that the three guards did not catch.
