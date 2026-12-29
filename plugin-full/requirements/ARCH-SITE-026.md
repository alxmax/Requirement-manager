---
id: ARCH-SITE-026
status: confirmed
level: architecture
layer: feature
owner: Alex
milestone: v1.35
depends_on: [ARCH-MAP-007, ARCH-VIEWER-007]
satisfies: [SYS-VISUAL-106]
---

# Generate & maintain a project presentation page

## Description
> A project is easier to grasp from one presentation page than from a folder of
> files. This capability lets the engine keep that page's links and key numbers
> current — injecting engine-owned regions into a page the author still controls,
> and shipping a template to start one from — so the page never drifts from the registry.

Every bullet below is binding.
- `sync` refreshes the marker-delimited `nav` and `stats` regions of the project's presentation page idempotently, replacing only the bytes between each region's paired markers and preserving all other authored content. It never creates the page. [[REQ-SITE-924]]

## Cases
CASE-1
  Given  a page with `nav`/`stats` markers
  When   `sync` runs twice
  Then   the second run leaves the file byte-identical and authored prose intact

CASE-2
  Given  a repo with no git remote
  When   `sync` injects `nav`
  Then   it exits 0 and emits no GitHub link

CASE-3
  Given  `docs/architecture.html` copied from the skill's `site-template.html`
  When   `sync` runs
  Then   both regions are filled and the placeholder-hero marker is unchanged

CASE-4
  Given  a generated site page
  When   its `stats` region is edited to differ from a fresh render
  Then   the site freshness check names the page (it names nothing before the edit)

## Context
**Notes**
- The engine owns `nav` + `stats` only; everything else on the page, the
  template's hero included, is authored content.
- Until v10.0.0 `init` created the page. See [ADR-0124](../../docs/adr/0124-init-has-one-form.md).
- Plugin v8.2.0 removed this capability (ADR-0047); it was restored at the
  maintainer's direction. v9.0.0 removed `sync --attach` (ADR-0109).
- The interactive "scan docs/ and ask which target" flow lives in the
  requirement-manager skill, not the engine (the engine is headless-safe).

**Current implementation**
- `cmd_site`, `_render_region`, `_inject_region`/`_extract_region` and
  `site_stale` in `site.py`; `_git_remote_web_url` in `git.py`;
  `_site_default_target` in `site.py` and the `sync` step in `synctail.py`.


--------------------


---
id: REQ-SITE-924
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-SITE-026]
---

# Inject engine-owned regions into a presentation page

## Description
> `sync` writes the `nav` and `stats` regions into `docs/architecture.html`, a page
> the author still edits by hand, touching only the bytes between each region's markers.
> Without it, keeping a hand-authored page's links and counts in sync with the registry
> would mean either regenerating the whole page (losing authored prose) or manually
> copying numbers every time the corpus changes.

Every bullet below is binding.
- `sync` refreshes the marker-delimited `nav` and `stats` regions of
  `docs/architecture.html`, replacing only the bytes between each region's paired markers and
  preserving all other (authored) content. A re-run with no underlying change produces
  a byte-identical file (idempotent).
- It does so only when that file already carries an engine region. A page with no region, which another tool may
  generate, is left byte-identical, and an absent page is not created.
- The skill ships a self-contained page, `references/site-template.html`, that carries both
  regions and an authored placeholder hero; `sync` fills a copy of it.
- A page that is not UTF-8 is left byte-identical.
- The `nav` region emits a link only when its target resolves: Live Map when a sibling
  `map.html` exists, GitHub when a git remote resolves. A missing git remote, missing
  artifact, or non-checkout never raises.
- `site_stale` names the site page when its on-disk `stats` region differs from a fresh
  render. The `nav` region and the `engine` cell are excluded (the first embeds the
  fork-specific repo URL, the second moves on every engine bump). A page that was never
  generated, or that lacks a `stats` region, is not stale.

## Cases
CASE-1 — a second run with no change is byte-identical
  Given  a page carrying a `nav` region, `<h1>Mine</h1>` and no underlying data change
  When   `cmd_site` runs on it twice
  Then   the file's content after the second run equals the content after the first, and
         `<h1>Mine</h1>` is still present

CASE-2 — a page made from the template is filled
  Given  a copy of `site-template.html` and one requirement
  When   `cmd_site` runs on it
  Then   the `nav` region holds the links bar, the `stats` region counts 1 requirement, and the
         "<!-- author me -->" hero is still there

CASE-3 — an absent nav target is omitted, not an error
  Given  a rendering context with no repo URL and no map
  When   `_render_region("nav", ctx)` runs
  Then   it returns markup with no `<a` link and raises nothing

CASE-4 — the freshness check fires only after the stats region is tampered with
  Given  a freshly generated site page with a `stats` region
  When   `site_stale` runs before and after the `stats` region is overwritten with
         "TAMPERED"
  Then   it returns None before the edit and the page's file name after it

CASE-5 — a bare sync leaves a page with no engine region alone
  Given  `docs/architecture.html` holding `<h1>Built elsewhere</h1>` and no region marker
  When   `sync` runs
  Then   the file is byte-identical
