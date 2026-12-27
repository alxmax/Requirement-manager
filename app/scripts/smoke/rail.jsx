// tested-by: ARCH-VIEWER-007
/* Render smoke test, part: rail readings, design tab, roadmap zoom and
   horizons. */
import { renderToString } from "react-dom/server";

import App, { openScope, openTab } from "../../src/App.jsx";
import { Rail } from "../../src/components/Rail.jsx";
import { NoMap } from "../../src/components/NoMap.jsx";
import { rankRequirements, searchRequirements } from "../../src/lib/search.js";
import {
  adoptMapExport, REQUIREMENTS, ROADMAP, HISTORY, TARGETS,
} from "../../src/lib/data.js";
import { adaptNode, loadData } from "../../src/lib/loadData.js";
import {
  ProblemsView, computeProblems,
} from "../../src/views/ProblemsView.jsx";
import { RoadmapView } from "../../src/views/RoadmapView.jsx";
import {
  DesignProblemsPanel, HealthPanel,
} from "../../src/views/problems/ProblemsPanels.jsx";
import {
  PlanGantt, noteText, matchItem, ShippedNote, VersionNote,
} from "../../src/views/roadmap/PlanGantt.jsx";
import { PickedNote } from "../../src/views/roadmap/PlanNotes.jsx";
import { buildPlanBars } from "../../src/lib/planBars.js";
import { stackBars, buildDayBands } from "../../src/lib/timeline.js";
import { SpecDoc } from "../../src/views/SpecDoc.jsx";
import { REQ_BY_ID } from "../../src/lib/data.js";
import { ExplorerView } from "../../src/views/ExplorerView.jsx";
import { CommandsView } from "../../src/views/CommandsView.jsx";

import { I18nProvider, translate } from "../../src/lib/i18n.jsx";
import { computeLayout } from "../../src/lib/layout.js";
import {
  buildHierarchy, defaultExpanded, allExpanded, flattenTree, ancestorsOf,
  keepSetFor, openQuestions, levelOf,
} from "../../src/lib/tree.js";
import { json, noop, specOf, test, fail } from "./harness.jsx";

// ---- the rail's two engine-emitted readings (REQ-VIEWER-969) ---------------
adoptMapExport({ nodes: json.nodes.map(adaptNode) });
const SCORES = [{ score: 78, healthy: 39, total: 50 },
                { score: 23, clean_files: 7, files: 30 }];
adoptMapExport({ health: SCORES[0], design: SCORES[1] });
const railHtml = renderToString(<App />);
// an older map carries neither key
adoptMapExport({ health: null, design: null });
const railBare = renderToString(<App />);
// a waived check travels with the score (REQ-HEALTH-968)
adoptMapExport({ health: { ...SCORES[0], exempt: 4 }, design: SCORES[1] });
const railExempt = renderToString(<App />);
adoptMapExport({ health: SCORES[0], design: SCORES[1] });
const gaugeChecks = [
  // verifies: REQ-VIEWER-969#CASE-1
  ["rail: both readings render the engine's own numbers",
    railHtml.includes("39/50 green") && railHtml.includes("7/30 files clean")
    && railHtml.includes(">78<") && railHtml.includes(">23<")],
  // verifies: REQ-VIEWER-969#CASE-2
  ["rail: a mid-band score takes the partial tone, not the green one",
    railHtml.includes('stroke="var(--cov-partial)"')
    && !railHtml.includes('stroke="var(--cov-tested)"')],
  // verifies: REQ-VIEWER-969#CASE-2
  ["rail: the advisory design ring stays in one neutral ink",
    // 23 would be red on the health scale; the design score is advice,
    // never a failure
    railHtml.includes('stroke="var(--fg-muted)"')
    && !railHtml.includes('stroke="var(--cov-untested)"')],
  // verifies: REQ-VIEWER-969#CASE-3
  ["rail: a map with neither record shows no gauge at all",
    !railBare.includes("rail-gauges") && !railBare.includes("gauge-row")],
  // verifies: REQ-VIEWER-969#CASE-4
  ["rail: both readings are controls, neither is static",
    !railHtml.includes("gauge-row static")
      && (railHtml.match(/<button[^>]*class="gauge-row"/g) || []).length
        === 2],
  // verifies: REQ-HEALTH-968#CASE-4
  ["rail: the exemption count sits beside the score, and only when "
    + "there is one",
    railExempt.includes("4 exempt") && !/\d exempt/.test(railHtml)
    && translate("ro", "{n} exempt", { n: 4 }) === "4 cu scutire"],
  // verifies: REQ-VIEWER-969#CASE-5
  ["rail: the labels follow the chosen language",
    translate("ro", "Health") === "Sănătate"
    && translate("ro", "{a}/{b} green", { a: 39, b: 50 }) === "39/50 verzi"],
];
for (const [label, ok] of gaugeChecks) test(label, ok);
{
  const tone = (score) => {
    adoptMapExport({ health: { ...SCORES[0], score }, design: null });
    return (/stroke="var\(--cov-(\w+)\)"/.exec(renderToString(<App />)) || [])[1];
  };
  // verifies: REQ-VIEWER-969#CASE-2
  test("rail: the health ring is green from 90, amber from 60, red below",
    [90, 89, 60, 59].map(tone).join() === "tested,partial,partial,untested");
  adoptMapExport({ health: SCORES[0], design: SCORES[1] });
}

// ---- the advisory design tab (REQ-VIEWER-977) -----------------------------
// The engine ships its code-review candidates in `_map.json`; the tab lists
// them by pillar, and since 2026-09-07 each is one computed signal (so the
// rail counts it) at its own severity, never a Warning row and never a row
// of "All". A map written before that carries no `findings`, so the tab
// must simply not appear rather than render an empty shell, and nothing is
// counted.
const DESIGN_WITH = {
  score: 23, clean_files: 7, files: 30,
  candidates: {
    encapsulation: 1, abstraction: 1, inheritance: 0, polymorphism: 0,
    standards: 0,
  },
  findings: [
    { pillar: "encapsulation", kind: "long-parameter-list",
      file: "src/thing.py",
      line: 12, name: "build", detail: "`build` takes 9 parameters (over 6)" },
    { pillar: "abstraction", kind: "long-function", file: "src/thing.py",
      line: 40, name: "run", detail: "`run` is 120 lines (over 80)" },
  ],
  advice: {
    "long-parameter-list":
      "a parameter list this long is an object waiting to be named",
    "long-function": "a function this long hides several steps",
  },
};
adoptMapExport({ health: null, design: DESIGN_WITH });
const designHtml = renderToString(<ProblemsView openSpec={noop} />);
const designRows = computeProblems().filter(p => p.signal === "design");
adoptMapExport({
  health: null,
  design: { score: 23, clean_files: 7, files: 30, candidates: {} },
});
const designBare = renderToString(<ProblemsView openSpec={noop} />);
adoptMapExport({ health: null, design: null });
const designChecks = [
  // verifies: REQ-VIEWER-977#CASE-1
  ["design: the tab is offered with the candidate count",
    designHtml.includes("Design") && designHtml.includes(">2<")],
  // verifies: REQ-VIEWER-977#CASE-2
  ["design: no tab when the map carries no candidates",
    !designBare.includes(">Design<")],
  // verifies: REQ-VIEWER-977#CASE-3
  ["design: candidates are counted at their own severity, listed only in "
    + "their tab",
    designRows.length === 2
    && designRows.every(p => p.sev === "DESIGN" && p.noSpec)
    && designRows.some(p => p.loc === "src/thing.py:12")
    && !designHtml.includes("src/thing.py:12")
    && computeProblems().every(p => p.signal !== "design")],
];
for (const [label, ok] of designChecks) test(label, ok);
{
  const two = [...DESIGN_WITH.findings, { pillar: "encapsulation",
    kind: "long-parameter-list", file: "src/other.py", line: 3, name: "make",
    detail: "`make` takes 8 parameters (over 6)" }];
  const byPillar = two.reduce((a, f) => {
    (a[f.pillar] = a[f.pillar] || []).push(f);
    return a;
  }, {});
  const panel = renderToString(<DesignProblemsPanel byPillar={byPillar}
    advice={DESIGN_WITH.advice} />);
  const enc = panel.slice(panel.indexOf("<b>encapsulation</b>"));
  // verifies: REQ-VIEWER-977#CASE-4
  test("design: candidates are grouped by pillar, advice once, marked advisory",
    panel.indexOf("<b>abstraction</b>") < panel.indexOf("<b>encapsulation</b>")
      && ["long-parameter-list", "make", "`make` takes 8", "src/other.py<!-- -->:<!-- -->3"]
        .every((s) => enc.includes(s))
      && enc.split("an object waiting to be named").length === 2
      && panel.includes("never enters the gate"));
}

// restore the real dataset for anything after this point
adoptMapExport({ nodes: json.nodes.map(adaptNode) });

// ---- roadmap zoom and density (REQ-VIEWER-984) ----------------------------
// The wheel handler is NOT reachable from here: renderToString has no DOM and
// dispatches no events. What IS observable is the primitive each control uses,
// which is where both of this feature's real bugs lived.
const roadZoomed  = renderToString(
  <RoadmapView openSpec={noop} initialZoom={40} />);
const roadDefault = renderToString(<RoadmapView openSpec={noop} />);
// A storage whose read throws (private mode, blocked cookies) must not break
// the render: the reader just gets the default scale.
globalThis.window = { localStorage: { getItem() { throw new Error("blocked"); } } };
let roadBlocked = "";
try { roadBlocked = renderToString(<RoadmapView openSpec={noop} />); }
finally { delete globalThis.window; }
// the chart inside the wrapper has a zoom of its own, always 1: read them all
const allZooms = (html) => {
  const found = [...html.matchAll(/[";]zoom:([\d.]+)/g)].map((m) => m[1]);
  return found.length > 0 && found.every((z) => z === "1");
};
const roadmapChecks = [
  // verifies: REQ-VIEWER-984#CASE-1
  ["roadmap: scaling uses CSS zoom, not a transform",
    // text-transform:uppercase is all over the markup, so the assertion
    // has to name the scale itself
    roadZoomed.includes("zoom:0.4")
      && !roadZoomed.includes("transform:scale")],
  // verifies: REQ-VIEWER-984#CASE-2
  ["roadmap: the default scale is 100%",
    allZooms(roadDefault) && roadDefault.includes(">100%<")],
  // verifies: REQ-VIEWER-984#CASE-3
  ["roadmap: a storage that throws leaves the scale at 100%",
    allZooms(roadBlocked) && roadBlocked.includes(">100%<")],
];
for (const [label, ok] of roadmapChecks) test(label, ok);

// ---- roadmap horizons (REQ-VIEWER-999) -----------------------------------
// `initialRoadmap` is the seam `initialZoom` already opens: a fixture
// without mutating the loaded export.
const HZ = [
  { name: "the open one", horizon: "now", req: json.nodes[0].id,
    unpark: null, done: false },
  { name: "the done one", horizon: "now", req: null, unpark: null,
    done: true },
  { name: "the queued one", horizon: "next", req: "NOPE-X-999",
    unpark: null, done: false },
  { name: "the parked one", horizon: "later", req: null,
    unpark: "a named consumer asks",
    done: false },
];
const hzNone = renderToString(
  <RoadmapView openSpec={noop} initialRoadmap={[]} />);
const barNoteChecks = [
  // verifies: REQ-VIEWER-999#CASE-4
  ["roadmap: the Horizons mode is gone",
    // Items are still carried — the panel reads them — but no mode renders
    // columns.
    (() => {
      const withItems = renderToString(
        <RoadmapView openSpec={noop} initialRoadmap={HZ} />);
      return !withItems.includes(">Horizons<")
        && !withItems.includes(">Versions<")
        && !(withItems.includes(">Now<") && withItems.includes(">Later<"));
    })()],
  // verifies: REQ-VIEWER-999#CASE-4
  ["roadmap: a stored Horizons choice lands on Plan, not on nothing",
    !hzNone.includes(">Horizons<")],
  // verifies: REQ-VIEWER-999#CASE-3
  ["roadmap: an HTML-comment note renders as its text",
    noteText("<!-- the reason -->") === "the reason"],
  // verifies: REQ-VIEWER-999#CASE-3
  ["roadmap: a multi-line note keeps its breaks and loses its indent",
    noteText(["<!--", "  first", "  second", "-->"].join("\n"))
      === ["first", "second"].join("\n")],
  // verifies: REQ-VIEWER-999#CASE-1
  ["roadmap: a bar finds its item by req:",
    (() => {
      const it = matchItem({ reqId: json.nodes[0].id }, HZ);
      return !!it && it.name === "the open one";
    })()],
  // verifies: REQ-VIEWER-999#CASE-2
  ["roadmap: a bar with no req, or an unmatched one, has no item",
    // NOT `NOPE-X-999`: the registry does not have it but the fixture's
    // `next` item carries it, so the join finds that item and should. The
    // join is bar->item, and whether the id also resolves to a requirement
    // is the panel's separate question.
    matchItem({ reqId: null }, HZ) === null
    && matchItem({ reqId: "ABSENT-Z-000" }, HZ) === null],
  // verifies: REQ-VIEWER-999#CASE-5
  ["roadmap: two bars sharing a req open their own notes, not the first one's",
    (() => {
      const items = [
        { name: "first with the id", req: "AREA-A-001", context: "first" },
        { name: "Named bar", req: "AREA-A-001", context: "named" },
      ];
      const named = { title: "named bar", reqId: "AREA-A-001" };
      const other = { title: "Another bar", reqId: "AREA-A-001" };
      const bars = [named, other];
      return matchItem(named, items, bars)?.context === "named"
        && matchItem(other, items, bars) === null
        && matchItem(other, items, [other])?.context === "first";
    })()],
  // verifies: REQ-VIEWER-999#CASE-6
  ["roadmap: a bar's roadmap key opens its item whatever its title says",
    (() => {
      const items = [
        { name: "v1.2 bugs", context: "linked" },
        { name: "v1.2 bugs (70)", context: "titled" },
      ];
      const title = "v1.2 bugs (70)";
      return matchItem({ title, roadmap: "v1.2 bugs" }, items)?.context === "linked"
        && matchItem({ title }, items)?.context === "titled";
    })()],
  // verifies: REQ-VIEWER-999#CASE-6
  ["roadmap: a bar built from the plan keeps its roadmap key",
    (() => {
      const items = [
        { name: "v1.2 bugs", context: "linked" },
        { name: "v1.2 bugs (70)", context: "titled" },
      ];
      const [bar] = buildPlanBars({ bars: [{
        title: "v1.2 bugs (70)", roadmap: "v1.2 bugs", start: "2026-01-05",
      }] });
      return matchItem(bar, items)?.context === "linked";
    })()],
  // tested-by: REQ-ROADMAP-998
  // verifies: REQ-ROADMAP-998#CASE-7
  ["roadmap: the roadmap payload survives the mode's removal",
    (() => {
      const adopted = adoptMapExport({
        nodes: json.nodes.map(adaptNode), roadmap: HZ,
      });
      const kept = (adopted && adopted.roadmap) || ROADMAP;
      adoptMapExport({ nodes: json.nodes.map(adaptNode) });
      return Array.isArray(kept) && kept.length === HZ.length;
    })()],
];
for (const [label, ok] of barNoteChecks) test(label, ok);
{
  const known = json.nodes[0].id;
  const asked = [];
  const bar = (req) => ({ key: req, title: "a bar", start: "2026-01-01",
    end: "2026-01-02", reqId: req });
  const noteOf = (req) => {
    let tree = null;
    const Probe = () => {
      const el = PickedNote({ picked: bar(req), lay: { bars: [bar(req)] },
        roadmap: [], todos: [], openSpec: (id) => asked.push(id), onPick: noop });
      tree = el.type(el.props);
      return null;
    };
    renderToString(<Probe />);
    return tree;
  };
  const find = (el, ok) => {
    if (Array.isArray(el)) {
      for (const c of el) { const f = find(c, ok); if (f) return f; }
      return null;
    }
    if (!el || typeof el !== "object" || !el.props) return null;
    return ok(el) ? el : find(el.props.children, ok);
  };
  const isReq = (id) => (e) => [].concat(e.props.children).includes(id);
  const knownEl = find(noteOf(known), isReq(known));
  const unknownEl = find(noteOf("NOPE-X-999"), isReq("NOPE-X-999"));
  knownEl.props.onClick();
  // verifies: REQ-VIEWER-999#CASE-7
  test("roadmap: a bar's requirement opens when the registry has it, else is text",
    knownEl.type === "button" && asked.join() === known
      && unknownEl.type === "span");

  const opened = (picked, roadmap) => renderToString(<PickedNote
    picked={picked} lay={{ bars: [picked] }} roadmap={roadmap} todos={[]}
    openSpec={noop} onPick={noop} />).replace(/<!-- -->/g, "");
  const why = "<!-- two sentences of why -->";
  const noted = opened({ ...bar("AREA-A-001"), milestone: "v1.2" },
    [{ name: "an item", req: "AREA-A-001", horizon: "next", context: why }]);
  // verifies: REQ-VIEWER-999#CASE-1
  // verifies: REQ-VIEWER-999#CASE-3
  test("roadmap: a bar's panel shows its title, its horizon and the note's text",
    noted.includes("<strong style=\"font-size:14px\">a bar</strong>")
      && noted.includes("2026-01-01 → 2026-01-02 · v1.2 · next")
      && noted.includes(">two sentences of why</div>"));
  const lone = opened({ ...bar(null), milestone: "v1.2" },
    [{ name: "an item", req: "AREA-A-001", horizon: "next", context: why }]);
  // verifies: REQ-VIEWER-999#CASE-2
  test("roadmap: a bar no item claims opens with its dates and no note",
    lone.includes(">a bar</strong>") && !lone.includes("two sentences")
      && lone.includes("2026-01-01 → 2026-01-02 · v1.2<"));
}

// ---- a registry tally row requests its slice (REQ-VIEWER-1082) ------------
// tested-by: REQ-VIEWER-1082
// The outline APPLIES a scope (REQ-VIEWER-945); these check the half that
// asks for one: the rail row and the shell that routes it.
adoptMapExport({ nodes: json.nodes.map(adaptNode) });
const railScoped = renderToString(
  <Rail view="map" setView={noop} focus="draft" setFocus={noop}
        problems={[]} />);
const pressedRows = (html) => (html.match(/aria-pressed="true"/g) || [])
  .length;
const draftN = REQUIREMENTS.filter((r) => r.status === "draft").length;
const routed = [];
openScope((k) => routed.push(["focus", k]),
          (v) => routed.push(["view", v]))("orphan");
const tallyChecks = [
  // verifies: REQ-VIEWER-1082#CASE-1
  ["tally: the requested slice's row is the one drawn pressed",
    pressedRows(railScoped) === 1
      && /stat-row on[^>]*>(?:(?!<\/button>).)*draft/.test(railScoped)],
  // verifies: REQ-VIEWER-1082#CASE-2
  ["tally: each row shows the count of the slice it would scope to",
    railScoped.includes(">draft<!-- --><span class=\"n\">" + draftN + "<")
      || new RegExp("draft(?:<!-- -->)?<span class=\"n\">" + draftN + "<")
        .test(railScoped)],
  // verifies: REQ-VIEWER-1082#CASE-3
  ["tally: choosing a row scopes the outline and opens it",
    JSON.stringify(routed)
      === JSON.stringify([["focus", "orphan"], ["view", "explorer"]])],
];
for (const [label, ok] of tallyChecks) test(label, ok);

// ---- a rail reading opens Problems on its own tab (REQ-VIEWER-1090) ------
// tested-by: REQ-VIEWER-1090
const route = (tab) => {
  const seen = [];
  openTab((k) => seen.push(["tab", k]), (v) => seen.push(["view", v]))(tab);
  return JSON.stringify(seen);
};
const routeChecks = [
  // verifies: REQ-VIEWER-1090#CASE-1
  ["rail: the design ring opens the Design tab",
    route("DESIGN") === JSON.stringify([["tab", "DESIGN"], ["view", "problems"]])],
  // verifies: REQ-VIEWER-1090#CASE-2
  ["rail: the health ring opens the Health tab",
    route("HEALTH") === JSON.stringify([["tab", "HEALTH"], ["view", "problems"]])],
  // verifies: REQ-VIEWER-1090#CASE-3
  ["rail: the tab is chosen before the surface is shown",
    route("HEALTH").indexOf("tab") < route("HEALTH").indexOf("view")],
];
for (const [label, ok] of routeChecks) test(label, ok);

// ---- a rail reading's rows (REQ-VIEWER-1084) -----------------------------
// tested-by: REQ-VIEWER-1084
const HROWS = {
  score: 50, healthy: 1, total: 3, scored: 3,
  unhealthy: [
    { id: "AREA-H-001", status: "confirmed", why: ["not tested"] },
    { id: "AREA-H-002", status: "confirmed", why: ["drift"] },
  ],
  exempt_ids: [],
};
adoptMapExport({ health: HROWS, design: {
  score: 50, clean_files: 1, files: 2,
  candidates: { encapsulation: 1, standards: 1 },
  findings: [
    { pillar: "encapsulation", kind: "global-state", file: "a.py", line: 1,
      name: "f", detail: "`f` writes module state: X" },
    { pillar: "standards", kind: "line-too-long", file: "b.py", line: 3,
      name: "b.py", detail: "1 line(s) wider than 80 columns" },
  ],
  advice: {} } });
const healthTab = renderToString(
  <ProblemsView openSpec={noop} initialFilter="HEALTH" />);
const driftOnly = renderToString(
  <HealthPanel health={HROWS} openSpec={noop} initialAxis="drift" />);
const designOnly = renderToString(
  <DesignProblemsPanel byPillar={{
    encapsulation: [{ kind: "global-state", name: "f", file: "a.py",
                      line: 1, detail: "writes X" }],
    standards: [{ kind: "line-too-long", name: "b.py", file: "b.py",
                  line: 3, detail: "wide" }],
  }} advice={{}} initialPillar="standards" />);
const rowFilterChecks = [
  // verifies: REQ-VIEWER-1084#CASE-1
  ["filters: the Health tab lists the rows the engine emitted",
    healthTab.includes("AREA-H-001") && healthTab.includes("not tested")],
  // verifies: REQ-VIEWER-1084#CASE-2
  ["filters: an axis chip narrows the Health list",
    driftOnly.includes("AREA-H-002") && !driftOnly.includes("AREA-H-001")
      && /ex-chip on[^>]*>drift/.test(driftOnly)],
  // verifies: REQ-VIEWER-1084#CASE-3
  ["filters: a pillar chip narrows the Design tab",
    designOnly.includes("line-too-long")
      && !designOnly.includes("global-state")],
];
for (const [label, ok] of rowFilterChecks) test(label, ok);
adoptMapExport({ health: { ...HROWS, unhealthy: [
  { id: "AREA-H-003", status: "draft", why: ["not confirmed"] },
  { id: "AREA-H-001", status: "confirmed", why: ["not tested"] },
] }, design: null });
const reviewOnly = renderToString(
  <ProblemsView openSpec={noop} problems={[]} initialFilter="HEALTH" />);
// verifies: REQ-VIEWER-1084#CASE-4
test("filters: a row that only awaits confirmation stays in Review",
  reviewOnly.includes("AREA-H-001") && !reviewOnly.includes("AREA-H-003")
    && /Health<span[^>]*>1</.test(reviewOnly)
    && reviewOnly.includes("1 only await confirmation"));
const merged = renderToString(
  <ProblemsView openSpec={noop} initialFilter="HEALTH" problems={[
    { id: "ERR-1", title: "orphan", sev: "ERROR", signal: "unimplemented",
      msg: "No implementing member", fix: "tag it", loc: "" },
    { id: "WARN-1", title: "gap", sev: "WARN", signal: "untested",
      msg: "Confirmed, but no tested-by", fix: "test it", loc: "" },
  ]} />);
// verifies: REQ-VIEWER-1084#CASE-5
test("filters: errors and warnings are listed on Health",
  merged.includes("ERR-1") && merged.includes("WARN-1")
    && !merged.includes("Errors<span") && !merged.includes("Warnings<span")
    && /Health<span[^>]*>3</.test(merged));
adoptMapExport({ nodes: json.nodes.map(adaptNode),
                 health: json.health || null, design: json.design || null });

// ---- no map: say so, never invent requirements (ADR-0065) -----------------
const noMapEn = renderToString(<I18nProvider initialLocale="en"><NoMap /></I18nProvider>);
const noMapRo = renderToString(<I18nProvider initialLocale="ro"><NoMap /></I18nProvider>);
test("no map: the screen names the command that writes one",
  noMapEn.includes("No requirement map to show")
    && noMapEn.includes("python scripts/reqmap.py sync"));
test("no map: the screen is translated, the command is not",
  noMapRo.includes("Nu există o hartă") && noMapRo.includes("python scripts/reqmap.py sync"));
