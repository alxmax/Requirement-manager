// tested-by: REQ-VIEWER-1170 @unit
/* Render smoke test, part: the viewer without a mouse, on a phone, and what
   it remembers. */
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { renderToString } from "react-dom/server";

import App from "../../src/App.jsx";
import { moveHit, treeKey } from "../../src/lib/keys.js";
import { buildHierarchy, flattenTree } from "../../src/lib/tree.js";
import { readTheme, storeTheme } from "../../src/lib/theme.js";
import { pressable } from "../../src/lib/ui.jsx";
import { ProblemsEmpty } from "../../src/views/problems/ProblemsPanels.jsx";
import { translate } from "../../src/lib/i18n.jsx";
import { test } from "./harness.jsx";

const html = renderToString(<App />);
// verifies: REQ-VIEWER-1170#CASE-1
test("keys: every page in the rail is a button, and one is current",
  (html.match(/<button[^>]*class="nav-item/g) || []).length >= 6
    && !/<div[^>]*class="nav-item/.test(html)
    && (html.match(/aria-current="page"/g) || []).length === 1);

const rows = [
  { id: "A", depth: 0, hasChildren: true, expanded: true },
  { id: "B", depth: 1, hasChildren: true, expanded: false },
  { id: "C", depth: 1, hasChildren: false },
];
const does = (id, key) => JSON.stringify(treeKey(rows, id, key));
// verifies: REQ-VIEWER-1170#CASE-2
test("keys: the outline has one tab stop and follows the arrows",
  (html.match(/role="treeitem"[^>]*tabindex="0"/gi) || []).length === 1
    && does("A", "ArrowDown") === '{"select":"B"}'
    && does("A", "ArrowUp") === "null"
    && does("B", "ArrowRight") === '{"toggle":"B"}'
    && does("A", "ArrowRight") === '{"select":"B"}'
    && does("C", "ArrowLeft") === '{"select":"A"}'
    && does("A", "ArrowLeft") === '{"toggle":"A"}'
    && does("A", "End") === '{"select":"C"}'
    && does("C", "Home") === '{"select":"A"}'
    && does("A", "x") === "null");

const nested = ["T-1", "T-2", "T-3"].map((id, i, all) => (
  { id, level: "code", satisfies: i ? [all[i - 1]] : [] }));
const filtered = flattenTree(buildHierarchy(nested), { expanded: {},
  keep: { "T-1": "context", "T-2": "context", "T-3": "match" } });
// verifies: REQ-VIEWER-1170#CASE-2
test("keys: under a filter, where no row closes, Left steps out of an open row",
  JSON.stringify(treeKey(filtered, "T-2", "ArrowLeft")) === '{"select":"T-1"}'
    && treeKey(filtered, "T-1", "ArrowLeft") === null);

// verifies: REQ-VIEWER-1170#CASE-3
test("keys: the search arrows wrap over the hits",
  moveHit("ArrowDown", 0, 3) === 1 && moveHit("ArrowDown", 2, 3) === 0
    && moveHit("ArrowUp", 0, 3) === 2 && moveHit("a", 1, 3) === 1
    && /<input[^>]*role="combobox"/.test(html));

let ran = 0;
const row = pressable(() => { ran += 1; });
const press = (key, inner) => {
  const self = {};
  row.onKeyDown({ key, target: inner ? {} : self, currentTarget: self,
    preventDefault() {} });
};
press("Enter"); press(" "); press("x"); press("Enter", true);
// verifies: REQ-VIEWER-1170#CASE-4
test("keys: a listed row answers Enter and Space, not a key inside it",
  ran === 2 && row.tabIndex === 0 && row.role === "button");

const css = readFileSync(resolve(process.cwd(), "src/styles/app.css"), "utf8");
// verifies: REQ-VIEWER-1170#CASE-5
test("keys: below 820px the rail stays, as a wrapped strip",
  !/\.rail \{ display: none/.test(css)
    && /\.rail \{ flex-flow: row wrap/.test(css));

const kept = {};
globalThis.window = { localStorage: {
  getItem: (k) => kept[k] ?? null, setItem: (k, v) => { kept[k] = v; } } };
const first = readTheme();
storeTheme("dark");
const second = readTheme();
globalThis.window = { get localStorage() { throw new Error("blocked"); } };
storeTheme("dark");
const blocked = readTheme();
delete globalThis.window;
// verifies: REQ-VIEWER-1170#CASE-6
test("theme: a choice survives a reload, and blocked storage is light",
  first === "light" && second === "dark" && blocked === "light");

const t = (s, p) => translate("en", s, p);
const empty = (elsewhere) => renderToString(
  <ProblemsEmpty filter="ALL" t={t} elsewhere={elsewhere} />);
// verifies: REQ-VIEWER-1170#CASE-7
test("problems: an empty All names what the other tabs hold",
  empty({ d: 7, b: 36 }).includes("7 design suggestions, 36 bugs")
    && !empty({ d: 0, b: 0 }).includes("In their own tabs"));
