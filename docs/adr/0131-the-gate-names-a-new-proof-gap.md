# ADR-0131 — The gate names a new gap in the proof

- **Status:** Accepted. Extends [ADR-0125](0125-gate-has-one-form.md): one rule joins those `gate`
  prints. [ADR-0049](0049-a-bare-gate-says-only-what-is-broken.md)'s reason for leaving `RM007` out
  stands, and so does [ADR-0092](0092-tests-that-cannot-fail.md)'s list under `gate --risk`.
- **Decided:** 2026-12-31, by the maintainer's decision.
- **Evidence:** [`examples/tool-comparison`](../../examples/tool-comparison/README.md), 29 planted
  mistakes. v12.0.0 passed five that take a requirement's proof away: a test file deleted, a new
  requirement with code and no test, an assertion replaced with `assert True`, a test emptied, and
  a test skipped. Four of them were in `gate --risk` already; the skipped test was nowhere.

## Context

ADR-0049 took "confirmed but no `tested-by`" off the commit screen, because a consumer got 16 such
lines on every commit and read none. That was right about old gaps and lost the new ones with them:
the moment a test is emptied is the moment someone can still say why.

## Decision

1. **`RM039` reports a gap that was not there before.** A gap is a confirmed requirement with no
   test, or a case whose every tagged test cannot fail or never runs.
2. **`_prooflock.json` holds what was there.** The first `sync` writes every gap; later ones only
   take closed gaps out. A gap that comes later is never written, so no `sync` hides it.
3. **It is a warning, and `--strict` makes it an error**, as for the other test links.
4. **Requirements with no test share one line.** However many there are, the gate prints one.
5. **An always skipped test counts as one that cannot fail**, in `gate --risk` and on the map too.

## Rejected

- **Comparing with the branch's base commit.** A CI checkout of depth 1 has no base, and the rule
  would be silent exactly where it matters.
- **Printing `RM007` again.** See ADR-0049.
- **Accepting a gap with `--accept-drift`.** `test_exempt:` already asks for the reason, in the
  requirement, where a reader looks for it.

## Consequences

- One more committed file. If it is not in git, `RM020` says so.
- Nothing changes on the day of the upgrade: the first `sync` records what is there. After that, a
  build with `--strict` can fail on a new gap.
- A requirement that goes back to draft leaves the record. Confirmed again with no test, it is
  reported: that is when a person has just read it.
- Only tests with a `verifies:` tag are judged, in Python, C and C++. A skip that depends on the
  platform is not a gap.
- `CORE_LOGICAL_BUDGET` rises from 7,412 to 7,481. `skippedtests.py` loads only for a tagged
  Python test.

## Revisit when

- A consumer carries `RM039` for weeks: then it is advice again.
- More than one in five case lines turns out to be a test that does check something.
