# ADR-0103 — The core budget moves to 8,000

- **Status:** Accepted.
- **Decided:** 2026-12-21, by the maintainer's decision.
- **Evidence:** `python scripts/check_engine_budget.py` on `main` at `565029ed`: core 7,402
  logical lines in 66 modules against a budget of 7,500; physical total 22,729 against the
  23,000 ceiling. The pending speed-up that shares one masking pass per file and memoises the
  body readers measures 7,429.

## Context

ADR-0095 moved `CORE_LOGICAL_BUDGET` to 7,500 so that the budget left room above the measured
core instead of tracking it line by line. Since then the core grew from 7,168 to 7,402. The
room left is 98 logical lines, or 71 once the speed-up lands. That is less than one feature
that adds a flag, its dispatch and its map lines.

## Decision

- **`CORE_LOGICAL_BUDGET` moves from 7,500 to 8,000.** This leaves 598 logical lines of room
  above today's measured core.
- **Everything else in ADR-0053 stands.** CORE is still derived on every run. The unit is
  still `tokenize.NEWLINE`. A capability that only some commands need is still imported at
  call time and stays out of CORE. A cut that removes a CORE module still lowers the budget
  to the measured result in the same commit.
- **`TOTAL_LINE_CEILING` stays at 23,000.** The physical total is the alarm that this move
  does not touch.

## Consequences

- A feature that fits in the room needs no record of its own for the budget. A change that
  would cross 8,000 fails `check_engine_budget.py` and asks for a decision, as before.
- The ceiling is now the nearer limit: 271 physical lines of room today. The next large
  feature will meet the ceiling before it meets the budget.

## Revisit when

- The measured core passes 7,900. Decide whether to cut, make a module lazy, or move the
  budget, in a new record.
- The physical total reaches 23,000.
