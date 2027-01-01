# Maps in Requirement Manager

Open a requirement in the offline review viewer and choose **Explore Map** (experimental) beside its title. The map uses the data in the current export. No new route, server or package is required. The classic rail and review inbox are unchanged.

## Try the map offline

From the repository root run `cd plugin-full` and `python -X utf8 scripts/reqmap.py sync --code ..`. Open the generated `requirements/_map.html` in a browser. Search for **ARCH-MAP-007** and open its map.

1. **Focus** shows the requirement in the centre. Select Rule, Docs, Code or Tests to read the underlying clauses, cases or locations. Escape closes the detail first.
2. **Trace** follows the hierarchy. Select a child, then a file to see its locations. Code and test locations stay separate even in the same file. Each column pages five entries at a time. On a leaf, Trace shows the leaf's own files. **List** shows all children and locations.
3. **Impact** shows declared dependents at their shortest distance. Select a number or a name to highlight a path. Larger graphs show up to 11, 16 and 22 nodes on the first three rings. The diagram omits paths that would cross an omitted predecessor. **List** includes every distance, evidence and separate review hints. With no dependents the evidence list opens directly.

Pause stops the animation. The system setting for reduced motion suppresses it. Exploring other IDs changes only the overlay. **Open requirement** navigates to the selected spec. Close or Escape returns to the original review. Following a source link opens GitHub when a verified destination is available.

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

## Work on the same components in Vite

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
2. In Trace, select a child or expand one in List. Choose **Focus on** to follow it. **Open requirement** takes you to the existing viewer at `#/req/<id>`.
3. Return to the example and open Impact. Check the first two distances against the export. At distance two, include the retired group in the total. These counts can change after a sync.

## Data contract

The preview calls `loadData()` in `src/lib/loadData.js` before mounting. Pass the live `REQUIREMENTS` and `REPO` bindings from `src/lib/data.js` to `Maps`. Never bundle the prototype's snapshot or use a fixed owner, commit or graph size.

| View | Adapted fields | Meaning |
| --- | --- | --- |
| Focus | `contract`, `acc`, `gwt`, `members`, `clarify` | Count folded acceptance items and display the raw block when present. Count each explicit implementation or test location. A link says nothing about a test result. |
| Trace | `satisfies` reversed into `children` | Each listed child supplies its own links. A leaf shows its direct members. Multiple parents can reference the same child. |
| Impact | `deps` reversed into `dependents` | Traverse breadth first. A visited set excludes cycles and counts each reachable requirement once at its shortest distance. One predecessor per ID explains a shortest route. |

The engine exports `depends_on` and older exports use `deps`. The adapter already handles this. Deriving both inverse indexes from declarations gives a single source of truth when inverse lists are absent. An unknown endpoint creates no artificial requirement. Keep unresolved links visible in Problems. Building the indexes and traversing impact each take linear time in nodes and edges.

## Integration and verification

[ExploreMap](../src/next/ExploreMap.jsx) mounts the shared [Maps](Maps.jsx) component only on request. The overlay uses a modal dialog and returns focus to its trigger. The Vite bootstrap stays outside the distributed bundle. This preserves the existing viewer navigation contract in REQ-VIEWER-942. REQ-EXPLORE-1233 records the experiment as a draft.

The map and the spec share the same graph index and in-memory report. An implementation link never changes the dependency traversal. Verify REQ-MAP-1144 and ARCH-MAP-007 against the examples above, then check keyboard dismissal, narrow layouts and reduced motion offline.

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
