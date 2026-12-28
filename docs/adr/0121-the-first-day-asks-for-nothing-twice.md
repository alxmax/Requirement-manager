# ADR-0121 — The first day asks for nothing twice

- **Status:** Accepted. Amends point 2 of the Decision in
  [ADR-0049](0049-a-bare-gate-says-only-what-is-broken.md); the rest of it stands.
- **Decided:** 2026-12-28, by the maintainer's decision.
- **Evidence:** v9.10.0 set up in throwaway repositories, one empty, one of 4 files, one of 199.
  One run each, so no adoption by a team was observed.

## Context

Three things went wrong between `init` and the first confirmed requirement:

- `init` puts the map in `.gitignore` (ADR-0111), yet a local copy older than the last edit failed
  the gate and the hook, asking for a commit of a file git ignores. A clean clone passed.
- A person who wrote the clauses and `status: confirmed` in one edit was sent back to `draft`: the
  lock held the text of the empty draft, so the first text read as an edited contract.
- An empty draft could be confirmed, and the bare gate answered `All clean`.

## Decision

1. **Only a map git tracks is compared.** Without a git work tree every map on disk still is.
2. **The first text of an empty draft is not drift.** The engine knows the hash of the empty
   drafts `init` writes; `_reqlock.json` gains nothing.
3. **The bare gate names a confirmed requirement with no clause**, as a warning, also under
   `--strict`.

## Rejected

- **Another word than `PASS` while nothing is confirmed.** The same line already says
  `0 confirmed` and `text not enforced`, and scripts read the word.
- **`init` choosing a part of a large repository.** The size to start at would be a guess, and
  `.reqmapignore` already narrows the scan.

## Consequences

- A requirement confirmed while empty keeps its status when its first text arrives. Point 3 names
  it until then.
- A draft left empty by an older engine, with other template text, is still sent back once.

## Revisit when

- Five real first adoptions are recorded and one of them stops at another step.
