# What stays still

v12.0.0 removed no flag and no verb; `sync` keeps the baseline of changed code
([ADR-0130](adr/0130-sync-keeps-the-baseline-of-changed-code.md)). The command line is six verbs: `init`, `gate`, `sync`, `clarify`, `ask`,
`mcp`. A test reads the registry and fails if that set changes
(`REQ-SURFACE-1095`). Removing or renaming a verb, or a flag a verb already owns, is a
major version. Adding a flag to a verb that exists is a minor version. An existing
invocation keeps working across 12.x.

The MCP tools `reqmap_gate` through `reqmap_release` are the same set they were on
2026-09-21, minus `reqmap_design`. Removing or renaming one of the thirteen is a change
to `REQ-MCPTOOLS-1028` first.

## Two ways to install

Copy `plugin-full/scripts/reqmap.py` and `plugin-full/scripts/reqmap_engine/` into the consumer
repository, under `scripts/`. That is the offline install: stdlib only, no package
index, and it is what the CI action runs.

`pip install requirement-manager` installs the same engine as the `reqmap` command, and so
does `pip install .` from a checkout of this repository. The offline viewer template
(`_map_viewer.html`) ships with both; without it, `sync` still
writes `_map.md` and `_map.json`.

## What the first day looks like

`init` drafts requirements from the code that is there, and `gate` checks them.
The command alone confirms nothing. An assistant that has the skill also fills the drafts of this
first run, and confirms those a test proves, with no open question and no possible bug. They keep
`owner: auto` until a person has read them
([ADR-0127](adr/0127-the-first-init-confirms-what-a-test-proves.md)). Without tests, all stay `draft`.
After the first run, only a person sets `status: confirmed`.
