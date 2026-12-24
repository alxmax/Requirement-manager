# ADR-0110 — The engine is published to PyPI as `requirement-manager`

- **Status:** Accepted.
- **Decided:** 2026-12-24, by the maintainer's decision.
- **Evidence:** `https://pypi.org/pypi/reqmap/json` answers with another project's `reqmap` 0.2.0,
  and `requirement-manager` answers 404. A wheel built from `main` at `0b4e4b76` holds no
  `_map_viewer.html`, and `sync` run from that wheel wrote no `_map.html`.

## Context

`pip install .` worked only from a checkout, under a name PyPI had already given away.

## Decision

- **The distribution is `requirement-manager`; the command and the import stay `reqmap`.**
- **The wheel carries the viewer template**, beside `reqmap.py`. `setup.py` copies it, because
  `pyproject.toml` cannot place a data file next to a top-level module. The engine is unchanged.
- **Publishing is started by hand on a release tag**, through Trusted Publishing, so no PyPI
  token is stored.
- **Copying the engine stays the offline install** and what the CI action runs (ADR-0001).

## Consequences

- An environment that also installs the other `reqmap` project has two owners for one name.
- PyPI never accepts the same version twice, so a bad upload costs a new version.

## Revisit when

- Someone reports that clash.
