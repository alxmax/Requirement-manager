// implements: ARCH-VIEWER-007
// tested-by: REQ-VIEWER-1167
// tested-by: REQ-VIEWER-1168
/* Render smoke test, part: problems and questions grouped by module, and the
 * layout that fits a phone. Each
 * check adopts its own fixture and the real export is put back at the end. */
import { renderToString } from "react-dom/server";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

import { adoptMapExport } from "../../src/lib/data.js";
import { adaptNode } from "../../src/lib/loadData.js";
import { groupByModule, moduleFinder } from "../../src/lib/modules.js";
import { RO } from "../../src/lib/i18n.ro.js";
import { DE } from "../../src/lib/i18n.de.js";
import { ProblemsView } from "../../src/views/ProblemsView.jsx";
import { QuestionsView } from "../../src/views/QuestionsView.jsx";
import { ModuleGroups } from "../../src/views/problems/ModuleGroups.jsx";
import { measured } from "../../src/views/problems/BugChart.jsx";
import { QuestionChart } from "../../src/views/report/QuestionChart.jsx";
import { json, noop, test } from "./harness.jsx";

const Q = (basis) => ({ rule: "r-" + basis, severity: "advisory", basis,
  where: "Description", quote: "", question: `the ${basis} question`, suggest: "s" });
const node = (id, title, more = {}) => adaptNode({ id, title, layer: "feature",
  status: "confirmed", intent: "i", contract: [], acc: [], deps: [], used_by: [],
  members: [], ...more });
const TREE = [
  node("SYS-SHOP-1", "A shop", { level: "system" }),
  node("ARCH-CART-2", "Cart 2", { level: "architecture", satisfies: ["SYS-SHOP-1"] }),
  node("ARCH-CART-10", "Cart 10", { level: "architecture", satisfies: ["SYS-SHOP-1"],
    verify: ["Who empties the cart?"] }),
  node("ARCH-PAY-3", "Payments", { level: "architecture", satisfies: ["SYS-SHOP-1"] }),
  node("REQ-CART-4", "Add a line", { level: "code", satisfies: ["ARCH-CART-2"],
    risks: [{ signal: "untested" }], clarify: [Q("structure"), Q("wording")] }),
  node("REQ-PAY-5", "Take a card", { level: "code", satisfies: ["ARCH-PAY-3"],
    risks: [{ signal: "unimplemented" }], clarify: [Q("count")] }),
];
const AREAS = [["PAY-1", "Pay"], ["CART-1", "Cart"]].map(([id, title]) =>
  node(id, title, { risks: [{ signal: "untested" }], verify: ["Is it so?"] }));
const problem = (id, sev) => ({ id, title: id, sev, msg: "m", fix: "f" });
const PROBLEMS = [problem("REQ-PAY-5", "ERROR"), problem("REQ-CART-4", "WARN"),
  problem("ARCH-CART-10", "WARN"), problem("REQ-CART-4", "REVIEW"),
  problem("SYS-SHOP-1", "WARN")];

/** Each group as `[open, name, its summary's text, its body]`. */
const groupsOf = (html) => html.split('<details class="bug-group"').slice(1)
  .map((g) => {
    const text = (s) => s.replace(/<!-- -->/g, "").replace(/<[^>]+>/g, " ")
      .replace(/\s+/g, " ").trim();
    const end = g.indexOf("</summary>");
    return { open: g.startsWith(' open=""'), name: /<b>(.*?)<\/b>/.exec(g)[1],
      head: text(g.slice(g.indexOf("<summary>"), end)), body: text(g.slice(end)) };
  });
const problems = (list) => renderToString(
  <ProblemsView openSpec={noop} problems={list} />);
const questions = (tab) => renderToString(
  <QuestionsView openSpec={noop} initialTab={tab} />);

adoptMapExport({ nodes: TREE });
const byModule = groupsOf(problems(PROBLEMS));
// verifies: REQ-VIEWER-1167#CASE-1
test("modules: problems sit under the architecture requirement above them",
  byModule.map((g) => g.name).join("|") === "Payments|Cart 2|Cart 10|No module"
    && byModule[1].head.endsWith("WARN 1 REVIEW 1")
    && byModule[1].body.includes("REQ-CART-4")
    && !byModule[1].body.includes("REQ-PAY-5")
    && byModule[2].body.includes("ARCH-CART-10")
    && byModule[3].body.includes("SYS-SHOP-1"));
// verifies: REQ-VIEWER-1167#CASE-2
test("modules: only a group holding an ERROR starts open, and it is first",
  byModule.map((g) => g.open).join() === "true,false,false,false"
    && groupsOf(problems(PROBLEMS.slice(1, 2)))[0].open);
const asked = groupsOf(questions("all"));
// verifies: REQ-VIEWER-1167#CASE-3
test("modules: questions of every origin are grouped and counted by priority",
  asked.map((g) => g.name).join("|") === "Cart 2|Cart 10|Payments"
    && asked[0].head.endsWith("high 1 low 1") && asked[1].head.endsWith("high 1")
    && asked[1].body.includes("Who empties the cart?")
    && asked[2].head.endsWith("medium 1"));
// verifies: REQ-VIEWER-1167#CASE-3
test("modules: a priority tab keeps only the modules with a question there",
  groupsOf(questions("low")).map((g) => g.name).join() === "Cart 2"
    && groupsOf(questions("low"))[0].head.endsWith("low 1"));
const printed = groupsOf(renderToString(<ModuleGroups print order={["WARN"]}
  rows={["REQ-CART-4", "REQ-PAY-5"].map((id) => ({ key: id, id,
    marks: { WARN: 1 }, node: id }))} />));
// verifies: REQ-VIEWER-1167#CASE-6
test("modules: printed, every group is open",
  printed.length === 2 && printed.every((g) => g.open));

// What a press of the button leads to; the first press opens every group.
const pressed = (openAll) => renderToString(<ModuleGroups order={["WARN"]}
  initialOpenAll={openAll} rows={["REQ-CART-4", "REQ-PAY-5"].map((id) => ({
    key: id, id, marks: { WARN: 1 }, urgent: id === "REQ-PAY-5", node: id }))} />);
// verifies: REQ-VIEWER-1167#CASE-2
test("modules: one button opens every group, then closes every group",
  groupsOf(pressed(true)).every((g) => g.open) && pressed(true).includes("Collapse all")
    && groupsOf(pressed(false)).every((g) => !g.open)
    && pressed(false).includes("Expand all"));

// ---- two system needs or more: they are the modules ------------------------
const sys = (id, title, up = []) => node(id, title, { level: "system", satisfies: up });
const arch = (id, title, up) => node(id, title, { level: "architecture", satisfies: up });
const code = (id, up, signal = "untested") => node(id, id,
  { level: "code", satisfies: [up], risks: [{ signal }] });
const NEEDS = [
  sys("SYS-ROOT-1", "The shop"), sys("SYS-SELL-2", "Selling", ["SYS-ROOT-1"]),
  sys("SYS-SHIP-3", "Shipping", ["SYS-ROOT-1"]),
  arch("ARCH-CART-4", "Cart", ["SYS-SELL-2"]), arch("ARCH-PAY-5", "Payments", ["SYS-SELL-2"]),
  arch("ARCH-BOX-6", "Boxes", ["SYS-SHIP-3"]), arch("ARCH-LOOSE-7", "Loose", []),
  code("REQ-CART-8", "ARCH-CART-4"), code("REQ-PAY-9", "ARCH-PAY-5", "unimplemented"),
  code("REQ-BOX-10", "ARCH-BOX-6"), code("REQ-LOOSE-11", "ARCH-LOOSE-7"),
];
adoptMapExport({ nodes: NEEDS });
const byNeed = groupsOf(problems()); // the page's own list, in its own order
// verifies: REQ-VIEWER-1167#CASE-7
test("modules: with two needs, rows sit under the nearest one, never the root",
  byNeed.map((g) => g.name).join("|") === "Selling|Loose|Shipping|The shop"
    && byNeed[0].head.endsWith("ERROR 1 WARN 4")
    && byNeed[1].body.includes("REQ-LOOSE-11")
    // the root's group holds only the root's own row
    && byNeed[3].head.endsWith("WARN 1") && byNeed[3].body.includes("SYS-ROOT-1"));
// verifies: REQ-VIEWER-1167#CASE-7
test("modules: inside a need the ERROR is listed before the WARN",
  byNeed[0].body.indexOf("REQ-PAY-9") >= 0
    && byNeed[0].body.indexOf("REQ-PAY-9") < byNeed[0].body.indexOf("REQ-CART-8"));
// verifies: REQ-VIEWER-1167#CASE-1
test("modules: a root over one need, or needs with nothing below, change nothing",
  [NEEDS.filter((r) => !["SYS-SHIP-3", "ARCH-BOX-6", "REQ-BOX-10"].includes(r.id)),
    [...TREE, sys("SYS-IDLE-9", "Idle")]]
    .every((reqs) => {
      const id = reqs.find((r) => r.level === "code").id;
      return moduleFinder(reqs)(id).key.startsWith("ARCH-CART-");
    }));

adoptMapExport({ nodes: AREAS });
// verifies: REQ-VIEWER-1167#CASE-4
test("modules: with no levels, two areas are the modules",
  groupsOf(problems(AREAS.map((r) => problem(r.id, "WARN"))))
    .map((g) => g.name).join() === "CART,PAY"
    && groupsOf(questions("all")).map((g) => g.name).join() === "CART,PAY");
adoptMapExport({ nodes: AREAS.slice(0, 1) });
const flat = problems([problem("PAY-1", "WARN")]) + questions("all");
// verifies: REQ-VIEWER-1167#CASE-5
test("modules: a map that names no modules keeps the plain list",
  !flat.includes("bug-group") && !flat.includes("Expand all")
    && flat.includes("PAY-1") && flat.includes("Is it so?"));

// verifies: REQ-VIEWER-1167#CASE-4
test("modules: a satisfies cycle or an unknown id does not break the grouping", (() => {
  const loop = [node("ARCH-A-1", "A", { level: "architecture", satisfies: ["REQ-B-2"] }),
    node("REQ-B-2", "B", { level: "code", satisfies: ["ARCH-A-1"] })];
  const find = moduleFinder(loop) || (() => null);
  return groupByModule([{ id: "GONE-9", marks: {} }, { id: "REQ-B-2", marks: {} }], find)
    .reduce((n, g) => n + g.rows.length, 0) === 2;
})());
test("modules: the new words are translated", Boolean(RO["No module"] && DE["No module"]));
adoptMapExport({ nodes: json.nodes.map(adaptNode), health: null });

// ---- every page fits a phone's width ---------------------------------------
const css = readFileSync(resolve(process.cwd(), "src/styles/app.css"), "utf8");
/** The rules inside every `@media (max-width: Npx)` block, joined. */
const upTo = (px) => css.split(`@media (max-width: ${px}px) {`).slice(1).map((b) => {
  let depth = 1;
  let i = 0;
  while (depth && i < b.length) { depth += { "{": 1, "}": -1 }[b[i]] || 0; i++; }
  return b.slice(0, i - 1);
}).join("\n");
const [narrow, phone] = [upTo(820), upTo(600)];
// verifies: REQ-VIEWER-1168#CASE-1
test("phone: the shell and the Explorer are one column no wider than the screen",
  [".app", ".body", ".explorer"].every((c) => narrow.includes(
    `${c} { grid-template-columns: minmax(0, 1fr);`)));
// verifies: REQ-VIEWER-1168#CASE-2
test("phone: the tab bar wraps and the top bar gives way",
  narrow.includes(".tabbar, .tab-legend { flex-wrap: wrap; }")
    && /\.search \{[^}]*min-width: 0/.test(narrow)
    && phone.includes(".brand .wm, .repo { display: none; }"));
// verifies: REQ-VIEWER-1168#CASE-2
test("phone: a long word breaks in a Report table and in a requirement's code",
  /\.rep-table td \{[^}]*overflow-wrap: anywhere/.test(phone)
    && /\.spec code \{[^}]*overflow-wrap: anywhere/.test(css));
// verifies: REQ-VIEWER-1168#CASE-3
test("chart: a chart measured while it is hidden keeps its width",
  measured(560, 0) === 560 && measured(560, 312.4) === 312);
const drawn = renderToString(<QuestionChart
  split={[{ prio: "low", confirmed: 151, other: 23 }]} />);
const bars = [...drawn.matchAll(/<rect x="([\d.]+)" y="\d+" width="([\d.]+)"/g)]
  .map((m) => Number(m[1]) + Number(m[2]));
// verifies: REQ-VIEWER-1168#CASE-3
test("phone: the questions chart leaves its end label room",
  drawn.includes('<svg width="560"') && Math.round(Math.max(...bars)) === 560 - 136);
