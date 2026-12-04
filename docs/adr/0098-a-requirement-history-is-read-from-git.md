# ADR-0098 — A requirement's history is read from git, counted in contract revisions, and never stored

- **Status:** Accepted. Replaces the `ROADMAP.md` "Not now" line "Requirement history —
  `git log -L` on the requirement's block is enough", which is deleted in the same change.
  Leaves [ADR-0003](0003-drift-baseline-shape.md) (the lock stays byte-stable) and
  [ADR-0006](0006-three-version-axes.md) (a version number per consumption mechanism) as they are.
- **Decided:** 2026-12-03
- **Evidence:** a prototype run over all 382 requirements of this corpus on 2026-12-03, walking
  every commit of each file (`git log --follow`, all parents):
  - commits touching the file: median 14 (IQR 11–23); commits where the block is present:
    median 9 (IQR 6–15); contract revisions: median 2 (IQR 1–3), maximum 33; 148 ids have one.
  - 250 ids are missing from some earlier commit of their own file. 121 were added to a file
    that already existed (a birth, nothing lost). 129 appeared in the commit where other ids
    left the file: 13 are one-to-one renames that kept stem and number
    (`REQ-INIT-012` → `ARCH-INIT-012`), 116 are folds of several old ids into one new one.
    One id (`REQ-VIEWER-1145`) is absent from one commit after it first appeared.
  - `gate --show ID --history` on `main` at `5577883`, first-parent: `ARCH-DRIFT-003` 4
    revisions over 11 commits (5 over 13 counting branch commits), `REQ-DRIFT-841` 2 over 8,
    `ARCH-INIT-012` 4 over 12, the trail ending at `544a6ac` with `REQ-INIT-012` named.
    About 1 s on Windows.
  - `git log --follow --reverse` returns one commit: git reverses before it follows.

## Context

A maintainer edits a requirement today and wants to know tomorrow what it said before and what
changed. `_driftlog.json` keeps only the last waiver per id, and `_reqlock.json` only the current
hash. The record that `git log -L` was enough was right that git holds the answer and wrong that
a reader would get it: `-L` follows lines, not a block whose id, file and directory all moved
(`plugin/` → `plugin-full/`, `REQ-` → `ARCH-`), and it shows every reworded explanation as a
change.

Three shapes were prototyped. A derived counter of contract changes with a clause diff. A
semver per requirement computed from that diff, which bumped its patch on commits that never
touched the block and could not tell a reword from a breaking change, so its major number
reached 3 on rewording alone. And an anchor to the plugin release that first shipped each
revision, which reads tags a CI checkout does not always fetch.

## Decision

1. **A revision is a change of `binding_hash`** along the first-parent history of the
   requirement's file. The intent quote, the Context, the frontmatter and other blocks in the
   same file are outside it, as they are outside drift. A contract that returns to an earlier
   wording is a new revision. The count is named "contract revision", `r1`…`rN`.
2. **What changed** is a diff of units: one clause bullet, one bold group label or one case,
   continuation lines joined. Each revision lists the units it removed and added.
3. **Nothing is stored.** No lock, map, sidecar or frontmatter field carries it, so it cannot
   drift from git and no one keeps a number by hand. It is not in `_map.json`: the committed
   map would go stale on every history-only change, and `sync` would walk git for every id.
4. **It is shown on request only:** `gate --show ID --history` and `reqmap_show(id,
   history=true)`, from a module `sync` and `gate --full` never import.
5. **What git cannot answer is said.** A shallow clone, a directory outside a work tree or a
   file with no commit print `History: unavailable (<reason>)`. An id that first appears in a
   file that already existed, or a file created in a commit that deleted requirement files
   beside it, prints `trail ends at <sha>` with the ids or files that left, same trailing
   number first. A shorter list with no marker is a defect.

Not built: a per-requirement semver, for the two reasons above. Not yet: the release anchor and
the viewer, which wait on tags being reliably fetched; and following an old id into another
file, which the 13 one-to-one renames may not justify (the marker already names the old id).

## Consequences

- One lazy module and one flag; the core budget does not move.
- A first-parent count is lower than an all-commits count when a branch changed a contract
  twice before merging. That is the history `main` saw, and it does not depend on merge order.
- The history of a requirement older than this corpus's 2026-09-03 restructure ends at a
  marker, not at its first wording.

## Revisit when

- A reader is misled by a history that ended without a marker: the marker rule is incomplete.
- A request to follow an old id lands twice: build alias following on the stem-and-number rule
  the 13 renames share.
- Tags are fetched in every CI checkout: the release anchor can be unparked.
