# Roadmap

The product plan. It is not a log: what shipped lives in the CHANGELOG and in the git tags, and
a checked item leaves this file.

Edit it here, directly. The bars in the viewer's Gantt are written in `plugin-full/requirements/_planning.json`.

Format: `- [ ] text | req: ID` under Now/Next. Later needs `unpark:`.
Reserved headings: Now, Next, Later, Not now. Categories are `###` headings inside them.
Cadence: one release a week, not one per merge.

## Now

## Next

### Drafts left after the 2026-11-21 read

- [ ] The trace block's caps are tested. Done when: a test proves a suggestion lists at most 3 tests and a design rule keeps at most 50 hits | req: REQ-MAP-1144
- [ ] A failed `retire --delete` leaves the member files as they were. Done when: when a later member file cannot be written, the tags already cut from earlier files are put back, and a test proves it | req: REQ-RETIRE-1130
- [ ] `init`'s "wire the gate" line names the engine path the repository runs. Done when: it prints the same relative or bare path as the assistant block below it, instead of a fixed `python scripts/reqmap.py gate` | req: ARCH-INIT-012
- [ ] The German viewer text is read by a native reader. Done when: each correction lands in `app/src/lib/i18n.de.js`, and the smoke check that every language translates the same strings still passes | req: REQ-VIEWER-943

### Command surface (review 2026-12-14)

- [ ] To decide: `init --watch` and `init --propose` move to `ask`. Done when: a new ADR restates ADR-0044's principle for a writing verb, the move lands in the same minor as the bug decision behind forwarding aliases, and ADR-0067's pre-workspace dispatch is kept | req: REQ-SURFACE-1095
- [ ] A dated v9.0.0 removal batch. Done when: `ROADMAP.md` and `_planning.json` carry its date before work starts, and one commit removes the aliases, refuses `ask --i18n` (ADR-0047) with its three queued siblings, deletes `sync --strict` and flips `init --wipe` to dry-run by default, so a bare `init --wipe` (no `--apply`, no `--dry-run`) exits non-zero with a 'preview only, pass --apply' line, never 0, with a fixture test in that commit; `gate --badge` goes only with zero hits in the consumer repos searched | req: ARCH-CMDREGISTRY-033

### Planning and releasing

- [ ] `sync --release --apply` ticks the `ROADMAP.md` items whose requirement id matches a bar on the cut milestone | req: ARCH-RELEASE-072
- [ ] `gate --strict` fails a stale plan (`REQ-PLANSTALE-1013`); bare `gate` stays warn-only | req: ARCH-RELEASE-072

### Checking an existing repository with Copilot

- [ ] The Copilot hands-on matrix is run and recorded. Done when: the skill-discovery and MCP-start-directory rows of `docs/integrations.md` carry a dated PASS or FAIL on Windows and Linux, and a FAIL names the change it calls for | req: ARCH-MCP-073
- [ ] `init` writes `.github/copilot-instructions.md` when absent. Done when: the matrix passes, a second `init` leaves an existing file byte-identical, and a record supersedes ADR-0084's print-only line | req: ARCH-INIT-012
- [ ] The skill takes "check folders X against requirements in Z into W" as one request. Done when: the matrix passes; the skill writes the folder's `_config.json` only when absent, refuses an output folder inside the scanned code, prints the absolute `_map.html` path and lists the person's steps; no engine file changes | req: ARCH-INIT-012

## Later

### Engine surface

- [ ] The next cut from the engine: one capability from the removable list (`gate --risk`/`--audit`, `clarify`/decompose, `ask`, lint, `sync --retire`), with an ADR, a retire and the budget lowered in the same commit. The floor with the ROADMAP, MCP and `init` kept: 9,303 lines (ADR-0048) | req: ARCH-SELFGATE-039 | unpark: the maintainer names the capability
- [ ] Checking separated from report generation: `gate` computes the verdict and nothing else, rendering lives outside the critical path | req: ARCH-CHECK-006 | unpark: a gate run is measured slower because of report code it does not need
- [ ] Configuration read into one explicit object instead of module globals mutated by `apply_config` | req: ARCH-CONFIG-060 | unpark: a config bug traced to a stale global
- [ ] Schema-upgrade fixtures: an engine upgrade keeps every confirmation unless the contract itself changed | req: ARCH-CHECK-006 | unpark: a consumer loses confirmations on an upgrade
- [ ] Compatibility aliases retired deliberately: inventory the consumers, publish the migration, then remove | req: ARCH-CMDREGISTRY-033 | unpark: an alias blocks a change
- [ ] The MCP tool list and the OpenAI schema generated from the same `COMMANDS` registry (ADR-0008) | req: ARCH-MCP-073 | unpark: the MCP freeze is lifted

### Planning and releasing

- [ ] `sync --release` refuses a milestone whose own bars are not done (`plandrift.bar_done`), never over Now/Next items elsewhere in the plan | req: ARCH-RELEASE-072 | unpark: the done predicate is checked on five repositories it was not tuned on, with the false-block rate stated
- [ ] One release path in this repository: CI tags from `sync --release --json` (ADR-0040), or the docs stop saying the plan cuts the tag | req: ARCH-RELEASE-072 | unpark: the maintainer picks one
- [ ] `cadence` accepts `every: day` (working days) and `every: none` (milestones only) | req: REQ-PLANCADENCE-1000 | unpark: with the milestone-not-bar guidance in `docs/planning.md`, a consumer plan still ships more than one version a week

### CI of this repository

- [ ] The portability matrix shrinks to 3.9 and 3.12 on one OS once `release` no longer needs every cell | req: ARCH-PYFLOOR-040 | unpark: CI minutes become a constraint

### Requirement levels

- [ ] RM032's tree checks become an error under `--strict` | req: REQ-TRACE-934 | unpark: `gate --full --strict` with them is run on this corpus and two consumer corpora, and the count per check is recorded in a record superseding ADR-0064's warn-only clause
- [ ] The fan-out band is read on the drafts `init` writes, not only through its write-time note | req: REQ-FANOUT-852 | unpark: lint with drafts included is run on a fresh `init` of two consumer repos and on this corpus, counting the over-band parents and the findings it adds

### Adoption

- [ ] Template repo `hello-reqmap`: "Use this template" produces a gate that passes | req: ARCH-INIT-012 | unpark: an evaluator reports that `init` left them stranded

### Checking an existing repository

- [ ] Several code folders in one check (`--code` repeated, or a list in `_config.json`) | req: ARCH-SCAN-002 | unpark: the common-parent plus `.reqmapignore` route fails a real run; the change must leave a single `--code` byte-identical in every lock, give two `a.py` files in different folders distinct members, and pay its core lines with an equal cut
- [ ] YAML requirement sources | req: ARCH-CUSTOMTRACE-077 | unpark: a second independent corpus needs YAML; the reader names its supported grammar in an ADR, reports a `file:line` problem per unsupported construct, and takes a block scalar's title from its folded text, not its first raw line
- [ ] Clarify questions with answer options saved and read by `sync` | req: ARCH-CLARIFY-062 | unpark: one real audit run with sources has happened, an answer rate is measured over five audits, a record supersedes ADR-0058's choice, and each saved answer carries its rule and its clause's hash so a changed clause reopens it. Until then the skill offers the options and the person edits the requirement
- [ ] A doctor that reports, per assistant, which of skill, MCP config and instructions is present, with the fix | req: ARCH-INIT-012 | unpark: the Copilot matrix passes and a person reports a setup they could not diagnose from the guide
- [ ] Audit packets for parallel reviewers (`--audit-plan --batches N`) and an ingest check | req: ARCH-AUDITRUN-076 | unpark: a recorded session of 30 or more requirements shows the hand step costs over 5 minutes each; ingest only validates and never writes `_audit.json`, a packet carries its contract hash and capped code, run 2 is a separate packet in a seeded order, and ADR-0076's k/n with Wilson intervals stays as it is
- [ ] A Copilot agent file for audit runs (`.github/agents/*.agent.md`) | req: ARCH-AUDITRUN-076 | unpark: the Copilot matrix passes and the file is generated from, or links to, the skill's `references/audit.md` instead of copying its prompt
- [ ] To decide: requirements checked as constraints by an optional solver (Z3 or similar). Numeric, ordering and state clauses are translated into constraints, a person confirms each translation, and the solver reports contradictions between requirements, one configuration that satisfies all of them, or a missing constraint. Prototype outside the engine first, on 10 to 20 numeric requirements | req: REQ-RULES-1143 | unpark: the prototype finds at least one real contradiction, its false alarms stay under 1 in 10 (ADR-0092's bar), and the maintainer decides it belongs in the engine as an optional adapter

### Viewer

- [ ] RO search: rank on inflections, not on literal matches | unpark: a reader from outside the repo who uses the viewer in RO
- [ ] A day-wide view for a short plan: the default day width follows the shortest bar, so one-day versions sit on one row | req: REQ-PLANSTACK-1012 | unpark: a one-version-a-day plan rendered at the current day width and at a day-view width shows fewer rows and no overlapping labels in the day view
- [ ] A fingerprint of the vendored `_map_viewer.html` (line endings normalised, data block removed), reported by `gate --audit` when it differs | req: ARCH-VIEWER-007 | unpark: a second consumer is found with a hand-edited vendored viewer

### Requirement history

- [ ] `gate --show ID --history` names the plugin release that first shipped each contract revision, and prints `release unknown (no tags)` when none is fetched (ADR-0098) | req: REQ-REVISION-1158 | unpark: every CI checkout of this repository fetches tags, so the committed map and the history read the same releases
- [ ] The history follows an old id into the file it was renamed from, by its stem and number (ADR-0098) | req: REQ-REVISION-1158 | unpark: a second request to see a requirement's history from before a rename

## Not now

- `verifiable by:` filled from 2 to 54 — ADR-0016 rejected a marker at 4% adoption
- Atomic form (54 → ~665 nodes) — ADR-0025
- A hard fan-out check in the gate — it stays warn-only (ADR-0023)
- `clarify --levels` — until an ADR replaces 0031 (revisit 2027-03-06)
