# ADR-0110 — The map may stay out of git, and the member lock names its engine

- **Status:** Accepted.
- **Decided:** 2026-12-24, by the maintainer's decision.
- **Supersedes:** the part of [ADR-0034](0034-one-rendered-map-built-where-it-is-published.md)
  that keeps `_map.json` committed as the viewer's input. [ADR-0005](0005-committed-build-artifacts.md)
  stands: the vendored viewer is still committed and re-derived in CI.
- **Evidence:** in this repository `_map.json` is 2.4 MB, and 72 of the 98 commits made in
  December 2026 rewrite it (`git log --no-merges -- plugin-full/requirements/_map.json`). It
  grows with the corpus, so a larger repository pays more.

## Context

Everything in `_map.json` and `_map.md` is rebuilt by `sync` from the requirements and the
code. Committing them bought a copy to read on GitHub and a freshness check, and cost a
conflict on almost every pair of branches.

They could not simply leave. `sync` tells an engine upgrade from an edited contract by the
engine that wrote the lock, and it read that version from the map committed beside the lock.
With no map in git, an upgrade that hashes contracts differently sends every one of them back
to `draft`.

## Decision

1. **`_memberlock.json` carries `engine_version`,** and `sync` reads it first. A commit from
   before this record still has it in its map. `_reqlock.json` gains nothing
   ([ADR-0003](0003-drift-baseline-shape.md)).
2. **`init` lists the map files in `.gitignore`,** except one git already tracks.
3. **Nothing is taken out for anyone.** A committed map is still compared with a fresh one.
   When it is 1 MB or more, `sync` prints the command that untracks it.

## Consequences

- A map that is not in git is not readable on GitHub. A repository that wants one attaches it to
  a release or publishes it.
- A fresh clone has no map until its first `sync`. The MCP server lists no requirement
  resources until then; its tools do not need the map.
- A script that reads `_map.json` from a checkout runs `sync` first.
- The old copies stay in git history; the repository does not get smaller, it stops growing.
- An engine older than this one reads the new member lock and ignores the key.

## Revisit when

- A consumer needs the map at every commit and cannot run `sync` there.
