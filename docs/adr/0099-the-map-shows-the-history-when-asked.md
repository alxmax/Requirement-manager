# ADR-0099 — The map shows a requirement's history when `sync --history` asks, in `_map.html` only

- **Status:** Accepted. Extends [ADR-0098](0098-a-requirement-history-is-read-from-git.md)
  point 4 ("shown on request only") to the viewer, and unparks the `ROADMAP.md` Later item
  "The viewer shows a requirement's contract revisions", which is deleted in the same change.
  ADR-0098 point 3 stands: `_map.json` never carries the history.
- **Decided:** 2026-12-04
- **Evidence:** this corpus on 2026-12-04, Windows, 85 requirement files, 1151 file-commits:
  - a `git show` per commit read every blob in 55 s; one `git log --first-parent --follow`
    per file took 14.8 s and one `git cat-file --batch` for all 1151 blobs 1.1 s.
  - `sync --code .. --history` took 33 s in all; the history under `revisions` is 1.5 MB of
    a 4.1 MB `_map.html`. 157 ids have one revision, 99 two, 60 three, the rest more;
    no id was unavailable.

## Context

A maintainer asked to see the history on the map rather than in a terminal. ADR-0098 kept it
out of `_map.json` (the committed map would go stale on every contract change, and `sync`
would walk git for every id) and parked the viewer until the release anchor shipped. The
anchor is not what the reader asked for. `_map.html` is already gitignored and already
carries what only the local page needs (the build time, the branch, the forge), so it can
carry the history without making anything committed go stale.

## Decision

1. `sync --history` puts `{id: history}` under `revisions` in `_map.html`, the same record
   `gate --show ID --history --json` returns. `_map.json` never carries it, and `sync`
   without the flag does not read git for it. The published map (`deploy-map`) has none.
2. The corpus is read with one `git log` per file and one `git cat-file --batch` for every
   blob; each id's record equals the one-id path, which reads its blobs the same way.
3. The viewer shows the history in the requirement's spec: newest revision first and open,
   removed and added units, the trail end, an uncommitted edit, or why it is unavailable.
   A page without `revisions` shows no section.

## Consequences

- `sync --history` costs about half a minute here; plain `sync` costs nothing more.
- A page built with the flag goes stale like any `_map.html`: the next `sync` without it
  drops the history again.

## Revisit when

- Readers keep running `sync` without the flag and ask where the history went: make it the
  default for `_map.html` only if its cost falls below a few seconds.
- The published map is asked to show history: that needs tags and full history in
  `deploy-map`'s checkout first.
