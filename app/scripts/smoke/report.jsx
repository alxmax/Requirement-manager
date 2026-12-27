// implements: ARCH-VIEWER-007
// tested-by: REQ-VIEWER-1139
// tested-by: REQ-VIEWER-1145
// tested-by: REQ-VIEWER-1153
// tested-by: REQ-TESTGAPS-1146
// tested-by: REQ-VIEWER-1155
/* The Report page: one place for the counts of bugs, questions and missing
 * tags, the ten most important questions and what to do next. Each check
 * adopts its own fixture and the real export is put back at the end. */
import { renderToString } from "react-dom/server";
import { adoptMapExport } from "../../src/lib/data.js";
import { adaptNode } from "../../src/lib/loadData.js";
import { computeReport } from "../../src/lib/report.js";
import { ReportView, ReportBody, problemRows } from "../../src/views/ReportView.jsx";
import { reportMarkdown } from "../../src/lib/reportMarkdown.js";
import { verifyRows } from "../../src/views/QuestionsView.jsx";
import { Ids } from "../../src/views/report/ReportSections.jsx";
import { Rail } from "../../src/components/Rail.jsx";
import { I18nProvider } from "../../src/lib/i18n.jsx";
import {
  ReportCharts, bugWeeksOf, toggled,
} from "../../src/views/report/ReportCharts.jsx";
import { BugChart } from "../../src/views/problems/BugChart.jsx";
import { QuestionChart } from "../../src/views/report/QuestionChart.jsx";
import { test, json, noop } from "./harness.jsx";

const node = (id, extra = {}) => adaptNode({ id, title: id, area: "R",
  layer: "feature", status: "confirmed", intent: "", contract: ["c"], acc: [],
  members: [], deps: [], used_by: [], ...extra });
const IMPL = { role: "implements", loc: "a.py:1" };
const TEST = { role: "tested-by", loc: "test_a.py:1" };
const CQ = (rule, basis) => ({ rule, basis, severity: "advisory",
  where: "clause 1", question: `the ${rule} question`, suggest: "s" });

// verifies: REQ-VIEWER-1139#CASE-1
const rail = renderToString(<Rail view="report" setView={noop} focus={null}
  setFocus={noop} problems={[]} openProblems={noop} />);
const at = (label) => rail.indexOf(`</svg>${label}<`);
test("report: the page sits last in the rail, after Questions",
  at("Report") > at("Questions") && at("Questions") > 0);

// verifies: REQ-VIEWER-1139#CASE-2
adoptMapExport({ nodes: [
  node("R-CONF-001"),
  node("R-DRAFT-002", { status: "draft" }),
  node("R-NOTEST-003", { members: [IMPL] }),
  node("R-AGG-004", { layer: "aggregate" }),
  node("R-CASES-005", { members: [IMPL, TEST], clauses: 3, covered: 1 }),
] });
const tr = computeReport().trace;
test("report: missing tags are counted over the requirements that need them",
  tr.noImplConfirmed.map((r) => r.id).join() === "R-CONF-001"
    && tr.noImplDraft.map((r) => r.id).join() === "R-DRAFT-002"
    && tr.noTest.map((r) => r.id).join() === "R-NOTEST-003"
    && tr.unprovenCases === 2
    && ![...tr.noImplConfirmed, ...tr.noImplDraft, ...tr.noTest]
      .some((r) => r.id === "R-AGG-004"));

// verifies: REQ-VIEWER-1139#CASE-2
adoptMapExport({ nodes: [
  node("R-NEED-001", { layer: "need" }),
  node("R-OLD-002", { status: "deprecated" }),
  node("R-EXEMPT-003", { members: [IMPL], test_exempt: "by hand", clauses: 2,
    covered: 0 }),
] });
const exempt = computeReport();
test("report: a need, a deprecated and a test-exempt requirement miss no tag",
  exempt.trace.noImplConfirmed.length === 0 && exempt.trace.noImplDraft.length === 0
    && exempt.trace.noTest.length === 0 && exempt.trace.unprovenCases === 0
    && exempt.total === 2);

// verifies: REQ-VIEWER-1139#CASE-3
adoptMapExport({
  nodes: [node("R-Q-001", { members: [IMPL, TEST], clarify: [
    CQ("no-cases", "structure"), CQ("clause-without-case", "count"),
    CQ("vague-term", "wording")] })],
  bugs: [{ id: "b1", ref: "B-1", prio: "P1", module: "m", title: "one" },
    { id: "b2", ref: "B-2", prio: "P2", module: "m", title: "two" }],
  bugs_fixed: [{ id: "b3", ref: "B-3", title: "three", version: "v1" },
    { id: "b4", ref: "B-4", title: "four", version: "not a bug" }],
});
const c3 = computeReport();
const page = renderToString(<ReportView openSpec={noop} />);
test("report: bugs and questions are counted as their pages count them",
  c3.bugs.open.length === 2 && c3.bugs.byPrio.P1 === 1
    && c3.bugs.byPrio.P2 === 1 && c3.bugs.fixed === 1
    && c3.questions.high === 1 && c3.questions.medium === 1
    && c3.questions.low === 1
    && page.includes("P1 1 · P2 1"));
// verifies: REQ-VIEWER-1145#CASE-5
test("report: the seven sections come in order, each in the contents",
  ["Summary", "How it was checked", "Results in numbers", "Problem types",
    "Top 10 questions", "Recommendations", "Deliverables"]
    .map((h) => page.indexOf(`>${h}<`))
    .every((i, k, a) => i > 0 && (k === 0 || i > a[k - 1]))
    && (page.match(/class="rep-toc-i/g) || []).length === 7);
// verifies: REQ-VIEWER-1145#CASE-6
test("report: each question priority opens its requirements",
  ["high", "medium", "low"].every((p) => c3.questionIds[p].length === 1)
    && c3.deliverables.some((d) => d.path === "bugs/"));

// verifies: REQ-VIEWER-1139#CASE-4
test("report: what the map does not carry is not shown as zero",
  c3.dangling === null && c3.drift === null
    && page.includes("not measured"));
// verifies: REQ-VIEWER-1145#CASE-7
test("report: a build stamp the map lacks is left out, not 'not measured'",
  c3.method.at === null && !page.includes("Map written")
    && !page.includes(">Date:<")
    && !/Map written|not measured/.test(reportMarkdown(c3, null, problemRows(c3))
      .split("## Results")[0]));

// verifies: REQ-VIEWER-1139#CASE-5
adoptMapExport({ nodes: [
  node("R-0-DRAFT-HIGH", { status: "draft", verify: ["Why?"] }),
  node("R-A-LEAF-HIGH", { verify: ["When?"] }),   // first by id, second by use
  node("R-HUB-HIGH", { verify: ["Who?"], used_by: ["R-L-1", "R-L-2"] }),
  ...Array.from({ length: 9 }, (_, i) => node(`R-L-${i + 1}`, {
    clarify: [CQ("vague-term", "wording")] })),
] });
const top = computeReport().top;
test("report: the top questions come in priority order and stop at ten",
  top.length === 10
    && top.slice(0, 3).map((q) => q.id).join()
      === "R-HUB-HIGH,R-A-LEAF-HIGH,R-0-DRAFT-HIGH"
    && top.slice(3).every((q) => q.prio === "low"));

// verifies: REQ-VIEWER-1139#CASE-5
adoptMapExport({ nodes: [node("R-A", { verify: ["**Why** is `a*b*` 5 s?"] }),
  node("R-B", { verify: ["*Which limit?* The lower_one.\n  a) 5 s"] })] });
test("report: a top question reads as text, with no stray emphasis mark",
  computeReport().top.map((q) => q.text).join("|")
    === "Why is `a*b*` 5 s?|Which limit? The lower_one.");

// verifies: REQ-VIEWER-1139#CASE-6
adoptMapExport({ nodes: [
  node("R-NOCODE-001"), node("R-NOTEST-002", { members: [IMPL] })] });
const rec = computeReport().recommendations;
adoptMapExport({ nodes: [node("R-OK-001", { members: [IMPL, TEST] })] });
const none = renderToString(<ReportView openSpec={noop} />);
test("report: a recommendation per problem, most severe first",
  rec.length === 2 && rec[0].n === 1 && /no code/.test(rec[0].text)
    && /no test/.test(rec[1].text)
    && none.includes("Nothing is open: no recommendation."));

// verifies: REQ-VIEWER-1145#CASE-1
adoptMapExport({ nodes: [node("R-AUD-001", { members: [IMPL, TEST],
  verify: ["Observed (audit, bug): the code clamps at 10, the clause says 12.",
    "Which unit does the limit use?"] })] });
const vf = computeReport().findings;
const personQs = verifyRows("person");
test("report: an audit finding is not a question",
  vf.length === 1 && vf[0].kind === "bug" && vf[0].ids.join() === "R-AUD-001"
    && personQs.length === 1 && personQs[0].questions.length === 1
    && verifyRows("code").length === 0
    && /unit/.test(personQs[0].questions[0]));

// verifies: REQ-VIEWER-1145#CASE-1
adoptMapExport({ nodes: [node("R-AUD-002", { members: [IMPL, TEST], verify: [
  "Observed (audit, missing code): a", "Observed (audit, constructor): b"] })] });
test("report: any word is a kind, and missing code has its recommendation",
  computeReport().findings.map((f) => f.kind).join() === "constructor,missing code"
    && computeReport().recommendations.some((r) => r.n === 1
      && /does not do what a clause says/.test(r.text)));

// verifies: REQ-VIEWER-1145#CASE-2
const TRACE = { coverage: { code_files: 4, tagged_files: 2,
  production_files: 3, drift_files: 1 },
  suggestions: { "R-1": { tier: "A", tests: ["brake_test.c"] },
    "R-3": { tier: "C", tests: [] } },
  hygiene: { duplicates: [], title_only_confirmed: [], structural: 0 } };
adoptMapExport({ nodes: [node("R-1", { members: [IMPL] }),
  node("R-3", { members: [IMPL] })], trace: TRACE });
const page2 = renderToString(<ReportView openSpec={noop} />);
test("report: the trace reach is shown",
  page2.includes("50%")
    && page2.includes("2/4"));

// verifies: REQ-VIEWER-1145#CASE-3
const c3b = computeReport();
const tierRows = problemRows(c3b).filter(([l]) => /tier/.test(l));
test("report: suggestions are listed by tier with their test",
  c3b.tiers.A[0].id === "R-1" && c3b.tiers.A[0].tests[0] === "brake_test.c"
    && c3b.tiers.C[0].id === "R-3" && tierRows.length === 2
    && c3b.recommendations.some((r) => /already names them/.test(r.text) && r.n === 1)
    // the one tier A already counts is not asked for twice
    && c3b.recommendations.some((r) => /but no test/.test(r.text) && r.n === 1));

// verifies: REQ-VIEWER-1145#CASE-4
const md = reportMarkdown(c3b, "demo/repo", problemRows(c3b));
test("report: the Markdown export carries the same numbers",
  ["## Summary", "## How it was checked", "## Results in numbers",
    "## Problem types", "## Top 10 questions", "## Recommendations",
    "## Deliverables"]
    .every((h) => md.includes(h))
    && md.includes("| Open bugs | 0 |") && md.includes("brake_test.c")
    && md.includes("2/4 (50%)"));

// verifies: REQ-VIEWER-1145#CASE-3
adoptMapExport({ nodes: [node("R-1", { members: [IMPL, TEST] }),
  node("R-3", { members: [IMPL, TEST] })],
  trace: { ...TRACE, suggestions: {},
    hygiene: { duplicates: [["R-1", "R-3"]], title_only_confirmed: ["R-3"],
      structural: 0 },
    rules: [{ id: "no-print", why: "use the logger", count: 1,
      hits: [{ file: "a.py", line: 2 }] }] } });
const ch = computeReport();
const hyRows = problemRows(ch).map(([l]) => l);
test("report: duplicates, empty confirmed requirements and design hits are listed",
  hyRows.includes("Same text under two ids")
    && hyRows.includes("Confirmed with a title and no clause")
    && hyRows.includes("Design rule: no-print (use the logger)")
    && ["word for word", "a title and no clause", "design rules"]
      .every((w) => ch.recommendations.some((r) => r.text.includes(w))));

// verifies: REQ-TESTGAPS-1146#CASE-5
adoptMapExport({ nodes: [node("R-1", { members: [IMPL, TEST] })],
  trace: { ...TRACE, vacuous: [{ file: "test_a.py", line: 7, test: "test_same",
    kind: "compares a value with itself", cases: ["R-1#CASE-2"] }] } });
const cv = computeReport();
const page3 = renderToString(<ReportView openSpec={noop} />);
test("report: a test that cannot fail is counted, listed and has a fix",
  cv.vacuous.length === 1 && page3.includes("Tests that cannot fail")
    && problemRows(cv).some(([l, list]) => l === "Tests that cannot fail"
      && list[0].includes("test_a.py:7 test_same"))
    && cv.recommendations.some((r) => /cannot fail/.test(r.text))
    && c3b.vacuous === null);

// ---- what each Report section holds (REQ-VIEWER-1153) ----------------------
adoptMapExport({ engine_version: "2026-01-01", branch: "main",
  generated_at: "2026-11-26 10:00",
  health: { score: 80, healthy: 4, total: 5,
    gate_error_lines: [
      "dangling tag: code references NOPE-1 but no requirement exists"],
    unhealthy: [{ id: "R-NOCODE-001", why: ["drift"] },
      { id: "R-Q-002", why: ["open question"] }] },
  nodes: [node("R-NOCODE-001"), node("R-Q-002", { members: [IMPL, TEST],
    clarify: [CQ("no-cases", "structure")] })],
  bugs: [{ id: "b1", ref: "B-1", prio: "P1", module: "m", title: "one" }] });
const c6 = computeReport();
const opened6 = [];
const page6 = renderToString(<ReportView openSpec={(id) => opened6.push(id)} />);
const sec = (title) => page6.slice(page6.indexOf(`>${title}</h2>`),
  page6.indexOf("</section>", page6.indexOf(`>${title}</h2>`)));
// verifies: REQ-VIEWER-1153#CASE-1
test("report: the summary names the health, the confirmed share, the largest count",
  /class="rep-summary">Health 80\/100[^<]*2 live requirements are confirmed[^<]*largest open item: [^<]*\(1\)/
    .test(page6));
// verifies: REQ-VIEWER-1153#CASE-2
test("report: how it was checked names the stamp and each check once",
  ["2026-01-01", "main", "2026-11-26 10:00", "2 requirements and 2 tagged files read"]
    .every((s) => sec("How it was checked").includes(s))
    && ["Gate link sync", "Drift lock", "Test links", "questions read from each",
      "Bug files"].every((s) => sec("How it was checked").split(s).length === 2));
// verifies: REQ-VIEWER-1153#CASE-3
const types6 = problemRows(c6);
const row6 = (l) => types6.find(([label]) => label === l);
test("report: problem types carry the dangling tags, drift and each clarify rule",
  row6("Dangling tags (RM001)")[1].length === 1
    && row6("Drift")[1].join() === "R-NOCODE-001"
    && row6("no-cases")[3] === 1 && row6("no-cases")[1].join() === "R-Q-002");
// verifies: REQ-VIEWER-1153#CASE-4
test("report: deliverables are paths with what each holds",
  ["report.md", "_map.json", "bugs/"].every((p) =>
    new RegExp(`>${p.replace(".", "\.")}</td><td colSpan="2">[^<]+<`, "i")
      .test(sec("Deliverables"))));
// verifies: REQ-VIEWER-1153#CASE-5
const idsEl = Ids({ rows: ["R-NOCODE-001"], ctx: { t: (s) => s, full: true,
  openSpec: (id) => opened6.push(id) } });
idsEl.props.children[0].props.onClick();
test("report: a listed requirement opens its document",
  opened6.join() === "R-NOCODE-001");
// verifies: REQ-VIEWER-1153#CASE-6
const printed6 = renderToString(<ReportBody c={c6} full />);
test("report: the PDF prints every list out in full",
  page6.includes("Export PDF") && page6.includes("<details")
    && !printed6.includes("<details") && printed6.includes("R-NOCODE-001"));

test("report: on paper a list with no chip is named by its label",
  /<b>High<\/b><div class="rep-ids">/.test(printed6));

{
  // A register with P0 and P2 only, and questions on a confirmed and a draft.
  const dated = (id, prio, date, extra = {}) => ({ id, ref: id, prio, module: "m",
    title: id, date, ...extra });
  adoptMapExport({
    nodes: [
      node("R-C-001", { members: [IMPL, TEST], clarify: [
        CQ("no-cases", "structure"), CQ("vague-term", "wording")] }),
      node("R-D-002", { status: "draft", members: [IMPL, TEST], clarify: [
        CQ("no-cases", "structure")] }),
    ],
    bugs: [dated("b1", "P0", "2026-10-05"), dated("b2", "P2", "2026-10-06")],
    bugs_fixed: [dated("b3", "P2", "2026-10-05",
      { fixed: "2026-10-14", version: "1.0" })],
  });
  const c = computeReport();
  const charts = (locale) => renderToString(
    <I18nProvider initialLocale={locale}><ReportCharts c={c} /></I18nProvider>)
    .replace(/<!-- -->/g, "");
  const en = charts("en");
  const ro = charts("ro");
  const body = renderToString(<ReportBody c={c} />);
  // verifies: REQ-VIEWER-1155#CASE-1
  test("report: the numbers carry a bug chart and a questions chart",
    body.indexOf("rep-kv") < body.indexOf("rep-charts")
      && (en.match(/<polyline/g) || []).length === 2
      && en.includes("Open questions by priority"));
  // verifies: REQ-VIEWER-1155#CASE-2
  test("report: the bug filter offers only the priorities the register holds",
    />P0</.test(en) && />P2</.test(en) && !/>P1</.test(en) && !/>P4</.test(en)
      && bugWeeksOf(c.bugs.open, c.bugs.fixedRows, ["P0"]).at(-1).open === 1
      && bugWeeksOf(c.bugs.open, c.bugs.fixedRows, ["P0", "P2"]).at(-1).open === 2
      && toggled(["P0"], "P0").join() === "P0"
      && toggled(["P0", "P2"], "P0").join() === "P2");
  // verifies: REQ-VIEWER-1155#CASE-3
  test("report: questions are counted by priority, on confirmed and on drafts",
    c.questionSplit.map((x) => `${x.prio} ${x.confirmed} ${x.other}`).join()
      === "high 1 1,medium 0 0,low 1 0"
      && en.includes("2 (1 on confirmed)"));
  // verifies: REQ-VIEWER-1155#CASE-2
  test("report: a filter that leaves nothing to draw keeps its buttons",
    renderToString(<BugChart weeks={[]} dateOf={String}
      filter={<span>FILTER</span>} />).includes("FILTER")
      && renderToString(<QuestionChart split={[{ prio: "medium", confirmed: 0,
        other: 0 }]} filter={<span>FILTER</span>} />).includes("FILTER"));
  // verifies: REQ-VIEWER-1155#CASE-2
  const filters = { present: ["P0", "P2"], bugPrios: ["P0"], qPrios: ["low"],
    setBugPrios: noop, setQPrios: noop };
  const paper = renderToString(<ReportBody c={c} filters={filters} full />)
    .replace(/<!-- -->/g, "");
  test("report: the printed copy draws the charts the page's filters keep",
    paper.includes("0 fixed, 1 still open") && !paper.includes("2 (1 on confirmed)")
      && paper.includes("1 (1 on confirmed)")
      && /aria-pressed="false">P2</.test(paper));
  // verifies: REQ-VIEWER-1155#CASE-4
  test("report: the charts and their filters are translated",
    ro.includes("Întrebări deschise, pe prioritate") && ro.includes("Ridicată")
      && ro.includes("Priorități buguri")
      && !ro.includes("Open questions") && !ro.includes("on confirmed"));
}

adoptMapExport({ nodes: json.nodes.map(adaptNode), branch: null });
