# requirement-manager

A written contract for every feature of your project, and a small Python script that
checks your code still honours it. Each requirement is one Markdown file; your code links
back to it with a one-line comment (`# implements: AUTH-LOGIN-001`). When the contract or
the code moves without the other, the gate says so, and a map shows how the requirements
connect. It keeps an AI agent, or two of them, from re-deciding what you already settled.

This plugin ships three skills and the engine:

- **`requirement-manager`**: set up, draft, sync, confirm, update-engine and triage
  requirements, and run the drift gate before a commit.
- **`requirement-quality-review`**: an advisory review of whether each requirement is
  testable and says why. It never gates anything and its suggestions are never applied
  automatically.
- **`design-review`**: an advisory look at the shape of the code: long functions, deep nesting,
  duplicated methods. It runs on its own, without the engine.

## Install

Claude Code:

```
/plugin marketplace add alxmax/requirement-manager
/plugin install requirement-manager@requirement-manager
```

It was called `requirement-manager-full` until v9.11.0; an installed copy moves to the new name
after `/plugin marketplace update requirement-manager` and a new session.

Other assistants through [APM](https://github.com/microsoft/apm):
`apm install alxmax/requirement-manager/plugin-full`. The skill carries a copy of the engine, so
the install is self-contained. Any assistant that can run a shell command can also drive the
engine directly; see the [integrations guide](https://github.com/alxmax/Requirement-manager/blob/main/docs/integrations.md).

Needs Python 3.9 or newer and `git`. The engine uses only the Python standard library.

## What it runs, reads, writes and sends

**Runs.** `python scripts/reqmap.py <verb>` in your repository, and `git` for read-only
queries (`ls-files`, `log`, `diff`, `status`, `rev-parse`, `show`, `tag -l`,
`config --get remote.origin.url`). It never commits, tags, pushes or changes git
configuration. It does not call a language model.

**Sends.** Nothing. The engine opens no network connection and has no telemetry. Your
requirements and code stay on your machine.

**Reads.** The files under the repository root, minus what `.reqmapignore` excludes, and
four environment variables. None holds a secret, and the engine reads no other:

- `REQMAP_EXTRA_CODE_EXTS`: extra source-file extensions to scan, comma separated.
- `REQMAP_REPO`: the project's web address for links in the map, instead of the one derived
  from `remote.origin.url`; empty turns the links off.
- `CLAUDE_PLUGIN_ROOT`: the plugin's install path, to tell you when your seeded engine
  is older than the installed one.
- `CLAUDE_PROJECT_DIR`: the project path the MCP server resolves relative paths against.

`hooks/pre-commit` runs `"$PY" -X utf8 scripts/reqmap.py gate`, where `PY` is `python3` or
`python`, whichever the machine has. It runs locally and makes no network connection.

**Writes.**

- On first use the skill copies `reqmap.py`, `reqmap_engine/` and `_map_viewer.html` into
  the repository's `scripts/` directory.
- `init` creates `requirements/` and `.reqmapignore` and adds `requirements/_map.html` to
  `.gitignore`. It also drafts
  one requirement per source file and writes a one-line tag comment at the top of that file.
  It never overwrites a file that exists. A plan, a release workflow, an MCP config or a
  project page is written by your assistant, and only when you ask for it.
- `sync` rewrites the files it derives: the drift lock, `requirements/_map.md`,
  `requirements/_map.json` and `requirements/_findings.md`. `sync --release` writes only
  with `--apply`, and tagging is left to CI.
- `gate` and `ask` write nothing.
- No git hook is installed for you. `hooks/pre-commit` is a file to copy yourself.

A requirement becomes `confirmed` only when a person edits its status. The engine and the
skills draft; they do not confirm.

## Two files a scanner may flag

- `skills/requirement-manager/references/reqmap-release.yml` is a template of a GitHub
  Actions workflow, copied into your repository only when you ask for it. It names
  `github.token`, the token GitHub Actions itself provides to the job. The plugin reads no
  credential from your machine.
- `scripts/_map_viewer.html` is the built single-file requirement-map viewer. Its source is
  the `app/` directory of the repository, and the engine only fills one data marker in it.

## Licence

Apache-2.0. Source, design records and the requirement corpus the engine describes itself with:
<https://github.com/alxmax/Requirement-manager>.
