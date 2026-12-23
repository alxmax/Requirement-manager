# All commands

[← back to the README](../README.md)


> In **this** repo, run commands from inside `plugin-full/`. In **your** repo, run
> from wherever `requirements/` lives — the engine resolves paths relative to cwd.

The CLI is **six verbs**. Five do the work, and everything else is a flag on `gate` (the
verdict and the reports on it), on `ask` (every other read-only question) or on `sync` (every
write), so the shape of a command tells you whether it can change a file. The sixth, `mcp`,
serves those same commands to an AI assistant. A seventh, `new`, scaffolded a blank
requirement until v8.0.0 removed it ([ADR-0045](adr/0045-new-is-deprecated.md)): write
`requirements/<ID>.md` yourself, or ask your assistant to.

Known bugs follow the same split: `sync --bug` writes a row and `ask --bugs` reads the list ([by module](requirements.md#known-bugs-by-module-adr-0080)).

**`ask --mutation ID`** is report-only mutation testing for one requirement
([ADR-0100](adr/0100-requirement-linked-mutation-testing-is-a-report-on-ask.md)). It is the
one `ask` mode that **runs tests**: it copies the git-tracked files into a temporary
directory, changes the requirement's def-level Python members there one at a time (a
comparison flipped, `and`/`or` or `+`/`-` swapped, a number moved by one, a `return` made
`return None`), runs the requirement's traced unittest tests from each test file's own
directory, and lists every change no test noticed as `file:line:operator`. It refuses to
score when the tests fail on the unchanged copy, when rewriting a module alone breaks
them, or when they do not notice a module that raises on import. `--max N` caps the
mutants (default 60), `--json` gives one record, and the exit code is always 0. In this
repository run it with `--code ..`, or the engine's own code is not scanned.

`reqmap.py --help` lists the six verbs and where to start; `reqmap.py <verb> --help` lists
that verb's everyday flags and `--help --all` every flag. A call with no verb also prints
a Next block, up to three commands to run with the reason for each, and still exits 2;
`gate --risk` opens with the same block. Both are drawn from the command registry, as is this page's table
of flags.

| Verb | What it does |
|---|---|
| `init` | First-time setup: scaffold `requirements/` + `.reqmapignore`, add `requirements/_map.html` to `.gitignore`, draft the three-rung pyramid from untagged code and capability prose (one `level: system` placeholder, one `level: architecture` node per source directory, one `level: code` draft per file; a test file gets no draft and no tag), then build the lock and map. It also seeds what planning and releasing need — `ROADMAP.md`, `requirements/_planning.json`, a `CHANGELOG.md`, and on a GitHub repo `.github/workflows/reqmap-release.yml` — and prints which file the version is read from. Idempotent; never clobbers an existing file. `--wipe` hard-resets first; `--wipe --dry-run` lists what it would delete and strip and writes nothing; `--wipe --apply` is the spelling that keeps deleting after v9.0.0, when a bare `--wipe` only previews. `--minimal` skips the planning, release, MCP and site scaffolding and keeps the rest. `--watch REF` prints draft suggestions for code files changed since REF and writes nothing. `--propose TEXT` prints one draft and writes nothing. `--propose-files` names the paths that draft is about. |
| `gate` | **The verdict.** Bare, it is the commit/CI check (below). `--risk`, `--audit` and `--show` report on the same subject instead. Never writes anything. |
| `ask` | **Every other read-only question**: search, overlapping contracts, the review plan, the known bugs, and how many small changes to one requirement's code its traced tests notice (`--mutation ID`, below). Never writes to the working tree, and its exit code is the question's, never the verdict's. Since v8.0.0 `gate` refuses them and names `ask` ([ADR-0044](adr/0044-questions-leave-the-verdict-verb.md)); every verb refuses a flag another verb owns. |
| `sync` | **The write path.** Rescan members, advance the drift baseline, and regenerate the map, `_findings.md` and the generated integration artifacts — in one step. When the gate fails, only the map is written, with the gate's errors in it, and `sync` exits 1, so a first check of an existing repository can be read. `--accept-drift` is required when a `confirmed` or `implemented` contract changed. |
| `mcp` | Serve the engine over the Model Context Protocol on stdio: eleven read-only tools named for the question they answer, and two that write (`reqmap_sync`, `reqmap_release`) only behind `--allow-writes`, each one `reqmap.py` invocation in a fresh process, plus each requirement and the committed map as resources. Read-only unless `--allow-writes`. `init --watch` and `init --propose` stay command-line flags. See [MCP server](integrations.md#mcp-server-claude-code-vs-code-with-copilot-any-mcp-client). |
| `clarify AREA-NAME-NNN` | Ask what a requirement has *not* answered: vague terms with no threshold, clauses with no case, a missing failure path. Its word lists are `CLARIFY_HEDGES` and `CLARIFY_FAILURE_WORDS` in `_config.json`, which a corpus in another language replaces. Read-only, always exit 0, never a gate rule — run it before implementing, so the ambiguity is resolved in the requirement rather than guessed in code. `--json` for an agent. |

**`gate` — the bare verdict.** Link sync (every tag resolves, every enforced
requirement has an `implements:` member, every `depends_on` target exists) then
requirement readability then committed-map freshness. Exits non-zero on link-sync
errors only; drift and test-link integrity are warnings. Bare, it runs only the rules
that say a link, the drift baseline or the committed map is broken, and prints
readability errors only ([ADR-0049](adr/0049-a-bare-gate-says-only-what-is-broken.md));
`--full` runs every rule and prints every readability warning. `--strict` promotes
drift and test-link integrity to errors, `--json` emits one machine-readable document with the same rule, lint and map
verdict as text output,
`--since <ref>` scopes it to requirements whose members changed since a git ref, and
`--no-lint` / `--no-map-check` opt out of the two extras.

When a change removes the last implementation tag, `--since` checks the requirement
against the remaining code. If Git cannot supply the comparison, the full scan runs.
Restore a damaged `_reqlock.json` from version control before running `sync`. A missing
baseline on first use remains valid.

### Questions worth reviewing

- With a clause such as “Open when elapsed time >= 100 ms” and cases at 99 ms and
  101 ms, `clarify ID` asks what should happen at 100 ms. An exact example silences it.
  The check recognizes integer comparisons with `<`, `>`, `<=`, `>=`, `≤`, `≥`, “at least”,
  “at most”, “above”, “below”, “more than” and “less than”. It compares the same written
  unit only (ms, s, us, µs, Hz, bytes, km/h). Check that both examples describe the same
  input. This is a wording hint, never a build failure.
- When drafting from Python, a repeated constant key in a dictionary prompts a question
  on the line where its value is overwritten. Computed keys and unpacked mappings are
  outside this check. Existing requirements are left alone.
- `gate --full` reports a mismatch between a stated constant such as `LIMIT` = 100 and
  its literal definition. RM038 compares large integers exactly and skips compound C
  macros. It does not evaluate expressions or decide which value is correct.

**`gate` — the reports on the verdict.**

| Flag | What it answers |
|---|---|
| `--risk` | *What should I work on next?* A health score plus counted risk buckets. `--json`/`--badge` for the numbers alone, `--untagged` for the files carrying no `implements:` tag. |
| `--audit` | *How is this repo doing?* Every discovery pass in one report: gate, risk, duplicates, design, tag coverage, the exemptions in force, corpus shape, and the plan against the releases (a milestone already shipped, version sources that disagree). The exit code comes from the gate alone — the rest is advice. |
| `--show ID` | *What does this do / where is X?* One requirement's dossier: contract, dependencies both ways, members by role with `file:line`, open questions, risk signals. `--json` adds the requirement's frontmatter and body. |
| `--show ID --history` | *What did it say before, and what changed?* The dossier, then its contract revisions read from git, newest first, each with the clauses and cases it removed and added. A revision is a change of the contract hash, so a reworded intent quote is not one. A shallow clone prints `History: unavailable`, and a history that starts late ends at a `trail ends at <sha>` line naming what was renamed or folded there. Nothing is stored (ADR-0098). |

**`ask` — the questions.**

| Flag | What it answers |
|---|---|
| `--search "query"` | Rank requirements by lexical relevance (TF-IDF cosine). `--top N`. Says so explicitly when nothing clears the floor, rather than showing a spurious top hit. `--json` for an agent. |
| `--dupes` | Requirement pairs whose contracts overlap, so a divergent re-implementation is caught before it lands. `--threshold T` (default 0.35). A pair a reviewer read and found different is recorded with `distinct_from: [ID]` and stops being reported; `--json` lists every pair and what was skipped. |
| `--review [ID]` | A JSON review plan (intent, contract, acceptance, anchors) — the AI feed for advisory quality review. |

**`sync` — the write modes.**

| Flag | What it does |
|---|---|
| *(bare)* | Rebuild everything derived: lock, `_map.*`, `_findings.md`, the integration artifacts. Then print, as suggestions only, where the plan and reality disagree — see [Planning and releasing](planning.md). |
| `--accept-drift` | Advance the baseline for a `confirmed`/`implemented` contract you edited on purpose. Without it, `sync` demotes each edited contract to `draft`. |
| `--history` | With `sync`: also put every requirement's contract revisions, read from git, in `_map.html`, where the spec shows them newest first. Never in `_map.json`, and a plain `sync` does not read them. About half a minute on a corpus of 85 files (ADR-0099). |
| `--release [vX.Y.Z]` | Cut the next version planned in `_planning.json` — the lowest milestone above the version already declared — or the one named. Prints the plan and writes nothing without `--apply`; with it, bumps the version files, writes the dated CHANGELOG entry and drops the milestone and its bars from the plan. Exit 2 when nothing is planned, the version is not above the baseline, or the gate has errors. `--json` is what a release workflow reads. |
| `--retire ID [ID ...]` | Take one requirement — or a whole class — out of service. Prints the blast radius first and writes nothing without `--apply`; `--delete` removes it outright instead of deprecating, `--force` proceeds past dependents or a dirty tree. A batch retires in a graph-computed order under one working-tree check; a dependent that is already `deprecated`, or that is in the same batch, never blocks. |
| `--audit-plan` | Start an audit session (ADR-0076): write `requirements/_audit.json` with a ranked set (`--ranked N`, default 25) and a seeded random set (`--random N`, `--seed S`; default 25 and today as `YYYYMMDD`) of confirmed requirements that carry code, and the decision bands from `AUDIT_BANDS`. Written once: an existing file is never replaced, and the run exits 1. |

**An audit session.** After the plan, each review run adds findings to `_audit.json`
(`id`, `run`, `label` of `bug` / `not-implemented` / `false-coverage` / `ok`, `clause`,
`note`) and a person adds one decision per finding (`id`, `clause`, `counter`, `by`). The
engine only reads the file: a malformed entry is an `INPUT:audit` warning (an error under
`--strict`). `gate --audit` gains an audit section with every rate as k/n and its Wilson 95%
interval, and the band the result falls in; `sync` copies it into the map, where the viewer
shows an Audit view. `ask --review` carries the review prompt and each requirement's place in
the plan. The MCP server gains no tool and stays read-only. The method for an assistant is in
the skill's `references/audit.md`.

Confirming a requirement is **not** a command — it is a human's answer. Edit
`status: confirmed` in the frontmatter once someone has actually read it. The gate
enforces the invariant (a confirmed requirement with no `implements:` member is an
error), and `sync` demotes an edited contract back to `draft` on its own.

**Map size — `MAP_PROFILE` and `MAP_LOCALES`.** Two keys in `requirements/_config.json`
choose how much the committed map carries. The defaults, `"full"` and every cached locale,
write all four Mermaid diagrams to `_map.md`. `{"MAP_PROFILE": "compact", "MAP_LOCALES": []}`
writes a short `_map.md` (status totals, system needs, links to `_map.json` and the offline
viewer) and minified JSON without cached translations; `["ro"]` keeps Romanian only.
Compact JSON keeps every contract, case, note and link. The offline `_map.html` embeds
minified JSON in either profile, and map freshness compares JSON by content, not bytes.

## Scanning a repo without adopting it

To look at a repository you do not own, or before deciding to adopt the tool, point `--code` at
it and `--reqs` at an empty directory outside it. These four commands then leave the repo
untouched and write nothing into that directory:

```bash
W="--code <repo> --reqs <empty-dir>"
python reqmap.py gate --audit $W                  # one report of every pass below
python reqmap.py ask --design $W                  # long functions and parameter lists, deep nesting
python reqmap.py gate --risk --untagged $W        # tag coverage per directory
python reqmap.py init --plan --out plan.json $W   # capability candidates as JSON
```

`init --plan` lists, per candidate, its files, `loc`, `split_candidate` (too large), `tested_by`
(empty: no test found) and `importer_count` (how many candidates import it; read for Python only,
so it is 0 for every other language). The `Health` line of `gate --audit` is `0/100` with no
requirements and says nothing about the code.

What these do not give is traceability: requirements with no code, code and tests naming a
requirement that does not exist, cases no test verifies. That needs requirements in this
tool's Markdown form and `implements:` / `tested-by:` / `verifies:` tags. A repo that keeps
its own requirement files and its own tag syntax can be checked by converting both into a
copy outside it and running `gate --full --no-lint --no-map-check` on the copy. Bare `init`
is not a scan: it writes `requirements/`, client configs and a tag at the top of each
source file.

> Removed in `v4.0.0`: the old one-verb-per-question CLI (`map`, `next`, `scan`,
> `lint`, `show`, `health`, `export`, `draft`, `plan`, `findings`, `confirm`,
> `coverage`, `site`, `dupes`, `search`, `review`, `check`). Each is now a flag
> above. `translate` was removed separately on 2026-09-05; the viewer still reads
> a `requirements/_i18n/<locale>.json` cache if one is committed, but nothing
> regenerates it any more.
