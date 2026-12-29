# MCP server (`reqmap.py mcp`)

Part of the `requirement-manager` skill; [SKILL.md](../SKILL.md) links here.

The engine is also served over the Model Context Protocol (ADR-0043). When the `reqmap_*`
tools are available in this session (in Claude Code they appear as `mcp__reqmap__reqmap_gate`
and so on), **ask the corpus through them instead of the terminal**: they take typed
arguments, return JSON and are marked read-only, which a client may honour by not asking
before each call (whether it does is the client's setting). Use the
terminal for what the server does not offer. When the tools are absent, every command above
works the same from the shell.

| Question | Tool | Same as |
|---|---|---|
| Is the repo in step? (exit 1 is a FAIL verdict, not a tool error) | `reqmap_gate` | `gate` |
| What should I do next? | `reqmap_next` / `reqmap_health` | `gate --risk` / `--risk --json` |
| What does this requirement say, and where is its code? | `reqmap_show(id)` | `gate --show ID --json` |
| How did this requirement change, and what did it say before? | `reqmap_show(id, history=true)` | `gate --show ID --history --json` |
| Which requirement covers X? | `reqmap_search(query)` | `ask --search Q --json` |
| Everything that is wrong, at once | `reqmap_audit` | `gate --audit --json` |
| Do two contracts overlap? | `reqmap_dupes` | `ask --dupes --json` |
| What is unanswered in a requirement? | `reqmap_clarify(id)` | `clarify ID --json` |
| Review plan / tag coverage | `reqmap_review(id)` / `reqmap_untagged` | `ask --review` / `gate --risk --untagged` |
| What would the next release cut? | `reqmap_release_plan` | `sync --release --json` |

**Resources.** `reqmap://requirement/<id>` is one requirement's dossier, and `reqmap://map`
the `_map.json` the last `sync` wrote (after a fresh clone, run `sync` once). Attach a requirement as a resource when the task is "implement
or change this requirement", so the contract is in context before any code is written.
Claude Code and Visual Studio list resources; Copilot's other clients (VS Code, the CLI,
the cloud agent) list only tools, so there call `reqmap_show(id)` instead.

**Writing is opt-in.** `reqmap_sync` and `reqmap_release` exist only when the
user started the server with `--allow-writes`. Without them, run `sync` in the terminal as
before; never ask the user to restart the server with writes just to save a command. Some
decisions stay with a person whichever path runs them: flipping `status: confirmed`, the
reason passed as `accept_drift`, and `status: deprecated`, which the server does not offer at all.

**Setup.** When a person asks for the server, write the config of the client they use. Never edit
one that exists: say which entry is missing. The engine must be inside the repository, or a clone
could not start it. On macOS and Linux the command is `python3`.

`.mcp.json`, read by Claude Code and Copilot. Its paths are relative, because the clients that
read it share no variable:

```json
{"mcpServers": {"reqmap": {"type": "stdio", "command": "python",
  "args": ["./scripts/reqmap.py", "mcp", "--root", ".",
           "--reqs", "./requirements", "--code", "."]}}}
```

`.vscode/mcp.json`, read by VS Code:

```json
{"servers": {"reqmap": {"type": "stdio", "command": "python",
  "args": ["${workspaceFolder}/scripts/reqmap.py", "mcp", "--root", "${workspaceFolder}",
           "--reqs", "${workspaceFolder}/requirements", "--code", "${workspaceFolder}"]}}}
```

Claude Code asks the user once to approve the project server. Each call runs the CLI in a fresh
process and rescans the tree, so batch questions instead of calling a tool in a tight loop.
