// tested-by: REQ-TRANSLATE-938
// tested-by: REQ-VIEWER-942
// tested-by: REQ-VIEWER-943
// tested-by: ARCH-VIEWER-007
// tested-by: REQ-VIEWER-944
// tested-by: REQ-VIEWER-945
// tested-by: REQ-VIEWER-1101
// tested-by: ARCH-SEARCH-036
// tested-by: REQ-SEARCH-965
// tested-by: REQ-VIEWER-969
// tested-by: REQ-VIEWER-977
// tested-by: REQ-VIEWER-964
// tested-by: REQ-VIEWER-984
// tested-by: REQ-TRANSLATE-996
// tested-by: REQ-VIEWER-999
// tested-by: REQ-PLANCADENCE-1000
// tested-by: REQ-HISTORY-1003
// tested-by: REQ-FINDINGS-853
/* Render smoke test, part: every view renders; spec document; acceptance;
   layout. */
import { renderToString } from "react-dom/server";

import App from "../../src/App.jsx";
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
  PlanGantt, noteText, matchItem, ShippedNote, VersionNote,
} from "../../src/views/roadmap/PlanGantt.jsx";
import { stackBars, buildDayBands } from "../../src/lib/timeline.js";
import { SpecDoc } from "../../src/views/SpecDoc.jsx";
import { ProblemRow } from "../../src/views/problems/ProblemsPanels.jsx";
import { REQ_BY_ID } from "../../src/lib/data.js";
import { ExplorerView } from "../../src/views/ExplorerView.jsx";
import { reqLinkProps } from "../../src/lib/ui.jsx";
import { CommandsView } from "../../src/views/CommandsView.jsx";

import {
  I18nProvider, translate, DICT_KEYS, dateLocale,
} from "../../src/lib/i18n.jsx";
import { computeLayout } from "../../src/lib/layout.js";
import {
  buildHierarchy, defaultExpanded, allExpanded, flattenTree, ancestorsOf,
  keepSetFor, openQuestions, levelOf,
} from "../../src/lib/tree.js";
import { json, noop, specOf, test, fail } from "./harness.jsx";

const cases = {
  App: <App />,
  ProblemsView: <ProblemsView openSpec={noop} />,
  RoadmapView: <RoadmapView openSpec={noop} />,
  SpecDoc: specOf("ARCH-MAP-007"),
  ExplorerView: <ExplorerView selId="ARCH-MAP-007" setSelId={noop} />,
};
for (const [name, el] of Object.entries(cases)) {
  try {
    const html = renderToString(el);
    if (html.length < 200) {
      fail(`FAIL ${name}: output too short (${html.length})`);
    } else console.log(`ok   ${name} (${html.length} chars)`);
  } catch (e) {
    fail(`FAIL ${name}: ${e.message}`);
  }
}

// LANGUAGE sets the viewer's default locale.
// tested-by: REQ-TRANSLATE-996
// SSR has no window; a minimal one with only the inlined blob is exactly
// the state the provider sees at mount time in the single-file viewer (no
// localStorage = no reader choice).
{
  const RO_MARKERS = ["verzi", "Întrebări", "Nicio", "deschis", "cerin"];
  const renderWith = (language) => {
    globalThis.window = { __REQMAP_DATA__: { language } };
    try { return renderToString(<I18nProvider><App /></I18nProvider>); }
    finally { delete globalThis.window; }
  };
  const roHtml = renderWith("ro"), enHtml = renderWith("en");
  const bothHtml = renderWith("both");
  const hasRo = (h) => RO_MARKERS.some(m => h.includes(m));
  const langChecks = [
    // verifies: REQ-TRANSLATE-996#CASE-7
    ["LANGUAGE ro opens the viewer in Romanian",            hasRo(roHtml)],
    // verifies: REQ-TRANSLATE-996#CASE-7
    ["LANGUAGE en opens the viewer in English",             !hasRo(enHtml)],
    // verifies: REQ-TRANSLATE-996#CASE-7
    ["LANGUAGE both opens in English",                      !hasRo(bothHtml)],
    ["a reader's own choice beats the engine default",
      !hasRo(renderToString(
        <I18nProvider initialLocale="en"><App /></I18nProvider>))],
  ];
  for (const [label, ok] of langChecks) test(label, ok);
}

// content assertions against the live (engine) registry
const appHtml = renderToString(<App />);
const checks = [
  ["registry loaded from engine", REQUIREMENTS.length >= 13],
  ["renders a real capability id", appHtml.includes("ARCH-PARSE-001")],
  ["renders the brand", appHtml.includes("Manager")],
  ["renders Problems nav", appHtml.includes("Problems")],
];
for (const [label, ok] of checks) test(label, ok);

// ranked-search parity (ARCH-SEARCH-036): the viewer's search must rank by
// the SAME TF-IDF model as the engine `search` CLI. This golden fixture is
// asserted identically in the Python `Search` tests (class SearchParity) —
// the query scores 0.501 on REQ-LOCK-004 and 0.395 on REQ-DRIFT-001 in BOTH runtimes, and a
// no-overlap query floors out to nothing. If either runtime drifts from
// the model, one of these fails.
const SEARCH_FIXTURE = [
  { id: "REQ-DRIFT-001", title: "Drift", intent: "detect divergence",
    contract: [
      "detect when a contract changes against the lock hash baseline",
    ] },
  { id: "REQ-MAP-002", title: "Map", intent: "diagram",
    contract: ["render mermaid diagrams of the requirement graph"] },
  { id: "REQ-SCAN-003", title: "Scan", intent: "find tags",
    contract: [
      "walk the code and find implements and tested-by tags in source files",
    ] },
  // a two-line intent, joined with a space as the map carries it
  { id: "REQ-LOCK-004", title: "Lock",
    intent: "keep the baseline so a changed contract is noticed",
    contract: ["write the hash of every confirmed contract"] },
];
const ranked = rankRequirements(
  SEARCH_FIXTURE, "contract changed against the lock hash");
const nomatch = rankRequirements(
  SEARCH_FIXTURE, "banana photosynthesis wombat");
const searchChecks = [  // tested-by: REQ-SEARCH-912
  ["ranked search ranks on the whole intent",
    ranked[0]?.req.id === "REQ-LOCK-004" && ranked[1]?.req.id === "REQ-DRIFT-001"],
  // verifies: REQ-SEARCH-912#CASE-5
  ["ranked search scores match the engine (0.501, 0.395)",
    ranked[1] && Math.abs(ranked[0].score - 0.501) < 5e-4
      && Math.abs(ranked[1].score - 0.395) < 5e-4],
  ["ranked search shows a score per hit", typeof ranked[0]?.score === "number"],
  ["ranked search floors out a no-overlap query", nomatch.length === 0],
];
for (const [label, ok] of searchChecks) test(label, ok);

// XSS regression: untrusted requirement HTML must render ESCAPED in the
// dangerouslySetInnerHTML sink (SpecDoc), never live.
adoptMapExport({ nodes: [adaptNode({
  id: "XSS-TEST-001", title: "xss", area: "XSS", layer: "feature",
  status: "confirmed",
  intent: "i", contract: ['danger <img src=x onerror="boom( })">'],
  acc: ['<script>boom()</script>'], members: [], deps: [], used_by: [],
})] });
const xssSpec = renderToString(specOf("XSS-TEST-001"));
const xssChecks = [
  ["SpecDoc escapes injected contract HTML",
    xssSpec.includes("&lt;img") && !xssSpec.includes("<img src=x onerror")],
  ["SpecDoc escapes injected acceptance HTML",
    xssSpec.includes("&lt;script&gt;") && !xssSpec.includes("<script>boom")],
];
for (const [label, ok] of xssChecks) test(label, ok);

// ---- cross-references and header fields (REQ-VIEWER-944) -------------------
// `[[ID]]` is how an author points one requirement at another. Rendered
// literally it was a pair of brackets leading nowhere, on every architecture
// requirement in the corpus.
adoptMapExport({ nodes: [
  adaptNode({ id: "LINK-SRC-001", title: "source", area: "LINK",
    layer: "feature",
    status: "confirmed",
    intent: "i",
    contract: ['see [[LINK-DST-002]] and [[LINK-GONE-999]] <b>x</b>'],
    acc: [], members: [], deps: [], used_by: [] }),
  adaptNode({ id: "LINK-DST-002", title: "target", area: "LINK",
    layer: "feature",
    status: "confirmed",
    intent: "i", contract: ["a clause"], acc: [], members: [], deps: [],
    used_by: [] }),
] });
const linkSpec = renderToString(specOf("LINK-SRC-001"));
const linkChecks = [
  // verifies: REQ-VIEWER-944#CASE-1
  ["links: a resolvable cross-reference renders as a control carrying the id",
    linkSpec.includes('data-req="LINK-DST-002"')
      && !linkSpec.includes("[[LINK-DST-002]]")],
  // verifies: REQ-VIEWER-944#CASE-2
  ["links: a dangling cross-reference is marked, not linked",
    linkSpec.includes("wikilink off")
      && !linkSpec.includes('data-req="LINK-GONE-999"')],
  // verifies: REQ-VIEWER-944#CASE-3
  ["links: markup beside a cross-reference stays escaped",
    linkSpec.includes("&lt;b&gt;") && !linkSpec.includes("<b>x</b>")],
  // verifies: REQ-VIEWER-944#CASE-4
  ["links: the header states no owner, a field the export never carried",
    !linkSpec.includes("owner")],
];
for (const [label, ok] of linkChecks) test(label, ok);
{
  // the delegate the document hangs on its prose: Enter and Space on a link
  // open it as a click does, and a key on plain text opens nothing
  const opened = [];
  const props = reqLinkProps((id) => opened.push(id));
  const on = (key) => ({ key, target: { dataset: { req: "LINK-DST-002" } },
    stopPropagation: () => {}, preventDefault: () => {} });
  props.onClick(on());
  props.onKeyDown(on("Enter"));
  props.onKeyDown(on(" "));
  props.onKeyDown(on("a"));
  props.onKeyDown({ key: "Enter", target: { dataset: {} } });
  // verifies: REQ-VIEWER-944#CASE-1
  test("links: Enter and Space on a cross-reference open it as a click does",
    opened.join() === "LINK-DST-002,LINK-DST-002,LINK-DST-002");
}

// ---- the depends-on list wraps between items, never before a comma ---------
// Each id was a button (an atomic inline) preceded by a bare ", " text node,
// so a wrap could land BEFORE the comma and start a line with ", ID".
adoptMapExport({ nodes: ["DEP-A-001", "DEP-B-002", "DEP-C-003"].map((id, i) =>
  adaptNode({ id, title: id, area: "DEP", layer: "feature", status: "draft",
    intent: "", contract: ["c"], acc: [], members: [], used_by: [],
    deps: i === 0 ? ["DEP-B-002", "DEP-C-003"] : [] })) });
const depSpec = renderToString(specOf("DEP-A-001"));
const depItems = depSpec.match(/<span class="dep-item">.*?<\/span>/g) || [];
const depChecks = [
  ["deps: every id sits in its own nowrap item", depItems.length === 2],
  ["deps: the comma is inside the item it follows, not before the next",
    depItems[0] && depItems[0].endsWith("</button>,</span>")
      && !depSpec.includes(", <button")],
  ["deps: the last item carries no trailing comma",
    depItems[1] && depItems[1].endsWith("</button></span>")],
];
for (const [label, ok] of depChecks) test(label, ok);

// ---- a question asked as a decision (REQ-FINDINGS-853) ---------------------
// One verify string: the question, then a line per option and label. Each
// line after the first is its own block; a plain question stays as it was.
const DECISION = "**Retry on a timeout?**\na) Three times.\n<b>x</b>\n"
  + "*Default:* b)\nsee [[LINK-DST-002]]";
adoptMapExport({ nodes: [
  adaptNode({ id: "Q-DEC-001", title: "decision", area: "Q", layer: "feature",
    status: "draft", intent: "i", contract: [], acc: [], members: [],
    deps: [], used_by: [], verify: [DECISION, "plain **q** `c`"] }),
  adaptNode({ id: "LINK-DST-002", title: "target", area: "LINK",
    layer: "feature", status: "confirmed", intent: "i", contract: [],
    acc: [], members: [], deps: [], used_by: [] }),
] });
const decSpec = renderToString(specOf("Q-DEC-001"));
const decRow = renderToString(<ProblemRow t={(s) => s} openSpec={noop} p={{
  id: "Q-DEC-001", title: "decision", sev: "QUESTION", status: "draft",
  questions: [DECISION, "plain **q** `c`"], fix: "f", loc: "" }} />);
const optCount = (h) => (h.match(/class="q-opt"/g) || []).length;
const decChecks = [
  // verifies: REQ-FINDINGS-853#CASE-6
  ["decision: the question is bold and each later line is its own block",
    decSpec.includes("<strong>Retry on a timeout?</strong>")
      && optCount(decSpec) === 4 && optCount(decRow) === 4],
  ["decision: a line-start label is italic and markup stays escaped",
    decRow.includes("<em>Default:</em> b)") && decRow.includes("&lt;b&gt;x")
      && !decRow.includes("<b>x</b>")],
  ["decision: a plain question in the Questions list is the text it was",
    decRow.includes("<li>plain **q** `c`</li>")],
  ["decision: a cross-reference in an option is a link with its own id",
    decRow.includes('data-req="LINK-DST-002"')],
];
for (const [label, ok] of decChecks) test(label, ok);

// i18n: the toggle must translate UI CHROME and leave requirement content
// alone. Rendered inside the provider with the locale forced, since the
// provider's own initial value comes from localStorage, which does not
// exist here.
adoptMapExport({ nodes: json.nodes.map(adaptNode) });
const spec = (locale) => renderToString(
  <I18nProvider initialLocale={locale}>
    {specOf("ARCH-MAP-007")}
  </I18nProvider>);
const specEn = spec("en"), specRo = spec("ro"), specDe = spec("de");
const reqUnderTest = REQ_BY_ID["ARCH-MAP-007"];
const i18nChecks = [
  // verifies: REQ-VIEWER-943#CASE-1
  ["i18n: English is the default rendering",
    specEn.includes("Where — Members in code")],
  // verifies: REQ-VIEWER-943#CASE-2
  ["i18n: Romanian translates a section header",
    specRo.includes("Unde — Membri în cod")
      && !specRo.includes("Where — Members in code")],
  // verifies: REQ-VIEWER-943#CASE-3
  ["i18n: an unknown string falls back to English rather than blanking",
    translate("ro", "Not In The Dictionary") === "Not In The Dictionary"],
  // verifies: REQ-VIEWER-943#CASE-4
  ["i18n: placeholders interpolate",
    translate("ro", "{n} members bound", { n: 7 }) === "7 membri legați"],
  // verifies: REQ-VIEWER-943#CASE-6
  ["i18n: engine vocabulary stays literal (status value, not a translation)",
    specRo.includes(reqUnderTest.status)],
  // verifies: REQ-VIEWER-943#CASE-2
  ["i18n: German translates a section header and keeps the status literal",
    specDe.includes("Wo — Mitglieder im Code")
      && !specDe.includes("Where — Members in code")
      && specDe.includes(reqUnderTest.status)
      && translate("de", "{n} members bound", { n: 7 }) === "7 Mitglieder gebunden"
      && dateLocale("de") === "de-DE" && dateLocale("xx") === "en-GB"],
  // verifies: REQ-VIEWER-943#CASE-7
  ["i18n: every bundled language translates the same strings",
    Object.values(DICT_KEYS).every((keys) =>
      keys.length === DICT_KEYS.ro.length
        && [...keys].sort().join("\n") === [...DICT_KEYS.ro].sort().join("\n"))
      && Object.keys(DICT_KEYS).length >= 2],
];
for (const [label, ok] of i18nChecks) test(label, ok);

// i18n content translation (opt-in, cached, always marked) —
// REQ-TRANSLATE-042. A node with a cached en-locale translation renders the
// translated text WITH the "machine-translated, unreviewed" badge; a node
// with no cache entry (the default for every requirement until
// `reqmap.py translate` runs) renders the author's text and shows no badge
// at all — the untranslated path must stay unchanged.
adoptMapExport({ nodes: [adaptNode({
  id: "I18N-CONTENT-TEST-001", title: "Titlu original", area: "I18N",
  layer: "feature",
  status: "confirmed", intent: "Motivul original.",
  contract: ["- Clauza originală."],
  acc: ["- Criteriul original."], members: [], deps: [], used_by: [],
  i18n: { en: { title: "Original title", intent: "The original reason.",
                contract: "- The original clause.",
                acceptance: "- The original criterion." } },
})] });
const translatedSpecEn = renderToString(
  <I18nProvider initialLocale="en">
    {specOf("I18N-CONTENT-TEST-001")}
  </I18nProvider>);
const translatedSpecRo = renderToString(
  <I18nProvider initialLocale="ro">
    {specOf("I18N-CONTENT-TEST-001")}
  </I18nProvider>);
adoptMapExport({ nodes: [adaptNode({
  id: "I18N-NOCACHE-TEST-001", title: "Titlu fără cache", area: "I18N",
  layer: "feature",
  status: "confirmed", intent: "Motiv.", contract: ["- Clauză."],
  acc: ["- Criteriu."],
  members: [], deps: [], used_by: [],
})] });
const noCacheSpecEn = renderToString(
  <I18nProvider initialLocale="en">
    {specOf("I18N-NOCACHE-TEST-001")}
  </I18nProvider>);
const noCacheSpecRo = renderToString(
  <I18nProvider initialLocale="ro">
    {specOf("I18N-NOCACHE-TEST-001")}
  </I18nProvider>);
const i18nContentChecks = [
  // verifies: REQ-TRANSLATE-938#CASE-4
  ["i18n content: cached en translation renders the translated title",
    translatedSpecEn.includes("Original title")],
  // verifies: REQ-TRANSLATE-938#CASE-4
  ["i18n content: cached translation shows the machine-translated badge",
    translatedSpecEn.includes("machine-translated, unreviewed")],
  // verifies: REQ-TRANSLATE-938#CASE-4
  ["i18n content: no cache entry for ro falls back to the author's title",
    translatedSpecRo.includes("Titlu original")
      && !translatedSpecRo.includes("Original title")],
  // verifies: REQ-TRANSLATE-938#CASE-4
  ["i18n content: no cache entry at all shows no badge",
    noCacheSpecEn.includes("Titlu f")
      && !noCacheSpecEn.includes("machine-translated, unreviewed")],
  // COUNT, not presence. The four checks above assert the badge string
  // appears SOMEWHERE in the rendered document, which no single render
  // site owns: a mutation matrix over all four `<TranslatedBadge />` sites
  // in SpecDoc.jsx (title, contract, intent, acceptance) killed 0 of 4 —
  // deleting any one left every check green, so a refactor could drop a
  // badge and ship machine-translated prose as the author's own with
  // nothing failing. The fixture caches all four fields, so a
  // fully-translated node owes exactly four badges.
  // verifies: REQ-TRANSLATE-938#CASE-4
  ["i18n content: every translated field carries its own badge, not just "
    + "one somewhere",
    (translatedSpecEn.match(/machine-translated, unreviewed/g) || [])
      .length === 4],
  // The boundary the feature exists to respect: the CHROME toggle never
  // translates the artifact under review. Asserted on a requirement with
  // NO `i18n` cache entry, because a cached translation IS rendered, with
  // a badge — that is REQ-TRANSLATE-938's job and a different axis. Until
  // the Spec tab was removed this read `specRo.includes(title)` against
  // ARCH-MAP-007, which the repo's own cache DOES translate; it passed
  // only because the tab's 220px nav listed every title untranslated
  // beside the document.
  // verifies: REQ-VIEWER-943#CASE-5
  ["i18n: the chrome toggle leaves an untranslated requirement alone",
    noCacheSpecRo.includes("Titlu f")
      && !noCacheSpecRo.includes("machine-translated, unreviewed")],
];
for (const [label, ok] of i18nContentChecks) test(label, ok);
// ---- acceptance criteria keep their Given/When/Then lines ------------------
// The engine emits BOTH `accept` (the raw labelled Gherkin block) and `acc`
// (the same criteria folded to one line each, for search and counting).
// `gwt` used to be set only when `acc` was empty — true for every
// requirement until the engine learned to parse the block form (v2.29.0),
// and false for every one after, which silently turned every criterion
// into a single run-on line.
const GWT_ACCEPT = "AC-1\n  Given  a repo with no requirements/\n"
  + "  When   `init` runs\n"
  + "  Then   it creates the directory";
adoptMapExport({ nodes: [adaptNode({
  id: "GWT-TEST-001", title: "Acceptance block", area: "GWT",
  layer: "feature",
  status: "confirmed", intent: "Reason.", contract: ["- A clause."],
  acc: ["AC-1 — Given  a repo with no requirements/ When   `init` runs "
    + "Then   it creates the directory"],
  accept: GWT_ACCEPT, members: [], deps: [], used_by: [],
})] });
const gwtSpec = renderToString(specOf("GWT-TEST-001"));
const gwtChecks = [
  // verifies: REQ-VIEWER-942#CASE-5
  ["acceptance: a labelled block renders as the multi-line gwt block, not "
    + "a folded bullet",
    gwtSpec.includes('class="gwt"')],
  // verifies: REQ-VIEWER-942#CASE-5
  ["acceptance: the folded one-line form is not what the reader sees",
    gwtSpec.includes("Given") && gwtSpec.includes("Then")
    && !gwtSpec.includes("AC-1 — Given")],
  ["acceptance: adaptNode still exposes acc for search and counting",
    adaptNode({ id: "X", acc: ["AC-1 — a"], accept: GWT_ACCEPT })
      .acc.length === 1],
];
for (const [label, ok] of gwtChecks) test(label, ok);
// ---- layout on a CYCLIC registry -------------------------------------------
// A `depends_on` cycle is a modelling error the gate reports, but the
// viewer still has to draw the registry. Longest-path ranking never
// converges on a cycle: it ran its full pass budget and returned maxRank
// 236 for a real 59-node corpus (a DAG of 59 cannot exceed 58), i.e. a
// 71,000px canvas of empty columns.
const cyc = [
  { id: "A-1", deps: ["B-2"] },
  { id: "B-2", deps: ["C-3"] },
  { id: "C-3", deps: ["A-1"] },          // closes the cycle
  { id: "D-4", deps: ["A-1"] },
];
const cycLayout = computeLayout(cyc);
const cycMaxRank = Math.max(...Object.values(cycLayout.rankOf));
const chain = Array.from({ length: 12 }, (_, i) => ({
  id: `L-${i}`, deps: i < 11 ? [`L-${i + 1}`] : [],  // an honest 12-deep DAG
}));
const chainMaxRank = Math.max(...Object.values(computeLayout(chain).rankOf));
const layoutChecks = [
  // verifies: REQ-VIEWER-942#CASE-3
  ["layout: a cycle cannot rank beyond the node count",
    cycMaxRank <= cyc.length - 1],
  // verifies: REQ-VIEWER-942#CASE-3
  ["layout: a cyclic graph stays in a bounded canvas", cycLayout.width < 2000],
  // verifies: REQ-VIEWER-942#CASE-2
  ["layout: every node still gets a position",
    cyc.every((r) => cycLayout.pos[r.id])],
  // verifies: REQ-VIEWER-942#CASE-2
  ["layout: cycle-closing edges are still drawn", cycLayout.edges.length === 4],
  // verifies: REQ-VIEWER-942#CASE-1
  ["layout: a deep DAG still ranks by longest path", chainMaxRank === 11],
];
for (const [label, ok] of layoutChecks) test(label, ok);

// ---- the map carries accept once; the viewer folds it (v8.3.0) ------------
const FOLD_ACCEPT = "CASE-1 — first\n  Given  a\n  When   b\n  Then   c\n\n"
  + "CASE-2\n  Given  d <!-- verifiable by: automated test -->\n  Then   e";
const folded = adaptNode({ id: "FOLD-001", title: "t", accept: FOLD_ACCEPT,
                           depends_on: ["DEP-001"] });
const legacy = adaptNode({
  id: "FOLD-002", title: "t", acc: ["AC-1 — kept"], deps: ["OLD-001"],
});
const foldChecks = [
  // verifies: REQ-VIEWER-942#CASE-4
  ["fold: a node with no acc gets one folded entry per criterion",
    JSON.stringify(folded.acc) === JSON.stringify(
      ["CASE-1 — — first Given  a When   b Then   c",
        "CASE-2 — Given  d  Then   e"])],
  ["fold: an acc the engine still emits (atomic form, older map) is kept as is",
    JSON.stringify(legacy.acc) === JSON.stringify(["AC-1 — kept"])],
  ["deps: depends_on is read, and an older map's deps still is",
    folded.deps[0] === "DEP-001" && legacy.deps[0] === "OLD-001"],
];
for (const [label, ok] of foldChecks) test(label, ok);

// ---- ARCH-VIEWER-007: the architecture-level cases -------------------------
// verifies: ARCH-VIEWER-007#CASE-1
test("layout: a depends_on cycle places every node, ranks within the node "
  + "count, and still draws every cycle edge",
  cyc.every((r) => cycLayout.pos[r.id])
    && cycMaxRank <= cyc.length - 1
    && [["A-1", "B-2"], ["B-2", "C-3"], ["C-3", "A-1"]].every(([a, b]) =>
      cycLayout.edges.some(([x, y]) => x === a && y === b)));

// verifies: ARCH-VIEWER-007#CASE-2
{
  adoptMapExport({ nodes: [adaptNode({
    id: "LOCALE-TEST-001", title: "Authored title", area: "LOCALE",
    layer: "feature", status: "confirmed", intent: "Authored reason.",
    contract: ["- The authored clause."],
    accept: "CASE-1\n  Given  an authored state\n  Then   an authored result",
    members: [], deps: [], used_by: [],
  })] });
  const ro = renderToString(
    <I18nProvider initialLocale="ro">{specOf("LOCALE-TEST-001")}</I18nProvider>);
  test("i18n: a non-English locale translates the section headers and leaves "
    + "the title, contract, acceptance and status/layer values as authored",
    ro.includes("Descriere") && ro.includes("Cazuri")
      && ro.includes("Unde — Membri în cod")
      && !ro.includes("Description") && !ro.includes("Where — Members in code")
      && ro.includes("Authored title") && ro.includes("The authored clause.")
      && ro.includes("<div>  Given  an authored state</div>")
      && ro.includes("<div>  Then   an authored result</div>")
      && ro.includes(">confirmed<") && ro.includes(">feature<"));
  adoptMapExport({ nodes: json.nodes.map(adaptNode) });
}

// verifies: ARCH-VIEWER-007#CASE-3
test("acceptance: with both accept and acc, each authored Given/When/Then "
  + "line renders on its own line and the folded form is not shown",
  gwtSpec.includes('class="gwt"')
    && GWT_ACCEPT.split("\n").every((ln) => gwtSpec.includes(`<div>${ln}</div>`))
    && !gwtSpec.includes("AC-1 — Given"));
