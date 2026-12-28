# ADR-0120 — Test results are read, not run

- **Status:** Accepted.
- **Decided:** 2026-12-28, by the maintainer's decision.
- **Evidence:** a `verifies:` tag on a test that fails, is skipped or never runs passes
  `gate --strict` like one on a test that passes. Reports written by pytest 8.3 and by
  `node --test` name the test and its class or file, and neither names a commit.

## Context

The gate proves that a test is linked to a case. It cannot say whether that test ran, passed, or ran
on this code. ADR-0109 removed `ask --mutation`, which ran tests itself and which nobody used. Every
CI already runs the tests and can write JUnit XML.

## Decision

- **`gate --results` reads JUnit XML that another tool wrote.** The engine starts no test.
- **The link is the `verifies:` tag.** A result counts for a case only when the tag sits on that test.
  A `tested-by:` tag names no case, so it gets no result.
- **No guess.** Two tests that fit equally well are `unclear`, and a test the report does not name is
  `not in the report`. Neither is a pass.
- **The caller states the commit** with `--results-commit`. Without it the output says the commit is
  unknown; with another commit than the one checked out, that the results are old.
- **Report only.** The verdict and the exit code stay the gate's. A report that cannot be read exits 2,
  because the caller asked for it by name.
- **Nothing is stored.** A result kept in the repository would be old at the next commit.

## Consequences

- Two flags on `gate`. The code is loaded only when they are used, outside the core budget.
- A failing test still has to stop the merge through the CI step that ran it.
- Java, Kotlin, C# and others give `unclear` or `not in the report` until their test names are read.
- Line coverage is not read. It says that code ran, not that a case holds.

## Revisit when

- A pull request verdict needs required tests: a missing result would then have to block.
- No repository passes `--results` for a year; it then leaves, as ADR-0109 did with the others.
