// implements: ARCH-VIEWER-007
// tested-by: REQ-CHECK-1133
// tested-by: REQ-VIEWER-1153
// tested-by: REQ-VIEWER-1139
// tested-by: REQ-VIEWER-1152
// tested-by: REQ-VIEWER-945
// tested-by: REQ-VIEWER-944
// tested-by: REQ-VIEWER-943
// tested-by: REQ-VIEWER-1151
// tested-by: REQ-BUGS-1126
// tested-by: REQ-BUGS-1129
// tested-by: REQ-BUGS-1156
// tested-by: REQ-SEARCH-965
/* Render smoke test, part: regressions in the Report, the Problems banner, the
 * exports, the explorer and the chart. Each check adopts its own fixture and
 * the real export is put back at the end. */
import { act } from "react";
import { createRoot } from "react-dom/client";
import { renderToString } from "react-dom/server";

import App from "../../src/App.jsx";
import { adoptMapExport } from "../../src/lib/data.js";
import { adaptNode } from "../../src/lib/loadData.js";
import { computeReport } from "../../src/lib/report.js";
import { plain, bugRows } from "../../src/lib/exportRows.js";
import { fixedSince } from "../../src/lib/bugStats.js";
import { moduleKey } from "../../src/lib/bugFile.js";
import { mdInline } from "../../src/lib/ui.jsx";
import { searchRequirements } from "../../src/lib/search.js";
import { RO } from "../../src/lib/i18n.ro.js";
import { DE } from "../../src/lib/i18n.de.js";
import { ProblemsView } from "../../src/views/ProblemsView.jsx";
import { ExplorerView, useExplorerFilters } from "../../src/views/ExplorerView.jsx";
import {
  computeQuestions, questionTabs, countKept,
} from "../../src/views/QuestionsView.jsx";
import { BugChart } from "../../src/views/problems/BugChart.jsx";
import { json, noop, specOf, test } from "./harness.jsx";

const node = (id, extra = {}) => adaptNode({ id, title: id, area: "F",
  layer: "feature", status: "confirmed", intent: "", contract: ["c"], acc: [],
  members: [], deps: [], used_by: [], ...extra });
const text = (html) => html.replace(/<!-- -->/g, "");

// ---- the Report reads the engine's own dangling lines ----------------------
const DANGLING = "dangling tag: code references NOPE-1 but no requirement exists";
adoptMapExport({ nodes: [node("R-1")], health: { score: 100, healthy: 1,
  total: 1, unhealthy: [], gate_errors: 1, gate_error_lines: [DANGLING] } });
const rep = computeReport();
// verifies: REQ-VIEWER-1153#CASE-3
test("fixes: the report counts the engine's dangling-tag line",
  rep.dangling.join() === DANGLING
    && rep.recommendations.some((r) => /name no requirement/.test(r.text)));

// ---- the banner gives the gate's verdict -----------------------------------
const banner = (health, problems) => {
  adoptMapExport({ nodes: [node("R-1")], health });
  return text(renderToString(
    <ProblemsView openSpec={noop} problems={problems} />));
};
const HEALTH = { score: 100, healthy: 1, total: 1, unhealthy: [] };
const failing = banner({ ...HEALTH, gate_errors: 1,
  gate_error_lines: ["R-1: depends_on missing NOPE-1"] }, []);
const waived = banner({ ...HEALTH, gate_errors: 0, gate_error_lines: [] },
  [{ id: "R-1", sev: "ERROR", signal: "unimplemented", msg: "m", fix: "f" }]);
// verifies: REQ-CHECK-1133#CASE-7
test("fixes: the banner takes its verdict from the map's gate errors",
  failing.includes("gate blocks the build — 1 error")
    && waived.includes("gate passes"));

// ---- spreadsheet text keeps identifiers ------------------------------------
// verifies: REQ-VIEWER-1152#CASE-6
test("fixes: an exported cell keeps underscores and stars inside identifiers",
  plain("`_config.json` sets MAX_RETRIES, __init__.py, `a*b*c` and 2**8")
    === "_config.json sets MAX_RETRIES, __init__.py, a*b*c and 2**8"
  && plain("**bold**, *soft*, _also_ and `code` in .worktrees/**")
    === "bold, soft, also and code in .worktrees/**");
// verifies: REQ-VIEWER-1152#CASE-7
test("fixes: a bug row names its requirements, else its source",
  bugRows([{ prio: "P1", title: "t", reqs: ["R-1", "R-2"], source: "audit" }])[0][1]
    === "R-1, R-2"
  && bugRows([{ prio: "P1", title: "t", reqs: [], source: "audit" }])[0][1]
    === "audit");

// ---- the register ----------------------------------------------------------
// verifies: REQ-BUGS-1156#CASE-4
test("fixes: a dismissal or a duplicate is not listed as fixed",
  fixedSince([{ id: "a", fixed: "2026-10-01", version: "not a bug" },
    { id: "b", fixed: "2026-10-01", version: "duplicate" },
    { id: "c", fixed: "2026-10-01", version: "v1" }], "2026-10-02")
    .map((b) => b.id).join() === "c");
// verifies: REQ-BUGS-1126#CASE-5
test("fixes: a module's name is folded as the engine folds it",
  moduleKey("Straße") === moduleKey("STRASSE")
    && moduleKey("STRAẞE") === "strasse");

// ---- ids in the search box -------------------------------------------------
// verifies: REQ-SEARCH-965#CASE-7
test("fixes: id matches are the first three in id order, not map order",
  searchRequirements(["X-ABC-4", "X-ABC-2", "X-ABC-3", "X-ABC-1"]
    .map((id) => ({ id, title: "t", contract: [] })), "x-abc")
    .filter((h) => h.kind === "id")
    .map((h) => h.req.id).join() === "X-ABC-1,X-ABC-2,X-ABC-3");
// verifies: REQ-SEARCH-965#CASE-2
test("fixes: an id past the cap does not come back as a text match",
  searchRequirements(["X-ABC-1", "X-ABC-2", "X-ABC-3", "X-ABC-4"]
    .map((id) => ({ id, title: "t", contract: [] })), "x-abc").length === 3);
// verifies: REQ-SEARCH-965#CASE-3
test("fixes: a phrase wrapped over two lines is a text match, in id order",
  searchRequirements(["R-2", "R-1"].map((id) => ({ id, title: "t",
    gwt: "CASE-1\n  Given  a user who has\n         logged in" })),
  "who has logged in").map((h) => h.kind + h.req.id).join() === "textR-1,textR-2");

// ---- an id the map does not hold -------------------------------------------
adoptMapExport({ health: null, nodes: [node("A-FIRST-001"),
  node("ARCH-CHECK-006", { deps: ["GONE-DEP-1"], satisfies: ["GONE-UP-2"] })] });
const unknown = text(renderToString(
  <ExplorerView selId="NOPE-404" setSelId={noop} clearFocus={noop} />));
const app = renderToString(<App />);
// verifies: REQ-VIEWER-944#CASE-5
test("fixes: an unknown id says so and no other requirement is shown",
  unknown.includes("NOPE-404") && unknown.includes("not in this map")
    && !unknown.includes("spec-meta")
    && /class="spec-meta"><span class="mk-val">A-FIRST-001</.test(app));
const broken = renderToString(
  <ExplorerView selId="ARCH-CHECK-006" setSelId={noop} clearFocus={noop} />);
const button = (html, id) => new RegExp(`<button[^>]*>${id}</button>`).test(html);
// verifies: REQ-VIEWER-944#CASE-6
test("fixes: a missing id is drawn as text, not as a button",
  broken.includes("GONE-DEP-1") && broken.includes("GONE-UP-2")
    && !button(broken, "GONE-DEP-1") && !button(broken, "GONE-UP-2")
    && !button(renderToString(specOf("ARCH-CHECK-006")), "GONE-DEP-1"));

// ---- a filter chip clicked after a tally row -------------------------------
{
  // The hook's effect only runs in a client render: a container with just
  // enough of a DOM for a component that draws nothing.
  const realWindow = globalThis.window;
  globalThis.window = { HTMLIFrameElement: class {} };
  globalThis.IS_REACT_ACT_ENVIRONMENT = true;
  const doc = { nodeType: 9, addEventListener() {} };
  const root = createRoot({ nodeType: 1, nodeName: "DIV",
    tagName: "DIV", ownerDocument: doc,
    addEventListener() {} });
  const seen = {};
  function Probe({ focus }) {
    seen.f = useExplorerFilters(focus, () => root.render(<Probe focus={null} />));
    return null;
  }
  act(() => root.render(<Probe focus="confirmed" />));
  act(() => { seen.f.clearFocus(); seen.f.flipStatus("draft"); });
  const kept = Object.keys(seen.f.status).sort().join();
  act(() => root.render(<Probe focus="draft" />));
  act(() => root.render(<Probe focus={null} />));
  const cleared = Object.keys(seen.f.status).length;
  act(() => root.unmount());
  globalThis.window = realWindow;
  globalThis.IS_REACT_ACT_ENVIRONMENT = false;
  // verifies: REQ-VIEWER-945#CASE-5
  test("fixes: the chip clicked after a tally row stays on",
    kept === "confirmed,draft" && cleared === 0);
}

// ---- markup inside a code span ---------------------------------------------
// verifies: REQ-VIEWER-944#CASE-7
test("fixes: a code span keeps its stars and bold still wraps one",
  mdInline("`.worktrees/**` and `.claude/**` **see `<x>`** `[[A-1]]`")
    === "<code>.worktrees/**</code> and <code>.claude/**</code> "
      + "<strong>see <code>&lt;x&gt;</code></strong> <code>[[A-1]]</code>");

// ---- the printed question count --------------------------------------------
adoptMapExport({ nodes: [node("Q-1", { clarify: ["vague-term", "vague-term",
  "no-cases"].map((rule) => ({ rule, basis: "wording", severity: "advisory",
  where: "clause 1", question: "q", suggest: "s" })) })] });
const qs = computeQuestions();
const low = questionTabs(qs).find((t) => t.key === "low");
// verifies: REQ-VIEWER-1151#CASE-6
test("fixes: a printed rule filter counts the questions it prints",
  countKept(qs, low, (q) => low.keep(q) && q.rule === "vague-term") === 2
    && countKept(qs, low, low.keep) === low.n);

// ---- a chart with nothing ever open ----------------------------------------
const chart = text(renderToString(<BugChart dateOf={String} weeks={[{
  week: "2026-01-05", found: 0, fixed: 1, open: 0, foundSoFar: 0,
  fixedSoFar: 1 }]} />));
// verifies: REQ-BUGS-1129#CASE-4
test("fixes: with nothing ever open the chart names no peak",
  chart.includes("1 fixed, 0 still open.") && !chart.includes("peaked"));

// verifies: REQ-VIEWER-943#CASE-7
test("fixes: Romanian and German translate the same strings",
  Object.keys(RO).length > 10
    && Object.keys(RO).sort().join("\n") === Object.keys(DE).sort().join("\n"));

adoptMapExport({ nodes: json.nodes.map(adaptNode), health: null });
