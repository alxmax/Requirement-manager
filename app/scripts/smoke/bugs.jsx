// tested-by: REQ-BUGS-1121
// tested-by: REQ-BUGS-1122
// tested-by: REQ-BUGS-1123
// tested-by: REQ-BUGS-1126
// tested-by: REQ-BUGS-1129
// tested-by: REQ-BUGS-1131
// tested-by: REQ-BUGS-1154
// tested-by: REQ-BUGS-1156
// tested-by: REQ-MAPSTAMP-1124
// tested-by: REQ-MAPSTAMP-1125
/* Render smoke test, part: the Bugs tab and the file it writes. Adopts a list
 * of bugs, checks the panel, then adopts an empty one so the parts after this
 * see the real export again. */
import { renderToString } from "react-dom/server";

import { adoptMapExport } from "../../src/lib/data.js";
import { I18nProvider, useI18n } from "../../src/lib/i18n.jsx";
import { Rail } from "../../src/components/Rail.jsx";
import {
  appendBug, bugCommand, bugFile, moduleFile, saveBug,
} from "../../src/lib/bugFile.js";
import {
  fixedIn, fixedSince, isFix, medianDays, openPeak, pageOf, spreadLabels, weekly,
} from "../../src/lib/bugStats.js";
import NextApp from "../../src/next/NextApp.jsx";
import { ProblemsView } from "../../src/views/ProblemsView.jsx";
import {
  BugForm, BugHistory, BugReport, BugsPanel, moduleChoices,
  nextOpenAll, toggleAllLabel, groupOpen, BugRow, filterBugs, reportScope,
  addOutcome,
} from "../../src/views/problems/BugsPanel.jsx";
import { BugChart, niceTicks } from "../../src/views/problems/BugChart.jsx";
import { json, noop, specOf, test } from "./harness.jsx";
import { bugsNaming } from "../../src/views/spec/SpecParts.jsx";
import fixture from "./bugfile.fixture.json";
import shapes from "./bugshape.fixture.json";

const bug = (ref, module, prio, date = "") => ({
  id: `${module}:${ref}`, ref, module, prio, date, title: `Title ${ref}`,
  estimated: false, where: "", why: "", source: "", file: "" });
const BUGS_FIXTURE = [bug("B1", "Payments", "P1", "2026-03-15"),
  bug("B2", "Payments", "P2"), bug("B1", "Search", "P3")];

const page = (locale) => renderToString(
  <I18nProvider initialLocale={locale}>
    <ProblemsView openSpec={noop} problems={[]} initialFilter="BUGS" />
  </I18nProvider>);
const panel = renderToString(
  <I18nProvider initialLocale="en">
    <BugsPanel added={[]} setAdded={noop} />
  </I18nProvider>);

adoptMapExport({ bugs: BUGS_FIXTURE });
const english = page("en");
const romanian = page("ro");
const emptyPanelOf = () => renderToString(
  <I18nProvider initialLocale="en">
    <BugsPanel added={[]} setAdded={noop} />
  </I18nProvider>);
const fullPanel = emptyPanelOf();
const groups = (english.match(/class="bug-group"/g) || []).length;
adoptMapExport({ bugs: [] });
const empty = page("en");
const emptyPanel = emptyPanelOf();

const reported = { ...bug("B1", "Payments", "P1", "2026-03-15"), why: "Money",
  where: "`p.py:3`", source: "ticket", file: "bugs/Payments.md", line: 5 };
const report = renderToString(
  <I18nProvider initialLocale="en">
    <BugReport keys={["Payments"]} scope="P1"
      groups={{ Payments: [bug("B2", "Payments", "P2"), reported] }} />
  </I18nProvider>);
const narrowed = filterBugs([...BUGS_FIXTURE, reported], "", "P1");
const narrowedReport = renderToString(
  <I18nProvider initialLocale="en">
    <BugReport keys={narrowed.keys} groups={narrowed.groups}
      scope={reportScope("P1", "  ")} />
  </I18nProvider>).replace(/<!-- -->/g, "");

const closed = { id: "Billing:B1", title: "Refund", module: "Billing", prio: "P1",
  date: "2026-10-05", fixed: "2026-10-15", version: "1.2.3", commit: "abc1234" };
const dismissed = { id: "Billing:B2", title: "Works as designed",
  module: "Billing", prio: "P2", date: "2026-10-06", fixed: "2026-10-07",
  version: "not a bug", note: "by design" };
adoptMapExport({ forge: "https://github.com/o/r" });
const historyOf = (query) => renderToString(
  <I18nProvider initialLocale="en">
    <BugHistory open={[]} fixed={[closed, dismissed]} query={query} />
  </I18nProvider>);
const history = historyOf("Billing");
const unpicked = historyOf("");
adoptMapExport({ bugs: Array.from({ length: 30 },
  (_, n) => bug(`B${n}`, "Payments", "P2")) });
const longGroup = emptyPanelOf();
adoptMapExport({});
const weeks = weekly([bug("B9", "Billing", "P3", "2026-10-13")],
  [closed, dismissed]);
const printedFixed = renderToString(
  <I18nProvider initialLocale="en">
    <BugReport keys={[]} groups={{}} scope=""
      fixed={fixedSince([closed], "2026-11-01")} />
  </I18nProvider>);

const rail = () => renderToString(
  <I18nProvider initialLocale="en">
    <Rail view="explorer" setView={noop} focus={null} setFocus={noop}
      problems={[]} openProblems={noop} />
  </I18nProvider>);
adoptMapExport({ engine_version: "2026-11-02.1", branch: "side" });
const stamped = rail();
adoptMapExport({ branch: null });
const unstamped = rail();

/** What the provider picks and stores, with a fake window: `ro` from the map,
 *  nothing written by opening it. */
function LocaleProbe() {
  return <i>{useI18n().t("Bugs")}</i>;
}
const realWindow = globalThis.window;
const written = [];
globalThis.window = { __REQMAP_DATA__: { language: "ro" }, localStorage: {
  getItem: () => null, setItem: (k, v) => written.push([k, v]) } };
const opened = renderToString(<I18nProvider><LocaleProbe /></I18nProvider>);
globalThis.window = realWindow;

/** A folder handle over a plain object: what the File System Access API
 *  hands back, and the only way to run `saveBug` outside a browser. */
const bytesOf = (v) => (typeof v === "string" || !v
  ? new TextEncoder().encode(v || "") : v);

function fakeFolder(files) {
  const handle = (name) => ({
    getFile: async () => ({
      // bytes, read as `File.text()` reads them: a BOM dropped, a bad byte lost
      text: async () => new TextDecoder().decode(bytesOf(files[name])),
      arrayBuffer: async () => bytesOf(files[name]).slice().buffer,
    }),
    createWritable: async () => ({
      write: async (text) => { files[name] = text; }, close: async () => {},
    }),
  });
  const folder = {
    getFileHandle: async (name, opts) => {
      if (!(name in files) && !(opts && opts.create)) throw new Error("none");
      return handle(name);
    },
    getDirectoryHandle: async () => folder,
    values: async function* values() {
      for (const name of Object.keys(files)) {
        yield { kind: "file", name, ...handle(name) };
      }
    },
  };
  return folder;
}

const form = renderToString(
  <I18nProvider initialLocale="en">
    <BugForm modules={["Core"]} add={noop} close={noop} error={null} />
  </I18nProvider>);

const command = bugCommand({ title: 'Says "no"', module: "Core", prio: "P1" });

const bugChecks = [
  // verifies: REQ-BUGS-1121#CASE-1
  ["bugs: the tab counts the known bugs", />Bugs<span[^>]*>3</.test(english)],
  // verifies: REQ-BUGS-1121#CASE-2
  ["bugs: one group per module, the date under the priority",
    groups === 2 && english.includes("Payments") && /P1<\/span><span class="bug-date">15\.03\.2026</.test(english)],
  // verifies: REQ-BUGS-1121#CASE-3
  ["bugs: the label follows the language",
    />Buguri<span/.test(romanian) && romanian.includes("Caută în buguri")
      && !/>Bugs<span/.test(romanian)],
  // verifies: REQ-BUGS-1121#CASE-4
  ["bugs: a repository with no bugs still has the tab and the button",
    />Bugs<span[^>]*>0</.test(empty) && empty.includes("Add bug")
      && panel.includes("Add bug")],
  // verifies: REQ-BUGS-1121#CASE-5
  ["bugs: one button opens or closes every group",
    /Expand all<\/button><\/div><\/div>/.test(english)
      && english.indexOf("Expand all") > english.indexOf(">All<")
      && nextOpenAll(null) === true && toggleAllLabel(true) === "Collapse all"
      && groupOpen(true, false) === true
      && nextOpenAll(true) === false && toggleAllLabel(false) === "Expand all"
      && groupOpen(false, true) === false && groupOpen(null, true) === true],
  // verifies: REQ-BUGS-1121#CASE-6
  ["bugs: a legend names each priority in its rows' colour",
    english.indexOf('class="bug-legend"') > english.indexOf("Expand all")
      && ["P0", "P1", "P2", "P3", "P4"].map((p) => english.search(new RegExp(
        `>${p}</span> (<!-- -->)?`
        + { P0: "critical", P1: "high", P2: "medium", P3: "low", P4: "minor" }[p])))
        .every((i, k, a) => i > 0 && (k === 0 || i > a[k - 1]))
      && english.includes('class="prob-sev sev-ERROR">P0</span>')
      && english.includes("estimated, not yet confirmed by a user")
      && romanian.includes("Priorități") && romanian.includes("foarte grav")],
  // verifies: REQ-BUGS-1123#CASE-1
  ["bugs: the report holds every field, highest priority first",
    ["P1 1", "P2 1", "Money", "`p.py:3`", "ticket", "bugs/Payments.md:5",
      "15.03.2026"].every((s) => report.includes(s))
      && report.indexOf("B1") < report.indexOf("B2")
      && !report.includes("<details")],
  // verifies: REQ-BUGS-1123#CASE-2
  ["bugs: the report states its filter and total",
    /2 bugs ·.*· P1</.test(narrowedReport)
      && narrowedReport.includes("Title B1") && !narrowedReport.includes("Title B2")
      && !narrowedReport.includes("Title B3")
      && reportScope("P1", " refund ") === "P1 · refund"],
  // verifies: REQ-BUGS-1123#CASE-3
  ["bugs: the export button needs something to export",
    /<button[^>]*disabled=""[^>]*>Export PDF/.test(emptyPanel)
      && /<button[^>]*>Export PDF/.test(fullPanel)
      && !/<button[^>]*disabled=""[^>]*>Export PDF/.test(fullPanel)],
  // verifies: REQ-MAPSTAMP-1124#CASE-3
  ["stamp: the footer shows what the map carries",
    stamped.includes("engine 2026-11-02.1 · side")
      && !unstamped.includes("map-stamp")],
  // verifies: REQ-MAPSTAMP-1125#CASE-4
  ["language: the page opens in the map's language and stores nothing",
    opened.includes("Buguri") && written.length === 0],
  // verifies: REQ-BUGS-1119#CASE-4
  ["bugs: the viewer writes the fixture's bytes",
    fixture.every((c) => moduleFile(c.bug.module) === c.file
      && appendBug(c.text, c.bug).text === c.expected)],
  // verifies: REQ-BUGS-1126#CASE-5
  ["bugs: the viewer picks the fixture's file and writes its bytes",
    shapes.every((c) => {
      const out = appendBug(new Map(c.files).get(c.chosen) || "", c.bug,
        c.floor, c.format);
      return bugFile(c.files, c.module) === c.chosen
        && out.text === c.expected && out.ref === c.ref;
    })],
  // tested-by: REQ-BUGS-1116 @unit
  ["bugs: an indented table is read, so its ids are not given twice",
    appendBug("# Bugs — Pay\n\n   | ID | Bug | Priority |\n   |---|---|---|\n"
      + "   | B1 | Lost | P1 |\n", { module: "Pay", title: "New", prio: "P1" }).ref === "B2"],
  // tested-by: REQ-BUGS-1148 @unit
  ["bugs: a skip pattern that does not compile skips nothing",
    appendBug("", { module: "Pay", title: "New", prio: "P1" }, 0,
      { columns: {}, skip: "(" }).ref === "B1"],
  // verifies: REQ-BUGS-1129#CASE-3
  ["bugs: the history shows dates, version, a linked commit and the note",
    ["Found 05.10.2026", "Fixed 15.10.2026", "1.2.3", "by design",
      'href="https://github.com/o/r/commit/abc1234"']
      .every((s) => history.replace(/<!-- -->/g, "").includes(s))],
  // verifies: REQ-BUGS-1129#CASE-4
  ["bugs: a dismissal is no fix, and leaves the open count",
    weeks.map((w) => `${w.week} ${w.found} ${w.fixed} ${w.open}`).join()
      === "2026-10-05 2 0 1,2026-10-12 1 1 1"
      && medianDays([closed, dismissed], "prio").join() === "P1,10,1"],
  // verifies: REQ-BUGS-1129#CASE-6
  ["bugs: the rows wait for a week or a search",
    !unpicked.includes("Refund") && unpicked.includes("Pick a week")
      && fixedIn([closed, dismissed], "2026-10-12").length === 1
      && fixedIn([closed, dismissed], "2026-10-05").length === 1],
  // verifies: REQ-BUGS-1129#CASE-7
  ["bugs: a long list comes in pages",
    (longGroup.match(/bug-row/g) || []).length === 25
      && longGroup.replace(/<!-- -->/g, "").includes("Page 1 of 2")
      && pageOf([1, 2, 3], 9, 2).rows.join() === "3"],
  // verifies: REQ-BUGS-1129#CASE-5
  ["bugs: the export has the month's fixes",
    printedFixed.includes("Fixed in the last 30 days")
      && printedFixed.includes("Refund")
      && fixedSince([closed], "2026-12-30").length === 0],
  // verifies: REQ-BUGS-1122#CASE-5
  ["bugs: the form has six fields and suggests modules",
    (form.match(/<(input|select|textarea)\b/g) || []).length === 6
      && form.includes('list="bug-modules"') && form.includes('value="Core"')],
  // verifies: REQ-BUGS-1122#CASE-3
  ["bugs: no API, a quoted command",
    command === 'python scripts/reqmap.py sync --bug "Says \\"no\\"" '
      + '--module "Core" --prio "P1"'],
  // verifies: REQ-BUGS-1122#CASE-4
  ["bugs: a new repository still has module suggestions",
    moduleChoices([], [
      { level: "architecture", status: "draft", title: "Checkout" },
      { level: "architecture", status: "deprecated", title: "Old" },
      { level: "code", status: "draft", title: "Detail" },
    ]).join() === "Checkout"],
];
for (const [label, ok] of bugChecks) test(label, ok);

{
  // An opened row, and the chips and search that narrow the list.
  // SSR cannot click: BugRow is called inside a render and its handler run.
  let tree = null;
  const Probe = () => { tree = BugRow({ b: reported, open: true, toggle: noop });
    return null; };
  renderToString(<I18nProvider initialLocale="en"><Probe /></I18nProvider>);
  const find = (el, ok) => {
    if (Array.isArray(el)) {
      for (const c of el) { const f = find(c, ok); if (f) return f; }
      return null;
    }
    if (!el || typeof el !== "object" || !el.props) return null;
    return ok(el) ? el : find(el.props.children, ok);
  };
  let stopped = 0;
  find(tree, (e) => e.props.className === "bug-more").props.onClick(
    { stopPropagation: () => { stopped++; } });
  const openRow = renderToString(<I18nProvider initialLocale="en">
    <BugRow b={reported} open toggle={noop} /></I18nProvider>)
    .replace(/<!-- -->/g, "");
  // verifies: REQ-BUGS-1121#CASE-2
  test("bugs: an opened row shows why, where, source and file, and stays open",
    ["Why it matters:</b> Money", "`p.py:3`", "Source:</b> ticket",
      "bugs/Payments.md:5"].every((s) => openRow.includes(s))
      && stopped === 1);
  const all = BUGS_FIXTURE;
  const byPrio = filterBugs(all, "", "P3");
  const bySearch = filterBugs(all, "title b2", null);
  // verifies: REQ-BUGS-1121#CASE-7
  test("bugs: a chip or a search narrows the list and opens its groups",
    byPrio.keys.join() === "Search" && byPrio.groups.Search.length === 1
      && byPrio.counts.P1 === 1 && byPrio.found.length === 3
      && bySearch.keys.join() === "Payments"
      && bySearch.groups.Payments.map((b) => b.ref).join() === "B2"
      && groupOpen(null, false) === false && groupOpen(null, true) === true);
}

/** `saveBug` over a fake folder. It caches the folder it was given, so the
 * refusal runs first: a refused folder is never cached. */
export async function bugFileChecks() {
  globalThis.window = globalThis.window || {};
  const picker = window.showDirectoryPicker;
  const refusedFiles = {};
  window.showDirectoryPicker = async () => fakeFolder(refusedFiles);
  const refused = await saveBug({ module: "Core", title: "T", prio: "P2" })
    .then(() => "", (e) => e.message);
  const disk = { "_map.json": "{}" };
  disk["Core.md"] = appendBug("", { module: "Core", title: "Newer",
    prio: "P1" }).text;
  window.showDirectoryPicker = async () => fakeFolder(disk);
  const saved = await saveBug({ module: "Core", title: "Mine", prio: "P2" });
  // a Latin-1 byte, and a BOM, in two module files of the folder just chosen
  const latin1 = Uint8Array.from([...new TextEncoder().encode("# Bugs — Old\n\ncaf"),
    0xe9, 0x0a]);
  disk["Old.md"] = latin1;
  const spoiled = await saveBug({ module: "Old", title: "T", prio: "P2" })
    .then(() => "", (e) => e.message);
  disk["Bom.md"] = "\uFEFF# Bugs — Bom\n";
  await saveBug({ module: "Bom", title: "T", prio: "P2" });
  window.showDirectoryPicker = picker;
  // verifies: REQ-BUGS-1122#CASE-2
  test("bugs: a file that is not UTF-8 is refused and left as it was",
    spoiled.includes("Old.md") && spoiled.includes("UTF-8")
      && disk["Old.md"] === latin1 && disk["Bom.md"].startsWith("# Bugs — Bom"));
  // verifies: REQ-BUGS-1122#CASE-1
  test("bugs: a save keeps what the file holds now",
    saved.ref === "B2" && disk["Core.md"].includes("| B1 | Newer | P1 |")
      && disk["Core.md"].includes("| B2 | Mine | P2 |"));
  // verifies: REQ-BUGS-1122#CASE-2
  test("bugs: a folder with no _map.json is refused",
    refused.includes("requirements folder")
      && Object.keys(refusedFiles).length === 0);
  const draft = { module: "Core", title: "Mine", prio: "P2" };
  const savedOut = await addOutcome(draft, true,
    async () => ({ ref: "B4", file: "requirements/bugs/Core.md" }));
  adoptMapExport({ bugs: BUGS_FIXTURE });
  const withSaved = renderToString(
    <I18nProvider initialLocale="en">
      <ProblemsView openSpec={noop} problems={[]} initialFilter="BUGS"
        initialAddedBugs={[savedOut.row]} />
    </I18nProvider>);
  adoptMapExport({ bugs: [] });
  // verifies: REQ-BUGS-1122#CASE-6
  test("bugs: a saved bug shows at once, waiting for sync, and is counted",
    savedOut.close && savedOut.row.added && savedOut.row.ref === "B4"
      && withSaved.includes("added, run sync") && />Bugs<span[^>]*>4</.test(withSaved));
  const abort = Object.assign(new Error("cancelled"), { name: "AbortError" });
  const cancelled = await addOutcome(draft, true, async () => { throw abort; });
  const failed = await addOutcome(draft, true, async () => {
    throw new Error("disk full"); });
  const noApi = await addOutcome(draft, false, null);
  // verifies: REQ-BUGS-1122#CASE-7
  test("bugs: cancelling the folder picker keeps the form, with no error",
    cancelled.close === false && cancelled.error === null && !cancelled.row
      && failed.close === false && failed.error === "disk full"
      && noApi.close === true && noApi.command.includes("sync --bug"));
}

{
  // verifies: REQ-BUGS-1131#CASE-6
  // A requirement's document lists the open bugs whose row names it.
  const id = json.nodes[0].id;
  const named = { ...bug("B9", "Core", "P0"), where: "core.py:9", reqs: [id] };
  const other = { ...bug("B8", "Core", "P1"), reqs: [] };
  adoptMapExport({ bugs: [other, named] });
  const en = renderToString(
    <I18nProvider initialLocale="en">{specOf(id)}</I18nProvider>);
  const ro = renderToString(
    <I18nProvider initialLocale="ro">{specOf(id)}</I18nProvider>);
  adoptMapExport({ bugs: [] });
  const none = renderToString(
    <I18nProvider initialLocale="en">{specOf(id)}</I18nProvider>);
  // the review page is the first page a reader opens
  const review = (locale) => renderToString(<I18nProvider initialLocale={locale}>
    <NextApp initialRoute={{ view: "req", id }} /></I18nProvider>);
  const clean = review("en");
  adoptMapExport({ bugs: [other, named] });
  const page = review("en"), pagina = review("ro");
  adoptMapExport({ bugs: [] });
  test("bugs: the review page of a requirement lists them too",
    page.includes("Open bugs") && page.includes("Core:B9") && page.includes("core.py:9")
      && !page.includes("Core:B8") && pagina.includes("Buguri deschise") && !clean.includes("Open bugs"));
  test("bugs: a requirement's document lists the open bugs that name it",
    en.includes("Open bugs") && en.includes("Core:B9") && en.includes("core.py:9")
      && !en.includes("Core:B8") && ro.includes("Buguri deschise")
      && !none.includes("Open bugs")
      && bugsNaming(id, [other, named]).length === 1);
}

{
  // Twelve weeks of a register: two found and one fixed each week.
  const day = (n) => new Date(Date.UTC(2026, 0, 5 + 7 * n)).toISOString().slice(0, 10);
  const found = Array.from({ length: 24 }, (_, n) => ({
    id: `Core:B${n}`, title: `T${n}`, module: "Core", prio: "P2",
    date: day(Math.floor(n / 2)) }));
  const fixedRows = found.filter((_, n) => n % 2 === 0)
    .map((b, n) => ({ ...b, fixed: day(n), version: "1.0.0" }));
  const stillOpen = found.filter((_, n) => n % 2 === 1);
  const chartOf = (locale) => renderToString(
    <I18nProvider initialLocale={locale}>
      <BugHistory open={stillOpen} fixed={fixedRows} query="" />
    </I18nProvider>).replace(/<!-- -->/g, "");
  const en = chartOf("en");
  const ro = chartOf("ro");
  const de = chartOf("de");
  const weeks = weekly(stillOpen, fixedRows);
  const last = weeks[weeks.length - 1];
  // verifies: REQ-BUGS-1154#CASE-1
  test("bugs: the chart draws two lines of twelve points under the table",
    en.indexOf("bug-weeks") < en.indexOf("bug-chart")
      && (en.match(/<polyline/g) || []).length === 2
      && en.match(/points="([^"]*)"/)[1].split(" ").length === 12
      && (en.match(/class="bug-chart-hit"/g) || []).length === 12
      && en.includes("Show total") && !en.includes("12 total"));
  // verifies: REQ-BUGS-1154#CASE-2
  test("bugs: the chart's last point is what is still open",
    last.open === stillOpen.length && last.fixedSoFar === fixedRows.length
      && last.foundSoFar === found.length
      && en.includes(`${last.open} still open`) && en.includes(`${last.fixedSoFar} fixed`)
      && openPeak([{ week: "a", open: 3 }, { week: "b", open: 5 },
        { week: "c", open: 5 }]).week === "b"
      && en.includes("Open peaked at 12 on 23.03.")
      && niceTicks(349).join() === "0,100,200,300,400"
      && niceTicks(12).join() === "0,5,10,15"
      && niceTicks(0).join() === "0,1"
      && renderToString(<BugChart dateOf={(d) => d} dayOf={(d) => d} weeks={[
        { week: "a", open: 5, fixedSoFar: 0, foundSoFar: 5 },
        { week: "b", open: 3, fixedSoFar: 2, foundSoFar: 5 }]} />)
        .replace(/<!-- -->/g, "").includes("Open peaked at 5 on a and has come down since."));
  // verifies: REQ-BUGS-1154#CASE-3
  test("bugs: end labels closer than 14px are pushed apart",
    spreadLabels([100, 105, 40]).join() === "100,114,40"
      && spreadLabels([10, 50]).join() === "10,50");
  // verifies: REQ-BUGS-1154#CASE-4
  test("bugs: every chart string is translated",
    ro.includes("Rezolvate și încă deschise") && ro.includes("Arată totalul")
      && ro.includes("Până la 05.01.2026: 1 rezolvate, 1 încă deschise")
      && de.includes("Behoben und noch offen") && de.includes("Gesamt anzeigen")
      && ["Fixed and still open", "Show total", "still open", "peaked", "Up to"]
        .every((s) => !ro.includes(s) && !de.includes(s)));
}

{
  // verifies: REQ-BUGS-1156#CASE-4
  const dup = { id: "Core:B2", module: "Core", prio: "P2", date: "2026-10-05",
    fixed: "2026-10-06", version: "duplicate", note: "duplicate of Core:B1" };
  const real = { ...dup, id: "Core:B3", version: "1.0.0", note: "" };
  test("bugs: a duplicate leaves the open count and is no fix",
    !isFix(dup) && isFix(real)
      && weekly([], [dup, real]).map((w) => `${w.fixed} ${w.open}`).join() === "1 0"
      && medianDays([dup, real], "prio").join() === "P2,1,1");
}
