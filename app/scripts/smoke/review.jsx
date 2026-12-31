// tested-by: ARCH-REVIEWUI-082
// tested-by: REQ-REVIEWUI-1182
// tested-by: REQ-REVIEWUI-1183
// tested-by: REQ-REVIEWUI-1184
// tested-by: REQ-REVIEWUI-1185
// tested-by: REQ-REVIEWUI-1186
// tested-by: REQ-REVIEWUI-1187
// tested-by: REQ-REVIEWUI-1188
// tested-by: REQ-REVIEWUI-1197
// tested-by: REQ-REVIEWUI-1221
/* Render smoke test, part: the review UI. Swaps the dataset and puts it back. */
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { renderToString } from "react-dom/server";
import { adoptMapExport, REQUIREMENTS, REQ_BY_ID } from "../../src/lib/data.js";
import { adaptNode } from "../../src/lib/loadData.js";
import NextApp from "../../src/next/NextApp.jsx";
import { areasOf, casesOf, changesSince, inboxItems } from "../../src/next/model.js";
import { clauseChanges, foldCases, stepsOf } from "../../src/next/diff.js";
import { answerText, readQuestion } from "../../src/next/questions.js";
import { Prose } from "../../src/next/text.jsx";
import { requestFor } from "../../src/next/assistant.js";
import { openPlanCount } from "../../src/views/RoadmapView.jsx";
import { json, test } from "./harness.jsx";

const rev = (n, status, added, removed = []) => ({ rev: n, commit: "c" + n,
  date: "2026-12-0" + n, subject: "edit " + n, status, hash: "h" + n, added, removed });
const history = (confirmed, ...revisions) => ({ available: true, revisions, confirmed,
  commits: revisions.length, trail_end: null, uncommitted: false });
const node = (id, more = {}) => adaptNode({ id, title: "Title of " + id, status: "confirmed",
  contract: ["It `pays` once."], accept: "", members: [], ...more });
const adopt = (nodes, more = {}) => adoptMapExport({ nodes, ...more });
const show = (route) => renderToString(<NextApp initialRoute={route} />);

{
  const kids = (n) => Array.from({ length: n }, (_, i) => ({ id: "PAY-1" + i }));
  const ask = (made, codeless = false) =>
    requestFor(node("PAY-1"), { file: "requirements/PAY.md", made, codeless });
  // verifies: REQ-REVIEWUI-1221#CASE-1
  test("review: the request for an assistant says what to report for each rule",
    ["requirements/PAY.md, requirement PAY-1.", "yes, partly or no", "line of the code",
      'or "no test"', "any setting"].every((s) => ask([]).includes(s))
    && !ask([]).includes("under it"));
  // verifies: REQ-REVIEWUI-1221#CASE-3
  test("review: the request counts the requirements under one, and names a short list",
    ask(kids(2)).includes("under it: 2") && ask(kids(2)).includes("(PAY-10, PAY-11)")
    && ask(kids(13)).includes("under it: 13") && !ask(kids(13)).includes("PAY-10"));
  // verifies: REQ-REVIEWUI-1221#CASE-4
  test("review: the request for a need asks what covers it, and for no code",
    ask(kids(2), true).includes("under it cover it") && !/line|Code/.test(ask(kids(2), true)));
  // verifies: REQ-REVIEWUI-1221#CASE-2
  adopt([node("PAY-1", { status: "draft" }),
    node("PAY-2", { status: "draft", contract: ["TODO: one obligation this capability owes"] })]);
  const offers = (id) => show({ view: "req", id }).includes("Have an assistant check it");
  test("review: a draft with only a TODO rule offers no check", offers("PAY-1") && !offers("PAY-2"));
}

const OLD = "A discount above 50 percent is refused.";
const NEW = "A discount above 30 percent is refused.";
const edited = node("PAY-1", { status: "draft", contract: [NEW],
  accept: "CASE-1 - pays\n  Given  an order\n  Then   it is paid\n\nCASE-2 - refuses\n  Then   no",
  members: [{ role: "implements", loc: "src/pay.py:3" }] });
const fresh = node("PAY-2", { status: "draft" });
const revisions = {
  "PAY-1": history({ rev: 1, date: "2026-12-01", commit: "c1" },
    rev(1, "confirmed", [OLD]), rev(2, "draft", [NEW], [OLD])),
  "PAY-2": history(null, rev(3, "draft", ["It `pays` once."])),
};
const evidence = { "PAY-1": { file: "requirements/PAY.md",
  code: [{ loc: "src/pay.py:3", name: "pay", text: "def pay():\n    return LIMIT", more: 0 }],
  tests: { "CASE-1": [{ name: "test_pays_once", loc: "tests/test_pay.py:9" }] } } };

adopt([fresh, edited], { revisions, evidence });
{
  // verifies: REQ-REVIEWUI-1182#CASE-1
  const items = inboxItems();
  test("review: a changed draft comes before a new one, each in its group",
    items.map((i) => i.id + ":" + i.g).join() === "PAY-1:edited,PAY-2:fresh");
  // verifies: ARCH-REVIEWUI-082#CASE-1
  const home = show({ view: "inbox" });
  test("review: the page opens on what needs the reader",
    home.includes("2 things need you") && home.includes("then the text changed"));
  // verifies: REQ-REVIEWUI-1187#CASE-1
  const names = ["Everything waiting", "To confirm again", "New, to confirm", "Questions", "Tests",
    "All requirements", "Roadmap", "Report", "Problems", "Questions", "Commands"];
  test("review: every screen is named in the menu, with nothing to open first",
    names.every((n) => home.includes(`<span>${n}</span>`)) && !home.includes("<span>Blocked</span>"));
  // verifies: REQ-REVIEWUI-1187#CASE-3
  const tile = (name) => (new RegExp(`<span>${name}</span>(?:<b>(\\d+)</b>)?</button>`).exec(home) || [])[1];
  const allTab = (view) => (/>All<[^>]*>\s*(\d+)</.exec(show({ view })) || [])[1];
  test("review: the menu counts problems and text checks as their screens do",
    tile("Problems") !== undefined && tile("Problems") === allTab("problems")
    && tile("Text checks") !== undefined && tile("Text checks") === allTab("questions"));
  test("review: the roadmap has a number, the report and the commands have none",
    tile("Roadmap") === String(openPlanCount())
    && tile("Report") === undefined && tile("Commands") === undefined);
  // verifies: REQ-REVIEWUI-1187#CASE-2
  const part = show({ view: "changed" });
  test("review: a list in the menu holds its own items and is marked",
    part.includes("Title of PAY-1") && !part.includes("Title of PAY-2")
    && /aria-current="page"[^>]*>.{0,900}?<span>To confirm again<\/span>/s.test(part));
  // verifies: REQ-REVIEWUI-1184#CASE-1
  const [line, ...rest] = clauseChanges([OLD], [NEW]);
  const marked = (op) => line.parts.filter((p) => p.op === op).map((p) => p.text).join();
  test("review: one changed number is one edited line with that number marked",
    !rest.length && line.tag === "Edited" && marked("-") === "50" && marked("+") === "30");
  const seen = (html) => html.replace(/<[^>]+>/g, "");
  test("review: an old and a new last word do not run together",
    seen(renderToString(<Prose parts={clauseChanges(["the total is 50"], ["the total is 70"])[0].parts} />))
      === "the total is 50 70");
  // verifies: REQ-REVIEWUI-1183#CASE-1
  const page = show({ view: "req", id: "PAY-1" });
  test("review: text, code and tests share one screen",
    page.includes("return LIMIT") && page.includes("No test is tied to this case")
    && page.includes("Cases with a test: 1 of 2."));
}
adopt([fresh, edited], { revisions });
{
  // verifies: REQ-REVIEWUI-1183#CASE-2
  const page = show({ view: "req", id: "PAY-1" });
  test("review: a page without evidence names the command and accuses no case",
    page.includes("sync --open") && !page.includes("No test is tied"));
  // the map counted the cases, so "tied to the whole requirement" would be false
  adopt([node("PAY-1", { accept: "CASE-1 - a\n  Then   x\n\nCASE-2 - b\n  Then   y",
    clauses: 2, covered: 1, members: [{ role: "tested-by", loc: "tests/test_pay.py:9" }] })]);
  const counted = show({ view: "req", id: "PAY-1" });
  test("review: a page without evidence still says how many cases have a test",
    counted.includes("Cases with a test: 1 of 2.") && !counted.includes("tied to the whole")
    && !counted.includes("No test is tied"));
}
{
  // a parent with no code of its own: what the page says is what the gate says
  const kid = node("PAY-2", { satisfies: ["PAY-1"] });
  const says = (more, extra) => {
    adopt([node("PAY-1", more), kid], extra);
    return show({ view: "req", id: "PAY-1" });
  };
  const asked = "No code points to it, and the gate asks for that.", fine = "No code of its own.";
  const stops = { evidence: { "PAY-1": { file: "a.md", hash: "h", stops: ["No code points to it."] } } };
  test("review: a parent whose missing code stops the gate is not told that all is well",
    says({ risks: [{ signal: "unimplemented", advice: "" }] }).includes(asked)
    && says({ status: "draft" }, stops).includes(asked)
    && says({ layer: "need", level: "system" }).includes(fine));
  // a need or an aggregate owes no code, so its question names none
  const told = (more, extra) => says({ status: "draft", ...more }, extra);
  const want = "Is this what you want?", does = "Does the code do what the text says?";
  test("review: a draft that owes no code is not asked whether the code does it",
    ["need", "aggregate"].every((layer) => told({ layer }).includes(want) && !told({ layer }).includes(does))
    && told({ layer: "feature" }).includes(does) && !told({ layer: "feature" }).includes(want));
  const stopped = (n) => { adopt([node("PAY-1")], { health: { score: 1, gate_errors: n } }); return show({ view: "inbox" }); };
  test("review: one gate error is one error",
    stopped(1).includes("The gate stops: 1 error.") && stopped(2).includes("The gate stops: 2 errors.")
    && stopped(0).includes("0 errors"));
  adoptMapExport({ health: null });
  // the gate asks for one parent, but the page shows what the files say
  adopt([node("PAY-1"), node("PAY-3"), node("PAY-2", { satisfies: ["PAY-1", "PAY-3"] })]);
  const link = (at, to) => show({ view: "req", id: at }).includes(`href="#/req/${to}"`);
  test("review: a requirement with two parents is on the page of both, and names both",
    link("PAY-1", "PAY-2") && link("PAY-3", "PAY-2") && link("PAY-2", "PAY-1") && link("PAY-2", "PAY-3"));
  // the one case of an atomic requirement comes as a single line
  const [one] = casesOf(node("PAY-3", { accept: "",
    acc: ["Scenario: a card pays Given  a card When   it is used Then   the bill, Given or not, is paid"] }));
  test("review: a scenario is a title and its steps, not one line",
    one.title === "a card pays" && one.steps.map(([w]) => w).slice(0, 3).join() === "Given,When,Then"
    && one.steps[0][1] === "a card" && casesOf(node("PAY-3", { acc: ["it pays"] }))[0].title === "it pays");
  // a title is somebody's text, and may hold a word longer than the screen
  const css = readFileSync(resolve(process.cwd(), "src/next/next.css"), "utf8");
  test("review: a long word in a title breaks in the links and in the area list",
    [".nx a.nx-link", ".nx-area-h .nx-h3"].every((s) => css.split(s + " {").slice(1)
      .some((x) => x.split("}")[0].includes("overflow-wrap: anywhere"))));
}
{
  const both = (rule, kase) => history({ rev: 1, date: "2026-12-01", commit: "c1" },
    rev(1, "confirmed", [OLD, kase(OLD)]),
    rev(2, "draft", [NEW, kase(NEW)], [OLD, kase(OLD)]));
  const tests = { "PAY-1": { ...evidence["PAY-1"],
    tests: { "AC-3": [{ name: "test_limit", loc: "tests/test_pay.py:12" }] } } };
  const text = (html) => html.replace(/<!-- -->|\u200b/g, "");
  // verifies: REQ-REVIEWUI-1188#CASE-1
  adopt([edited], { evidence: tests, revisions: { "PAY-1": both(OLD, (s) => "AC-3 " + s) } });
  const same = changesSince("PAY-1", 1), one = text(show({ view: "inbox" }));
  test("review: a case that repeats its rule is said once, with its test",
    same.rules.length === 1 && !same.cases.length && one.includes("Case 3 says the same.")
    && one.includes("test_limit") && one.includes("what it must do")
    && !one.includes("how that is checked"));
  // verifies: REQ-REVIEWUI-1188#CASE-2
  const gwt = (s) => `CASE-3 — a limit Given an order When it is paid Then ${s}`;
  adopt([edited], { evidence: tests, revisions: { "PAY-1": both(OLD, gwt) } });
  const two = changesSince("PAY-1", 1), page = text(show({ view: "inbox" }));
  test("review: a case with an example stands under its own heading, step by step",
    two.cases.length === 1 && page.includes("how that is checked")
    && stepsOf(two.cases[0].parts).map((s) => s.word).join() === ",Given,When,Then"
    && foldCases(two.rules, []).cases.length === 0);
}
adopt([fresh], { revisions: { "PAY-2": { available: false, reason: "shallow clone",
  revisions: [], confirmed: null } } });
{
  // verifies: REQ-REVIEWUI-1182#CASE-2
  const home = show({ view: "inbox" });
  test("review: without git history it gives the reason and claims nothing about confirmation",
    home.includes("shallow clone") && !home.includes("Nobody has confirmed"));
}
adopt([edited], { revisions: { "PAY-1": history({ rev: 1, date: "2026-12-01", commit: "c1" },
  rev(1, "confirmed", [OLD]), rev(2, "draft", ["Passing through."]),
  rev(3, "draft", [], ["Passing through."])) } });
{
  // verifies: REQ-REVIEWUI-1184#CASE-2
  const { rules, cases } = changesSince("PAY-1", 1);
  test("review: a clause that came and went is no change", !rules.length && !cases.length);
}
{
  const tree = [node("ROOT")];
  for (let i = 0; i < 6; i++) {
    tree.push(node("A-" + i, { satisfies: ["ROOT"] }), node("B-" + i, { satisfies: ["A-" + i] }));
  }
  adopt(tree);
  // verifies: REQ-REVIEWUI-1185#CASE-1
  const areas = areasOf();
  const ids = areas.flatMap((a) => (a.head ? [a.head] : []).concat(a.sets.flat())).map((r) => r.id);
  test("review: one root opens into its children, and nothing is lost or doubled",
    areas.length === 7 && ids.length === tree.length && new Set(ids).size === tree.length);
  adopt([...tree, node("LOOP-1", { satisfies: ["LOOP-2"] }), node("LOOP-2", { satisfies: ["LOOP-1"] })]);
  test("review: two requirements that name each other as parent are still listed once",
    areasOf().flatMap((a) => a.sets.flat()).filter((r) => r.id.startsWith("LOOP")).length === 2);
  adopt([node("PAY-1"), node("PAY-2"), node("SHIP-1")]);
  // verifies: REQ-REVIEWUI-1185#CASE-2
  test("review: a corpus with no tree is grouped by its ids", areasOf().length === 2);
}
{
  const keyAt = (hash) => {
    adopt([node("PAY-1", { status: "draft" })], { revisions: {}, evidence: { "PAY-1": { file: "a.md", hash } } });
    return inboxItems()[0].key;
  };
  test("review: without git's history too, a changed text is a new item to handle",
    keyAt("one") === keyAt("one") && keyAt("one") !== keyAt("two"));
}
{
  // verifies: REQ-REVIEWUI-1197#CASE-1
  const plain = readQuestion("The code uses `(a) x`. Who pays? Options: (A) the buyer; (B) the shop, or (C) nobody. "
    + "Recommendation: B, because (A) may leave.");
  test("questions: the options and the recommended one come out of the text",
    plain.text === "Who pays?" && plain.around === "The code uses `(a) x`." && !plain.many
    && plain.options.map((o) => o.letter + o.best + o.text).join("|")
      === "Afalsethe buyer|Btruethe shop|Cfalsenobody" && plain.why.startsWith("B, because"));
  const both = readQuestion("Which part moves? A) one; B) two; C) none. Recomandare: A și B, separat.");
  test("questions: two recommended options can both be chosen",
    both.many && answerText(both.options.filter((o) => o.best), " now ") === "A) one; B) two — now");
  const form = readQuestion("**Does it run first?**\na) Yes: same. *(recommended)*\nb) No: later.\n*Default:* stays a).");
  test("questions: the decision form reads the same way",
    form.text === "Does it run first?" && form.options[0].best && form.options[1].text === "No: later"
    && form.notes === "*Default:* stays a).");
  const open = readQuestion("Is 30 right? Recommendation: write 30 in the rule.");
  test("questions: a recommendation without options is itself one, a note asks nothing",
    open.options.length === 1 && open.options[0].best && !readQuestion("The value was never measured.").asks);
  // verifies: REQ-REVIEWUI-1197#CASE-2
  adopt([node("PAY-1", { verify: ["Who pays? (a) the buyer (b) the shop", "Observed (audit, bug): no"] }),
    node("PAY-2", { status: "draft", verify: ["Why 30?"] }), node("PAY-3", { status: "deprecated", verify: ["Old?"] })]);
  const items = inboxItems().filter((i) => i.g === "ask");
  const page = show({ view: "ask" });
  test("questions: a list of their own, one item each, with options, a field and Send",
    items.map((i) => i.id + i.q).join("|") === "PAY-2Why 30?|PAY-1Who pays? (a) the buyer (b) the shop"
    && (page.match(/type="radio"/g) || []).length === 3 && page.includes("<textarea")
    && page.includes(">Send<") && !show({ view: "open" }).includes("Who pays"));
}
{
  // tested-by: REQ-REVIEWUI-1207
  // verifies: REQ-REVIEWUI-1207#CASE-1
  const said = "One question about it is still open.", ev = { evidence: { "PAY-2": { file: "a.md", hash: "h" } } };
  const agree = (html) => /<button[^>]*>I agree, confirm it</.exec(html)[0];
  adopt([node("PAY-2", { status: "draft", verify: ["Why 30?"] })], ev);
  const pages = () => [show({ view: "unconfirmed" }), show({ view: "req", id: "PAY-2" })];
  test("questions: a draft's open question stands beside its yes, which still works",
    pages().every((html) => html.includes(said) && html.includes("Why 30?") && !agree(html).includes("disabled")));
  // verifies: REQ-REVIEWUI-1207#CASE-2
  const kept = globalThis.window, key = inboxItems().find((i) => i.q).key;
  globalThis.window = { localStorage: { getItem: () => JSON.stringify([key]), setItem() {} } };
  const answered = pages();
  globalThis.window = kept;
  adopt([node("PAY-2", { status: "draft" })], ev);
  test("questions: an answered question, or none, leaves nothing to say",
    [...answered, ...pages()].every((html) => agree(html) && !html.includes(said)));
}
adoptMapExport({ ...json, nodes: json.nodes.map(adaptNode) });
{
  // verifies: REQ-REVIEWUI-1186#CASE-1
  const views = ["roadmap", "questions", "problems", "report", "commands"].map((view) => [view, show({ view })]);
  const bad = views.filter(([, html]) => !html.includes("nx-nav") || !html.includes("nx-legacy")
    || html.length < 4000).map(([v]) => v);
  test("review: every reused view renders beside the menu " + bad.join(), !bad.length);
  const all = show({ view: "all" });
  const ids = areasOf().flatMap((a) => (a.head ? [a.head] : []).concat(a.sets.flat()));
  test("review: this corpus is split with every requirement in one area",
    ids.length === REQUIREMENTS.length && all.includes("nx-area"));
  const broken = REQUIREMENTS.filter((r) => {
    try { return !show({ view: "req", id: r.id }).includes(r.id); } catch { return true; }
  });
  test("review: every requirement of this corpus renders", !broken.length && !!REQ_BY_ID);
}
