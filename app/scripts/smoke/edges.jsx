// implements: ARCH-VIEWER-007
// tested-by: REQ-VIEWER-944
// tested-by: REQ-VIEWER-999
// tested-by: REQ-VIEWER-1084
// tested-by: REQ-HISTORY-1081
/* Render smoke test, part: ids the page is asked for, the Health chips and
 * the labels of the Shipped band. Each check adopts its own fixture and the
 * real export is put back at the end. */
import { renderToString } from "react-dom/server";

import App from "../../src/App.jsx";
import { adoptMapExport } from "../../src/lib/data.js";
import { adaptNode } from "../../src/lib/loadData.js";
import { mdInline } from "../../src/lib/ui.jsx";
import { layoutPlan } from "../../src/views/roadmap/ganttLayout.js";
import {
  PlanGantt, ReleaseNote, VersionNote,
} from "../../src/views/roadmap/PlanGantt.jsx";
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

adoptMapExport({ ...json, nodes: json.nodes.map(adaptNode) });
