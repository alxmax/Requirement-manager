# ADR-0126 — The design review is a skill of its own

- **Status:** Accepted. Supersedes, for the design review,
  [ADR-0051](0051-the-oop-design-review-returns-to-the-engine.md), which put the review in the engine
  "and not a separate tool". Its checks and limits stay.
- **Decided:** 2026-12-29, by the maintainer's decision, after a trial branch.
- **Evidence:** moving it takes the engine from 22,100 to 21,347 lines and its core from 7,776 to
  7,341 logical lines. On this repository the script gives the 28 candidates `ask --design` gave.

## Context

The review reads code, not requirements. Inside the engine it is copied into every repository that
vendors it, `sync` runs it every time, and its rows need an exception in the map's freshness check
(issue #243). ADR-0051 accepted those costs to have one tool. Since then the engine has a line
ceiling it has reached, and the aim is fewer commands and flags.

## Decision

1. **The review moves to `skills/design-review/`**: one script, `design_review.py [FOLDER] [--json]`,
   with no import from the engine.
2. **The engine drops `ask --design`** and the design rows of `_map.json`, `_map.md`, `gate --risk`,
   `gate --audit` and the end of `sync`.
3. **Limits stay in `requirements/_config.json`** under the same `DESIGN_*` names. The skill reads
   them; the engine ignores them without a message. `DESIGN_RULES` is another feature and stays.
4. **A design block in an older map is still ignored by the freshness check**, and so is the map's
   list of the engine's commands. Updating the engine does not fail a gate.
5. **A copy of the skill inside a repository is not scanned for tags**, like a copied engine.

## Consequences

- Removing a flag needs a major version.
- The viewer's design ring and Design tab appear only on a map an older engine wrote. Their code
  leaves in a later change.
- The score is no longer recorded, so nobody sees it move unless they run the skill.
- A repository that has only the vendored engine, without the plugin, has no design review.

## Revisit when

- Someone misses the score in the map: the skill can write its own file, and the engine stays out.
