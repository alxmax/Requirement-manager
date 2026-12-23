# What stays still

v9.0.0 removed eighteen flags and no verb
([ADR-0109](adr/0109-v9-removes-the-flags-nobody-used.md)). The command line is six verbs: `init`, `gate`, `sync`, `clarify`, `ask`,
`mcp`. A test reads the registry and fails if that set changes
(`REQ-SURFACE-1095`). Removing or renaming a verb, or a flag a verb already owns, is a
major version. Adding a flag to a verb that exists is a minor version. An existing
invocation keeps working across 9.x.

The MCP tools `reqmap_gate` through `reqmap_release` are the same set they were on
2026-09-21, minus `reqmap_design`. Removing or renaming one of the thirteen is a change
to `REQ-MCPTOOLS-1028` first.

## Two ways to install

Copy `plugin-full/scripts/reqmap.py` and `plugin-full/scripts/reqmap_engine/` into the consumer
repository, under `scripts/`. That is the offline install: stdlib only, no package
index, and it is what the CI action runs.

From a checkout of this repository, `pip install .` installs the same engine as the
`reqmap` command. It is not published to a package index by this version. The offline
viewer template (`_map_viewer.html`) ships with the copy; without it, `sync` still
writes `_map.md` and `_map.json`.

## What the first day looks like

`init --minimal` drafts requirements from the code that is there, and `gate` checks them.
Set `status: confirmed` only after a person has read the file. The assistant does not
confirm it.
