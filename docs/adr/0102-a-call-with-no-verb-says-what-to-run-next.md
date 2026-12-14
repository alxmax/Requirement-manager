# ADR-0102 — A call with no verb says what to run next, and help shows the everyday flags first

- **Status:** Proposed. Keeps [ADR-0037](0037-the-command-surface-is-already-five-the-cut-is-one-mode-per-release.md)
  (no verb is added or removed) and [ADR-0044](0044-questions-leave-the-verdict-verb.md);
  changes the bare-call clause of `REQ-CMDREGISTRY-1085`, which said the call never scans.
- **Decided:** 2026-12-14, proposed for the maintainer's review in a pull request.
- **Evidence:** the maintainer, the tool's main human user, reports using only `sync` and
  `gate` since adopting it. The CLI has 6 verbs and 70 flags (init 11, clarify 4, sync 28,
  gate 13, ask 13, mcp 1). `gate --risk` already ranks what to do next, but it names
  requirements, not commands, and a person who types only `gate` never finds it. The
  automated callers (`check/action.yml`, both pre-commit hooks, the MCP tools in
  `reqmap_engine/mcp.py`, the shipped skills) call the modes by flag.

## Context

Three answers were weighed. Cutting the CLI to five or six commands with no flags would
rewrite every automated caller and the skills for a reader who already gets by with two
commands. Keeping every flag but showing all of them in `<verb> --help` leaves the 28 of
`sync` between a person and the one they need. A ranked list of the next commands answers
"what now" without asking the person to learn the surface at all.

## Decision

1. Flags stay. No verb or flag is removed beyond the v9.0.0 batch already in `ROADMAP.md`.
2. `<verb> --help` lists the flags `EVERYDAY` in `reqmap_engine/commands.py` names for that
   verb (`init --minimal`; `sync --accept-drift`; `gate --risk`, `--show`, `--full`), counts
   the rest and names `--help --all`, which prints every flag as before. A verb with no
   everyday flag prints no empty `Flags:` block. `EVERYDAY` is read by the help only: no
   generated artifact changes.
3. A Next block (`reqmap_engine/nextsteps.py`) lists at most three commands, each with its
   reason, from what the bare gate, the map check and the `gate --risk` buckets already find:
   `gate` on an error, `sync --accept-drift` for confirmed drift, `sync` for member drift or
   a stale map, then `gate --show ID` per bucket. Each command repeats the workspace flags
   the call was given. It adds no gate rule and writes nothing.
4. `gate --risk` prints it first. A call with no verb prints the overview and the same block
   on stderr, nothing on stdout, and still exits 2, so a script that forgot its verb still
   fails. It scans only where `requirements/` exists, and a failed scan prints the overview
   alone.

## Consequences

- The bare call now reads the repository when `requirements/` exists: a few seconds on a
  large corpus where it used to be instant. `gate --risk` pays the same, once.
- `--help` for `ask`, `clarify` and `mcp` shows no flag by default, only the count and the
  `--all` hint.
- The recommendation is only as good as the signals beneath it; it adds none.

## Revisit when

- v9.0.0 is cut: whether a bare call should exit 0 is decided there, by a record that
  supersedes point 4, never earlier.
- A person reports a recommended command that was wrong for the state they were in.
