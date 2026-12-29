# ADR-0124 — `init` has one form

- **Status:** Accepted, for v10.0.0. Supersedes
  [ADR-0101](0101-a-wipe-is-previewed-before-it-runs.md) whole. Amends
  [ADR-0043](0043-the-engine-is-served-over-mcp.md) and
  [ADR-0096](0096-mcp-json-uses-relative-paths.md) on who writes the client configs, and
  [ADR-0021](0021-corpus-grows-only-by-design.md), whose one exception, the wipe, is gone.
- **Decided:** 2026-12-29, by the maintainer's decision.
- **Evidence:** the registry at v9.12.1 gives `init` six flags. A bare run in a GitHub repository
  with a `docs/` folder wrote seven files besides the requirements: a roadmap, a dated plan, a
  changelog, a release workflow, two MCP configs and a web page. Every install guide in this
  repository already said `init --minimal`.

## Context

The recommended first command was the one with a flag, and the bare one filled a new repository
with files nobody had asked for. `--plan` answered in JSON what the drafts themselves show, and
`--wipe` could delete every requirement a team had written.

## Decision

1. **`init` does what `init --minimal` did**: `requirements/`, `.reqmapignore`, the map's lines in
   `.gitignore`, a draft and a tag per untagged source file, the lock and the map.
2. **`--minimal` and `--no-site` stay accepted, with no effect**, so an older script still runs.
3. **`--plan`, `--wipe`, `--dry-run` and `--apply` are removed.** Each exits 2 and writes nothing.
4. **The plan, changelog, release workflow, MCP configs and project page are templates in the
   skill's `references/`.** An assistant adds one when asked. `sync` still refreshes the regions of
   a project page that carries them.
5. **Code with no caller left the engine**: the extraction plan, the wipe, the seeds, `mcpconfig`
   and `site_template`.

## Rejected

- **A question at the start** about which files to add. The maintainer wants one path.
- **Keeping `--wipe`.** Git undoes a first run, and no other path should delete requirements.
- **Refusing `--minimal`.** It is in guides and scripts already published.

## Consequences

- A breaking change: it needs a major version, and `check@v9` stays on the old one.
- `init` has no preview. A throwaway branch or a copy of the repository is one.
- Someone with the engine and no assistant copies the templates by hand.
- `BUS_FANIN_THRESHOLD` and `SPLIT_LOC_THRESHOLD` are ignored in `_config.json`.

## Revisit when

- Two repositories ask for a preview, or for one of the optional files from the command.
