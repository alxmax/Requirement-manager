# requirement-manager

[![ci](https://github.com/alxmax/requirement-manager/actions/workflows/ci.yml/badge.svg)](https://github.com/alxmax/requirement-manager/actions/workflows/ci.yml)

**Stop your AI agent from drifting away from what you already agreed on.**

A long agent session forgets earlier decisions. A fresh session re-implements something a
different way. Two agents on the same repo make incompatible choices, and nothing tells
either of them. The fix isn't a longer prompt — it's a written contract to check against.

`requirement-manager` gives every feature of your project one such file: a Markdown spec
that says *what it should do*. Your code links back to it with a one-line comment,

```python
# implements: AUTH-LOGIN-001
def login(email, password): ...
```

and a small Python script checks that the two never fall out of sync — then draws you a
map of how everything connects. The engine is stdlib only, 21,400 lines across
`scripts/reqmap.py` and the `reqmap_engine/` package beside it: Python 3.9+, no install,
no AI SDK. Copy the two into any repo and it runs, with any assistant or none.
`pip install requirement-manager` installs the same engine as the `reqmap` command.
The copy stays the offline install. See [docs/stability.md](docs/stability.md).
The three skills also install into Copilot, Cursor, Codex, Gemini and others with
[APM](docs/integrations.md#apm-agent-package-manager).

In Claude Code it is one plugin, `requirement-manager`: three skills, the engine with its MCP
server, a git pre-commit hook you turn on per repository, and a session-start hook that names the
requirement questions waiting for you. Until v9.11.0 it was two plugins; see
[what an update changes](docs/integrations.md#one-plugin-since-v9120).
The engine runs under Claude, Copilot, Cursor, Codex, Gemini or in CI.

**[Interactive introduction](https://alxmax.github.io/Requirement-manager/)** · [Video walkthroughs](https://alxmax.github.io/Requirement-manager/#videos)

**▶ [Live requirement map](https://alxmax.github.io/Requirement-manager/map.html)** —
this repo's own requirement graph, republished on every push to `main`.

## 60-second quickstart

From a checkout of this repository:

```bash
cd examples/hello-drift
python ../../plugin-full/scripts/reqmap.py gate
```

You should see `WARN RM018 HELLO-GREET-001: DRIFT` and then `gate: PASS`. The requirement
changed; `hello.py` did not. That warning is the product. Details:
[examples/hello-drift](examples/hello-drift).

On your own tree:

```bash
python scripts/reqmap.py init                # drafts from the code you have
python scripts/reqmap.py gate                # the verdict, once something is confirmed
```

The command leaves every draft as `status: draft`, for a person to read and confirm. An assistant
with the skill can fill them on the first run and confirm those a test proves; these keep
`owner: auto` until a person has read them.

To look at a repo without adopting the tool at all, three read-only commands scan it and
write nothing: [Scanning a repo without adopting it](docs/commands.md#scanning-a-repo-without-adopting-it).

## Three commands

```bash
python scripts/reqmap.py init     # set up requirements/, draft one per capability from the code you have
python scripts/reqmap.py gate     # THE verdict: do the code and the specs still agree? (report-only)
python scripts/reqmap.py sync     # rebuild everything derived: drift baseline, map, findings
```

`init` is idempotent and never clobbers a file you already have. `gate` is what you wire
into your pre-commit hook and CI — the only one that can fail a build, and it never writes.
`sync` is the only one that does, so you never edit `_map.*` or `_reqlock.json` by hand.
Confirming a requirement is **not** a command but a person's answer: set
`status: confirmed` once someone has read it. From then on the gate holds you to it, and
`sync` demotes the contract to `draft` if you edit it without re-checking the code.

## The drift it catches

One requirement, one file, one contract change. It is in this repository as a demo you can
run, [`examples/hello-drift`](examples/hello-drift), and this is its real output:

```
$ cd examples/hello-drift
$ python ../../plugin-full/scripts/reqmap.py gate
WARN  RM018 HELLO-GREET-001: DRIFT — contract changed since lock; re-check 1 member(s): hello.py:1

1 requirements (1 confirmed, 0 legacy-schema), 1 members, 0 errors, 1 warnings.
...
gate: PASS — link sync + drift + test links, readability, map freshness; 1 confirmed, 0 draft (text not enforced) (2 advice: `gate --risk`).
```

`HELLO-GREET-001` asked from the start for the spaces around `name` to be stripped, and
`hello.py` did exactly that; a person confirmed it and `sync` recorded the contract. Then the
contract gained one more rule — an empty name greets `Hello, there!` — and the code that backs
it, `hello.py`, was never touched. Nothing else in the toolchain catches that; `gate` does,
because the drift baseline in `_reqlock.json` hashes the requirement's own contract text, not
just its existence.

## Run the gate in CI

Run the gate on every push and pull request. Drift is advisory by default;
set `DRIFT_SEVERITY` to `"error"` in `requirements/_config.json` to block it:

```yaml
- uses: alxmax/requirement-manager/check@v11
```

The action runs `reqmap.py gate` — also the readability lint and the map-freshness check —
and warns when the engine you vendored is older than the one it ships. Inputs, pinning and
the plain `- run:` alternative: [docs/integrations.md](docs/integrations.md).

## How an audit runs

[![How an audit runs in Requirement Manager](docs/requirement-manager-audit-engine.png)](docs/requirement-manager-audit-engine.png)

The engine checks the links and the tests of a component, offline and with no AI tokens. An
assistant then reads the code next to each rule, and a person decides every finding.
**▶ [Watch an audit, 2 minutes](https://alxmax.github.io/Requirement-manager/architecture.html#video)**
· [all the videos](https://alxmax.github.io/Requirement-manager/#videos)

## Read more

| | |
|---|---|
| [Writing a requirement](docs/requirements.md) | the file format, the optional specification levels, the jargon in plain words |
| [All commands](docs/commands.md) | every verb and flag: `gate`, `ask`, `sync`, `clarify`, `init`, `mcp` |
| [Integrations](docs/integrations.md) | plain CLI, the Claude Code plugin, APM, the MCP server, other assistants, the CI action |
| [Planning and releasing](docs/planning.md) | `ROADMAP.md`, `_planning.json`, `CHANGELOG.md` and `sync --release` |
| [Internals](docs/internals.md) | how this repo is laid out, and measured numbers on a 10,000-file tree |
| [`workflow.md`](plugin-full/skills/requirement-manager/references/workflow.md) | the skill's authoritative contract: authoring rules, statuses, the gate |
| [Decision records](docs/adr/README.md) | why it works the way it does — including four things considered and not built |
| [60-second path, and what stays still](docs/stability.md) | the six verbs, the two installs |
| [Case studies](docs/case-studies.md) | none from outside this repo yet — a write-up of a real tree belongs here |

Contributing: [`CONTRIBUTING.md`](CONTRIBUTING.md) · security: [`SECURITY.md`](SECURITY.md)
· licence: [LICENSE](LICENSE), Apache-2.0.
