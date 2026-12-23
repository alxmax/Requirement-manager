# ADR-0107 — A draft holds no placeholder, and a test file gets no draft

- **Status:** Accepted.
- **Decided:** 2026-12-23, by the maintainer's decision.
- **Evidence:** `init --minimal` on one source file and its test file. Engine `2026-12-23` wrote
  5 files with 15 `TODO` lines. Engine `2026-12-23.1` writes 3 files with none.

## Context

`init` filled every section it could not write with a `TODO` line, so a first run handed the
reader a list of chores that named nothing. It also drafted a requirement for each test file. A
requirement whose only member is a test cannot be confirmed (RM006), so each of those was a file
to delete.

## Decision

- **An unwritten section is empty**, under a comment that says what belongs there.
- **A draft asks at most one question**, about the first line the scan found. The other lines are
  notes under Context, up to the same eight per file.
- **A test file gets no draft and no tag**, and is not reported as untagged. `init` prints how
  many it left. The author adds `tested-by:` where a test verifies a requirement.
- **A confirmed requirement that still holds a `TODO` clause or case gets an `empty-section`
  warning.** No new rule code: the existing check fits.
- The three rungs stay (ADR-0030).

## Consequences

- Drafts written by an older engine are not changed. Their `TODO` lines still read as unwritten.
- `init --wipe` strips `tested-by:` tags as before, and the drafting that follows no longer
  writes them back. Under ADR-0107 a wiped test file stays untagged until someone tags it.
- The coverage ratio leaves out untagged test files, so it can rise on upgrade with no new tag.

## Revisit when

- Authors report confirming drafts without noticing the notes under Context.
- A repository needs its untagged tests listed.
