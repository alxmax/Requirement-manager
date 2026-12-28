# ADR-0119 — Changed shared code is one review row

- **Status:** Accepted. Replaces the third point of the Decision in
  [ADR-0118](0118-a-parent-does-not-share-its-childs-code.md); the rest of it stands.
- **Decided:** 2026-12-28, by the maintainer's decision.
- **Evidence:** a function tagged by three requirements, `>= 100` changed to `> 100`, then `sync`:
  `gate --strict` passes, and `gate --since` could name the place only because its file changed. It
  named every other shared place in that file too.

## Context

Code that unrelated requirements share has no recorded hash (ADR-0003, ADR-0118), because a change
in it names no single contract. ADR-0118 left two ways to report it: store a hash per shared place,
or compare with the code at the ref.

## Decision

- **`gate --since REF` compares shared code with the commit where the branch left REF**, reading
  that commit's files with the readers used for today's. One changed place is one row under
  `REVIEW`, with every requirement that tags it.
- **No hash of shared code is stored.** `sync` would overwrite it, and the change would be reported
  once. The commit cannot be overwritten, and a branch that left before the upgrade is compared too.
- **A row is a request to read.** It changes neither the verdict nor the exit code, `--strict`
  included, and does not say that a requirement is broken.
- **What cannot be compared is said**: a place that is gone, and an earlier version git cannot read.

## Consequences

- Unchanged shared code in a changed file is no longer listed.
- Bare `gate` and `gate --strict` still say nothing about shared code; the review needs `--since`.
- A tag outside any definition covers the whole file, so any edit to that file gives a row. Those
  rows come last and say `(whole file)`.
- A rename is a row for the old name. New shared code is not a row.

## Revisit when

- A pull request verdict needs an open review to block: that is a new rule, not this list.
- The rows are mostly whole files in a real repository.
