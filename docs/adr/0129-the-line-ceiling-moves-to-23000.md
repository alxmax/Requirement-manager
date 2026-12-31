# ADR-0129 — The line ceiling moves to 23,000

- **Status:** Accepted.
- **Decided:** 2026-12-31, by the maintainer's decision.
- **Supersedes:** [ADR-0128](0128-the-line-ceiling-moves-to-21500.md).
- **Evidence:** `python scripts/check_engine_budget.py` with the v11.2.2 fixes: 21,483
  physical lines in 91 files, against the 21,500 ceiling ADR-0128 set the same day.

## Context

ADR-0128 left 81 lines of room. Three corrections used 64 of them: where `init` puts its tag,
which tests are listed as unable to fail, and the advice for untagged pages. The next
correction would need another record.

## Decision

- **`TOTAL_LINE_CEILING` moves from 21,500 to 23,000.**
- **`CORE_LOGICAL_BUDGET` stays at 7,400.** What `sync` and `gate` load is still held tight; a
  capability only some commands or some repositories need is loaded when it is called.

## Consequences

- Corrections and small features no longer need a cut elsewhere in the same change.
- The ceiling is again the one ADR-0117 set, and below the 23,500 of ADR-0106.

## Revisit when

- A change removes a module or a flag: lower the ceiling with what goes.
- The physical total passes 22,800.
