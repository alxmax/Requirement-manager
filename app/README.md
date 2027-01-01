# Requirement Manager — App

A real **Vite + React** recreation of the Requirement Manager product
surfaces, built from the high-fidelity design system in *Reqmap Design System*:

| Surface | View | What it is |
|---|---|---|
| **Problems** | `src/views/ProblemsView.jsx` | Linter-style inbox of every open signal (errors / warnings / review / cautions), filterable; each row jumps to its spec. |
| **Spec** | `src/views/SpecDoc.jsx` | One requirement rendered for reading: frontmatter → coverage strip → Description → Why → Cases → Members in code → open questions → Risk. |

The colours in `src/styles/colors_and_type.css` are generated from
`design/tokens.json` by `scripts/gen_tokens.py`: edit the JSON, not the CSS. Never hardcode hex; use the
`--*` custom properties. Light warm-cream is the default; a dark navy-indigo
theme toggles via the top bar (`<html data-theme="dark">`).

## Run

```bash
cd app
npm install
npm run dev          # http://localhost:5173 (live, hot-reload)
npm run build        # → dist/  (standard multi-file bundle)
npm run build:viewer # → one self-contained file, installed into the plugin (see below)
```

Choose **Explore Map** (experimental) on a requirement in the offline review viewer. See the [map guide](maps/PLAN.md). For the standalone Vite preview, run `npm run sync -- --require` in `app/` and open [maps.html](http://localhost:5173/maps.html?id=ARCH-MAP-007) on the dev server.

## The self-contained viewer (`_map.html`)

`npm run build:viewer` builds `viewer.html` into **one file** (JS + CSS inlined via
`vite-plugin-singlefile`) and copies it to `plugin-full/scripts/_map_viewer.html`. That
file carries a `<!--REQMAP_DATA-->` marker. The stdlib engine (`reqmap.py sync`) swaps
the marker for `<script>window.__REQMAP_DATA__ = {…this repo's graph…}</script>` and
writes `requirements/_map.html` — the **same app** as `npm run dev`, but a single file
you open by double-click, no server, no npm. `loadData()` reads the inlined data first,
then a fetched `_map.json`; with neither, the app says there is no map and names the
command that writes one.

Re-run `npm run build:viewer` only when the **app UI** changes (it re-bakes the
template). Day-to-day, `reqmap.py sync` refreshes the **data** in `_map.html`.

## Data: fed by the engine

The app reads its registry from `public/data.json` when present. Without it there is
nothing to show, and the app says so rather than inventing requirements.

To drive it with live registry data:

```bash
# 1. emit the registry graph from the engine
python ../plugin-full/scripts/reqmap.py sync        # writes requirements/_map.json

# 2. copy it into the app
npm run sync                                    # → public/data.json
```

`reqmap.py sync` emits the same `{nodes, edges}` graph that drives the
engine's `_map.html`; `src/lib/loadData.js` adapts each node to the app's
requirement shape. Coverage and git dates are *derived in the viewer* (as the
design specifies) — they are never stored.

## Notes

- The view components are ported from the design system's `ui_kits/` React
  prototypes (which ran via in-browser Babel and `window` globals) into proper
  ES modules with imports/exports.
- The design system's `tweaks-panel` is omitted — it is host-protocol design
  tooling, not product UI. The runtime theme toggle is kept.
