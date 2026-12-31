# ADR-0128 — The line ceiling moves to 21,500

- **Status:** Accepted.
- **Decided:** 2026-12-31, by the maintainer's decision.
- **Supersedes:** the line ceiling set by
  [ADR-0126](0126-the-design-review-is-a-skill-of-its-own.md); the rest of that record stands.
- **Evidence:** `python scripts/check_engine_budget.py` at `01b6a904`: 21,419 physical lines in
  90 files against the 21,400 ceiling; core 7,376 logical lines against a budget of 7,400.

## Context

v10.0.0 lowered the ceiling to 21,400, and `main` had reached exactly that number, so any
correction that adds a line was over it. The excerpts of `sync --evidence` lost lines of code
without saying so; telling a docstring from a string, and a comment from code that starts with
`*`, costs 19 lines.

## Decision

- **`TOTAL_LINE_CEILING` moves from 21,400 to 21,500.** This leaves 81 lines of room, for
  corrections and not for a new capability.
- **`CORE_LOGICAL_BUDGET` stays at 7,400.**

## Consequences

- A small correction no longer needs a cut elsewhere in the same change.
- The engine is still smaller than before v10.0.0.

## Revisit when

- A change removes a module or a flag: lower the ceiling with what goes.
- The physical total passes 21,480.
