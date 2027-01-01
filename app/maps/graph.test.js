import test from "node:test";
import assert from "node:assert/strict";
import { adaptNode } from "../src/lib/loadData.js";
import { caseResult, readReport, sourceLink } from "../src/lib/proof.js";
import { filesOf, focusOf, ringsOf } from "./graph.js";
import { buildGraph, impactOf, reviewOf, routeTo } from "../src/lib/impact.js";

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

// tested-by: REQ-IMPACT-1229
const code = (id, places = [], fields = {}) => adaptNode({
  id, status: "confirmed", level: "code",
  members: places.map((loc) => ({ role: "implements", loc })), ...fields,
});

// verifies: REQ-IMPACT-1229#CASE-1
test("Shared means exact file and line between confirmed code requirements", () => {
  const places = ["a.py:2", "b.py:5"];
  const graph = buildGraph([
    code("A", [...places, "a.py:2", "invalid"]), code("B", [...places, "a.py:2"]),
    code("C", ["a.py:3", "invalid"]), code("D", places, { status: "deprecated" }),
    code("E", places, { level: "architecture" }), code("F", places, { status: "draft" }),
    code("G", [], { members: [{ role: "tested-by", loc: "a.py:2" }] }),
  ]);
  assert.deepEqual(reviewOf(graph, "A").hints, [{ id: "B", locs: places }]);
  for (const id of ["C", "D", "E", "F", "G"]) assert.deepEqual(reviewOf(graph, id).hints, []);
  assert.equal(reviewOf(graph, "A").previous.size, 0);
});

// verifies: REQ-IMPACT-1229#CASE-2
test("Context comes from each confirmed parent and excludes self, missing and retired nodes", () => {
  const graph = buildGraph([
    code("A", [], { satisfies: ["P", "Q", "Q", "R", "unknown"], depends_on: ["P"] }),
    code("P"), code("Q"), code("R", [], { status: "deprecated" }),
    code("B", [], { depends_on: ["P", "Q", "R"] }),
    code("C", [], { depends_on: ["Q"], status: "deprecated" }),
    code("D", [], { depends_on: ["Q"], status: "draft" }),
  ]);
  const result = reviewOf(graph, "A");
  assert.deepEqual(result.hints, [{ id: "P", consumers: ["B"] }, { id: "Q", consumers: ["B"] }]);
  assert.deepEqual(result.levels, []);
  assert.deepEqual(result.missing, ["unknown"]);
  assert.equal(reviewOf(graph, "missing"), null);
});

// verifies: REQ-IMPACT-1229#CASE-3
test("A route explains the shortest chain in the direction of the declarations", () => {
  const graph = buildGraph([
    code("A", [], { depends_on: ["C"] }), code("B", [], { depends_on: ["A"] }),
    code("C", [], { depends_on: ["B"] }), code("D", [], { depends_on: ["C", "A"] }),
  ]);
  const result = reviewOf(graph, "A");
  assert.deepEqual(routeTo(result.previous, "C"), ["C", "B", "A"]);
  assert.deepEqual(routeTo(result.previous, "D"), ["D", "A"]);
});

// tested-by: REQ-PROOF-1230
const commit = "a".repeat(40);
const tests = [{ loc: "test.py:22", status: "passed" }];
const sample = { id: "A", case: "CASE-1", tests, status: "passed" };
const load = (cases = [sample], fields = {}) =>
  readReport({ results: { state: "current", commit, cases, ...fields } }, commit);

// verifies: REQ-PROOF-1230#CASE-2
test("A result needs a current commit, a matching case and all its test locations", () => {
  const valid = load();
  assert.equal(caseResult(valid, "A", "CASE-1", tests), "passed");
  assert.equal(caseResult(valid, "B", "CASE-1", tests), "No result");
  assert.equal(caseResult(valid, "A", "CASE-2", tests), "No result");
  assert.equal(caseResult(valid, "A", "CASE-1", []), "Unverified links");
  assert.equal(caseResult(valid, "A", "CASE-1", [{ loc: "wrong:22" }]), "Unverified links");
  for (const fields of [{ state: "old" }, { state: "edited" }, { state: "unstated" },
    { state: "unknown" }, { commit: "b".repeat(40) }]) assert.ok(load([sample], fields).error);
  assert.ok(readReport({ results: { cases: [], commit: null, state: "current" } }, null).error);
  assert.equal(caseResult(null, "A", "CASE-1", tests), null);
});

// verifies: REQ-PROOF-1230#CASE-3
test("Ambiguous, missing, inconsistent and repeated evidence cannot create a pass", () => {
  assert.ok(load([sample, sample]).error);
  assert.ok(load([null]).error);
  assert.ok(load([{ ...sample, tests: [null] }]).error);
  assert.ok(load([{ ...sample, tests: [...tests, ...tests] }]).error);
  for (const status of ["failed", "skipped", "unclear", "not in the report"]) {
    const pair = tests.concat({ loc: "other.py:1", status });
    assert.ok(load([{ ...sample, tests: pair }]).error);
    const report = load([{ ...sample, status, tests: pair }]);
    assert.equal(caseResult(report, "A", "CASE-1", pair), status);
    assert.equal(caseResult(report, "A", "CASE-1", tests), "Unverified links");
  }
});

// verifies: REQ-PROOF-1230#CASE-4
test("Source links pin a known GitHub revision and stay inside the repository", () => {
  const forge = "https://github.com/acme/demo";
  assert.equal(sourceLink(forge, commit, "src/x y#.py:12"),
    forge + "/blob/" + commit + "/src/x%20y%23.py#L12");
  for (const loc of ["../out:2", "src/../b:1", "C:\\b:1", "/b:1", "b:0", "b"])
    assert.equal(sourceLink(forge, commit, loc), null);
  assert.equal(sourceLink(forge, "main", "b:2"), null);
  assert.equal(sourceLink("https://github.com.example.com/a/b", commit, "b:2"), null);
});

// tested-by: REQ-EXPLORE-1233
// verifies: REQ-EXPLORE-1233#CASE-2
test("Trace preserves lines, directories and roles", () => {
  const r = code("A", ["a/x.py:1", "a/x.py:8", "b/x.py:3"]);
  r.members.push({ role: "tested-by", loc: "a/x.py:9" });
  assert.deepEqual(filesOf(r), [
    { role: "code", file: "a/x.py", items: ["a/x.py:1", "a/x.py:8"] },
    { role: "code", file: "b/x.py", items: ["b/x.py:3"] },
    { role: "tests", file: "a/x.py", items: ["a/x.py:9"] },
  ]);
  assert.deepEqual(filesOf(code("B")), []);
});

// verifies: REQ-EXPLORE-1233#CASE-3
test("Impact bounds rings without losing full routes or drawing disconnected nodes", () => {
  const depends = (id, parent) => code(id, [], { depends_on: [parent] });
  const review = reviewOf(buildGraph([
    code("A"), ...Array.from({ length: 30 }, (_, i) => depends("B" + i, "A")),
    depends("C", "B0"), depends("D", "C"), depends("E", "D"), depends("Z", "B29"),
  ]), "A");
  const rings = ringsOf(review, "A");
  assert.deepEqual(rings.map((ring) => ring.nodes.length), [11, 1, 1]);
  assert.equal(rings[2].nodes[0].parent, rings[1].nodes[0]);
  assert.equal(rings[1].nodes[0].parent, rings[0].nodes[0]);
  assert.equal(review.previous.size, 34);
  assert.deepEqual(routeTo(review.previous, "E"), ["E", "D", "C", "B0", "A"]);
  assert.deepEqual(routeTo(review.previous, "Z"), ["Z", "B29", "A"]);
});
