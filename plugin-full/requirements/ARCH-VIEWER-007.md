---
id: ARCH-VIEWER-007
status: confirmed
level: architecture
layer: feature
owner: Alex
milestone: v1.04
depends_on: [ARCH-MAP-007]
satisfies: [SYS-VISUAL-106]
lint_exempt: [file-spread]
---

# Self-contained HTML map viewer

## Description
> What the viewer shows once it is open: the outline, a requirement's spec, the
> roadmap and its plan, the inbox of open signals, the commands. The file it
> ships in, and the escaping that makes that file safe, is
> [[ARCH-VIEWERFILE-074]]. The local experiment [[REQ-MAPSPREVIEW-1226]] runs
> in a separate development entry while the shipped navigation stays unchanged.

Every bullet below is binding.
- The viewer ranks a `depends_on` layout by longest path so those edges flow one way, and renders a node's acceptance criteria as the author wrote them, not folded to one line. A requirement's spec opens on its title, with no Map page. [[REQ-VIEWER-942]]
- The viewer renders its own UI chrome in a chosen language while requirement content and engine vocabulary stay exactly as authored. [[REQ-VIEWER-943]]
- The viewer turns a requirement's `[[ID]]` cross-references into navigation, and states only header fields the export actually carries. [[REQ-VIEWER-944]]
- The viewer's outline applies a requested scope from its first render, and the scope it applies is always visible and clearable. [[REQ-VIEWER-945]]
- Each row of the viewer's registry tally requests the slice it counts and brings the outline forward. [[REQ-VIEWER-1082]]
- The viewer draws a lone release from its first commit to its last, patch releases of one minor version sharing a block per ISO week labelled vX.Y.x, releases that start on the same day sharing one block labelled from the lowest version to the highest, at least as wide as its version, on a second row only where those boxes would cover each other, and selecting a block opens that release with its headline and its CHANGELOG entry. [[REQ-HISTORY-1081]] [[REQ-HISTORYWEEK-1098]]
- The viewer documents the engine's own commands, in the reader's language, from the list the map carries. [[REQ-VIEWER-964]]
- The viewer gives open questions a page of their own, each marked High, Medium or Low priority, and keeps them out of the Problems inbox. [[REQ-VIEWER-1101]]
- Choosing a question on that page shows it in a panel beside the list, with the requirement's clauses and cases, instead of leaving the page. [[REQ-VIEWER-1114]]
- A Report page gives in one place the counts of open bugs, open questions by priority and missing trace tags, with the requirements behind each, and prints as a PDF. [[REQ-VIEWER-1139]]
- Each Report section between the counts and the recommendations holds what its title says: the summary, how the map was checked, the problem types and the deliverables. [[REQ-VIEWER-1153]]
- The Report's numbers carry a bug chart and a questions chart, each filtered by priority. [[REQ-VIEWER-1155]]
- Problems and questions are listed under the module they belong to, when the map names modules. [[REQ-VIEWER-1167]]
- On a phone every page fits the width of the screen. [[REQ-VIEWER-1168]]
- The Report page also reads an audit: its findings by kind apart from the questions, the trace's reach and test suggestions, the corpus's defects, and downloads as Markdown. [[REQ-VIEWER-1145]]
- The viewer shows the engine's health and design readings as two rings in the rail, displaying the numbers it was given rather than computing its own. [[REQ-VIEWER-969]]
- Each rail reading opens the rows behind its number in Problems, filterable by the reason each row is there. [[REQ-VIEWER-1084]]
- Choosing a rail reading opens Problems on that reading's own tab. [[REQ-VIEWER-1090]]
- The viewer lists the engine's code-review candidates in a tab of their own, kept out of the count of what is open about the corpus. [[REQ-VIEWER-977]]
- The roadmap chart is readable at a corpus's real width: the reader scales it, and that choice survives a reload. [[REQ-VIEWER-984]]
- Selecting a plan bar opens a detail panel carrying the note its author wrote under the matching `ROADMAP.md` item. [[REQ-VIEWER-999]]
- The plan chart draws every bar where no neighbour covers it, keeps the lane names in place while it scrolls sideways, and ties each bar to its days with guides. [[REQ-PLANSTACK-1012]]
- Under the week row, the plan chart labels every day with its `day/month`. [[REQ-PLANDAYS-1021]]
- Milestones due close together all stay visible on the plan chart. [[REQ-VIEWER-1087]]
- Selecting a version on the plan lists the open `TODO.md` items filed under it, each with its description folded beneath. [[REQ-VERSIONTODOS-1097]]
- Every page that lists findings, and each requirement, prints as a PDF that looks like the page, on the paper theme whatever the screen's theme. [[REQ-VIEWER-1151]]
- The Bugs tab and the Questions page export what they list as a spreadsheet, one row per bug or question, highest priority first. [[REQ-VIEWER-1152]]
- Every page of the viewer is reachable from the keyboard and on a phone. [[REQ-VIEWER-1170]]

## Cases
CASE-1
  Given  a registry whose `depends_on` edges form a cycle
  When   the layout is computed
  Then   every node is placed, no rank exceeds the node count, and the closing edge is drawn

CASE-2
  Given  the viewer rendered with a non-English locale selected
  When   a requirement's spec is shown
  Then   the section headers appear in that language while the requirement's own title,
         contract and acceptance text stay exactly as authored, and `status` / `layer`
         values stay literal

CASE-3
  Given  a node carrying both a labelled `accept` block and the folded `acc` list
  When   its spec is rendered
  Then   the Given/When/Then lines appear as authored, one per line, and the folded
         one-line form is not what the reader sees


## Context
**Terms**
- the template   scripts/_map_viewer.html — the pre-built React viewer vendored
- beside the engine, carrying a `REQMAP_DATA` marker.
- the graph      the `{nodes, edges}` registry data [[ARCH-MAP-007]] builds.
- a V8 no-op     an escape the browser's JavaScript engine reads as if it were
- not there, so the data means the same after escaping. -->

**Notes**
- Split on 2026-09-22 (ADR-0050) along the seam this note used to defer: the ARTIFACT
  (`_map.html`, its template and the escaping) is [[ARCH-VIEWERFILE-074]]; what the file
  RENDERS stays here. The `over-scoped` and `ac-count-high` exemptions left with it.
- `file-spread` stands as a warning ([ADR-0063](docs/adr/0063-the-viewer-architecture-stays-whole.md)):
  the members are the viewer's source tree, built into ONE artifact. Splitting by folder would
  name capabilities after directories, so only a piece that changes for its own reasons leaves.
- The single-file build (`app/` → `npm run build:viewer`) is vendored beside the engine as
  `scripts/_map_viewer.html` with a `<!--REQMAP_DATA-->` marker; the stdlib engine swaps the
  marker for the inline data, so it ships a rich UI without itself depending on Node/npm.
- `_map.html` is a regenerable artifact (template + `_map.json`), not committed; rebuild with
  `map`. `_map.json` (owned by [[ARCH-MAP-007]]) is the committed source of its data.
- Publishing this viewer to a repo's GitHub Pages folder and gating that copy is a separate
  capability — see [[ARCH-PAGES-021]].

**Example**
<!-- Plain-language story; the Contract + Acceptance above are the precise version. -->
- Ana runs `reqmap.py sync`, then double-clicks `_map.html`. It opens in her browser with the
  whole requirement graph inlined — no server — even though the engine itself is stdlib-only.

**Current implementation**
- `render_html`, `_inject_viewer`, `_viewer_template_path` in `reqmap.py`; `render_html` is
  called by `cmd_map` after `_map.json`/`_map.md` are written.
- With no map to read — the bare template, or `npm run dev` before `npm run sync` — the
  viewer says so and names the command that produces one. It carries no demo dataset: the
  invented requirements it once showed in that case read as real (ADR-0065), and RM017, which
  kept them in step with the corpus, is retired with them.
- The locale dictionary and provider live in `app/src/lib/i18n.jsx`; the toggle is part of the
  top bar in `app/src/App.jsx`. Both are outside the plugin scan root, like the rest of the app,
  so the SSR smoke (`npm run smoke`) is what holds them — it asserts both directions: that a
  header translates, and that requirement content and engine vocabulary do not.
- The Vite+React source lives in `app/src/views/` (repo root, outside the plugin scan root):
  - `ExplorerView.jsx` — the outline. A requirement's spec opens on its title.
    At the end, the neighbourhood of what uses it and what it depends on, then
    the four trace links. There is no Map page.
  - `ProblemsView.jsx` — gate errors, drift items, and open risk inbox
  - `RoadmapView.jsx` — milestone Gantt built from requirement `milestone:` fields
  - `SpecView.jsx` — full requirement dossier (contract, ACs, members, deps)
  - `app/src/lib/data.js` — loads `window.__REQMAP_DATA__` into the views
  Every file under `app/src/` carries an `implements:` tag (this requirement for the shell,
  views, styles and data loading; `ARCH-SEARCH-036` for `lib/search.js`; `ARCH-TRANSLATE-044`
  alongside on `lib/i18n.jsx` and `views/SpecView.jsx`), as do `app/scripts/install-viewer.mjs`
  and `app/vite.viewer.config.js` — the vendoring step and the single-file build are part of
  this contract. `app/scripts/ssr-smoke.jsx` is the `tested-by` member; `npm run smoke`
  (app/CLAUDE.md) runs it in CI's `artifacts` job, which also rebuilds the vendored viewer and
  fails when the committed copy differs. The build strips the comments, so the tags never reach
  `_map_viewer.html`; only `app/dist*`, `app/.vite` and the SSR bundle stay in `.reqmapignore`.


--------------------


---
id: REQ-VIEWER-942
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-VIEWER-007]
---

# Ranking nodes and rendering acceptance criteria as authored

## Description
> A force-directed graph with no fixed coordinates would jump around on every reload and
> correlate nothing with the dependency structure it is meant to show. Ranking by longest path
> makes every `depends_on` edge point the same visual direction, so a reader learns the shape of
> the corpus from where a node sits, not only from its label. The acceptance block gets the same
> care: folding it to one line for search must not become what the reader is actually shown.

Every bullet below is binding.
- The viewer ranks nodes by longest dependency path, so `depends_on` edges flow one way.
- The viewer offers no Map page. A requirement's spec opens on its title. At the
  end it draws that requirement between what uses it and what it depends on, and
  lists the four trace links after that picture.
- The viewer excludes a cycle-closing edge from that ranking, and still draws it.
- No node ranks higher than the number of nodes, whatever the registry's shape.
- A node carries the acceptance section once, as `accept`, the labelled Given/When/Then
  block as the author wrote it. The viewer derives `acc`, the same criteria folded to one
  line each, from it, criterion for criterion as the engine folds them.
- The viewer renders `accept` — one line per line, as authored. `acc` is for search and
  counting, never the thing a reader is shown when the authored block exists.

## Cases
CASE-1 — a deep dependency chain ranks by longest path
  Given  an honest 12-node `depends_on` chain with no cycle
  When   the layout is computed
  Then   the deepest node's rank equals 11, one more than each of its direct predecessors

CASE-2 — a cycle-closing edge is excluded from ranking but still drawn
  Given  a registry whose `depends_on` edges close a 3-node cycle, plus a fourth node
         depending on the cycle
  When   the layout is computed
  Then   the cycle-closing edge still appears among the drawn edges, and every node —
         cyclic or not — receives a position

CASE-3 — no rank exceeds the node count even on a cyclic registry
  Given  the same cyclic registry
  When   the layout is computed
  Then   the highest rank is at most the node count minus one, and the canvas width stays
         bounded rather than growing with the number of relaxation passes

CASE-4 — the viewer folds the raw accept block itself
  Given  a map node whose `accept` holds a labelled `## Cases` block of two criteria and
         which carries no `acc`
  When   the viewer adapts the node
  Then   the adapted requirement's `acc` has two folded entries, each `CASE-N — ` followed
         by its Given/When/Then text on one line

CASE-5 — the reader sees the authored Given/When/Then lines, not the folded one-liner
  Given  a node whose `accept` field holds a labelled multi-line Given/When/Then case and
         whose `acc` field holds the same case folded to one line
  When   its spec is rendered
  Then   the multi-line block appears as authored, and the folded one-line text is not
         what the reader sees

CASE-6 — the neighborhood closes the spec, and there is no Map page
  Given  a requirement that depends on one other and is used by one other
  When   its spec is rendered, and the shell is rendered
  Then   the description precedes both neighbours, the four trace links follow
         that picture, and the shell offers no Map page


--------------------

## Context
**Notes**
- `lint_exempt: file-spread` — ranking and acceptance rendering are one obligation about
  what the map export hands the viewer, and it is enforced where the data is built and again
  where it is drawn. The spread is the trace of one rule, not several.
---
id: REQ-VIEWER-943
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-VIEWER-007]
---

# UI chrome language, requirement content untranslated

## Description
> The viewer's own chrome — nav labels, buttons, section headers — is UI text the tool owns and
> can safely translate. A requirement's title, contract and acceptance criteria are the artifact
> under review; translating those live would put words in the author's mouth and silently
> diverge from the `.md` file on disk. The two must never be confused, so this draws the line
> and holds it under every locale.

Every bullet below is binding.
- The viewer renders its own UI chrome in English by default.
- A locale control in the viewer's top bar switches that chrome to another bundled language.
- Requirement content is never translated: id, title, intent, contract clauses, acceptance
  criteria and member paths stay in the language their author wrote them in.
- The engine's own vocabulary is never translated either: `status`, `layer`, tag-role and
  severity values stay the literal strings the requirement files and the gate use.
- A chrome string with no entry in the active locale falls back to its English text.
- The reader's chosen locale is remembered on their machine and is never written into the
  generated file, so `_map.html` stays byte-identical whatever anyone last selected.
- The bundled languages are English, Romanian and German, and each translates the same set
  of chrome strings.

## Cases
CASE-1 — the viewer defaults to English chrome
  Given  no locale has been selected before
  When   a requirement's spec is rendered
  Then   its section headers appear in English

CASE-2 — switching locale translates chrome section headers
  Given  the Romanian or the German locale selected
  When   the same spec is rendered
  Then   its section headers appear in that language, and the English header text is gone

CASE-3 — an untranslated chrome string falls back to English
  Given  a chrome string with no entry in the active locale's dictionary
  When   it is looked up for display
  Then   it renders as the original English text, not blank

CASE-4 — chrome translations interpolate their placeholders
  Given  a chrome string containing a `{n}`-style placeholder
  When   it is rendered in a non-English locale
  Then   the placeholder's value is substituted into the translated sentence

CASE-5 — requirement content stays in the author's language under any locale
  Given  the Romanian locale selected and a requirement's spec rendered
  Then   the requirement's own title appears exactly as authored, untranslated

CASE-6 — engine vocabulary stays literal under any locale
  Given  the Romanian locale selected and a requirement's spec rendered
  Then   its `status` value appears as the literal engine string, not a translated word

CASE-7 — every bundled language translates the same strings
  Given  the Romanian and German dictionaries
  When   their English keys are compared
  Then   both name exactly the same chrome strings
---
id: REQ-VIEWER-944
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v4.2
satisfies: [ARCH-VIEWER-007]
---

# Cross-references and header fields in a rendered spec

## Description
> Authors write `[[REQ-CHECK-828]]` in a clause to point at the requirement that details it.
> Rendered literally, that is a pair of brackets that leads nowhere — on this corpus every
> architecture requirement carries several. The same document also used to print a frontmatter
> block including `owner:`, a field the engine has never exported, so every repo but the one it
> was hard-coded from read someone else's name.

Every bullet below is binding.
- A `[[ID]]` cross-reference in requirement prose renders as the bare id, without its brackets.
- When the loaded map holds that id, the reference is an activatable control that opens that
  requirement; keyboard activation does the same thing as a click.
- When the loaded map does not hold it, the id renders as marked text that navigates nowhere —
  a dangling reference is reported, not hidden.
- Requirement prose is HTML-escaped before either transform runs, so no authored text can reach
  the DOM as markup.
- A rendered document states only header fields the export carries; a field the engine does not
  emit is absent rather than invented.
- Bold and `[[ID]]` apply outside code spans only.
- An id the map does not hold, asked for by the page's address, shows as `not in this map`;
  in a requirement's header and links it is marked text. With no id asked for, the first
  requirement opens.

## Cases
CASE-1 — a resolvable cross-reference becomes a control
  Given  a clause containing `[[ID]]` and a registry holding that id
  When   the requirement's document is rendered
  Then   the id appears as an activatable link carrying that id, the brackets are gone,
         and Enter or Space on it opens the requirement as a click does

CASE-2 — a dangling cross-reference is marked, not linked
  Given  a clause containing `[[ID]]` and a registry that does not hold that id
  When   the requirement's document is rendered
  Then   the id appears as marked text with no link control

CASE-3 — escaping still wins over both transforms
  Given  a clause containing HTML markup alongside a cross-reference
  When   the requirement's document is rendered
  Then   the markup appears escaped and only the cross-reference is a control

CASE-4 — the header invents no field
  Given  a requirement rendered from an engine export, which carries no `owner`
  When   its document header is rendered
  Then   no owner is shown

CASE-5 — an id the map does not hold opens nothing else
  Given  a map that lacks the id asked for, and whose first requirement is not ARCH-CHECK-006
  When   the Explorer is rendered for that id, and the app is opened with no id
  Then   the first says the id is not in this map and shows no requirement, and the second
         shows the first requirement

CASE-6 — a missing id in the header and links is text
  Given  a requirement that depends on and satisfies ids the map does not hold
  When   its page is rendered
  Then   each missing id shows as marked text, not as a button

CASE-7 — a code span is left alone
  Given  prose with `.worktrees/**` twice in code spans, and bold wrapping a code span
  When   it is rendered
  Then   the stars in the spans stay as text and the bold wraps its span
---
id: REQ-VIEWER-945
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v4.2
satisfies: [ARCH-VIEWER-007]
---

# Scoping the outline from the registry tally

## Description
> The rail's registry tally answers "how many are drafts?" and then leaves you to find them by
> hand. The number and the rows behind it are the same query, so the number is the natural place
> to ask for them — as long as what it applied stays visible, or a reader is left with a filtered
> list and no idea why.

Every bullet below is binding.
- The outline accepts a requested slice: a status value, or `orphan`.
- The `orphan` row scopes to the gate's own error condition — an enforced requirement with no
  `implements:` member — which is a computed state, not a status value.
- The status chips are `confirmed`, `draft`, `deprecated` and `orphan`.
- An applied scope is rendered as an active filter chip, and clearing that chip, or clicking the
  same tally row again, restores the full outline.
- A chip clicked while a tally scope is applied stays as clicked, beside the scope's chips.
- The scope applies to the first render, not only after one — the outline is never painted
  unfiltered when a scope was requested.

## Cases
CASE-1 — a tally row narrows the outline
  Given  the outline rendered with the `draft` slice requested
  When   its rows are counted
  Then   fewer rows are shown than with no slice requested

CASE-2 — the orphan row scopes to the gate's condition, not a status
  Given  a registry in which every enforced requirement has an `implements:` member
  When   the outline is rendered with the `orphan` slice requested
  Then   no row matches, and the empty state says so

CASE-3 — the applied scope is visible and clearable
  Given  the outline rendered with a slice requested
  When   its filter row is drawn
  Then   the chip naming that slice is drawn active

CASE-4 — the same row, or the active chip, clears the slice
  Given  the `draft` slice requested from the tally
  When   the `draft` tally row is clicked again, and the active `draft` chip is clicked
  Then   the row asks for no slice, the chip clears the requested slice and turns itself
         off, and the status chips read `confirmed`, `draft`, `deprecated` and `orphan`

CASE-5 — the chip clicked after a tally row stays on
  Given  the `confirmed` slice requested from the tally
  When   the `draft` chip is clicked, and later a tally row asks for no slice
  Then   both chips are on after the click, and none is on after the row


---
id: REQ-VIEWER-964
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v4.2
satisfies: [ARCH-VIEWER-007]
---

# The command reference, in the reader's language

## Description
> Someone reading the map to understand a repository is one question away from "how do I run this?"
> — and the answer used to live only in a README they would have to go and find. The viewer shows
> the commands themselves, grouped by the moment of work they belong to.

Every bullet below is binding.
- The viewer renders one entry per command the map carries, grouped by authoring, building and
  reading, showing the invocation, its summary and each flag with its help text.
- A command's summary is shown in the reader's chosen language, falling back to the engine's own
  English when that language has no entry for it.
- Flag names are never translated: they are literals the reader types.
- A map carrying no command list renders a named empty state saying how to regenerate one, never a
  blank page.

## Cases
CASE-1 — the commands are listed with their flags
  Given  a map carrying a command list
  When   the command reference is rendered
  Then   each command appears with its invocation, its summary and one row per flag

CASE-2 — the summary follows the chosen language
  Given  the Romanian locale and a command with a Romanian summary
  When   the reference is rendered
  Then   the Romanian summary is shown and the English one is not

CASE-3 — an untranslated command falls back to English
  Given  a locale with no entry for one command
  When   the reference is rendered
  Then   that command shows the engine's English summary rather than blank

CASE-4 — a map with no command list says so
  Given  a map produced before the list existed
  When   the reference is rendered
  Then   a named empty state appears naming the command that regenerates it
---
id: REQ-VIEWER-966
status: deprecated
superseded_by: REQ-VIEWER-1101
level: code
layer: feature
owner: Alex
milestone: v4.2
satisfies: [ARCH-VIEWER-007]
---

# One inbox, with the origin of a signal as a tab

## Description
> Two inboxes stood side by side because one of them used to be six hundred rows of draft noise,
> and a question a human had written down was invisible in there. That corpus is gone, and the
> noise is collapsed where it occurs. What is worth keeping is not the second screen but the
> distinction it protected: a warning the engine computed and a question a person wrote are
> different news, and a reader should be able to ask for one without reading the other.
> See [ADR-0028](../../docs/adr/0028-one-inbox-for-every-open-signal.md).

Every bullet below is binding.
- A requirement's open `## Verify intent` questions appear in the problems inbox as rows of their
  own kind, carrying the question text and the step that closes it.
- The authored placeholder is not a question, exactly as it is not one for the engine's own
  digest: a requirement that recorded nothing contributes no row.
- The inbox offers the origin as a filter of its own, so "what did a human ask?" is one click and
  never a severity ranked among computed signals.
- A question sorts above an unreviewed draft and below an error or a warning.
- The rail badge for authored questions is hidden at zero rather than rendered as a proud `0`.

## Cases
CASE-1 — an authored question is a row in the inbox
  Given  a requirement carrying one real Verify-intent question
  When   the problems inbox is computed
  Then   it holds a row for that requirement, of the question kind

CASE-2 — the placeholder is still not a question
  Given  a requirement whose Verify-intent section holds only the authored placeholder
  When   the inbox is computed
  Then   no question row is raised for it, whatever else its state raises

CASE-3 — authored questions are counted apart from computed signals
  Given  an inbox holding both kinds of row
  When   the questions are counted for the rail badge
  Then   only the authored ones are counted

CASE-4 — the origin is offered as a filter, with the question text shown
  Given  an inbox holding a question row
  When   it is rendered
  Then   a tab for questions is offered and the question's own text is displayed
--------------------


---
id: REQ-VIEWER-969
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v4.2
satisfies: [ARCH-VIEWER-007]
---

# Two engine-emitted readings in the rail

## Description
> `reqmap.py gate --risk` opens with two numbers — how much of the corpus is green, and how much
> of the code is free of design candidates — and the viewer showed neither. They belong
> where a reader already looks for the shape of the repo: the rail, under the navigation.
> The viewer displays the records the map hands it; recomputing either one here is what
> would let the terminal and the browser report different repos.

Every bullet below is binding.
- The rail renders one ring per reading, showing the score, its label and the fraction
  behind it, from the `health` and `design` records the map carries.
- The health ring is coloured by band, since it is a verdict: green while at or above 90,
  amber down to 60, red below. The design ring stays in one neutral ink — that score is
  advice the gate never enforces, and a red ring would read as a failure the repo does not
  have.
- Both rings are controls: the health ring opens the Problems inbox on its Health tab, the
  design ring on its Design tab, where the rows behind each number are listed.
- A map carrying neither record renders no ring at all. An older map has neither key, and a
  reading invented client-side would be worse than an absent one.
- Both labels and both captions follow the chosen interface language, like the rest of the
  chrome.

## Cases
CASE-1 — the rings show the numbers the engine emitted
  Given  a map carrying a health record of 39 of 50 and a design record of 7 of 30
  When   the rail renders
  Then   both scores and both fractions appear as given, with nothing recomputed

CASE-2 — the health band follows the score
  Given  a health score of 78
  When   the rail renders
  Then   the health ring is drawn in the partial tone, not the green one

CASE-3 — an older map renders no ring
  Given  a map carrying neither a health nor a design record
  When   the rail renders
  Then   no gauge is present in the output

CASE-4 — both readings are controls
  Given  both records are present
  When   the rail renders
  Then   both rows are buttons and neither is marked static

CASE-5 — the labels follow the interface language
  Given  the interface language is Romanian
  When   a label and a caption are translated
  Then   both come back in Romanian, numbers interpolated unchanged

---
id: REQ-VIEWER-977
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v5.6
satisfies: [ARCH-VIEWER-007]
distinct_from: [REQ-DESIGN-954]
---

# The advisory design tab

## Description
> The rail already showed a design score, and a reader who wanted to know which shapes
> cost the missing points had to leave the viewer for a terminal. The candidates now
> travel in the map, so the Problems screen lists them — in a tab of their own, because
> they are the only rows here that are about a file rather than a requirement, and the
> only ones that gate nothing.

Every bullet below is binding.
- `ProblemsView` offers a `Design` tab, labelled with the number of candidates the map carries, and offers it only when the map carries at least one.
- The tab groups candidates by pillar, shows each one's kind, name, detail and `file:line`, and prints each kind's advice once per group — the same shape the CLI prints.
- Design candidates count as problems — each is one computed signal, so the rail's Problems number includes them — but they are listed only under the `Design` tab: none is a row of `All`, of `Warnings` or of any other severity tab, and none opens a requirement.
- The tab states that a candidate is advisory and never enters the gate, so a reader does not mistake the list for a build failure.
- A map written before the engine carried candidates leaves the tab unoffered rather than rendering an empty one.

## Cases
CASE-1 — the tab appears with its count
  Given  a map whose `design` record carries two candidates
  When   `ProblemsView` renders
  Then   a `Design` tab is offered showing the count 2

CASE-2 — an older map offers nothing
  Given  a map whose `design` record carries a score but no candidates
  When   `ProblemsView` renders
  Then   no `Design` tab is offered

CASE-3 — the candidates are counted, and listed only in their tab
  Given  a map carrying both corpus signals and two design candidates
  When   the open signals are computed and the `All` tab renders
  Then   exactly two computed signals carry the `design` signal at their own severity, each with its `file:line`; neither is rendered in `All`; and a map with no candidates adds none

CASE-4 — the tab groups by pillar, gives each kind's advice once, and says it is advisory
  Given  two candidates of one kind under one pillar and one under another
  When   the `Design` tab's list renders
  Then   each pillar heads its own group, every candidate shows its kind, name, detail and
         `file:line`, the kind's advice appears once in its group, and the tab says a
         candidate never enters the gate

## Context
**Notes**
- `distinct_from: REQ-DESIGN-954` - `REQ-DESIGN-954` is the design data the engine writes into the map; this is the viewer tab that draws it.


--------------------


---
id: REQ-VIEWER-984
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v6.3
satisfies: [ARCH-VIEWER-007]
---

# Reading a roadmap wider than the screen

## Description
> The plan runs wider than a screen once a corpus has a real history. Zoom shrinks the
> chart together with its scroll extent, so the reader sees more of it without panning
> across empty space.

Every bullet below is binding.
- The chart scales through the CSS `zoom` property, so its scroll extent shrinks with its
  contents. A `transform` would leave the container at full size and make the reader pan
  across empty space to reach the last column.
- With nothing stored and nothing passed, the chart renders at 100%.
- `initialZoom` lets a host or a render test preset the scale; absent that, the reader's
  last choice is read from browser storage, and a storage that is missing or throws yields
  100% rather than an error.

## Cases
CASE-1 — the chart scales with CSS `zoom`, not with a transform
  Given  `RoadmapView` rendered with `initialZoom` 40
  When   the markup is inspected
  Then   the chart's wrapper carries `zoom:0.4` and no `transform`, so the scroll extent
         scales with the content rather than staying at full width

CASE-2 — the default scale is 100%
  Given  `RoadmapView` rendered with no `initialZoom` and no stored preference
  When   the markup is inspected
  Then   the zoom control reads `100%` and the wrapper carries `zoom:1`

CASE-3 — a storage that throws leaves the scale at 100%
  Given  `RoadmapView` rendered with no `initialZoom` and a browser storage whose read throws
  When   the markup is inspected
  Then   the zoom control reads `100%` and the wrapper carries `zoom:1`, with no error

## Context
**Notes**
- The wheel handler is deliberately NOT covered here, and the omission is the honest one:
  the render harness is `renderToString`, which has no DOM and dispatches no events, so a
  case asserting `ctrl`+wheel would assert nothing. Two failure modes live there and were
  each found by driving the built viewer by hand: a same-frame flick collapsing into one
  zoom step, and the browser's own page zoom firing because a React `onWheel` cannot
  `preventDefault`. Read the absence of a case as untested, not as passing.
- The zoom range is 40-150%. The ceiling is a legibility aid, not a use case anyone asked for.

**Current implementation**
- `app/src/views/RoadmapView.jsx` — `RoadmapView`, `ZoomControl`.
- `app/scripts/ssr-smoke.jsx` — the three cases above.


--------------------


---
id: REQ-VIEWER-999
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v7.7
satisfies: [ARCH-VIEWER-007]
distinct_from: [REQ-UNPLANNED-1024, REQ-ROADMAP-998, ARCH-ROADMAP-038]
---

# A plan bar opens the note its author wrote in ROADMAP.md

## Description
> A Gantt bar is a title and two dates. It says when something is scheduled and nothing
> about what it is, so the reader who does not already know goes to look somewhere else —
> and the place they would look, `ROADMAP.md`, already holds the answer: the lines an
> author writes under an item are where the reasoning lives. The Horizons mode that used
> to render those items as three columns is gone; a plan with dates and a plan with
> horizons were two pictures of one file, and the dated one is the one people read.

Every bullet below is binding.
- The panel reads the `roadmap` items the export carries (REQ-ROADMAP-998) and parses
  none of its own.
- Selecting a plan bar opens a detail panel below the chart carrying that bar's title, its
  milestone, its horizon when one is known, and the `context` of the matching roadmap item.
- A bar matches a roadmap item by the engine's rule (`bar_items`, REQ-PLANDATES-1022): the
  item named like the bar's `roadmap:`, or its title when it has none, or else the one
  carrying its `req:` when no other bar carries that `req:`. Two bars sharing a `req:` never both open the first item that has it.
- A bar no roadmap item claims opens the panel with its own title and dates, and no note.
- Context written as an HTML comment renders as its text, because the comment markers are
  how a plan file hides a note from a Markdown reader, not part of what the note says.
- The panel names the requirement when the bar carries a `req` the registry has, and opens
  it on request; an id the registry does not have is shown as plain text.
- Nothing renders a Now / Next / Later column, and the Roadmap tab does not offer a
  Versions mode: it shows the Plan.

## Cases
CASE-1 — selecting a bar shows the note written under its roadmap item
  Given  a bar carrying `req: AREA-A-001` and a roadmap item with the same `req:` whose
         context reads `two sentences of why`
  When   the reader selects that bar
  Then   a panel below the chart shows the bar's title and `two sentences of why`

CASE-2 — a bar with no matching item still opens, with no note
  Given  a bar carrying no `req`, and a roadmap list that does not mention it
  When   the reader selects that bar
  Then   the panel shows its title, milestone and dates, and no note section

CASE-3 — an HTML-comment context renders as text
  Given  a roadmap item whose context is `<!-- the reason -->`
  When   its bar is selected
  Then   the panel shows `the reason` and neither comment marker

CASE-4 — Horizons and Versions are both gone
  Given  an export whose `roadmap` carries one `now`, one `next` and one `later` item
  When   the Roadmap tab renders
  Then   the Plan is shown, and neither a Versions control nor a Now/Next/Later column
         exists

CASE-5 — two bars sharing a `req:` open their own notes, not the first one's
  Given  two bars carrying `req: AREA-A-001`, one titled like a roadmap item, and two roadmap
         items carrying that `req:`
  When   the reader selects each bar
  Then   the titled bar opens the item named like it, and the other opens no note

CASE-6 — a bar's `roadmap:` opens its item whatever its title says
  Given  items `v1.2 bugs` and `v1.2 bugs (70)`, and a bar titled `v1.2 bugs (70)`
  When   the bar is matched with `roadmap: v1.2 bugs`, then without it
  Then   the first opens `v1.2 bugs` and the second `v1.2 bugs (70)`

CASE-7 — the panel opens a requirement the registry has, and only that
  Given  one bar carrying a `req` the registry holds and one carrying an id it does not
  When   each bar's panel renders and its requirement is chosen
  Then   the first names the requirement and opens it, and the second shows the id as plain
         text with nothing to open

## Context
**Notes**
- `distinct_from: REQ-UNPLANNED-1024` - `REQ-UNPLANNED-1024` is an engine line counting unscheduled items; this is the viewer panel for one selected bar.
- `distinct_from: REQ-ROADMAP-998` - `REQ-ROADMAP-998` parses ROADMAP.md; this renders what it parsed.
- `distinct_from: ARCH-ROADMAP-038` - `ARCH-ROADMAP-038` is the engine's roadmap capability; this is its viewer side.

---
id: REQ-PLANSTACK-1012
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
---

# Bars are stacked by what is drawn, not by what is scheduled

## Description
> Two bars a week apart do not overlap as dates, so they were put on one row — and then
> painted 23px on top of each other, the first one's title vanishing under the second.
> The chart floors a bar at a readable width, and at 7px a day a week drew 43px and was
> floored to 72: nearly three days of borrowed room. A wider day gives a week 71px of its
> own and takes it out of the floor entirely, which leaves the floor to the bars that have
> no label room at any scale. The row chooser still has to know what the renderer will
> draw, because the renderer cannot know what the chooser meant — it draws what it is given.

Every bullet below is binding.
- One function answers where a bar is drawn and how wide.
- The renderer reads that function, as does the row chooser; neither computes its own.
- `stackBars` puts two bars on different sub-rows when their DRAWN boxes intersect, even
  where their dates do not. A title drawn beside its bar is part of that box.
- Two bars far enough apart that the floor cannot make them touch still share a row, so
  the lane grows only where two bars would otherwise overlap.
- The vertical guides mark the work: a dotted rule from the centre of each bar's start day on
  the ruler down to the bar, and a fainter dotted one from its end day, each stopping at the
  bar; a version's dotted rule runs from its due day down to its pill. Every guide is drawn
  under the bars and pills.
- Every bar and shipped-month box is opaque, so neither a guide nor a month rule shows
  through a title. `today` keeps its pill on the ruler, the
  milestones keep theirs there or in the release lane, and neither rules a line through the lanes.
- The track fills the width the lane column leaves, and keeps its true scale when the
  plan is longer than the viewport.
- A bar's title wraps, to a declared line limit, and the bar is tall enough to hold it.
- A title that does not fit inside its bar in that many lines, or holds a word wider than
  the bar, runs whole on one line beside the bar, on the chart's opaque surface; the bar
  keeps the width of its dates.
- The lane column stays in place while the chart scrolls sideways, which means no
  ancestor of it may declare an overflow: an ancestor that does becomes its scrollport,
  and a scrollport that never scrolls never lets its sticky child stick.

## Cases
CASE-1 — two one-day bars on consecutive days take separate rows
  Given  two one-day bars a day apart, each floored to the minimum bar width
  When   the Plan renders
  Then   they carry different sub-rows, and stacking them by date alone would not

CASE-2 — a week-long pair a week apart shares one row
  Given  two seven-day bars starting seven days apart
  When   the Plan renders
  Then   one row holds both, because neither is floored and they never touch

CASE-4 — the lane column survives a sideways scroll
  Given  a plan wide enough to scroll
  When   the reader scrolls the chart sideways
  Then   the lane names stay in place, as the note panel does

CASE-3 — the guides mark the work, not the dates
  Given  a plan carrying a bar and a milestone due date
  When   the Plan renders
  Then   the milestone keeps its header pill and no dashed full-height rule is drawn

CASE-5 — the guides are dotted and drawn under the bars
  Given  a plan carrying a bar
  When   the Plan renders
  Then   every guide is dotted and comes before the first bar in paint order, with no z-index,
         and every bar's background ends on the chart's opaque surface

CASE-6 — a title too long for its bar runs beside it, and is packed
  Given  four one-day bars on consecutive days titled `v1.0.N · Export`, and a two-week bar with a long title
  When   the Plan lays them out
  Then   each one-day bar keeps its date width and carries its whole title beside it, no two
         on one row meet, and the two-week bar still wraps its title inside itself

CASE-7 — the track fills the room the lanes leave, and a long plan keeps its scale
  Given  one plan ten days long and one four months long
  When   each Plan renders
  Then   the track grows into the width the lane column leaves, and the longer plan's
         track is at least as wide as its days drawn at scale, wider than the viewport

---
id: REQ-PLANDAYS-1021
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
---

# Each day on the Plan is labelled

## Description
> A week band says which week a bar falls in; placing a one-day bar or a Friday release
> needs the day itself, and counting ticks from a week's edge is how a reader gets it wrong.

Every bullet below is binding.
- Under the week row the Plan draws one cell per day, labelled `day/month` with no leading
  zero, written across within the width of one day.
- Today's label is drawn in the accent colour, and a Saturday or Sunday is fainter.
- Today is the reader's local calendar day, for the ruler and for the toolbar's next due
  milestone alike, whatever the UTC date is.

## Cases
CASE-1 — each day under the weeks is labelled day/month
  Given  a chart that covers Monday 14 September 2026 through the following Sunday
  When   the Plan renders
  Then   the days read 14/9 through 20/9, and only 19/9 and 20/9 are weekend days

CASE-2 — today stands out and a weekend recedes
  Given  a Friday that is today, a Friday that is not, and a Saturday
  When   each day's label is styled
  Then   today is in the accent colour, the other Friday is not, and the Saturday is fainter
         than the other Friday

CASE-3 — the day row spans the chart
  Given  a plan whose chart covers several weeks
  When   the Plan renders
  Then   it draws one labelled day cell per day the chart covers

CASE-4 — the next due milestone is read against the reader's local day
  Given  a reader at 05:00 on 1 January in UTC+14, still 31 December in UTC, and milestones
         due 31 December and 1 January
  When   the toolbar picks the next milestone due
  Then   it names the one due 1 January

--------------------


---
id: REQ-HISTORY-1081
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
distinct_from: [REQ-HISTORY-1003]
---

# Each shipped release, drawn on the plan

## Description
> The engine reads the CHANGELOG and groups it by month (REQ-HISTORY-1003); the reader
> looks at a chart. Patch releases of one minor version share a block per ISO week, as
> wide as their release dates and at least as wide as the version on it. A second row
> appears only where two of those boxes would cover each other.

Every bullet below is binding.
- The Plan draws shipped work on the Shipped band. Patch releases of the same minor
  version — `v7.21.0`, `v7.21.1`, `v7.21.10` — released in one ISO week share one block
  labelled `vX.Y.x`, from the earliest to the latest of their changelog dates, and a series
  over several weeks is split by [[REQ-HISTORYWEEK-1098]]. A release that is the only one
  of its minor version in the export keeps its own version and its first-to-last commit
  span, and the changelog date stands in when a commit date is absent.
- The block is at least as wide as its version, and for a `vX.Y.x` group as wide as the
  count of releases it holds, so a release shorter than its label is still readable.
- Blocks share a row. A block takes the next row only when its drawn box would cover
  another's.
- Releases that start on the same day share one block, labelled from the lowest version
  to the highest with a hyphen, as in `v5.10.x-v6.3.0`. A `vX.Y.x` patch group counts as
  one end of that range. The block shows that label, not a headline.
- The block shows its version, and for a `vX.Y.x` group that stands alone how many
  releases it holds. The headline is not drawn on the block.
- With no `history` in the export, no Shipped band is drawn.
- Selecting a single release opens a note with its headline, both commit dates
  and its CHANGELOG entry as written. Selecting a grouped block, a `vX.Y.x`
  line or a same-day range, lists every release in it, newest first, each with
  its headline, commit dates and entry. The note scrolls inside itself.

## Cases
CASE-1 — one block per release
  Given  an export whose `history` holds two releases
  When   the Plan renders
  Then   the Shipped band draws one block per release, each labelled by its version

CASE-2 — the headline stays in the note
  Given  a release with a headline
  When   the Plan renders, and that release is opened
  Then   the block shows the version and not the headline, and the note shows the headline

CASE-3 — no history means no band
  Given  an export with no `history`
  When   the Plan renders
  Then   no Shipped band is drawn

CASE-4 — a release opens to what it did and when
  Given  a release with a headline, a CHANGELOG entry and commit dates
  When   the reader selects that release
  Then   a note shows the headline, both commit dates and the entry, and the
         note scrolls inside itself

CASE-5 — a second row only where the drawn boxes would cover each other
  Given  two releases whose dates do not overlap, and two whose dates do
  When   the Plan lays them out
  Then   the first pair shares a row and the second pair does not

CASE-6 — a release shorter than its version widens to it
  Given  a one-day release whose version is longer than a day, with a neighbour the next
         day, and several releases that start on one day, a patch line among them
  When   the Plan lays them out
  Then   the one-day block is wider than one day and the neighbour takes another row,
         and the releases that share a start share one block labelled from the lowest
         version to the highest, as in `v5.10.x-v6.3.0`

CASE-7 — patch releases of one minor version released in one week share a block
  Given  `v7.21.0`, `v7.21.1` and `v7.21.10` released on three days of one ISO week, and a
         `v7.22.0` beside them
  When   the Plan lays them out
  Then   the three share one block labelled `v7.21.x` from the earliest changelog date to the
         latest, and `v7.22.0` stays its own block

## Context
**Notes**
- `distinct_from: REQ-HISTORY-1003` - `REQ-HISTORY-1003` reads the CHANGELOG into `history`; this draws those rows on the plan.


--------------------


---
id: REQ-VIEWER-1082
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
---

# A registry tally row asks for its slice

## Description
> The tally answers "how many are drafts?" and the next question is "which ones?".
> The row that counts them is the natural place to ask, from wherever the reader is:
> this is the asking half, and the outline applying the answer is REQ-VIEWER-945.

Every bullet below is binding.
- Each row of the rail's registry tally shows the count of the slice it would scope to.
- Choosing a row requests that slice and brings the outline forward, whatever surface
  was showing; choosing the same row again requests no slice.
- The row whose slice is in force is drawn pressed, and only that row.

## Cases
CASE-1 — the requested slice's row is drawn pressed
  Given  the rail rendered with the `draft` slice in force
  When   its tally is drawn
  Then   exactly one row is pressed, and it is the `draft` row

CASE-2 — each row shows its slice's count
  Given  a registry holding some drafts
  When   the rail's tally is drawn
  Then   the `draft` row shows the number of draft requirements

CASE-3 — choosing a row scopes the outline and opens it
  Given  the shell's handler for a tally row
  When   it is called with `orphan`
  Then   the slice becomes `orphan` and the outline is the surface shown



--------------------


---
id: REQ-VIEWER-1084
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
---

# A rail reading's rows

## Description
> A score says how the repo is doing and nothing about what to do. The rows behind it
> are the answer, and they should be one click from the number, already narrowed to
> what the reader is looking at, never recomputed in the browser.

Every bullet below is binding.
- The Health tab lists the `unhealthy` rows the map's health record carries, each with
  the axes it fails, followed by the `exempt_ids` it carries; its count is the sum of
  both.
- A row whose only failing axis is `not confirmed` is left out of the Health tab and
  its count, because the Review tab already lists it; the tab says how many it left
  out.
- The Health tab offers one chip per failing axis, each with its count; a chip narrows
  the list to the rows failing that axis, and `All` restores it.
- Gate errors and warnings have no tabs of their own. They are listed on the Health tab,
  and a requirement already listed there for a failing axis is not repeated. The tab's
  count includes them.
- The Design tab offers one chip per pillar, each with its count; a chip narrows the
  candidates to that pillar, and `All` restores them.

## Cases
CASE-1 — the Health tab lists the rows the engine emitted
  Given  a health record whose `unhealthy` holds one draft requirement
  When   Problems renders on its Health tab
  Then   that requirement is listed with the axis it fails

CASE-2 — an axis chip narrows the Health list
  Given  a health record with one row failing `not tested` and one failing `drift`
  When   the Health tab renders with the `drift` chip chosen
  Then   only the drifted row is listed and the `drift` chip is drawn pressed

CASE-3 — a pillar chip narrows the Design tab
  Given  candidates under two pillars
  When   the Design tab renders with one pillar's chip chosen
  Then   only that pillar's group is listed

CASE-4 — a row that only awaits confirmation stays in Review
  Given  a health record with one row failing only `not confirmed` and one failing
         `not tested`
  When   Problems renders on its Health tab
  Then   only the untested row is listed, the Health count is 1, and the tab says 1
         row only awaits confirmation

CASE-5 — errors and warnings are listed on the Health tab
  Given  an error, a warning, and a health row for another requirement
  When   Problems renders on its Health tab
  Then   both are listed, and no Errors or Warnings tab is offered

---
id: REQ-VIEWER-1090
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
---

# A rail reading opens Problems on its own tab

## Description
> The rail's two rings say how the repo is doing. One click on a ring should land on the
> rows behind it, not on a generic list the reader has to narrow again.

Every bullet below is binding.
- Choosing the health ring opens Problems on its Health tab; choosing the design ring
  opens it on its Design tab.
- The tab is chosen before Problems is shown, so the surface opens on that reading's rows.

## Cases
CASE-1 — the design ring opens the Design tab
  Given  the shell's handler for a rail reading
  When   it is called with `DESIGN`
  Then   the tab becomes `DESIGN` and Problems is the surface shown

CASE-2 — the health ring opens the Health tab
  Given  the shell's handler for a rail reading
  When   it is called with `HEALTH`
  Then   the tab becomes `HEALTH` and Problems is the surface shown

CASE-3 — the tab is chosen before the surface is shown
  Given  the shell's handler for a rail reading
  When   it is called with any tab
  Then   the tab is set first and Problems is shown second, never the reverse

---
id: REQ-VIEWER-1087
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
distinct_from: [REQ-PLANSTACK-1012]
---

# Milestones due close together all stay visible

## Description
> A version pill is wider than three days, so two milestones due within that of each other
> were drawn one on top of the other and one vanished. A consumer merged two milestones to
> get the hidden one back: a limit of the drawing changed the plan.

Every bullet below is binding.
- In the release lane, version pills whose boxes would overlap take separate rows, and the
  lane grows to hold every row; a single row stays centred where the pill always was.
- On the ruler, which has one row, milestones due within a pill's width of each other share
  one pill that names every one of them and lists each with its date on hover.
- Each version's guide runs to its own pill.

## Cases
CASE-1 — release-lane pills due close together take separate rows
  Given  four milestones in a release lane, three of them due within four days
  When   the plan chart renders
  Then   every pill is drawn, and the three close ones sit on three different rows

CASE-2 — ruler pills due close together become one pill naming each
  Given  the same milestones and no release lane
  When   the plan chart renders
  Then   one ruler pill names the three close versions, and a second names the fourth

CASE-3 — one milestone keeps its pill where it always was
  Given  a single milestone and a release lane
  When   the plan chart renders
  Then   its pill sits centred in the lane, as before

## Context
**Notes**
- `distinct_from: REQ-PLANSTACK-1012` - `REQ-PLANSTACK-1012` keeps bars from covering each other; this keeps version pills from covering each other.

---
id: REQ-VERSIONTODOS-1097
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
distinct_from: [REQ-PLANCADENCE-1000]
---

# An opened plan version lists the TODO.md items filed under it

## Description
> The plan says when a version is due and which bars it carries; the work itself lives in
> `TODO.md`. Opening a version shows that work, so "what is in v3.2.0" is answered where it
> is asked and not in a copy kept by hand.

Every bullet below is binding.
- A version opened on the plan lists the open `TODO.md` items whose `milestone` is that
  version, in file order.
- An item with a `detail` opens to show it beneath its name; an item with none is a plain row.
- A done item, and an item filed under another version, is not listed.
- A version with no bars and no open items says nothing is planned on it.

## Cases
CASE-1 — open items are listed, their detail folded
  Given  a version with two open items (one with `detail`), one done item, and an item filed
         under another version
  When   the version is selected on the plan
  Then   the note lists the two open items and shows the `detail` of the one that has it,
         and names neither the done item nor the other version's

CASE-2 — a version with nothing planned says so
  Given  a version with no bars and no open items
  When   the version is selected on the plan
  Then   the note says nothing is planned on it

CASE-3 — an item with no detail is a plain row
  Given  a version with one open item that has no `detail`
  When   the version is selected on the plan
  Then   the note lists the item by its name, with nothing to expand

## Context
**Notes**
- `distinct_from: REQ-PLANCADENCE-1000` - `REQ-PLANCADENCE-1000` computes the release dates the version pills sit on; this says what opening one shows.

---
id: REQ-HISTORYWEEK-1098
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
distinct_from: [REQ-HISTORY-1081]
---

# A series of patch releases is drawn one block per week, on the days it shipped

## Description
> A repository that ships a hotfix a day put a month of releases on one bar that began weeks
> before the first of them, so the chart said "continuous work" about a month in which
> nothing shipped for three weeks. The band answers "what shipped when": a block never
> crosses a week, and it stands on release dates, not on the first commit after the last tag.

Every bullet below is binding.
- Releases of one minor version are grouped by the ISO week of their changelog date, and no
  block holds releases of two weeks.
- A block runs from the earliest to the latest changelog date of the releases in it; the
  commit dates stay on each release in the note.
- A series that fits in one week keeps the label `vX.Y.x`; one that runs over several is
  labelled from its lowest version to its highest in each week, and a lone release in a week
  keeps its own version.
- A week with no release draws nothing, so a pause shows.

## Cases
CASE-1 — a series over two weeks is two blocks
  Given  `v3.2.0`, `v3.2.1` and `v3.2.2` released on three days of one ISO week, and `v3.2.3`
         and `v3.2.4` released the Monday and Tuesday after
  When   the Plan lays them out
  Then   there are two blocks, `v3.2.0-v3.2.2` and `v3.2.3-v3.2.4`, and none crosses the week
         boundary

CASE-2 — a block starts on its first release's changelog date
  Given  `v3.2.0` whose first commit is three weeks before its changelog date, and `v3.2.1` the
         next day
  When   the Plan lays them out
  Then   the block starts on `v3.2.0`'s changelog date, and the note still lists `v3.2.0`'s
         first commit

CASE-3 — a lone release in a week keeps its own version
  Given  `v3.2.0` and `v3.2.1` in one week and `v3.2.2` alone in the next
  When   the Plan lays them out
  Then   the next week holds a block labelled `v3.2.2`, drawn on its changelog date

CASE-4 — an ISO week that spans New Year is one week
  Given  `v3.2.0` released on 2026-12-31, `v3.2.1` on 2027-01-01 (the same ISO week) and `v3.2.2`
         on 2027-01-04
  When   the Plan lays them out
  Then   `v3.2.0` and `v3.2.1` share one block, and `v3.2.2` is a block of its own

## Context
**Notes**
- `distinct_from: REQ-HISTORY-1081` - `REQ-HISTORY-1081` says how a shipped release is drawn and opened; this says how a series is cut into weeks.

--------------------


---
id: REQ-VIEWER-1101
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
---

# Questions have a page of their own

## Description
> A question has three sources: the code, read by `draft`; a person, writing in Verify
> intent; and `clarify`, reading the requirement's own text. The Problems inbox showed
> only the second, and adding the third would have put five hundred advisory rows beside
> three health rows. A page of its own keeps what is broken apart from what is unanswered.
> See [ADR-0070](../../docs/adr/0070-questions-get-a-page-of-their-own.md).

Every bullet below is binding.
- The viewer's Workspace rail lists Questions below Commands, and selecting it opens a page
  of every open question.
- Every question has one priority. High: a `clarify` question resting on `structure`, and
  a Verify-intent bullet a person wrote (not starting `Observed`). Medium: a `clarify`
  question resting on a `count`, and a bullet starting `Observed`. Low: a `clarify`
  question resting on `wording`.
- The page has four tabs, in the Problems tab bar's form, each with its count: All, every
  question, which opens first; High; Medium; and Low.
- Within a requirement, `clarify` questions are listed by priority, High then Medium then
  Low, each with its rule, location, quoted clause and suggestion.
- Each `clarify` question is marked by its priority: High in red, Medium in amber and Low
  in grey, each labelled with its priority's name.
- The Low tab filters by rule. The tab bar states at its right how many High questions are
  open, or that none is.
- The authored placeholder (a bullet starting `None`) is not a question.
- A deprecated requirement contributes no question from any source.
- The rail count for Questions is the count of High and Medium questions, shown like every
  other entry's count.
- The Problems inbox has no Questions tab and lists no question row.

## Cases
CASE-1 — a person's question is High, an observed one Medium
  Given  a requirement whose Verify intent holds one question a person wrote, and another
         whose Verify intent holds a bullet starting `Observed at`
  When   the Questions page is computed and its tabs are rendered
  Then   High lists only the first, with the question's text; Medium lists only the
         second

CASE-2 — a placeholder and a deprecated requirement ask nothing
  Given  a requirement whose Verify intent holds only the authored placeholder, and a
         deprecated requirement holding a question and a `clarify` question
  When   the Questions page is computed
  Then   neither appears on any tab, and the deprecated one adds nothing to the rail's count

CASE-3 — clarify questions are listed by priority, Low on its own tab
  Given  a requirement whose map node carries a `count`, a `wording` and a `structure`
         question
  When   the page's questions are computed and the Low tab is rendered
  Then   they are kept in the order structure, count, wording, and the Low tab shows the
         `wording` one marked grey and labelled `low`, and not the `structure` one; it
         offers a chip per rule it holds, and a chosen rule keeps only that rule's questions

CASE-4 — the rail counts High and Medium, leaving Low out
  Given  one person's question, one observed question, and one `structure`, one
         `count` and one `wording` `clarify` question
  When   the rail is rendered
  Then   the Questions entry shows 4

CASE-5 — Problems no longer holds questions
  Given  a registry holding questions of every origin
  When   the Problems inbox is rendered
  Then   it offers no Questions tab and holds no question row

CASE-6 — the page sits below Commands in the rail
  Given  the rail rendered over any registry
  When   its Workspace entries are read in order
  Then   Questions comes after Commands

CASE-7 — All holds every question, and the bar names the four priorities
  Given  questions of every origin, with a `structure`, a `count` and a `wording`
         `clarify` question
  When   the page first opens
  Then   it is on All, which shows the `structure` question marked red and labelled
         `high` and the `wording` one labelled `low`; the bar offers High, Medium and
         Low, and says two High questions are open, the person's and the
         `structure` one

---
id: REQ-VIEWER-1114
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
---

# Choosing a question shows it beside the list

## Description
> A row on the Questions page used to open its requirement, which left the page: the
> reader lost the list and had to come back to it for every question. Answering a question
> needs the question and the text it is about, side by side, while the list stays put.

Every bullet below is binding.
- Choosing a row on the Questions page opens a panel beside the list and never leaves the
  page; the chosen row is marked.
- The panel shows the requirement's id, title and status, then the row's questions as the
  list shows them on the current tab, a decision question with its options on their own
  lines.
- Below the questions the panel shows the requirement's Description clauses and its Cases.
- A button in the panel opens the requirement, and another closes the panel. Both come
  before the questions, so a long requirement never pushes them out of sight.
- Below 820px the panel is a sheet fixed to the bottom of the screen, so a row chosen
  far down a long list still shows its panel.

## Cases
CASE-1 — choosing a question shows it beside the list
  Given  a requirement with a person's decision question and a `clarify` question
  When   the Questions page is rendered with that requirement chosen
  Then   a panel beside the list holds the decision question with each option on its
         own line, the `clarify` question with its suggestion, the clauses and the cases,
         and the chosen row is marked

CASE-2 — nothing chosen, no panel
  Given  the same registry
  When   the Questions page first opens
  Then   no panel is shown and no row is marked

CASE-3 — the panel opens the requirement only when asked
  Given  the panel for a chosen requirement
  When   its open button is used, then its close button, and the panel's layout is read
  Then   the requirement opens, choosing a row never opens it, the close button closes the
         panel, both buttons precede the questions, and the narrow layout pins the panel to
         the bottom of the screen

---
id: REQ-VIEWER-1139
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
---

# One page reports what is open

## Description
> Bugs, questions and missing tags each live on their own page, so the answer to "how much
> is left?" took four clicks and some adding up. One page counts them, lists what is behind
> each count, and prints, so the state of a repository can be handed to someone who does
> not open the map.

Every bullet below is binding.
- The viewer's Workspace rail lists Report last, and selecting it opens one page in seven
  sections, in this order: Summary, How it was checked, Results in numbers, Problem types,
  Top 10 questions, Recommendations and Deliverables.
- Results in numbers: open bugs in total and per priority, and the number fixed; open
  questions by High, Medium and Low as the Questions page counts them; and, over
  requirements that are neither deprecated, `need` nor `aggregate` (and not
  `test_exempt` for tests), those with no `implements:` member, split into confirmed and
  draft, those with code but no `tested-by:` member, and the cases no `# verifies:` tag
  proves, summed from the engine's `clauses` and `covered`, never estimated.
- Top 10 questions: the ten most important open questions, High before Medium before
  Low, then a confirmed requirement before a draft, then the requirement more others
  depend on first, then by id; each with its requirement, rule or origin and text.
- Recommendations: one per non-zero problem type, most severe first (dangling tags,
  confirmed with no code, drift, High questions, missing tests, unproven cases, open P0
  and P1 bugs, Medium questions), each naming the count and the command or edit that
  closes it. With nothing open it says so.
- What each section holds is [[REQ-VIEWER-1153]]'s.
- A count the map does not carry is shown as not measured, not as zero, and adds no
  recommendation.

## Cases
CASE-1 — the page sits last in the rail
  Given  the rail rendered over any registry
  When   its Workspace entries are read in order
  Then   Report comes after Questions

CASE-2 — missing tags are counted over the requirements that need them
  Given  a confirmed requirement with no member, a draft with no member, a requirement
         with code and no test, an `aggregate` with no member, and one with 3 cases of
         which 1 is covered
  When   the report is computed
  Then   no implements is 1 confirmed and 1 draft, no tested-by is 1, and 2 cases have no
         `# verifies:` tag; the `aggregate` is in no count

CASE-3 — bugs and questions are counted as their pages count them
  Given  two open bugs at P1 and P2, one fixed bug, and a `structure`, a `count` and a
         `wording` `clarify` question
  When   the report is rendered
  Then   it shows 2 open bugs, P1 1 and P2 1, 1 fixed, and High 1, Medium 1, Low 1

CASE-4 — what the map does not carry is not shown as zero
  Given  a map with no health record
  When   the report is rendered
  Then   dangling tags and drift read `not measured`

CASE-5 — the top questions come in priority order and stop at ten
  Given  twelve open questions: a High on a draft, a High on a confirmed requirement two
         others depend on, a High on a confirmed requirement nothing depends on, and nine
         Low
  When   the report is computed
  Then   it lists ten, starting with the confirmed High two depend on, then the other
         confirmed High, then the draft's

CASE-6 — a recommendation per problem, most severe first
  Given  one confirmed requirement with no code and one requirement with no test
  When   the report is computed
  Then   it recommends two things, the missing code first, each with its count; with
         nothing open it gives the single line that nothing is open

---
id: REQ-VIEWER-1145
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
lint_exempt: [file-spread]
---

# The Report reads an audit

## Description
> After an audit the Report page left out the audit itself, mixed its findings into the
> questions, and a reader needed a separate table to reconcile the two counts. It also kept no
> copy outside the browser. See [ADR-0091](../../docs/adr/0091-report-reads-an-audit.md).

Every bullet below is binding.
- A Verify-intent bullet starting `Observed (audit, KIND)` is an audit finding: the Questions
  page leaves it out, and the Report counts findings by kind with their requirements.
- With a `trace` block, the Report shows the share of code files with a tag and of production
  files watched for drift, the tested-by suggestions by tier with the test each names, the
  duplicates, the confirmed requirements with no clause and each design rule's hits.
- Each list of requirements sits behind a chip that opens it; printed, every list is open.
- `Export Markdown` downloads the same numbers and lists as a Markdown file.
- The page opens with a title and a line naming the date, branch and engine, each
  only when the map carries it; a contents list beside it names the seven sections, numbered,
  and marks the one in view.
- Summary shows the key numbers as tiles and the main conclusions as bullets, each with chips
  to the requirements behind it. Results in numbers is a table of indicator and value, where
  the open questions per priority and the requirements with no tested-by per tier each open
  from a chip.
- Recommendations add, when non-zero: audit findings of a bug or missing code, tier A
  suggestions, false-coverage findings, duplicates, empty confirmed requirements and design
  rule hits.

## Cases
CASE-1 — an audit finding is not a question
  Given  a requirement whose Verify intent holds `Observed (audit, bug) ...` and a question a
         person wrote
  When   the Questions page and the Report are computed
  Then   the page lists only the person's question, and the Report counts one `bug` finding

CASE-2 — the trace reach is shown
  Given  a map with a trace block with 2 of 4 code files tagged
  When   the Report is rendered
  Then   it shows 50% of code files with a tag, 2/4

CASE-3 — suggestions are listed by tier with their test
  Given  a trace block suggesting tier A for R-1 with `brake_test.c` and tier C for R-3
  When   the Report is rendered
  Then   tier A lists R-1 with `brake_test.c`, tier C lists R-3, and a recommendation names the
         tier A count; a trace naming a duplicate pair, a confirmed requirement with no clause
         and a design rule hit adds a problem row and a recommendation for each

CASE-4 — the Markdown export carries the same numbers
  Given  the Report of CASE-2
  When   its Markdown is produced
  Then   it holds the seven sections, the open bug count and every problem row

CASE-5 — a contents list names the seven sections
  Given  any registry
  When   the Report is rendered
  Then   the seven sections come in order, and the contents list holds one entry for each

CASE-6 — each question priority opens its requirements
  Given  one High, one Medium and one Low question, each on its own requirement
  When   the Report is computed
  Then   each priority lists one requirement behind its chip

CASE-7 — a build stamp the map lacks is left out
  Given  a map with no `generated_at`
  When   the Report and its Markdown are produced
  Then   neither says `Map written` nor shows a `Date` field, and neither says not measured
         for it

## Context
**Notes**
- `lint_exempt: file-spread` — the Report page is one view whose numbers live in `lib/`, whose layout lives in `views/` and whose print styles live in `styles/`: the viewer's own split, not several capabilities.

---
id: REQ-VIEWER-1153
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
---

# What each Report section holds

## Description
> The Report's order, its counts and its recommendations are [[REQ-VIEWER-1139]]'s. The
> sections in between were clauses there with no case to prove them, and that requirement
> had room for one more case, not five; they are split out here so each has its own.

Every bullet below is binding.
- Summary: one paragraph built from the counts below, naming the health score, the
  confirmed share, and the largest open count of bugs, High questions and missing tags.
- How it was checked: the engine version, the branch and the time the map was written,
  each only when the map carries it, the number of requirements and member files read, and the checks behind the numbers
  (gate link sync, drift lock, test links, `clarify`, the bug files), each named once.
- Problem types: every kind found, each with its count and the requirements behind it:
  missing implements, missing tested-by, unproven cases, each `clarify` rule, the gate's
  dangling tags (its `dangling tag:` lines) and drift, as the map's health record gives them.
- Deliverables: the files the report leaves behind, each with its path in the
  repository and what it holds.
- Every listed requirement opens its document.
- `Export PDF` prints the page through the browser's print dialog, every list out in full.

## Cases
CASE-1 — the summary names the health, the confirmed share and the largest open count
  Given  a map with health 80/100 over 5 requirements, one confirmed requirement with no code
         and one open bug
  When   the Report is rendered
  Then   its summary paragraph says `Health 80/100`, how many live requirements are
         confirmed, and names the largest open count

CASE-2 — how it was checked names the stamp and each check once
  Given  a map carrying its engine version, branch and write time
  When   the Report is rendered
  Then   the section names all three, the number of requirements and files read, and each
         of the five checks exactly once

CASE-3 — problem types carry the gate's dangling tags and drift
  Given  a health record with one `dangling tag:` line and one drifted requirement, and a
         `structure` `clarify` question
  When   the problem types are computed
  Then   there is a row for dangling tags, one for drift naming the requirement, and one for
         the `clarify` rule, each with its count

CASE-4 — deliverables are paths with what they hold
  Given  a map with open bugs
  When   the Report is rendered
  Then   the Deliverables table lists `report.md`, `_map.json` and `bugs/`, each with what it
         holds

CASE-5 — a listed requirement opens its document
  Given  a requirement listed under a problem type
  When   its entry is used
  Then   that requirement opens

CASE-6 — the PDF prints every list out in full
  Given  the Report
  When   it is rendered, and rendered for print
  Then   the page offers `Export PDF`, and the printed body holds every list open, with no
         folded chip

---
id: REQ-VIEWER-1151
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
---

# A PDF of a page looks like the page

## Description
> A list printed as plain black text loses what the page uses to say what matters: the
> priority badges, the cards, the colour of a state. A reviewer who gets a PDF should read the
> same page the author saw, so the export prints the page's own components, on paper.

Every bullet below is binding.
- The Questions, Health and Design pages each carry an `Export PDF` button, and a
  requirement's page carries one beside its status and layer badges.
- An export prints the components the page shows, in the viewer's own styles, under a header
  naming the tool, the repository, the page and the date; the buttons are left out.
- The Bugs tab and the Report print the same way: a bug is a card with its priority badge.
- A dark or high-contrast screen prints on the paper theme, and closing the print dialog puts
  the screen's theme back.
- A row, a card or a table line is kept on one sheet.
- A printed question list's header counts the questions it prints, a rule filter included.

## Cases
CASE-1 — every list page and every requirement has the button
  Given  the map export
  When   the Questions, Health and Design pages and a requirement's page are rendered
  Then   each holds an `Export PDF` button, the requirement's beside its badges

CASE-2 — the printed sheet names what it is
  Given  a printed sheet titled `Open questions` with the facts `All` and `3 questions`
  When   it is rendered for a repository `acme/pay`
  Then   it shows the tool, `acme/pay`, the title, today's date and both facts, in that order

CASE-3 — a printed bug is a card with its badge
  Given  a P1 bug in the module Payments
  When   the bug report is printed
  Then   the bug is a card with the `P1` badge in the colour the tab gives it

CASE-4 — a dark screen prints on paper
  Given  the page in the dark theme
  When   printing starts, then the print dialog closes
  Then   the page has no theme while printing, and the dark theme again after

CASE-5 — a row, a card or a table line is not split across sheets
  Given  the print styles and a printed bug report
  When   the page is printed
  Then   a problem row, a bug card, a table line and a list item each avoid a
         break inside them, and the printed bug carries the class that rule names

CASE-6 — the printed count follows the filter
  Given  the Low tab filtered to one rule holding two of its three questions
  When   the printed header counts them
  Then   it says 2

---
id: REQ-VIEWER-1152
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
---

# Bugs and questions export as a spreadsheet

## Description
> A PDF is for reading. Someone who triages, assigns or tracks wants the list in a
> spreadsheet: one row each, columns to sort and filter, and room for their own columns. The
> viewer is one HTML file that fetches nothing, so it writes the workbook itself.

Every bullet below is binding.
- The Bugs tab and the Questions page each carry an `Export XLSX` button, disabled when the
  tab lists nothing.
- A bug sheet has the columns Priority, Requirement and Description, one row per bug the tab
  lists, highest priority first; the Priority names its level after the code (`P2 - Medium`),
  and the Description is the title, then the why on its own line.
- A question sheet has the columns Priority, Requirement, Question and Answer options, one row
  per question the tab shows: a person's question is High, an observed one Medium, and a
  `clarify` question keeps its own priority, with its suggestion as the answer options.
- A question that lists options after `Options:`, `Choices:` or `Answer options:`, or as
  `(a) … (b) …`, has them as its answer options; any other has none.
- A cell drops paired Markdown only: a code span's text is kept as written, and a `*` or `_`
  inside a word or with no partner stays.
- A bug's Requirement is the ids its row names, else its source.
- The file is a valid `.xlsx` with a bold, frozen header row and a filter on every column,
  written in the browser with no library and nothing fetched.

## Cases
CASE-1 — bugs come out highest priority first
  Given  a P2 bug with a why and a P1 bug, each naming a requirement
  When   the bug rows are built
  Then   the P1 row comes first, each row holds priority, requirement and description, the
         priorities read `P1 - High` and `P2 - Medium`, and the P2 description is its title,
         a line break, then its why

CASE-2 — each question keeps the priority its page gives it
  Given  a person's question, an observed question and a `clarify` question of basis
         `wording` with a suggestion
  When   the question rows are built
  Then   they are High, Medium and Low in that order, and the `clarify` row's answer options
         are its suggestion

CASE-3 — answer options are read only where the question writes them
  Given  a question ending `Options: 100 ms / 300 ms`, one written `(a) lock (b) unlock`, and
         one with neither
  When   their answer options are read
  Then   they are `100 ms / 300 ms`, `(a) lock (b) unlock` and empty

CASE-4 — the workbook is a valid zip of a one-sheet spreadsheet
  Given  a header and two rows, one holding `&` and `<`
  When   the workbook is written
  Then   it starts with the zip signature, its CRC of `123456789` is `cbf43926`, the sheet
         holds the header bold and frozen with a filter, and the text is escaped

CASE-5 — the buttons are there, and idle when nothing is listed
  Given  the Bugs tab with and without bugs, and the Questions page
  When   they are rendered
  Then   each holds `Export XLSX`, disabled on the empty Bugs tab

CASE-6 — identifiers survive the export
  Given  text holding `_config.json`, MAX_RETRIES, `__init__.py`, a glob ending `/**` and paired
         bold and italic
  When   it is made plain
  Then   the identifiers and the glob are unchanged and only the paired marks are gone

CASE-7 — a bug row names its requirements
  Given  a bug naming two requirements and a source, and a bug with a source only
  When   the bug rows are built
  Then   the first reads both ids and the second its source

--------------------


---
id: REQ-VIEWER-1155
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
---

# The Report draws bugs and questions

## Description
> A reader of the Report, often on paper, sees the counts as a table; the charts show
> whether fixes keep up with what is found and where the open questions sit. The map holds
> no date for a question, so its chart is a picture of now, not a trend.

Every bullet below is binding.
- Under the table of numbers, the Report draws the Bugs tab's fixed and still-open chart when the register holds a row, and a bar per question priority, High, Medium and Low, split into questions on confirmed requirements and on drafts.
- The bug chart has a filter of the priorities P0 to P4 the open and fixed bugs hold, and draws only the bugs it keeps.
- The questions chart has a filter of High, Medium and Low, and draws only the priorities it keeps.
- A filter starts with every option on, never turns its last option off, and stays on screen when what it keeps has nothing to draw.
- The PDF prints the charts as filtered, and every string of the charts and filters is translated where the Report is.

## Cases
CASE-1 — both charts follow the numbers
  Given  a map with open and fixed bugs and open questions
  When   the Report renders
  Then   the bug chart and the questions chart follow the table of numbers

CASE-2 — the bug filter
  Given  open bugs at P0 and P2 and a fixed P2
  When   the charts render
  Then   the filter offers P0 and P2 only, P0 alone counts one still open, both count two,
         and the last option on cannot be turned off

CASE-3 — the questions are split
  Given  two High questions, one on a confirmed requirement and one on a draft, and a Low on
         the confirmed one
  When   the report is computed
  Then   High reads 1 and 1, Medium 0 and 0, Low 1 and 0, and the High bar is labelled
         `2 (1 on confirmed)`

CASE-4 — translated
  Given  the same map
  When   the charts render in Romanian
  Then   the title, the priorities and the filter labels are Romanian and no English string
         of the charts shows


--------------------


---
id: REQ-VIEWER-1167
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
---

# Problems and questions are grouped by module

## Description
> The Bugs tab lists bugs under their module, while problems and questions ran as one flat
> list, so a reader who owns one part of the system had to pick its rows out by id. The three
> lists now read the same way.

Every bullet below is binding.
- The Problems tabs All, Errors, Warnings and Review, and every Questions tab, list their rows
  under the module each requirement belongs to.
- A requirement's module is the nearest `system` requirement it is or sits under, when the map's
  other requirements sit under two or more of them. A requirement with none above it is under its
  `architecture` requirement.
- With fewer than two such needs, the module is the `architecture` requirement it is or sits
  under. In a map with no `code` requirement below an `architecture` one, the areas are the
  modules.
- A map with no such level and fewer than two areas names no modules, and its rows stay one
  plain list.
- A row that belongs to no module is under `No module`.
- A group's heading names the module and counts its rows: problems by severity, questions by
  priority.
- Groups are in natural order of the module's name, `No module` last. A group holding an `ERROR`
  comes before every other.
- A group holding an `ERROR`, and a group that is the only one, start open; the others start
  closed. One button opens every group, then closes every group.
- Inside a group the rows keep the order the page gave them.
- A printed page has every group open.

## Cases
CASE-1 — with one system need, a problem sits under the architecture requirement above it
  Given  a map with one `system` requirement, and problems on two `code` requirements under different `architecture` requirements, on
         an `architecture` requirement and on a `system` one
  When   the Problems page is rendered
  Then   each is under its own `architecture` requirement's title, the `system` one is under
         `No module` at the end, and each heading counts its problems by severity

CASE-2 — the group with an error is first and open
  Given  four groups, one of which holds an `ERROR`
  When   the page is rendered, then every group is opened and closed by the button
  Then   that group is first and is the only open one; the button first opens all four and
         then closes all four

CASE-3 — questions of every origin are grouped and counted by priority
  Given  a person's question on one module and `clarify` questions on two others
  When   the All tab and then the Low tab are rendered
  Then   All has three groups, each counting its questions by priority, and Low has only the
         module with a Low question

CASE-4 — without levels, areas are the modules
  Given  a map with no levels whose requirements are in two areas
  When   both pages are rendered
  Then   the rows are under the two areas

CASE-5 — a map that names no modules keeps the plain list
  Given  a map with no levels and one area
  When   both pages are rendered
  Then   every row is shown, with no group and no button

CASE-6 — printed, every group is open
  Given  two groups
  When   the page is printed
  Then   both are open

CASE-7 — with two system needs, rows sit under the nearest need
  Given  a root need with two needs under it, an `architecture` requirement under each, and an
         `architecture` requirement linked to no need
  When   the Problems page is rendered with an `ERROR` and a `WARN` under one need
  Then   there is a group per need below the root and one for the unlinked `architecture`
         requirement, and the `ERROR` is listed before the `WARN`


--------------------


---
id: REQ-VIEWER-1168
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
---

# Every page fits a phone's width

## Description
> On a phone the top bar needed 607 pixels, so the browser made every page that wide and the
> reader had to scroll sideways to read a line. Reading a map on a phone is reading text, and
> text should wrap at the edge of the screen.

Every bullet below is binding.
- From 360px of width up, no page is wider than the screen. Only the Roadmap's plan scrolls
  sideways, inside its own frame.
- At 820px or less a tab bar wraps onto more lines, and the repository's name is cut before
  the search box is.
- At 600px or less the top bar shows the logo, the search box, the language and the theme.
- The Report's charts are as wide as the space they are given, down to 260px, and the
  questions chart is at most 560px.

## Cases
CASE-1 — the shell's column stops at the screen
  Given  the viewer's stylesheet
  When   its rules for 820px or less are read
  Then   the app, its body and the Explorer each have one `minmax(0, 1fr)` column

CASE-2 — the bars give way
  Given  the same rules
  When   the rules for 820px and for 600px are read
  Then   the tab bar wraps, the search box may shrink, and at 600px the product's and the
         repository's names are hidden

CASE-3 — the charts follow their space
  Given  a questions chart whose longest bar is labelled `174 (151 on confirmed)`
  When   it is drawn before its space is measured
  Then   it is 560px wide, and the bar leaves 136px for the label

--------------------


---
id: REQ-VIEWER-1170
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
---

# Every page is reachable without a mouse and on a phone

## Description
> Below 820 pixels the rail was hidden and nothing replaced it, so a reader on a phone could
> open one page out of six. The rail, the outline and the search answered only a mouse. The
> Roadmap opened months in the past, and a chosen theme was gone after a reload.

Every bullet below is binding.
- Each page in the rail is a button, and the open one is marked as current.
- The outline is one tab stop. Up and Down move the selection, Right opens a closed row or
  steps in, Left closes an open row or steps out, Home and End go to the ends.
- In the search box Up and Down mark a hit, wrapping at the ends, and Enter opens it.
- A Problems, Questions or Bugs row that answers a click also answers Enter and Space.
- At 820px or less the rail is a strip of page names above the page. It wraps onto more
  lines instead of scrolling.
- The viewer remembers the chosen theme. Where storage is blocked it opens in the light one.
- When Problems has no row under All, it names how many design suggestions and bugs the
  other tabs list. The Questions entry's tooltip names how many Low questions its count omits.
- The Roadmap opens with today in view, when the plan covers today.

## Cases
CASE-1 — the rail is made of buttons
  Given  the viewer over any registry
  When   it is rendered
  Then   every rail entry is a `button` and exactly one carries `aria-current="page"`

CASE-2 — the outline follows the arrows
  Given  an open row with two children, the first closed with children of its own
  When   the arrow keys and End are read on each row
  Then   each selects or toggles the row the Description names, and one row is a tab stop

CASE-3 — the search follows the arrows
  Given  three hits
  When   Down is pressed on the last one and Up on the first
  Then   the first and the last are marked

CASE-4 — a row answers the keyboard
  Given  a clickable row
  When   Enter, Space, another key, and Enter on a link inside the row are pressed
  Then   its action runs twice

CASE-5 — the rail stays on a phone
  Given  the stylesheet's rules for 820px or less
  When   the rail's rule is read
  Then   it wraps in a row and is not hidden

CASE-6 — the theme is remembered
  Given  an empty storage, then a dark choice, then a storage that throws
  When   the theme is read each time
  Then   it is light, dark and light

CASE-7 — an empty All names the other tabs
  Given  no problem row, 7 design suggestions and 36 bugs
  When   the All tab is rendered
  Then   it names both numbers, and with none of either it names neither

--------------------

---
id: REQ-MAPSPREVIEW-1226
status: draft
level: code
layer: feature
owner: Alex
satisfies: [ARCH-VIEWER-007]
---

# Explore one requirement in a local Maps preview

## Description
> A reviewer can try a visual navigation idea on the current export before deciding
> whether it belongs in the shipped viewer.

Every bullet below is binding.
- A separate development entry shows the selected requirement's contract, acceptance criteria, implementation links and test links.
- Trace follows the declared requirement hierarchy and shows each child's own links.
- Impact groups dependent requirements by their shortest distance from the selection, omitting the selection itself.

## Cases
CASE-1 — focus on one requirement
  Given  two implementation links in the same file and one test link
  When   the reviewer opens Focus
  Then   it counts two implementation locations and one test location

CASE-2 — keep the two kinds of relationships apart
  Given  one child that satisfies the selected requirement and a different requirement that depends on it
  When   the reviewer opens Trace
  Then   the child appears with its own links and the dependent is absent

CASE-3 — converging paths and a cycle
  Given  two direct dependents with a shared dependent and an edge back to the selection
  When   the reviewer opens Impact
  Then   the shared dependent appears once at distance two and the selection is absent
