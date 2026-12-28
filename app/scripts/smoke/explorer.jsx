// tested-by: ARCH-VIEWER-007
/* Render smoke test, part: explorer, tally, commands, search, questions. */
import { renderToString } from "react-dom/server";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

import App from "../../src/App.jsx";
import { rankRequirements, searchRequirements } from "../../src/lib/search.js";
import {
  adoptMapExport, REQUIREMENTS, ROADMAP, HISTORY, TARGETS,
} from "../../src/lib/data.js";
import { adaptNode, loadData, readable } from "../../src/lib/loadData.js";
import {
  ProblemsView, computeProblems,
} from "../../src/views/ProblemsView.jsx";
import {
  QuestionsView, computeQuestions, questionCount, questionTabs, ClarifyRow,
  QuestionPanel,
} from "../../src/views/QuestionsView.jsx";
import { ProblemRow } from "../../src/views/problems/ProblemsPanels.jsx";
import { Rail } from "../../src/components/Rail.jsx";
import { RoadmapView } from "../../src/views/RoadmapView.jsx";
import {
  PlanGantt, noteText, matchItem, ShippedNote, VersionNote,
} from "../../src/views/roadmap/PlanGantt.jsx";
import { stackBars, buildDayBands } from "../../src/lib/timeline.js";
import { SpecDoc } from "../../src/views/SpecDoc.jsx";
import { REQ_BY_ID } from "../../src/lib/data.js";
import { ExplorerView } from "../../src/views/ExplorerView.jsx";
import { ExplorerFilters } from "../../src/views/explorer/ExplorerFilters.jsx";
import { CommandsView } from "../../src/views/CommandsView.jsx";

import { I18nProvider, translate } from "../../src/lib/i18n.jsx";
import { computeLayout } from "../../src/lib/layout.js";
import {
  buildHierarchy, defaultExpanded, allExpanded, flattenTree, ancestorsOf,
  keepSetFor, openQuestions, levelOf,
} from "../../src/lib/tree.js";
import { json, noop, specOf, test, fail } from "./harness.jsx";

// ---- hierarchy / module explorer -------------------------------------------
// The corpus this view exists for is a strict tree (one parent, one root,
// depth == level). These assert the SHAPE the outline depends on, plus the two
// degradations that must not throw: a registry with no `satisfies` at all (a
// map written before the field) and a `satisfies` cycle.
adoptMapExport({ nodes: json.nodes.map(adaptNode) });
const H = buildHierarchy(REQUIREMENTS);
const exp0 = defaultExpanded(H);
const rows0 = flattenTree(H, { expanded: exp0, keep: null });
const rowsAll = flattenTree(H, { expanded: allExpanded(H), keep: null });
const codeRows = REQUIREMENTS.filter((r) => levelOf(r) === "code");
const deepId = (codeRows[0] || {}).id;
const flatH = buildHierarchy([
  { id: "A-1", title: "a", level: "architecture", satisfies: [],
    satisfiedBy: [], deps: [] },
  { id: "A-2", title: "b", level: "architecture", satisfies: [],
    satisfiedBy: [], deps: [] },
]);
const cycH = buildHierarchy([
  { id: "C-1", title: "c1", level: "architecture", satisfies: ["C-2"],
    satisfiedBy: [] },
  { id: "C-2", title: "c2", level: "architecture", satisfies: ["C-1"],
    satisfiedBy: [] },
]);
const treeChecks = [
  ["tree: every requirement appears exactly once when fully expanded",
    rowsAll.length === REQUIREMENTS.length],
  ["tree: the default expansion collapses the code level to its parents",
    rows0.length < REQUIREMENTS.length
      && rows0.every((row) => levelOf(row.r) !== "code")],
  ["tree: adaptNode carries level/satisfies/satisfied_by through",
    REQUIREMENTS.some((r) => r.level === "code")
      && REQUIREMENTS.some((r) => r.satisfies.length)],
  ["tree: a code requirement has an ancestor chain to open",
    !!deepId && ancestorsOf(H, deepId).length > 0],
  ["tree: a filter keeps the ancestors of a match as context rows",
    (() => {
      if (!deepId) return false;
      const keep = keepSetFor(H, [deepId]);
      const rows = flattenTree(H, { expanded: exp0, keep });
      return rows.some((row) => row.id === deepId)
        && rows.length === ancestorsOf(H, deepId).length + 1;
    })()],
  ["tree: no `satisfies` anywhere degrades to a flat list",
    flatH.flat === true
      && flattenTree(flatH, { expanded: allExpanded(flatH), keep: null })
        .length === 2],
  ["tree: a satisfies cycle still renders every row exactly once",
    flattenTree(cycH, { expanded: { "C-1": true, "C-2": true }, keep: null })
      .length === 2],
  // 0 real findings today: every `verify` bullet in the export is the
  // "None — …" placeholder that `collect_findings` filters out.
  ["findings: the placeholder verify bullet is not a finding",
    openQuestions({
      verify: [
        "None — authored from known intent, not reconstructed from code.",
      ],
    }).length === 0],
  ["findings: a real verify bullet IS a finding",
    openQuestions({
      verify: ["Is a stale tested-by range an error or a warning?"],
    }).length === 1],
  ["findings: the live corpus reports zero open questions",
    computeQuestions().person.length === 0
      && computeQuestions().code.length === 0],
];
for (const [label, ok] of treeChecks) test(label, ok);

// A map written before `level` existed has none — adaptNode must default it so
// the outline still renders, and the Explorer must not throw on that registry.
const fallbackLevel = adaptNode({ id: "NOLEVEL-001", title: "t" }).level;
const explorerHtml = renderToString(
  <ExplorerView selId="ARCH-MAP-007" setSelId={noop} />);
const explorerChecks = [
  ["explorer: a node with no level defaults to architecture",
    fallbackLevel === "architecture"],
  ["explorer: the outline renders the root of the trace",
    explorerHtml.includes("SYS-SSOT-001")],
  ["explorer: the selected requirement's document renders beside it",
    explorerHtml.includes("ARCH-MAP-007")
      && explorerHtml.includes("Links — traceability")],
  ["explorer: a collapsed parent says how many children it has, and calls none a clause",
    />\d+ children</.test(explorerHtml) && !/>\d+ clauses?</.test(explorerHtml)],
  // The id and the title share one wrapping block, so a long id moves the title under
  // it instead of squeezing it to one letter, and the full title is on hover.
  ["explorer: a row's id and title wrap together, the title in full on hover",
    /<span class="ex-label"><span class="ex-id">SYS-SSOT-001<\/span><span class="ex-title" title="[^"]+">/
      .test(explorerHtml)],
];
for (const [label, ok] of explorerChecks) test(label, ok);
adoptMapExport({ nodes: [
  { id: "HUB-1", title: "The hub", status: "confirmed", layer: "feature",
    level: "architecture", depends_on: ["NEED-1"], used_by: ["USE-1"] },
  { id: "NEED-1", title: "The foundation", status: "confirmed", layer: "bus",
    level: "architecture", depends_on: [], used_by: ["HUB-1"] },
  { id: "USE-1", title: "The user", status: "confirmed", layer: "feature",
    level: "architecture", depends_on: ["HUB-1"], used_by: [] },
].map(adaptNode) });
const around = renderToString(
  <ExplorerView selId="HUB-1" setSelId={noop} />);
const shell = renderToString(<App />);
const pictureAt = around.indexOf("neigh");
const linksAt = around.indexOf("Links — traceability");
const descAt = around.indexOf("Description");
// verifies: REQ-VIEWER-942#CASE-6
test("spec: the neighborhood closes the spec, and there is no Map page",
  around.includes("NEED-1") && around.includes("USE-1")
    && descAt >= 0 && descAt < pictureAt && pictureAt < linksAt
    && !/Map<span class="count"/.test(shell));

// The empty state is a property of the VIEW, so it is asserted against an
// empty registry. It used to run against this repo's own map and passed only
// because the corpus happened to have nothing to fix — so the first draft
// requirement anyone added broke a test whose name says nothing about the
// corpus.
adoptMapExport({ nodes: [] });
test("problems: an empty inbox renders the named empty state, not a badge",
  renderToString(<ProblemsView openSpec={noop} />).includes("Nothing to fix."));

// ---- registry tally scopes the outline (REQ-VIEWER-945) ---------------------
adoptMapExport({ nodes: json.nodes.map(adaptNode) });
const unscoped = renderToString(
  <ExplorerView selId="ARCH-MAP-007" setSelId={noop} />);
const scopedDraft = renderToString(
  <ExplorerView selId="ARCH-MAP-007" setSelId={noop} focus="draft"
    clearFocus={noop} />);
const scopedOrphan = renderToString(
  <ExplorerView selId="ARCH-MAP-007" setSelId={noop} focus="orphan"
    clearFocus={noop} />);
const rowsOf = (html) => {
  const m = /(\d+) of (\d+) shown/.exec(html.replace(/<[^>]+>/g, ""));
  return m ? Number(m[1]) : -1;
};
const onChips = (html) => [...html.matchAll(
  /class="ex-chip on"[^>]*>([^<]*)</g)].map((m) => m[1]).join();
const focusChecks = [
  // verifies: REQ-VIEWER-945#CASE-1
  ["focus: a status slice narrows the outline on the first render",
    rowsOf(scopedDraft) >= 0 && rowsOf(scopedDraft) < rowsOf(unscoped)],
  // verifies: REQ-VIEWER-945#CASE-3
  ["focus: the active slice is shown as a chip that can clear it",
    onChips(scopedDraft) === "draft" && onChips(scopedOrphan) === "orphan"
      && onChips(unscoped) === ""],
  // verifies: REQ-VIEWER-945#CASE-2
  ["focus: orphan scopes to the gate's condition, not to a status",
    rowsOf(scopedOrphan) === 0
      && scopedOrphan.includes("No requirement matches these filters.")],
];
for (const [label, ok] of focusChecks) test(label, ok);
{
  // the slice finds a real orphan, so "no row" above is not an empty filter
  const orphan = (id, extra) => adaptNode({ id, title: id, layer: "feature",
    status: "confirmed", members: [], ...extra });
  adoptMapExport({ nodes: [orphan("ORPHAN-A-1"),
    orphan("DRAFT-B-2", { status: "draft" }), orphan("NEED-C-3", { layer: "need" }),
    orphan("BUILT-D-4", { members: [{ role: "implements", loc: "a.py:1" }] })] });
  const html = renderToString(<ExplorerView selId="ORPHAN-A-1" setSelId={noop}
    focus="orphan" clearFocus={noop} />);
  // verifies: REQ-VIEWER-945#CASE-2
  test("focus: orphan keeps an enforced requirement with no code, and only that",
    [...html.matchAll(/data-req-row="([^"]+)"/g)].map((m) => m[1]).join()
      === "ORPHAN-A-1");
  adoptMapExport({ nodes: json.nodes.map(adaptNode) });
}
{
  // SSR cannot click: each component is called inside a render, where its
  // hooks are valid, and the handlers on what it returns are called directly.
  const inRender = (fn) => {
    let out = null;
    const Probe = () => { out = fn(); return null; };
    renderToString(<Probe />);
    return out;
  };
  const all = (el, ok, acc = []) => {
    if (Array.isArray(el)) { el.forEach((c) => all(c, ok, acc)); return acc; }
    if (!el || typeof el !== "object" || !el.props) return acc;
    if (ok(el)) acc.push(el);
    all(el.props.children, ok, acc);
    return acc;
  };
  const text = (el) => [].concat(el.props.children).filter(
    (c) => typeof c === "string").join("");
  const asked = [];
  const statsEl = all(Rail({ view: "explorer", setView: noop, focus: "draft",
    setFocus: (k) => asked.push(k), problems: [], openProblems: noop }),
  (e) => e.props.setFocus && e.props.focus === "draft")[0];
  const rows = all(inRender(() => statsEl.type(statsEl.props)),
    (e) => e.type === "button" && String(e.props.className).startsWith("stat-row"));
  rows.find((b) => text(b) === "draft").props.onClick();
  const calls = [];
  const filters = { level: {}, status: { draft: true }, onlyQuestions: false,
    onlyOrphans: false, setOnlyQuestions: noop,
    setOnlyOrphans: () => calls.push("orphan"),
    clearFocus: () => calls.push("clear"), flipLevel: noop,
    flipStatus: (s) => calls.push("flip:" + s) };
  const chips = all(inRender(() => ExplorerFilters({ filters, tree: { shown: 1,
    total: 2, onExpandAll: noop, onCollapseAll: noop } })),
  (e) => e.type && e.type.name === "Chip");
  const statusChips = chips.slice(-5, -1);
  statusChips.find((c) => text(c) === "draft").props.onClick();
  // verifies: REQ-VIEWER-945#CASE-4
  test("focus: the same tally row, or the active chip, clears the slice",
    asked.length === 1 && asked[0] === null && calls.join() === "clear,flip:draft"
      && statusChips.map((c) => text(c).trim()).join()
        === "confirmed,draft,deprecated,orphan");
}

// ---- the command reference (REQ-VIEWER-964) --------------------------------
const CLI_FIXTURE = [
  { name: "gate", group: "build", summary: "Run the commit/CI gate.", arg: null,
    flags: [{ flag: "--strict", help: "promote warnings to errors" }] },
  // deliberately a name the Romanian dictionary does not carry, so the
  // fallback is exercised
  { name: "wibble", group: "read", summary: "A command no dictionary knows.",
    arg: "AREA-NAME-NNN", flags: [] },
];
adoptMapExport({ commands: CLI_FIXTURE });
const cmdsEn = renderToString(
  <I18nProvider initialLocale="en"><CommandsView /></I18nProvider>);
const cmdsRo = renderToString(
  <I18nProvider initialLocale="ro"><CommandsView /></I18nProvider>);
const cmdsDe = renderToString(
  <I18nProvider initialLocale="de"><CommandsView /></I18nProvider>);
adoptMapExport({ commands: [] });
const cmdsEmpty = renderToString(
  <I18nProvider initialLocale="en"><CommandsView /></I18nProvider>);
adoptMapExport({ commands: CLI_FIXTURE });
const cmdChecks = [
  // verifies: REQ-VIEWER-964#CASE-1
  ["commands: each verb is listed with its invocation and flags",
    cmdsEn.includes("reqmap.py gate") && cmdsEn.includes("--strict")
    && cmdsEn.includes("reqmap.py wibble AREA-NAME-NNN")
    && cmdsEn.includes("Run the commit/CI gate.")
    && cmdsEn.includes("A command no dictionary knows.")
    && (cmdsEn.match(/class="cmd-flag"/g) || []).length === 1
    && cmdsEn.includes("<dd>promote warnings to errors</dd>")],
  // verifies: REQ-VIEWER-964#CASE-2
  ["commands: the summary follows the chosen language",
    cmdsRo.includes("Verdictul complet")
      && !cmdsRo.includes("Run the commit/CI gate.")
      && cmdsDe.includes("Das vollständige Urteil")
      && !cmdsDe.includes("Run the commit/CI gate.")],
  // verifies: REQ-VIEWER-964#CASE-3
  ["commands: an untranslated command falls back to the engine's English",
    cmdsRo.includes("A command no dictionary knows.")],
  // verifies: REQ-VIEWER-964#CASE-4
  ["commands: a map with no list renders the named empty state",
    cmdsEmpty.includes("No command list in this map.")],
  ["commands: flag names are never translated",
    cmdsRo.includes("--strict")],
];
for (const [label, ok] of cmdChecks) test(label, ok);

// ---- id and literal-text search (REQ-SEARCH-965) ---------------------------
// The id is the primary key of this corpus and is in none of the ranked
// text: the viewer used to answer `ARCH-CHECK-006` with a different
// requirement entirely.
const SEARCH_LAYERS = [
  { id: "AREA-X-001", title: "Locking", intent: "why",
    contract: ["`gate` writes the lock."],
    acc: [], i18n: { ro: { title: "Blocare", intent: "de ce",
                           contract: "- `gate` scrie fisierul de blocare unic",
                           acceptance: "" } } },
  { id: "AREA-X-002", title: "Sync", intent: "why",
    contract: ["`sync` advances the baseline."],
    acc: ["CASE-1 a tag `GHOST-CAP-001` nothing defines"] },
];
const byId = searchRequirements(SEARCH_LAYERS, "AREA-X-001");
const byText = searchRequirements(SEARCH_LAYERS, "GHOST-CAP-001");
const byRo = searchRequirements(SEARCH_LAYERS, "fisierul de blocare unic");
const byWords = searchRequirements(SEARCH_LAYERS, "baseline advances");
const layerChecks = [
  // verifies: REQ-SEARCH-965#CASE-1
  ["search: an exact id is the first hit, marked as an id match",
    byId[0] && byId[0].req.id === "AREA-X-001" && byId[0].kind === "id"],
  // verifies: REQ-SEARCH-965#CASE-3
  ["search: a phrase inside a case is found as a text match",
    byText[0] && byText[0].req.id === "AREA-X-002"
      && byText[0].kind === "text"],
  // verifies: REQ-SEARCH-965#CASE-4
  ["search: a phrase from the cached translation is found",
    byRo[0] && byRo[0].req.id === "AREA-X-001"],
  // verifies: REQ-SEARCH-965#CASE-5
  ["search: a plain query still comes from the ranked model",
    byWords.length > 0 && byWords.every((h) => h.kind === "score")],
];
for (const [label, ok] of layerChecks) test(label, ok);

// ---- questions have a page of their own (REQ-VIEWER-1101) ------------------
// tested-by: REQ-VIEWER-1101
// ADR-0070: three sources of question, one page, grouped by where each came
// from; Problems keeps only what is broken or awaits review.
const CLARIFY_Q = (rule, severity, basis) => ({ rule, severity, basis,
  where: "clause 1",
  quote: "`gate` retries 3 times.", question: `the ${rule} question`,
  suggest: "say it" });
adoptMapExport({ nodes: [
  adaptNode({ id: "Q-ASKED-001", title: "asked", area: "Q", layer: "feature",
    status: "confirmed",
    intent: "i", contract: ["a clause"], acc: [],
    members: [{ role: "implements", loc: "a.py:1" }],
    verify: ["Is a stale tested-by range an error or a warning?"], deps: [],
    used_by: [] }),
  adaptNode({ id: "Q-QUIET-002", title: "quiet", area: "Q", layer: "feature",
    status: "confirmed",
    intent: "i", contract: ["a clause"], acc: [],
    members: [{ role: "implements", loc: "b.py:1" }],
    verify: ["None — authored from known intent."], deps: [], used_by: [] }),
  adaptNode({ id: "Q-SEEN-003", title: "seen", area: "Q", layer: "feature",
    status: "draft", intent: "i", contract: [], acc: [], members: [],
    verify: ["Observed at `src/x.py:6`: `except OSError:` swallows the "
      + "error. Intended fail-open, or a bug to fix?"], deps: [],
    used_by: [] }),
  adaptNode({ id: "Q-TEXT-004", title: "text", area: "Q", layer: "feature",
    status: "draft", intent: "i", contract: [], acc: [], members: [],
    verify: [], deps: [], used_by: [],
    clarify: [CLARIFY_Q("vague-term", "advisory", "wording"),
      CLARIFY_Q("clause-without-case", "advisory", "count"),
      CLARIFY_Q("no-cases", "blocking", "structure")] }),
  adaptNode({ id: "Q-OLD-005", title: "retired", area: "Q", layer: "feature",
    status: "deprecated", intent: "i", contract: [], acc: [], members: [],
    verify: ["Was this ever needed?"], deps: [], used_by: [],
    clarify: [CLARIFY_Q("no-cases", "blocking", "structure")] }),
] });
const merged = computeProblems();
const asked = computeQuestions();
const problemsHtml = renderToString(<ProblemsView openSpec={noop} />);
const pageHtml = (tab) => renderToString(
  <QuestionsView openSpec={noop} initialTab={tab} />);
const firstOpen = pageHtml();
const railHtml = renderToString(
  <Rail view="questions" setView={noop} focus={null} setFocus={noop}
    problems={merged} openProblems={noop} />);
const navAt = (label) => railHtml.indexOf(`</svg>${label}<`);
const mergeChecks = [
  // verifies: REQ-VIEWER-1101#CASE-1
  ["questions: a person's question is High",
    asked.person.length === 1 && asked.person[0].id === "Q-ASKED-001"
      && pageHtml("high").includes("stale tested-by range")
      && !pageHtml("high").includes("src/x.py:6")],
  // verifies: REQ-VIEWER-1101#CASE-1
  ["questions: an Observed bullet is Medium, never a person's",
    asked.code.length === 1 && asked.code[0].id === "Q-SEEN-003"
      && !asked.person.some((r) => r.id === "Q-SEEN-003")
      && pageHtml("medium").includes("src/x.py:6")
      && !pageHtml("medium").includes("stale tested-by range")],
  // verifies: REQ-VIEWER-1101#CASE-2
  ["questions: the placeholder verify bullet is still not a question",
    !Object.values(asked).flat().some((r) => r.id === "Q-QUIET-002")],
  // verifies: REQ-VIEWER-1101#CASE-3
  ["questions: clarify questions are listed by priority, Low on its tab",
    asked.clarify.length === 1
      && asked.clarify[0].questions.map((q) => q.basis).join()
        === "structure,count,wording"
      && pageHtml("low").includes("the vague-term question")
      && pageHtml("low").includes("basis-wording")
      && pageHtml("low").includes(">low</span>")
      && !pageHtml("low").includes("the no-cases question")],
  // verifies: REQ-VIEWER-1101#CASE-3
  ["questions: the Low tab offers a chip per rule, and a rule keeps only its own",
    /class="ex-chip"[^>]*>vague-term<span[^>]*>1</.test(pageHtml("low"))
      && !pageHtml("high").includes('class="ex-chip"')
      && renderToString(<ClarifyRow row={asked.clarify[0]} pick={noop}
        keep={(q) => q.rule === "vague-term"} />).includes("the vague-term question")
      && !renderToString(<ClarifyRow row={asked.clarify[0]} pick={noop}
        keep={(q) => q.rule === "vague-term"} />).includes("the no-cases question")],
  // verifies: REQ-VIEWER-1101#CASE-4
  ["questions: the rail counts High and Medium, leaving Low out",
    questionCount(asked) === 4
      && /<\/svg>Questions<span class="count">4</.test(railHtml)
      && railHtml.includes("1 more, of low priority, are on the page")],
  // verifies: REQ-VIEWER-1101#CASE-5
  ["questions: Problems has no Questions tab and lists no question row",
    !problemsHtml.includes(">Questions<")
      && !merged.some((p) => p.sev === "QUESTION")],
  // verifies: REQ-VIEWER-1101#CASE-6
  ["questions: the page sits in the rail below Commands",
    navAt("Questions") > navAt("Commands") && navAt("Commands") > 0],
  // verifies: REQ-VIEWER-1101#CASE-7
  ["questions: All holds every question, and the bar names the priorities",
    firstOpen.includes("the no-cases question")
      && firstOpen.includes("basis-structure")
      && firstOpen.includes(">high</span>")
      && firstOpen.includes("the clause-without-case question")
      && firstOpen.includes("stale tested-by range")
      && firstOpen.includes("the vague-term question")
      && ["All", "High", "Medium", "Low"].every(
        (l) => firstOpen.includes(`>${l}<span`))
      && !firstOpen.includes(">Optional<span")
      && firstOpen.includes("2 high priority open")],
  // verifies: REQ-VIEWER-1101#CASE-2
  ["questions: a deprecated requirement asks nothing",
    !Object.values(asked).flat().some((r) => r.id === "Q-OLD-005")
      && !firstOpen.includes("Q-OLD-005")],
];
for (const [label, ok] of mergeChecks) test(label, ok);

// verifies: REQ-VIEWER-1101#CASE-2
test("questions: only the word None is the placeholder, as the engine reads it",
  openQuestions({ verify: ["None of the callers check the result: is that meant?",
    "**Nonexistent** paths return 0: wanted?", "None - known intent.", "*none*",
    "None"] }).length === 2);

// ---- choosing a question shows it beside the list (REQ-VIEWER-1114) --------
// tested-by: REQ-VIEWER-1114
// A row used to open its requirement and leave the page; it now opens a panel
// and the requirement opens only from the panel's button.
const APP_CSS = readFileSync(resolve(process.cwd(), "src/styles/app.css"), "utf8");
adoptMapExport({ nodes: [
  adaptNode({ id: "Q-PICK-001", title: "picked", area: "Q", layer: "feature",
    status: "confirmed", intent: "i",
    contract: ["`gate` keeps the panel clause."],
    acc: ["CASE-1 — the panel case"],
    members: [{ role: "implements", loc: "a.py:1" }],
    verify: ["**Should the panel stay open?**\n  a) Yes: it stays.\n"
      + "  b) No: it closes."],
    deps: [], used_by: [],
    clarify: [CLARIFY_Q("clause-without-case", "advisory", "count")] }),
] });
const opened = [];
const pickHtml = renderToString(<QuestionsView openSpec={(id) => opened.push(id)}
  initialPick="Q-PICK-001" />);
const plainHtml = renderToString(<QuestionsView openSpec={noop} />);
const panel = pickHtml.slice(pickHtml.indexOf('class="q-panel"'));
// SSR cannot click, so the handlers are called on the rendered elements.
const findEl = (el, ok) => {
  if (!el || typeof el !== "object") return null;
  if (Array.isArray(el)) {
    for (const c of el) { const f = findEl(c, ok); if (f) return f; }
    return null;
  }
  if (el.props && ok(el)) return el;
  return el.props ? findEl(el.props.children, ok) : null;
};
const picks = [];
const pickQs = computeQuestions();
const pickRow = pickQs.clarify[0];
ClarifyRow({ row: pickRow, keep: () => true, pick: (id) => picks.push(id) })
  .props.onClick();
ProblemRow({ p: pickQs.person[0], openSpec: (id) => opened.push(id),
  t: (s) => s, onPick: (id) => picks.push(id) }).props.onClick();
const panelEl = QuestionPanel({ id: "Q-PICK-001",
  questions: { tab: questionTabs(pickQs)[0], keep: () => true, qs: pickQs },
  openSpec: (id) => opened.push("open:" + id),
  close: noop, t: (s) => s });
const openBtn = findEl(panelEl, (e) => e.type === "button"
  && String(e.props.className).includes("btn-secondary"));
const beforeOpen = opened.length;
openBtn.props.onClick();
let closed = 0;
const closeBtn = findEl(QuestionPanel({ id: "Q-PICK-001",
  questions: { tab: questionTabs(pickQs)[0], keep: () => true, qs: pickQs },
  openSpec: noop, close: () => { closed++; }, t: (s) => s }),
(e) => e.type === "button" && String(e.props.className).includes("btn-ghost"));
closeBtn.props.onClick();
const pickChecks = [
  // verifies: REQ-VIEWER-1114#CASE-1
  ["questions: a chosen question opens a panel beside the list",
    /<span class="prob-id">Q-PICK-001<[\s\S]*?confirmed[\s\S]*?<h3>picked<\/h3>/.test(panel)
      && pickHtml.includes('class="q-split"') && pickHtml.includes(" picked")
      && panel.includes("Should the panel stay open?")
      && (panel.match(/class="q-opt"/g) || []).length === 2
      && panel.includes("the clause-without-case question")
      && panel.includes("say it")
      && panel.includes("the panel clause") && panel.includes("the panel case")],
  // verifies: REQ-VIEWER-1114#CASE-2
  ["questions: nothing chosen, no panel and no marked row",
    !plainHtml.includes("q-panel") && !plainHtml.includes(" picked")
      && !plainHtml.includes("q-split")],
  // verifies: REQ-VIEWER-1114#CASE-3
  ["questions: choosing a row picks it, only the panel's button opens it",
    panel.includes("Open requirement") && panel.includes("Close")
      && picks.join() === "Q-PICK-001,Q-PICK-001" && beforeOpen === 0
      && opened.join() === "open:Q-PICK-001"
      && panel.indexOf("Open requirement") < panel.indexOf("Should the panel stay open?")
      && panel.indexOf(">Close<") < panel.indexOf("Should the panel stay open?")
      && closed === 1
      && /@media \(max-width: 820px\) \{[^@]*\.q-panel \{ position: fixed;[^}]*bottom: 0/
        .test(APP_CSS)],
];
for (const [label, ok] of pickChecks) test(label, ok);

// ---- a cached translation is shown, always marked (REQ-TRANSLATE-1080) -----
// tested-by: REQ-TRANSLATE-1080
// The reading half is the engine's (ARCH-TRANSLATE-044); this is the showing
// half: a cached entry is rendered only in its own locale, and never
// without the marker that says nobody reviewed it.
adoptMapExport({ nodes: json.nodes.map(adaptNode) });
const trBase = REQUIREMENTS[0];
const trNode = { ...trBase, i18n: { ro: { title: "Titlu tradus unic" } } };
const specIn = (r, locale) => renderToString(
  <I18nProvider initialLocale={locale}>
    <SpecDoc r={r} onNav={noop} />
  </I18nProvider>);
const trRo = specIn(trNode, "ro");
const trEn = specIn(trNode, "en");
const trNone = specIn({ ...trBase, i18n: undefined }, "ro");
const MARK = "machine-translated, unreviewed";
const translationChecks = [
  // verifies: REQ-TRANSLATE-1080#CASE-1
  ["translation: a cached title renders in its locale, with the marker",
    trRo.includes("Titlu tradus unic") && trRo.includes(MARK)],
  // verifies: REQ-TRANSLATE-1080#CASE-2
  ["translation: the authored locale shows the source, unmarked",
    !trEn.includes("Titlu tradus unic") && !trEn.includes(MARK)],
  // verifies: REQ-TRANSLATE-1080#CASE-3
  ["translation: no cache entry means the source text and no marker",
    !trNone.includes(MARK)],
];
for (const [label, ok] of translationChecks) test(label, ok);

// ---- a failing gate's dangling tags reach the page (REQ-CHECK-1133) ----------
// tested-by: REQ-CHECK-1133
{
  // verifies: REQ-CHECK-1133#CASE-5
  // A tag that names no requirement has no node; the map carries the gate's
  // lines, and only the dangling ones become rows (an orphan already is one).
  adoptMapExport({ nodes: json.nodes.map(adaptNode), health: { score: 50,
    gate_error_lines: [
      "dangling tag: code references GHOST-X-999 but no requirement exists",
      "ARCH-X-001: enforced requirement has no implements: member"] } });
  const rows = computeProblems().filter((p) => p.signal === "dangling");
  const html = renderToString(<ProblemsView openSpec={noop} />);
  adoptMapExport({ nodes: json.nodes.map(adaptNode) });
  test("problems: a tag that names no requirement is an error on the page",
    rows.length === 1 && rows[0].id === "GHOST-X-999" && rows[0].sev === "ERROR"
      && html.includes("GHOST-X-999") && html.includes("gate blocks the build"));
}
{
  // verifies: REQ-CHECK-1133#CASE-6
  // A first check of an existing repository: no requirement read yet, the gate
  // failed on tags. The viewer opens it, on Problems, with the error shown.
  const failed = { nodes: [], health: { score: 0, gate_error_lines: [
    "dangling tag: code references GHOST-X-999 but no requirement exists"] } };
  const prevWindow = globalThis.window;
  globalThis.window = { __REQMAP_DATA__: failed };
  loadData();
  globalThis.window = prevWindow;
  const firstCheck = renderToString(<App />);
  adoptMapExport({ nodes: json.nodes.map(adaptNode) });
  test("viewer: a map with no requirement but a failing gate opens on Problems",
    readable(failed) && !readable({ nodes: [] }) && !readable(null)
      && firstCheck.includes("GHOST-X-999")
      && firstCheck.includes("gate blocks the build"));
}
