import test from "node:test";
import assert from "node:assert/strict";
import { adaptNode } from "../src/lib/loadData.js";
import { buildGraph, focusOf, impactOf } from "./graph.js";

// tested-by: REQ-MAPSPREVIEW-1226
// verifies: REQ-MAPSPREVIEW-1226#CASE-1
test("Focus counts locations by role and leaves the authored cases intact", () => {
  const r = adaptNode({
    id: "A", contract: ["One clause"], accept: "CASE-1\n  Given a value\n  Then keep it",
    members: [
      { role: "implements", loc: "src/a.cpp:10" },
      { role: "implements", loc: "src/a.cpp:21" },
      { role: "tested-by", loc: "tests/a.cpp:1" },
      { role: "other", loc: "notes.md" },
    ],
  });
  assert.deepEqual(focusOf(r), {
    rule: ["One clause"], docs: ["CASE-1 — Given a value Then keep it"],
    code: ["src/a.cpp:10", "src/a.cpp:21"], tests: ["tests/a.cpp:1"],
  });
  assert.match(r.gwt, /\n  Given/);
  assert.deepEqual(focusOf(adaptNode({ id: "B" })), { rule: [], docs: [], code: [], tests: [] });
});

// verifies: REQ-MAPSPREVIEW-1226#CASE-2
test("Trace follows satisfies independently of dependency edges", () => {
  const graph = buildGraph([
    { id: "P" }, { id: "Q" },
    { id: "C", satisfies: ["P", "Q", "P"], members: [{ role: "implements", loc: "a.py:1" }] },
    { id: "D", depends_on: ["P"] },
  ].map(adaptNode));
  assert.deepEqual([...graph.children.get("P")], ["C"]);
  assert.deepEqual([...graph.children.get("Q")], ["C"]);
  assert.deepEqual(focusOf(graph.byId.get("C")).code, ["a.py:1"]);
  assert.deepEqual(impactOf(graph, "P").levels, [["D"]]);
});

// verifies: REQ-MAPSPREVIEW-1226#CASE-3
test("Impact deduplicates a diamond, a cycle, repeated links and a self-link", () => {
  const graph = buildGraph([
    { id: "A", depends_on: ["Z", "A"] },
    { id: "B", depends_on: ["A", "A"] },
    { id: "C", deps: ["A"] },
    { id: "Z", depends_on: ["B", "C", "missing"] },
  ].map(adaptNode));
  const result = impactOf(graph, "A");
  assert.deepEqual(result.levels, [["B", "C"], ["Z"]]);
  assert.equal(result.previous.get("Z"), "B");
  assert.equal(result.previous.has("A"), false);
  assert.deepEqual(impactOf(graph, "missing").levels, []);
});

test("A long chain stays iterative and the shorter route wins", () => {
  const rows = Array.from({ length: 5000 }, (_, i) =>
    adaptNode({ id: String(i), depends_on: i ? [String(i - 1)] : [] }));
  rows.at(-1).deps.push("0");
  const { levels, previous } = impactOf(buildGraph(rows), "0");
  assert.equal(previous.size, 4999);
  assert.equal(levels.length, 4998);
  assert.equal(previous.get("4999"), "0");
});
