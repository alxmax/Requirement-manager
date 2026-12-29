# Planning and releasing

[← back to the README](../README.md)


The plan says which version the work goes out in, `CHANGELOG.md` says what shipped, and a
version file says what the repository is. The engine reads all three as `vX.Y.Z`
([ADR-0040](adr/0040-a-release-is-cut-from-the-plan.md)):

- **The version** is read from `package.json`, `pyproject.toml`, `Cargo.toml`,
  `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` or `VERSION` — or from the files `VERSION_FILES` names in
  `requirements/_config.json`.
- **The CHANGELOG** is read in the common heading forms — `## [1.2.0] - 2026-09-16`,
  `## v1.2.0 - 2026-09-16`, `## 1.2.0 (2026-09-16)` — and a new entry is written in the form
  the file already uses.

**A version is a milestone; a bar is the work.** The Plan reads in three bands: what
shipped (drawn from the CHANGELOG, patch releases folded into one `vX.Y.x` block per ISO week), the
work (one bar per piece of work, each naming the requirement it delivers with `req:`), and
the releases (one pill per milestone, on its `due` day). A bar titled `v1.4.0 · Export` with
no `req:` is the version drawn a second time, and the work it ships has no bar at all —
`gate --audit` counts such bars. Ship a version a day if you like; plan it the same way:

```json
{
  "lanes": ["Feature", "Release"],
  "milestones": {
    "v1.0.1": {"due": "2026-10-07"},
    "v1.0.2": {"due": "2026-10-08"}
  },
  "bars": [
    {"title": "Session timeout", "lane": "Feature", "start": "2026-10-06",
     "end": "2026-10-07", "req": "AUTH-SESSION-012", "milestone": "v1.0.1"},
    {"title": "Export to CSV", "lane": "Feature", "start": "2026-10-07",
     "end": "2026-10-08", "req": "REPORT-CSV-031", "milestone": "v1.0.2"}
  ]
}
```

A bar too short for its title draws the title whole beside it, on one line. Once a
version ships, `sync --release --apply` takes its milestone and bars out of the plan; one
left behind is named by `sync` and `gate --audit` (below), and stays drawn until removed.

`sync` then says, without writing anything:

- a milestone planned at or below the version already declared — the plan describes the past;
- a milestone whose `due` has passed and whose version is not released;
- version files, the newest CHANGELOG entry and the newest tag that disagree;
- a bar whose requirement is done on a different day than the bar's `end` — the date of the
  last commit to that requirement's code — or a bar past its `end` whose requirement is not;
- `Now` / `Next` items in `ROADMAP.md` that no bar schedules;
- a key in `_planning.json` that nothing reads.

A bar counts as done when it carries `progress: 100`, when every `ROADMAP.md` item it
carries out is ticked, or when the requirement it names is confirmed or implemented. An open
item it carries out keeps it open whatever its requirement's status.

A bar carries out the `ROADMAP.md` item named like its title. When the title is drawn short
or carries a count, link the item explicitly with `"roadmap": "<item name>"` on the bar; the
title is then free for the chart, and the link decides the note, the done state, the tick
suggestions and the CHANGELOG wording.

**What the gate checks in the plan.** Only its input
([ADR-0057](adr/0057-plan-input-the-engine-cannot-read-reaches-the-gate.md)). `gate` warns,
under `RM037`, about a value in `_planning.json` the engine drops, repairs or cannot use:
a file that is not valid JSON, a bar with no `YYYY-MM-DD` `start` or with an `end` that is
not a date, a bar ending before it starts, a lane missing from `lanes`, a milestone with no
valid `due` and no label, an unknown `cadence`, a bar `req:` that names no requirement
or a deprecated one, or a bar `roadmap:` that names no `ROADMAP.md` item. `gate --strict`
makes each of them an error. Everything above this
paragraph stays a report.

**Cutting a release.** `sync --release` takes the lowest milestone planned above the
declared version and shows what it would do. When that milestone is due later, or `TODO.md`
still holds open items under it, it stops and asks for the version by name
(`sync --release v1.4.1`), so a fix is never numbered after a release months away. `sync --release --apply` does it: bumps every
version file (only the version text changes), writes the dated CHANGELOG entry headed by
the milestone's label with one bullet per bar planned on it, worded as the `ROADMAP.md`
item the bar's `roadmap:` links or else as its title — under `## [Unreleased]` when
the file has one, so what you collected there becomes the notes — removes the milestone and
its bars from `_planning.json`, and names the `ROADMAP.md` items to tick by hand.

A repository with neither a version file nor a tag cannot release: `--apply` refuses and
asks for a `VERSION` file, because CI tags only a version a file declares. With tags and no
version file, the release goes through and says to tag it by hand. A GitHub repository with
no release workflow is told so; the engine never writes one.

**Tagging stays in CI.** Ask your assistant for the release workflow: the skill ships a
template of `.github/workflows/reqmap-release.yml`. On a push to the default branch that touches a version file or the CHANGELOG, or when
started by hand, it reads `sync --release --json` and, only when the
declared version has no tag yet, creates the tag and a GitHub release whose notes are that
version's CHANGELOG entry. Commit the release, push, and the tag follows.

## The `TODO.md` format, and the note under a plan

**`TODO.md` format** — still read wherever a consumer keeps one; this repo retired its own
to [`docs/history/TODO-archive.md`](history/TODO-archive.md) on 2026-09-14 and plans in
`ROADMAP.md` instead. Group items under `## vX.Y` milestone headings; each item is
a checkbox with an optional `| lane: <label>` suffix. The lane is parsed and carried into
`_map.json`. The Roadmap tab draws the dated plan, not a column of chips per
version. Completed items (`[x]`) stay out of that chart.

```markdown
## v1.14
- [ ] Promote-todo command    | lane: feature
- [ ] Milestone id rejected on Windows paths | lane: bug
  Fails on `C:\x`; see src/ids.py:40.
```

Only trailing `| key: value` segments are metadata, so a `|` inside a title stays in the name.
Lines indented under an item are carried as its `detail`, and a version opened on the Plan lists
its open items with that text folded beneath each.

A `## ` heading that does not start with a version leaves the milestone above it in force,
and `sync` warns about it. A section that is deliberately not a milestone ends the one above
it with a marker, and its items belong to no version:

```markdown
## How the work is split <!-- reqmap: not-milestone -->
```

**The plan, and the note under it.** Two files hold a plan, `ROADMAP.md`
and `requirements/_planning.json`; `init` writes neither, and the skill has a template of
each. The first holds horizons — `Now` / `Next` / `Later`, an item
per line with `| req: ID`; **the lines you indent under an item are its note**, and the
Plan shows them when that item's bar is selected. A `### ` heading inside a horizon names
the category of the items under it; it is never read as the note of the item above. The second holds the bars, the lanes
and the release cadence — weekly on Friday unless you say otherwise with `every` and `on`.
While nothing in it has a date, its calendar runs to the end of the year, or three months
out, whichever is later; once bars exist it ends at the last of them, and `until` pins it.
A repo that has scheduled nothing still gets the calendar, which is the point: that is the
repo with planning to do. Name milestones in full, `vX.Y.Z`, the form tags and CHANGELOG
headings use.
