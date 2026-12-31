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

`reqmap.py --help` lists the six verbs and where to start; `reqmap.py <verb> --help` lists
that verb's everyday flags and `--help --all` every flag. A call with no verb also prints
a Next block, up to three commands to run with the reason for each, and still exits 2;
`gate --risk` opens with the same block. Both are drawn from the command registry, as is this page's table
of flags.

| Verb | What it does |
|---|---|
| `init` | First-time setup: scaffold `requirements/` + `.reqmapignore`, add the generated map (`requirements/_map.html`, `_map.json` and `_map.md`) to `.gitignore`, except a file git already tracks, draft the three-rung pyramid from untagged code and capability prose (one `level: system` placeholder, one `level: architecture` node per source directory, one `level: code` draft per file; a test file gets no draft and no tag), then build the lock and map. Idempotent; never clobbers an existing file. It has one form ([ADR-0124](adr/0124-init-has-one-form.md)): a plan, a release workflow, an MCP config or a project page is added only when you ask your assistant for it. `--minimal` and `--no-site` are accepted and do nothing. |
| `gate` | **The verdict.** Bare, it is the commit/CI check (below). `--risk`, `--audit` and `--show` report on the same subject instead. Never writes anything. |
| `ask` | **Every other read-only question**: search, overlapping contracts, the review plan and the known bugs. Never writes to the working tree, and its exit code is the question's, never the verdict's. Since v8.0.0 `gate` refuses them and names `ask` ([ADR-0044](adr/0044-questions-leave-the-verdict-verb.md)); every verb refuses a flag another verb owns. |
| `sync` | **The write path.** Rescan members, advance the drift baseline, and regenerate the map, `_findings.md` and the generated integration artifacts — in one step. When the gate fails, only the map is written, with the gate's errors in it, and `sync` exits 1, so a first check of an existing repository can be read. `--accept-drift` is required when a `confirmed` or `implemented` contract changed, or the code of a `confirmed` one. |
| `mcp` | Serve the engine over the Model Context Protocol on stdio: eleven read-only tools named for the question they answer, and two that write (`reqmap_sync`, `reqmap_release`) only behind `--allow-writes`, each one `reqmap.py` invocation in a fresh process, plus each requirement and the committed map as resources. Read-only unless `--allow-writes`. See [MCP server](integrations.md#mcp-server-claude-code-vs-code-with-copilot-any-mcp-client). |
| `clarify AREA-NAME-NNN` | Ask what a requirement has *not* answered: vague terms with no threshold, clauses with no case, a missing failure path. Its word lists are `CLARIFY_HEDGES` and `CLARIFY_FAILURE_WORDS` in `_config.json`, which a corpus in another language replaces. Read-only, always exit 0, never a gate rule — run it before implementing, so the ambiguity is resolved in the requirement rather than guessed in code. `--json` for an agent. |

**`gate` — the bare verdict.** Link sync (every tag resolves, every enforced
requirement has an `implements:` member, every `depends_on` target exists) then
requirement readability then committed-map freshness. Exits non-zero on link-sync
errors only; drift and test-link integrity are warnings. It has one form
([ADR-0125](adr/0125-gate-has-one-form.md)): every rule runs, what says a link, the drift
baseline or the committed map is broken is printed, and so are readability errors, plus a
warning for a confirmed requirement with no clause. A map git does not track is not compared
([ADR-0121](adr/0121-the-first-day-asks-for-nothing-twice.md));
The rest is advice: the last line counts it and `gate --risk` lists it. `--full` is accepted and
does nothing. To block on drift, test links and plan input as well, set
`"DRIFT_SEVERITY": "error"` in `requirements/_config.json`, once for every place the gate runs;
`--strict` does the same for one call. `--json` emits one machine-readable document with the same rule, lint and map
verdict as text output,
`--since <ref>` scopes it to requirements whose members changed since a git ref and lists the
confirmed ones whose code changed, even after a `sync`, then, under `REVIEW`, each changed place
that several requirements tag, with all their ids, and
`--no-lint` / `--no-map-check` opt out of the two extras.

`--results <file or folder>` reads the JUnit XML your test run wrote and says, for each case of a
confirmed requirement, whether the test its `verifies:` tag is on passed, failed, was skipped or is
not in the report. It runs no test and changes neither the verdict nor the exit code; an unreadable
report exits 2. Add `--results-commit <sha>` so that results from older code are called old. With
`--json` the same facts are under `results`. It reads Python tests, GoogleTest, and `test(` / `it(`
calls in JavaScript and TypeScript. When a JavaScript report names no file, or a file has two tests
of one title, the `describe` titles have to match too; otherwise the case is `unclear`.

```bash
pytest --junitxml=out/tests.xml
python scripts/reqmap.py gate --results out/tests.xml --results-commit "$(git rev-parse HEAD)"
```

To inspect a report beside a requirement, see [Impact and evidence](../app/maps/PLAN.md#review-impact-and-evidence-offline). The local viewer compares the reported revision and test locations with its evidence snapshot.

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
- `gate` warns (`RM039`) when a confirmed requirement loses its last test, or the last test of a
  case that can fail: emptied, asserting a constant, or skipped. The first `sync` records the gaps
  you already have in `requirements/_prooflock.json`, and only later ones are reported. Commit that
  file. A `test_exempt:` with its reason silences it.
- `gate --risk` lists a mismatch between a stated constant such as `LIMIT` = 100 and
  its literal definition. RM038 compares large integers exactly and skips compound C
  macros. It does not evaluate expressions or decide which value is correct.

**`gate` — the reports on the verdict.**

| Flag | What it answers |
|---|---|
| `--risk` | *What should I work on next?* A health score plus counted risk buckets. `--json` for the numbers alone, `--untagged` for the share of files carrying a tag (`implements:`, `tested-by:`, ...) in each directory, and with `--since <ref>` the new public Python functions in tagged files that no requirement names. |
| `--audit` | *How is this repo doing?* Every discovery pass in one report: gate, risk, duplicates, tag coverage, the exemptions in force, corpus shape, and the plan against the releases (a milestone already shipped, version sources that disagree). The exit code comes from the gate alone — the rest is advice. |
| `--show ID` | *What does this do / where is X?* One requirement's dossier: contract, dependencies both ways, members by role with `file:line`, open questions, risk signals. `--json` adds the requirement's frontmatter and body. |
| `--show ID --history` | *What did it say before, and what changed?* The dossier, then its contract revisions read from git, newest first, each with the clauses and cases it removed and added. A revision is a change of the contract hash, so a reworded intent quote is not one. A shallow clone prints `History: unavailable`, and a history that starts late ends at a `trail ends at <sha>` line naming what was renamed or folded there. Nothing is stored (ADR-0098). |

**`ask` — the questions.**

| Flag | What it answers |
|---|---|
| `--search "query"` | Find requirements: an id or part of one first, then text that holds the query as written, then lexical relevance (TF-IDF cosine). `--top N`. Says so explicitly when nothing clears the floor, rather than showing a spurious top hit. `--json` for an agent. |
| `--dupes` | Requirement pairs whose contracts overlap, so a divergent re-implementation is caught before it lands. `--threshold T` (default 0.35). A pair a reviewer read and found different is recorded with `distinct_from: [ID]` and stops being reported; `--json` lists every pair and what was skipped. |
| `--review [ID]` | A JSON review plan (intent, contract, acceptance, anchors) — the AI feed for advisory quality review. |

**`sync` — the write modes.**

| Flag | What it does |
|---|---|
| *(bare)* | Rebuild everything derived: lock, `_map.*`, `_findings.md`, the integration artifacts. Then print, as suggestions only, where the plan and reality disagree — see [Planning and releasing](planning.md). |
| `--accept-drift` | Advance the baseline for a `confirmed`/`implemented` contract you edited on purpose. Without it, `sync` demotes each edited contract to `draft`. It also accepts code that changed under a `confirmed` requirement; without it, `sync` keeps the old baseline and `gate` goes on reporting `RM019`. A reason after the flag is kept in `_driftlog.json` (ADR-0130). |
| `--only ID[,ID]` | With `--accept-drift`: accept these requirements and no other. |
| `--history` | With `sync`: also put every requirement's contract revisions, read from git, in `_map.html`, where the spec shows them newest first. Never in `_map.json`, and a plain `sync` does not read them. About half a minute on a corpus of 85 files (ADR-0099). |
| `--open` | With `sync`: do what `--evidence` does, then open the page for you to review. **I agree, confirm it** writes `status: confirmed` in that requirement's file, and **Undo the confirmation** puts `draft` back. **Questions** lists each open question with its options and a field for another answer; **Send** writes the answer under the question in the file, which closes it. Questions with one recommended option and a source for it are in a table under the others, where you tick an answer in each row and send them together. `sync` then lists the answers that are not in the rules yet, for your assistant to apply. It also lists the questions written before the current rule for questions, for the assistant to sort. With the plugin in Claude Code neither needs a request: each session starts with what waits. **Add a diagram** opens a drawing board for that requirement ([Diagrams](requirements.md#a-small-diagram-adr-0116)). Run it from any folder of the repository: it finds the requirements and the code by itself, and says which it took. The page is served to this computer only, until you press Ctrl+C; the map is then brought up to date. |
| `--evidence` | With `sync`: fill `_map.html` for reviewing. Everything `--history` adds, plus excerpts of the code behind each requirement and the name of the test behind each case. Never in `_map.json`. The page then holds source code, so think before publishing it. |
| `--release [vX.Y.Z]` | Cut the next version planned in `_planning.json` — the lowest milestone above the version already declared — or the one named. Prints the plan and writes nothing without `--apply`; with it, bumps the version files, writes the dated CHANGELOG entry and drops the milestone and its bars from the plan. Exit 2 when nothing is planned, the version is not above the baseline, or the gate has errors. `--json` is what a release workflow reads. |

Taking a requirement out of service is not a command either: set `status: deprecated` in its
frontmatter, or delete its block and its tags, then run `sync`.

Confirming a requirement is **not** a command — it is a human's answer. Edit
`status: confirmed` in the frontmatter once someone has actually read it. The gate
enforces the invariant (a confirmed requirement with no `implements:` member is an
error), and `sync` demotes an edited contract back to `draft` on its own. The one exception is the
first `init` an assistant runs with the skill: it confirms the drafts a test proves, with
`owner: auto` ([ADR-0127](adr/0127-the-first-init-confirms-what-a-test-proves.md)).

**Map size — `MAP_PROFILE` and `MAP_LOCALES`.** Two keys in `requirements/_config.json`
choose how much the committed map carries. The defaults, `"full"` and every cached locale,
write all four Mermaid diagrams to `_map.md`. `{"MAP_PROFILE": "compact", "MAP_LOCALES": []}`
writes a short `_map.md` (status totals, system needs, links to `_map.json` and the offline
viewer) and minified JSON without cached translations; `["ro"]` keeps Romanian only.
Compact JSON keeps every contract, case, note and link. The offline `_map.html` embeds
minified JSON in either profile, and map freshness compares JSON by content, not bytes.

## Scanning a repo without adopting it

To look at a repository you do not own, or before deciding to adopt the tool, point `--code` at
it and `--reqs` at an empty directory outside it. These two commands then leave the repo
untouched and write nothing into that directory:

```bash
W="--code <repo> --reqs <empty-dir>"
python reqmap.py gate --audit $W                  # one report of every pass below
python reqmap.py gate --risk --untagged $W        # tag coverage per directory
```

The `Health` line of `gate --audit` is `0/100` with no
requirements and says nothing about the code.

What these do not give is traceability: requirements with no code, code and tests naming a
requirement that does not exist, cases no test verifies. That needs requirements in this
tool's Markdown form and `implements:` / `tested-by:` / `verifies:` tags. A repo that keeps
its own requirement files and its own tag syntax can be checked by converting both into a
copy outside it and running `gate --audit` on the copy. `init`
is not a scan: it writes `requirements/` and a tag at the top of each source file.

> Removed in `v4.0.0`: the old one-verb-per-question CLI (`map`, `next`, `scan`,
> `lint`, `show`, `health`, `export`, `draft`, `plan`, `findings`, `confirm`,
> `coverage`, `site`, `dupes`, `search`, `review`, `check`). Each is now a flag
> above. `translate` was removed separately on 2026-09-05; the viewer still reads
> a `requirements/_i18n/<locale>.json` cache if one is committed, but nothing
> regenerates it any more.
