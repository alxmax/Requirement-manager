# ADR-0118 — A parent does not share its child's code

- **Status:** Accepted. Extends [ADR-0003](0003-drift-baseline-shape.md) and
  [ADR-0085](0085-drift-holds-on-an-existing-corpus.md); neither file format changes.
- **Decided:** 2026-12-28, by the maintainer's decision.
- **Evidence:** this repository at `2c8193cc`. Of 326 confirmed `level: code` requirements, 131
  had a member hash. Leaving out an owner that another owner satisfies gives 224.

## Context

ADR-0003 hashes only code dedicated to one requirement, so that an edit to shared code does not
nag a dozen contracts. The rule counted tags, and a function tagged by a requirement and by the
architecture requirement above it counted as shared. It is one contract seen from two rungs, and
a change in it was reported to nobody.

`gate --since` had the same gap and hid it: its note that shared code is not in the list was
printed only under a list with rows. A branch that changed shared code alone got no word.

## Decision

- **An owner that another owner of the same key names in `satisfies:`, directly or through a
  chain, does not count.** The change is reported to the child only.
- **The rule reads `satisfies:`, not `level:`.** `level:` is optional (ADR-0019). Excluding
  `level: architecture` would give 229 here, five more, by ignoring an architecture requirement
  that is not a parent of the other owner. That one is a second contract, and the code is shared.
- **Code that unrelated requirements share still has no hash.** `gate --since` names it with its
  owners when its file changed, and says that it cannot tell whether that code changed.

## Consequences

- One changed definition still gives one alert, now for more definitions.
- `_reqlock.json` and the schema of `_memberlock.json` stay. A key with no recorded hash is
  skipped, so the first `sync` after an upgrade records the new keys and reports no drift.
- Until that `sync` is committed on the target branch, `gate --since` cannot list the new keys.
- A parent tagged beside its child is never named by member drift for that code.

## Revisit when

- Code shared by unrelated requirements gets one grouped alert of its own: that needs a stored
  hash per shared key, or a comparison with the code at the ref.
- A real change is missed because only the child was named and the parent's text was the wrong one.
