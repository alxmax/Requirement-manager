# ADR-0111 — A milestone that is not ready is not the next release

- **Status:** Accepted.
- **Decided:** 2026-12-24, by the maintainer's decision.
- **Supersedes:** the part of [ADR-0040](0040-a-release-is-cut-from-the-plan.md) that takes the
  lowest planned milestone whatever its date.

## Context

`sync --release` with no version took the lowest milestone planned above the declared version.
That is right while work goes out in the plan's order. A repository that ships fixes under a
milestone months away was offered that milestone's number for each of them, and `--apply` would
have written it.

A milestone whose date passed with nothing released was read by the chart and by no check.

## Decision

1. **`sync --release` refuses a milestone that is due later, or that has open `TODO.md` items
   under it,** and prints the command with the next patch version. A named version is not held
   to this.
2. **Open bars and unticked `ROADMAP.md` items do not hold a release.** They are the work it
   announces, and they are ticked after it.
3. **`sync` and `gate --audit` name a planned version past its `due` and not released.** It is a
   report, never a gate rule, like the rest of the plan's content (ADR-0057).

## Consequences

- A release cut a day before its milestone's `due` needs the version by name.
- A plan with no `due` and no `TODO.md` behaves as before.

## Revisit when

- Someone names the version on most releases, which would mean the plan no longer decides it.
