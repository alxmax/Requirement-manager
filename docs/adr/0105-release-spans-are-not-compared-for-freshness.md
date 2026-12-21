# ADR-0105 — A release's span is left out of the map's freshness check

- **Status:** Accepted.
- **Decided:** 2026-12-21, by the maintainer's decision.
- **Evidence:** `main` at `c9c9547a`: `gate-and-tests` and `published-action` failed with
  `map is stale: _map.json`, and `deploy-map` was skipped. The only difference was `v8.36.2`'s
  `first_commit`, `2026-12-21` committed and `2026-12-18` fresh. Pull request #509 refreshed
  the map by hand.

## Context

`history.release_spans` ([REQ-HISTORY-1003]) draws each release from the first commit after
the previous tag through its own tag. A release with no tag yet is a point on its CHANGELOG
date. The map is committed in the pull request that bumps the version, before the tag exists.
The `release` job then pushes the tag on the merge commit, without a commit of its own.

From that moment the fresh map differs from the committed one, and the freshness check fails
on `main` until someone runs `sync` again and merges the result. It is not new: with their
tag present, the maps committed for `v8.33.2` and `v8.34.0` are stale too. Then the next merge
already carried a refreshed map. The merge after `v8.36.2`, worked on from 2026-12-18 to
2026-12-21, did not.

The freshness check answers one question: did a commit change something the map reflects
without running `sync`? A tag pushed by CI is not such a commit.

## Decision

- **`_strip_generated` removes `first_commit` and `last_commit` from every `history` entry of
  `_map.json` before the comparison.** This is the same treatment `repo`, `branch` and
  `engine_version` already get: fields the environment changes and the corpus does not.
- Every other field of `history` is still compared: version, date, headline and body.
- The release job does not commit a refreshed map. `main` takes changes only through a pull
  request, and a bot that bypasses that rule would weaken it for one generated line.

## Consequences

- A release no longer turns `main` red.
- The committed `_map.json` can carry a release's old point until the next `sync` on any
  pull request. The published map is rebuilt by `deploy-map` from a full clone, with every tag
  pushed by then. That job does not wait for `release`, so the newest release stays a point
  there until the next push to `main`.
- A span that is wrong in the committed map is not caught by the gate. The span is computed
  from git on every build, so the committed copy is never its source.

## Revisit when

- The map's history gains a field read from tags or other refs. It belongs in the same strip.
