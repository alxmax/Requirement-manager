# ADR-0117 — The line ceiling moves to 23,000

- **Status:** Accepted.
- **Decided:** 2026-12-28, by the maintainer's decision.
- **Supersedes:** the ceiling set by [ADR-0115](0115-the-line-ceiling-moves-to-22500.md).
- **Evidence:** `python scripts/check_engine_budget.py` at v9.8.0: 22,499 physical lines in 94
  files against the 22,500 ceiling; core 7,901 logical lines against a budget of 8,000.

## Context

ADR-0115 set `TOTAL_LINE_CEILING` to 22,500. One line is left, so the next fix would stop a
release for its size alone.

## Decision

- **`TOTAL_LINE_CEILING` moves from 22,500 to 23,000.** This leaves 501 lines of room.
- **`CORE_LOGICAL_BUDGET` stays at 8,000** (ADR-0103), and the rest of ADR-0053 stands.

## Consequences

- Fixes and small features fit again without a record of their own.
- The core budget is now the nearer limit: 99 logical lines of room. Code that only some
  commands need stays out of the core by loading at call time.

## Revisit when

- The physical total passes 22,900. Look for a cut before the ceiling moves again.
- A cut makes the engine smaller: lower the ceiling in the same commit.
