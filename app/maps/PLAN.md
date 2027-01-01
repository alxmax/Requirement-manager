# Maps in Requirement Manager

The offline review viewer and Maps preview share [impact analysis](../src/lib/impact.js) and an [evidence panel](../src/next/Impact.jsx). Focus and the Trace list remain a Vite preview. The main menu and the CLI stay unchanged.

## Review impact and evidence offline

Open a requirement in the review viewer and expand **Impact and evidence**. The first row shows this requirement's evidence. Expand a dependent to see its shortest path back to the selection, following `depends_on` in the direction it was written. Retired dependents stay in the total and have their own closed group. Review hints have a separate count.

- **REQ-MAP-1144** has zero declared dependents. Two other requirements tag the same export line. Expand **Also tagged here** to see it and **Review parent** to inspect the 10 confirmed direct dependents of ARCH-MAP-007. The eleventh direct dependent is a draft.
- **ARCH-MAP-007** has 11 direct dependents, seven active second-hop dependents and one retired second-hop dependent in this export. Expand ARCH-MAPSTAMP-079 for the route through ARCH-VIEWER-007.
- **REQ-MAP-870** has case-level tests. A link identifies where to inspect a test. It gives no run result on its own.

From a clean checkout of this repository, run the following in a POSIX shell. Keep reports outside the checkout. The first command generates the local viewer and its optional source excerpts. Keep that page private if it contains private source.

```sh
cd plugin-full
python -X utf8 scripts/reqmap.py sync --code .. --evidence
```

Open `plugin-full/requirements/_map.html`. To inspect a JUnit report produced by your test runner, set `TESTED_SHA` to the actual commit the runner tested and replace the example XML path. The engine reads results without executing tests.

```sh
python -X utf8 scripts/reqmap.py gate --code .. --json \
  --results ../../tests.xml --results-commit "${TESTED_SHA:?Set the tested commit}" > ../../gate.json
```

Choose **Load gate JSON** inside the panel. The page holds the report in memory until cleared or reloaded. Only a current report for the exact revision with matching requirement, case and test locations can show a reported pass. Missing, stale, duplicate or contradictory evidence cannot produce a pass. The report's provenance depends on the test runner and the supplied SHA. The viewer does not authenticate the report or change the gate verdict.

The picker needs an evidence snapshot stamped from a clean Git checkout. Dirty files, untracked files, missing Git metadata or a `REQMAP_REPO` override leave the page unstamped. Location links open GitHub only for recognized repository-root snapshots. Other locations remain readable as text. The development preview reads the ordinary JSON export, which has no excerpts, snapshot commit or run results.

## Try the animated preview locally

From the repository root, with Node 20 or 22 installed, run

```sh
cd app
npm ci
npm run sync -- --require
node --test maps/graph.test.js
npm run dev
```

Open [the preview for ARCH-MAP-007](http://localhost:5173/maps.html?id=ARCH-MAP-007). With another repository use [the first requirement](http://localhost:5173/maps.html) or pass its ID. Vite serves this page during development. Opening the source HTML from disk skips Vite's JSX transform.

1. In Focus, select **Rule** for the clauses or **Docs** for the authored acceptance cases. **Code** and **Tests** list member locations. The centre opens the requirement summary and clarification questions. Check that Pause stops the pulses and Escape closes the dialog.
2. In Trace, expand a child. Choose **Focus on** to follow it. **Open requirement** takes you to the existing viewer at `#/req/<id>`.
3. Return to the example and open Impact. Check the first two distances against the export. At distance two, include the retired group in the total. These counts can change after a sync.

## Data contract

The preview calls `loadData()` in `src/lib/loadData.js` before mounting. Pass the live `REQUIREMENTS` and `REPO` bindings from `src/lib/data.js` to `Maps`. Never bundle the prototype's snapshot or use a fixed owner, commit or graph size.

| View | Adapted fields | Meaning |
| --- | --- | --- |
| Focus | `contract`, `acc`, `gwt`, `members`, `clarify` | Count folded acceptance items and display the raw block when present. Count each explicit implementation or test location. A link says nothing about a test result. |
| Trace | `satisfies` reversed into `children` | Each listed child supplies its own links. A leaf shows its direct members. Multiple parents can reference the same child. |
| Impact | `deps` reversed into `dependents` | Traverse breadth first. A visited set excludes cycles and counts each reachable requirement once at its shortest distance. One predecessor per ID explains a shortest route. |

The engine exports `depends_on` and older exports use `deps`. The adapter already handles this. Deriving both inverse indexes from declarations gives a single source of truth when inverse lists are absent. An unknown endpoint creates no artificial requirement. Keep unresolved links visible in Problems. Building the indexes and traversing impact each take linear time in nodes and edges.

## Remaining implementation, in order

### 1. Agree on the entry point

The current contract in `plugin-full/requirements/ARCH-VIEWER-007.md`, especially `REQ-VIEWER-942` case 6, excludes a standalone Map page. The matching classic shell test is in `app/scripts/smoke/explorer.jsx`. The existing title-first spec and its neighbourhood should stay intact.

For animated Focus and Trace, the smallest integration is a **Maps** action inside `app/src/next/ReqPage.jsx` that opens a scoped overlay on the current requirement. Keep the main inbox, classic rail and existing hash unchanged. Return focus to the trigger on close. Let the reviewer approve the draft wording before changing its status.

For a dedicated Project tab instead, first revise the parent description, the confirmed clause and case 6 with the reviewer. Update the shell test to keep its title and neighbourhood assertions. Wire `next/Menu.jsx` (sections, name, mobile state) and `next/NextApp.jsx` (route parsing, selected ID, view and Back). Decide whether classic needs its own entry before touching `App.jsx` or `components/Rail.jsx`.

### 2. Embed the component

Reuse the existing impact component and move the remaining preview components into `app/src/next/maps/`. Pass the current requirement ID, an `open(id)` callback and a dismissal callback from the host. Replace the preview's stand-alone link and native select with the existing viewer search and navigation. Keep selection stable across modes, handle stale IDs explicitly and leave the Vite bootstrap out of the shipped bundle.

Scope styles under the component, remove development-only body styling and move the approved palette to `design/tokens.json` with `python scripts/gen_tokens.py`. Use `useWords()` and matching Romanian and German chrome entries in `next/strings.js`. Keep source text and paths verbatim. Show the existing evidence excerpts when provided. Only offer file links when the export identifies a trustworthy destination.

### 3. Finish the animated views

- **Trace** — render parent, child and member columns. Group member locations by role and file, retaining every line. Selecting another child changes only the outgoing paths. Page dense columns and keep the accessible list.
- **Impact** — draw one ring for each distance. Use `previous` for the highlighted route. Label any additional edges separately. Animate a single wave when the user requests it. Make clear this is a dependency review, with no writes, test execution or inferred failures.
- **Navigation** — add zoom, fit, pan, touch and keyboard equivalents. Keep the lists available at narrow widths. Honour reduced motion, suspend offscreen animation and clean up observers and event listeners on unmount.

### 4. Verify and package

Add SSR coverage to `app/scripts/smoke/` and register it in `app/scripts/ssr-smoke.jsx`. Check an empty export, an atomic case, missing members, a multi-parent diamond, a cycle, long labels, locales and browser Back. Test keyboard operation, touch and reduced motion at 390 and 1440 pixels. Keep the standalone link placement covered until the production entry replaces it.

For any future changes to the distributed viewer, update the plugin version and matching changelog entry, regenerate the skill payload and refresh the tracked graph. Work from the repository root.

```sh
cd app
npm run sync -- --require
npm run smoke
npm run build:viewer
cd ..
python -X utf8 scripts/bundle_skill_engine.py
python -X utf8 scripts/check_versions.py
python -X utf8 scripts/gen_tokens.py --check
cd plugin-full
python -X utf8 scripts/reqmap.py sync --code ..
python -X utf8 scripts/reqmap.py gate --code ..
```

Review drift before accepting any confirmed contract change. Verify the generated `requirements/_map.html` offline and check that all map actions work with network access disabled. Keep the single-file data marker intact. Never commit the generated repository-specific HTML.
