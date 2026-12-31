// tested-by: REQ-REVIEWUI-1231
// tested-by: REQ-REVIEWUI-1232
/* Render smoke test, part: the questions answered in one table, and the order of
 * all of them. Swaps the dataset and puts it back. */
import { renderToString } from "react-dom/server";
import { adoptMapExport, EVIDENCE } from "../../src/lib/data.js";
import { adaptNode } from "../../src/lib/loadData.js";
import NextApp from "../../src/next/NextApp.jsx";
import { sendAnswers } from "../../src/next/confirmFile.js";
import { inboxItems } from "../../src/next/model.js";
import { json, test } from "./harness.jsx";

const CLEAR = "**Does a hold end when the library shuts?**\na) Yes: it ends that day.\n"
  + "b) No: it moves to the next open day. *(recommended)*";
const evidence = {};
/* A requirement with one question; `source` is what the engine read out of it. */
const node = (id, q, { source = "the desk rules", ...more } = {}) => {
  evidence[id] = { file: "requirements/A.md", hash: "h", asks: [{ q, lines: ["- " + id], ...(source && { source }) }] };
  return adaptNode({ id, title: "Title of " + id, status: "confirmed", contract: ["One."],
    accept: "", members: [], verify: [q], ...more });
};
const adopt = (nodes, bugs = []) => adoptMapExport({ nodes, bugs, evidence });
const show = (route) => renderToString(<NextApp initialRoute={route} />);
const bug = (id, prio, ...reqs) => ({ id, prio, title: "t", reqs });
const asks = () => inboxItems().filter((i) => i.g === "ask");
const table = () => asks().filter((i) => i.table).map((i) => i.id).join();

{
  // verifies: REQ-REVIEWUI-1231#CASE-1
  adopt([node("LIB-1", CLEAR), node("LIB-2", CLEAR, { source: "" }),
    node("LIB-3", CLEAR.replace(" *(recommended)*", "")), node("LIB-4", CLEAR), node("LIB-5", CLEAR),
    node("LIB-6", CLEAR + "\n*Also decides:* [[LIB-NONE]] when it is free.")],
  [bug("B-1", "P2", "LIB-4"), bug("B-2", "P3", "LIB-5")]);
  test("ask table: only a sourced recommendation, with no urgent bug and no unknown id, is a row",
    table() === "LIB-5,LIB-1");
  // verifies: REQ-REVIEWUI-1231#CASE-2
  adopt([node("LIB-1", CLEAR), node("LIB-2", CLEAR + "\nc) It asks the reader.")]);
  const page = show({ view: "ask" }), row = page.slice(page.indexOf("<table"));
  test("ask table: both answers stand in words, and nothing is ticked",
    row.includes("it moves to the next open day") && row.includes("it ends that day") && row.includes("the desk rules")
    && (row.match(/type="checkbox"/g) || []).length === 3 && !row.includes("checked")
    && row.includes("See the 2 other answers") && /disabled[^>]*>Send the ticked answers \(0\)/.test(row));
  test("ask table: the inbox names the table instead of listing its rows",
    show({ view: "inbox" }).includes("Questions with a recommended answer: 2"));
}
{
  // verifies: REQ-REVIEWUI-1232#CASE-1
  const also = "Why 30?\n*Also decides:* [[LIB-1]] when it ends; [[LIB-2]] too.";
  adopt([node("LIB-1", "Why 1?"), node("LIB-2", "Why 2?", { status: "draft" }), node("LIB-3", also),
    node("LIB-4", "Why 4?"), node("LIB-5", "Why 5?")], [bug("B-1", "P3", "LIB-5"), bug("B-2", "P1", "LIB-4")]);
  test("questions: the worst bug first, then what settles the most, then drafts",
    asks().map((i) => i.id).join() === "LIB-4,LIB-5,LIB-3,LIB-2,LIB-1");
  test("questions: the card says which bug puts it first", show({ view: "ask" }).includes("B-2 (P1)"));
  // verifies: REQ-REVIEWUI-1232#CASE-2
  test("questions: a draft settled by a question of another requirement shows it before the yes",
    show({ view: "req", id: "LIB-2" }).includes("Why 30?"));
  adopt([node("LIB-1", "Why?\n*Also decides:* [[LIB-NONE]] too.")]);
  test("questions: an id that is not in the map is named",
    show({ view: "ask" }).includes("No requirement has the id LIB-NONE in this map."));
  // verifies: REQ-REVIEWUI-1232#CASE-3
  adopt(Array.from({ length: 20 }, (_, i) => node("LIB-" + (10 + i), "Why " + i + "?")));
  const page = show({ view: "ask" });
  test("questions: twelve are listed, with the number of all of them",
    page.includes("Why 11?") && !page.includes("Why 12?") && page.includes("Show all 20"));
}

export async function askTableChecks() {
  // verifies: REQ-REVIEWUI-1231#CASE-3
  const kept = globalThis.fetch, sizes = [];
  globalThis.window.__REQMAP_SERVER__ = "token";
  globalThis.fetch = async (_path, { body }) => {
    sizes.push(body.length);
    const { items } = JSON.parse(body);
    return { ok: true, json: async () => ({ items: items.map((i) => (
      i.id === "LIB-7" ? { why: "no" } : { line: "for " + i.id, hash: i.hash + "+" })) }) };
  };
  adopt([node("LIB-1", CLEAR), node("LIB-7", CLEAR)]);
  const rows = Array.from({ length: 90 }, (_, n) => (
    { id: n === 40 ? "LIB-7" : "LIB-1", lines: ["x".repeat(1500)], text: "b" }));
  const got = await sendAnswers(rows);
  globalThis.fetch = kept;
  delete globalThis.window.__REQMAP_SERVER__;
  test("ask table: many answers go in requests the engine accepts, and one refused stops no other",
    sizes.length === 3 && Math.max(...sizes) <= 1 << 16 && got.length === 90
    && got.filter((x) => x.why).length === 1 && got[40].why === "no" && got[89].line === "for LIB-1");
  test("ask table: a later request carries the text the earlier one left",
    EVIDENCE["LIB-1"].hash === "h+++");
  adoptMapExport({ ...json, nodes: json.nodes.map(adaptNode) });
}
adoptMapExport({ ...json, nodes: json.nodes.map(adaptNode) });
