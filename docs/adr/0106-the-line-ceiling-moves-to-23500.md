# ADR-0106 — The line ceiling moves to 23,500

- **Status:** Accepted.
- **Decided:** 2026-12-22, by the maintainer's decision.
- **Evidence:** `python scripts/check_engine_budget.py` on `main` at `a4099a39`: 22,968 physical
  lines in 94 files against the 23,000 ceiling; core 7,485 logical lines against a budget of
  8,000. The bug fixes of v8.36.4 to v8.36.11 took the total from 22,800 to 22,968.

## Context

ADR-0094 set `TOTAL_LINE_CEILING` to 23,000. 32 lines are left, less than one small fix with its
comments. The next change would stop a release for its size alone, before anyone has chosen
what to cut.

## Decision

- **`TOTAL_LINE_CEILING` moves from 23,000 to 23,500.** This leaves 532 lines of room.
- **The room is for the time until a refactoring, not in place of it.** The maintainer plans a
  refactoring or optimisation pass later; the pass that makes the engine smaller lowers the
  ceiling in the same commit.
- **`CORE_LOGICAL_BUDGET` stays at 8,000** (ADR-0103), and the rest of ADR-0053 stands.

## Consequences

- Fixes and one or two small features fit without a record of their own.
- The ceiling and the budget now leave similar room: 532 physical lines and 515 logical lines.

## Revisit when

- The refactoring starts: choose the cut and the new ceiling together.
- The physical total passes 23,400. Cut before the next feature instead of moving the ceiling
  again.
