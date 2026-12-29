# Files `init` does not write

Part of the `requirement-manager` skill; [SKILL.md](../SKILL.md) links here.

`init` writes `requirements/`, `.reqmapignore` and the map's lines in `.gitignore`, and nothing
else. When a person asks for a plan, releases, the MCP server or a project page, create the file
from here. Create only what was asked for, and never overwrite a file that exists: add to it, or
say what is missing.

| Asked for | File | From |
|---|---|---|
| a plan | `ROADMAP.md`, `requirements/_planning.json` | below |
| releases | `CHANGELOG.md`, and on GitHub `.github/workflows/reqmap-release.yml` | below, and [the workflow](reqmap-release.yml) |
| the MCP server | `.mcp.json`, `.vscode/mcp.json` | [mcp.md](mcp.md) |
| a project page | `docs/architecture.html` | [site.md](site.md) |

`ROADMAP.md`, `CHANGELOG.md` and the workflow must be listed in `.reqmapignore`, or the next `init`
drafts a requirement for each. The one `init` writes lists all three already.

## `ROADMAP.md`

````markdown
# Roadmap

The product plan. Not a log: versions live in CHANGELOG.md and in the git tag.

Format: `- [ ] text | req: ID` under Now or Next. A `Later` item needs `unpark:` —
a condition that would bring it back, because parked with no way back is parked
forever, and `gate --audit` says so.

Lines indented under an item are its note. They are carried into the map and shown
when its bar is selected in the Plan, so this is where the reasoning goes.

Reserved headings: Now, Next, Later, Not now. Items under any other `## ` heading
are skipped.

## Now

## Next

## Later

## Not now
````

## `requirements/_planning.json`

Leave `until` out: the engine then computes how far the calendar runs. The lanes are free to rename.
Name a milestone in full, `vX.Y.Z`.

```json
{
  "lanes": ["Feature", "Fix", "Release"],
  "cadence": {"every": "week", "on": "friday", "lane": "Release"},
  "milestones": {},
  "bars": []
}
```

## `CHANGELOG.md`

```markdown
# Changelog

Every release, newest first. A release is a heading `## [X.Y.Z] - YYYY-MM-DD`
whose first line is a bold sentence saying what shipped; the Plan chart reads
these as its history.
`reqmap.py sync --release --apply` writes the heading for the next planned
version, with the work planned on it, and anything collected under `Unreleased`
becomes that release's notes.

## [Unreleased]
```

## The release workflow

Copy [reqmap-release.yml](reqmap-release.yml) and fill in its two placeholders. It needs the engine
in the repository, and the folder that holds `.github/` must be the git root: GitHub runs a workflow
from nowhere else. Change `scripts/reqmap.py` and `requirements` in it when they are elsewhere.
