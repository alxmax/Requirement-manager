# Bugs — viewer

| ID | Bug | Priority | Date | Where | Why it matters | Source |
|---|---|---|---|---|---|---|
| B1 | Gantt bar note opens the wrong ROADMAP item because buildPlanBars drops the bar's `roadmap` key | P2* | 2026-12-06 | app/src/lib/planBars.js:36 | matchItem (PlanNotes.jsx:32) follows the engine rule plandrift.bar_items: it matches the ROADMAP item named like `bar.roadmap`, or the title if there is none, and falls back to `req:`. | bug hunt 2026-12-06 |
| B2 | Version pills are drawn on top of plan bars in the cadence lane | P3* | 2026-12-06 | app/src/views/roadmap/ganttLayout.js:424 | The release lane's height is the MAX of the bar rows and the pill rows (`Math.max(stackBars(...)*ROW_H+PAD*2, flagRows*PILL_ROW+PAD*2)`), not their sum. | bug hunt 2026-12-06 |
| B3 | A plan bar's beside-label runs past the chart's right edge (chartW ignores plan-bar labels) | P3* | 2026-12-06 | app/src/views/roadmap/ganttLayout.js:411 | chartW is widened for shipped release labels (shipExtent) but not for the beside-labels of plan bars (footprint/labelW). | bug hunt 2026-12-06 |
| B4 | Toolbar 'next … due' uses the UTC date while the chart's today uses local time | P3* | 2026-12-06 | app/src/views/RoadmapView.jsx:43 | nextDue computes today with `new Date().toISOString().slice(0,10)` (UTC). | bug hunt 2026-12-06 |
| B5 | 'No note in ROADMAP.md for this item.' has no Romanian or German translation | P3* | 2026-12-06 | app/src/views/roadmap/PlanNotes.jsx:310 | BarNote shows this string through say(t, …), but neither i18n.ro.js nor i18n.de.js has the key. | bug hunt 2026-12-06 |
| B6 | A duplicated lane name draws every bar twice, and the gate stays silent | P3* | 2026-12-06 | app/src/views/roadmap/ganttLayout.js:396 | targets.load_targets keeps `lanes` as written without removing duplicates, and planschema._raw_plan_problems does not report them. | bug hunt 2026-12-06 |
