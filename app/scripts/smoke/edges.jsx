// implements: ARCH-VIEWER-007
// tested-by: REQ-VIEWER-943
// tested-by: REQ-VIEWER-944
// tested-by: REQ-VIEWER-964
// tested-by: REQ-VIEWER-999
// tested-by: REQ-VIEWER-1084
// tested-by: REQ-HISTORY-1081
/* Render smoke test, part: ids the page is asked for, the Health chips,
 * the Shipped band's labels and the commands' summaries. Each check adopts its own fixture and the
 * real export is put back at the end. */
import { renderToString } from "react-dom/server";

import App from "../../src/App.jsx";
import { adoptMapExport } from "../../src/lib/data.js";
import { adaptNode } from "../../src/lib/loadData.js";
import { I18nProvider, commandSummary } from "../../src/lib/i18n.jsx";
import { mdInline } from "../../src/lib/ui.jsx";
import { layoutPlan } from "../../src/views/roadmap/ganttLayout.js";
import {
  PlanGantt, ReleaseNote, VersionNote,
} from "../../src/views/roadmap/PlanGantt.jsx";
import { ExplorerView } from "../../src/views/ExplorerView.jsx";
import { RoadmapView } from "../../src/views/RoadmapView.jsx";
import { HealthPanel } from "../../src/views/problems/ProblemsPanels.jsx";
import { TranslatedProse } from "../../src/views/spec/SpecParts.jsx";
import { json, noop, test } from "./harness.jsx";

const node = (id, extra = {}) => adaptNode({ id, title: id, area: "N",
  layer: "feature", status: "confirmed", intent: "", contract: ["c"], acc: [],
  members: [], deps: [], used_by: [], ...extra });

// ---- the id in the page's address ------------------------------------------
adoptMapExport({ health: null, nodes: [node("A-FIRST-001"), node("SR-1.2")] });
const opened = (hash) => {
  const was = globalThis.window;
  globalThis.window = { location: { hash } };
  try { return renderToString(<App />); }
  catch (e) { return `threw ${e.message}`; }
  finally { globalThis.window = was; }
};
const shows = (html, id) =>
  html.includes(`<div class="spec-meta"><span class="mk-val">${id}</span>`);
// verifies: REQ-VIEWER-944#CASE-5
test("address: an id with a dot opens its own requirement, not the first",
  shows(opened("#/req/SR-1.2"), "SR-1.2")
    && shows(opened("#/req/A-FIRST-001"), "A-FIRST-001"));
// verifies: REQ-VIEWER-944#CASE-5
test("address: a word every JavaScript object knows is not in the map either",
  opened("#/req/constructor").includes("not in this map"));
// verifies: REQ-VIEWER-944#CASE-2
test("links: such a word in a cross-reference is marked, not linked",
  mdInline("[[constructor]]").includes("wikilink off"));

// ---- a cross-reference in a translated paragraph ---------------------------
{
  const asked = [];
  const el = TranslatedProse({ text: "See [[SR-1.2]].\n\n- and [[SR-1.2]]",
    onNav: (id) => asked.push(id) });
  const blocks = el.props.children;
  blocks.forEach((b) => b.props.onClick && b.props.onClick({
    target: { dataset: { req: "SR-1.2" } }, stopPropagation: noop,
    preventDefault: noop }));
  // verifies: REQ-VIEWER-944#CASE-1
  test("links: a cross-reference in a translated paragraph opens too",
    blocks.length === 2 && asked.join() === "SR-1.2,SR-1.2");
}

// ---- a version's planned bars ----------------------------------------------
const planned = renderToString(<VersionNote version={{ ms: "v1", due: "2026-01-09" }}
  bars={["SR-1.2", "GONE-X-9"].map((reqId) => ({ key: reqId, title: "bar",
    milestone: "v1", start: "2026-01-05", end: "2026-01-06", reqId }))}
  openSpec={noop} onClose={noop} onPickBar={noop} />);
// verifies: REQ-VIEWER-999#CASE-7
test("roadmap: a version's bar offers no button for an id the map lacks",
  /<button[^>]*>SR-1\.2<\/button>/.test(planned)
    && planned.includes("GONE-X-9")
    && !/<button[^>]*>GONE-X-9<\/button>/.test(planned));

// ---- an axis chip and the exempt rows --------------------------------------
const waived = { unhealthy: [{ id: "A-1", status: "confirmed", why: ["drift"] }],
  exempt_ids: [{ id: "WAIVED-1", keys: ["test_exempt"] }] };
const panel = (axis) => renderToString(
  <HealthPanel health={waived} openSpec={noop} initialAxis={axis} />);
// verifies: REQ-VIEWER-1084#CASE-2
test("filters: an axis chip leaves out the exempt rows, and All brings them back",
  panel("drift").includes("A-1") && !panel("drift").includes("WAIVED-1")
    && panel(null).includes("WAIVED-1"));
{
  const html = renderToString(<HealthPanel health={waived} openSpec={noop}
    gateRows={[{ id: "ERR-1", sev: "ERROR", signal: "unimplemented", msg: "m",
      fix: "f" }]} />);
  // verifies: REQ-VIEWER-1084#CASE-5
  test("filters: the All chip counts every row the Health tab lists",
    (html.match(/class="prob-row"/g) || []).length === 3
      && />All<span[^>]*>3</.test(html) && />drift<span[^>]*>1</.test(html));
}

// ---- the label of a same-day block -----------------------------------------
const plan = { lanes: ["Feature"] };
const shipped = (version, date, first = date) => ({ version, date,
  headline: "h", first_commit: first, last_commit: date });
const months = (entries) => [{ month: "2026-10", count: entries.length,
  first: "2026-09-01", last: "2026-10-30",
  versions: entries.map((e) => e.version), landmark: entries[0].version,
  headline: "h", entries }];
// v3.2 runs over two weeks, so its second week is `v3.2.2-v3.2.3`; v3.3.0
// starts on the same Monday
const twoWeeks = months([
  shipped("v3.2.0", "2026-09-30"), shipped("v3.2.1", "2026-10-01"),
  shipped("v3.2.2", "2026-10-05", "2026-09-20"), shipped("v3.2.3", "2026-10-06"),
  shipped("v3.3.0", "2026-10-05"),
]);
const range = layoutPlan(plan, twoWeeks, "en").pastBars
  .find((b) => b.start === "2026-10-05");
// verifies: REQ-HISTORY-1081#CASE-6
test("history: a same-day block names its lowest and highest version only",
  range.version === "v3.2.2-v3.3.0");
// verifies: REQ-HISTORY-1081#CASE-4
test("history: a same-day block's note gives commit dates, not changelog ones",
  renderToString(<ReleaseNote release={range} t={(s) => s} onClose={noop} />)
    .includes("first commit 2026-09-20 · last commit 2026-10-06"));
const bare = (entries) => renderToString(<PlanGantt planning={plan}
  history={months(entries)} locale="en" t={(s) => s} zoom={100} />);
// verifies: REQ-HISTORY-1081#CASE-6
test("history: a range of versions written without a v shows no count",
  !/\d releases</.test(bare([shipped("1.4.0", "2026-10-05"),
    shipped("1.5.0", "2026-10-05")]))
    && bare([shipped("1.4.0", "2026-10-05"), shipped("1.4.1", "2026-10-06")])
      .includes("2 releases<"));
// verifies: REQ-HISTORY-1081#CASE-6
test("history: a pre-release is lower than the release it leads to",
  layoutPlan(plan, months(["v2.0.0", "v2.0.0-rc.10", "v2.0.0-rc.2",
    "v2.0.0-beta.1"].map((v) => shipped(v, "2026-10-05"))), "en")
    .pastBars[0].members.map((m) => m.version).join()
      === "v2.0.0-beta.1,v2.0.0-rc.2,v2.0.0-rc.10,v2.0.0");

// ---- the command reference in the bundled languages ------------------------
// verifies: REQ-VIEWER-964#CASE-2
test("commands: Romanian and German say what every command of this map does",
  json.commands.length > 0 && json.commands.every((c) => ["ro", "de"]
    .every((loc) => commandSummary(c, loc) !== c.summary)));
// verifies: REQ-VIEWER-964#CASE-2
test("commands: no language says clarify always ends with 0 or only reads",
  json.commands.filter((c) => c.name === "clarify").every((c) =>
    ["ro", "de"].every((loc) => commandSummary(c, loc).includes("--apply"))));

// ---- the coverage strip, the outline's chips and the zoom hint -------------
{
  const impl = { role: "implements", loc: "a.py:1" };
  adoptMapExport({ nodes: [node("S-1", { layer: "need" }),
    node("S-2", { satisfies: ["S-1"], members: [impl], clauses: 3, covered: 2 }),
    node("S-3", { satisfies: ["S-1"], members: [impl] }),
    node("S-4", { level: "code", satisfies: ["S-3"], members: [impl,
      { role: "tested-by", loc: "t.py:1" }] })] });
  const page = (loc, id) => renderToString(<I18nProvider initialLocale={loc}>
    <ExplorerView selId={id} setSelId={noop} clearFocus={noop} />
    <RoadmapView openSpec={noop} /></I18nProvider>).replace(/<!-- -->/g, "");
  const all = (loc) => ["S-1", "S-2", "S-3", "S-4"].map((id) => page(loc, id))
    .join("");
  const english = ["criteria verified", "no acceptance test linked",
    "acceptance test linked · no", "no code of its own", ">1 clause<",
    "ctrl + scroll"];
  // verifies: REQ-VIEWER-943#CASE-2
  test("i18n: the coverage strip, the outline's chips and the zoom hint follow it",
    english.every((s) => all("en").includes(s))
      && ["ro", "de"].every((loc) => english.every((s) => !all(loc).includes(s)))
      && page("ro", "S-2").includes("2 / 3 criterii verificate"));
}

adoptMapExport({ ...json, nodes: json.nodes.map(adaptNode) });
