# Maps in Requirement Manager

This draft gives a local reviewer a working Focus view and two lists for checking the data behind Trace and Impact. The Vite entry at `app/maps.html` reads the same registry as the viewer. The plugin, CLI and published navigation are unchanged.

## Try it locally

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
3. Return to the example and open Impact. Check the first two distances against the export. For this branch the example has 11 direct dependents and 8 more at distance two. These counts can change after a sync.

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

The smallest integration is a **Maps** action inside `app/src/next/ReqPage.jsx` that opens a scoped overlay on the current requirement. Keep the main inbox, classic rail and existing hash unchanged. Return focus to the trigger on close. Let the reviewer approve the draft wording before changing its status.

For a dedicated Project tab instead, first revise the parent description, the confirmed clause and case 6 with the reviewer. Update the shell test to keep its title and neighbourhood assertions. Wire `next/Menu.jsx` (sections, name, mobile state) and `next/NextApp.jsx` (route parsing, selected ID, view and Back). Decide whether classic needs its own entry before touching `App.jsx` or `components/Rail.jsx`.

### 2. Embed the component

Move the reusable components and graph helpers into `app/src/next/maps/`. Pass the current requirement ID, an `open(id)` callback and a dismissal callback from the host. Replace the preview's stand-alone link and native select with the existing viewer search and navigation. Keep selection stable across modes, handle stale IDs explicitly and leave the Vite bootstrap out of the shipped bundle.

Scope styles under the component, remove development-only body styling and move the approved palette to `design/tokens.json` with `python scripts/gen_tokens.py`. Use `useWords()` and matching Romanian and German chrome entries in `next/strings.js`. Keep source text and paths verbatim. Show the existing evidence excerpts when provided. Only offer file links when the export identifies a trustworthy destination.

### 3. Finish the animated views

- **Trace** — render parent, child and member columns. Group member locations by role and file, retaining every line. Selecting another child changes only the outgoing paths. Page dense columns and keep the accessible list.
- **Impact** — draw one ring for each distance. Use `previous` for the highlighted route. Label any additional edges separately. Animate a single wave when the user requests it. Make clear this is a dependency review, with no writes, test execution or inferred failures.
- **Navigation** — add zoom, fit, pan, touch and keyboard equivalents. Keep the lists available at narrow widths. Honour reduced motion, suspend offscreen animation and clean up observers and event listeners on unmount.

### 4. Verify and package

Add SSR coverage to `app/scripts/smoke/` and register it in `app/scripts/ssr-smoke.jsx`. Check an empty export, an atomic case, missing members, a multi-parent diamond, a cycle, long labels, locales and browser Back. Test keyboard operation, touch and reduced motion at 390 and 1440 pixels. Keep the standalone link placement covered until the production entry replaces it.

Once the viewer ships, update the plugin version and matching changelog entry, regenerate the skill payload and refresh the tracked graph. Work from the repository root.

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
