# ADR-0115 — The line ceiling moves to 22,500

- **Status:** Accepted.
- **Decided:** 2026-12-26, by the maintainer's decision.
- **Supersedes:** point 5 of [ADR-0109](0109-v9-removes-the-flags-nobody-used.md).
- **Evidence:** `python scripts/check_engine_budget.py` on the review-page branch at `370f4a2f`:
  22,163 physical lines in 93 files against the 21,800 ceiling; core 7,655 logical lines against
  a budget of 8,000.

## Context

The review page needs the engine to read excerpts and history (`sync --evidence`), to serve the
page and write what a person answers (`sync --open`,
[ADR-0113](0113-the-page-writes-what-a-person-answers.md)), and to list the questions to sort
([ADR-0114](0114-a-question-has-to-earn-its-place.md)). Those are three new modules, all standard
library.

## Decision

- **`TOTAL_LINE_CEILING` moves from 21,800 to 22,500.** This leaves 337 lines of room.
- **`CORE_LOGICAL_BUDGET` stays at 8,000** (ADR-0103), and the rest of ADR-0053 stands.

## Consequences

- The suite passes again on the branch, so it can become a pull request.
- The engine is larger than after the v9.0.0 cut by the size of the review page's half in Python.

## Revisit when

- The classic viewer is removed in favour of the review page: lower the ceiling with what goes.
- The physical total passes 22,400.
