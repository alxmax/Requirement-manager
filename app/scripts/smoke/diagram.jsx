// tested-by: ARCH-DIAGRAM-084
// tested-by: REQ-DIAGRAM-1211
// tested-by: REQ-DIAGRAM-1212
// tested-by: REQ-DIAGRAM-1213 @unit
/* Render smoke test, part: a requirement's diagram. The board itself needs a
 * browser; `smoke_board.mjs` drives it in one. */
import { renderToString } from "react-dom/server";
import { DIAGRAMS, adoptMapExport } from "../../src/lib/data.js";
import { adaptNode } from "../../src/lib/loadData.js";
import { saveDiagram } from "../../src/next/confirmFile.js";
import { Diagram } from "../../src/next/Diagram.jsx";
import {
  INKS, MAX_BOXES, SHAPES, SIZES, blank, bounds, fromSvg, isBlank, shapes, simpler, toSvg, valid,
} from "../../src/next/drawing.js";
import { json, test } from "./harness.jsx";

const box = (id, x, t = id) => ({ id, x, y: 0, w: 180, h: 70, t });
const model = { ...blank(),
  boxes: [box("b1", 0, 'Shop & <bar> "x"\ntakes the order'), { ...box("b2", 300, "Payment"), c: Object.keys(INKS)[1] }],
  links: [{ id: "l1", a: "b1", b: "b2" }], notes: [{ id: "n1", x: 0, y: 150, t: "a note" }],
  inks: SHAPES.map((kind, i) => ({ id: "i" + i, kind, c: Object.keys(INKS)[0], w: SIZES[0], pts: [[9, 200], [80, 240]] })) };
const other = '<svg xmlns="http://www.w3.org/2000/svg"><rect/></svg>';

export async function diagramChecks() {
  const svg = toSvg(model);
  // verifies: REQ-DIAGRAM-1212#CASE-1
  test("diagram: a file opened and saved unchanged is the same file",
    JSON.stringify(fromSvg(svg)) === JSON.stringify(model) && toSvg(fromSvg(svg)) === svg
    && fromSvg(svg.replace("<svg", '<svg data-text="ab"')) !== null);
  test("diagram: text reaches the file as text",
    !svg.includes("<bar>") && svg.includes("&lt;bar&gt;") && !toSvg({ ...blank(), boxes: [box("b", 0, "a\u0001b")] }).includes("\u0001"));
  // verifies: REQ-DIAGRAM-1212#CASE-2
  const boxes = Array.from({ length: MAX_BOXES + 1 }, (_, i) => box("b" + i, i * 200));
  test("diagram: eleven boxes are a drawing and twelve are not",
    valid({ ...blank(), boxes: boxes.slice(1) }) && !valid({ ...blank(), boxes }));
  // verifies: REQ-DIAGRAM-1212#CASE-3
  const held = (m) => fromSvg(other.replace("<rect/>", `<metadata>${JSON.stringify(m)}</metadata>`));
  test("diagram: a file from elsewhere, or from a later version, is not edited",
    fromSvg(other) === null && held({ ...blank(), v: 2 }) === null && isBlank(held(blank()))
    && held({ ...model, links: [{ id: "l", a: "b1", b: "gone" }] }) === null
    && held({ ...model, boxes: [{ ...box("b1", 0), id: '"><script>' }] }) === null);
  test("diagram: everything drawn lies inside the picture",
    shapes(model).length === 9 && bounds(model)[0] === -30 && bounds(model)[2] === 540);
  const wave = Array.from({ length: 400 }, (_, i) => [i, Math.round(Math.sin(i / 40) * 50)]);
  test("diagram: a pen stroke keeps its ends and a tenth of its points",
    simpler(wave).length < 60 && simpler(wave)[0] === wave[0] && simpler(wave).at(-1) === wave[399]);

  const r = { id: "ARCH-X-1", title: "Orders", level: "architecture" };
  const show = (own) => renderToString(<Diagram r={{ ...r, ...own }} />);
  const evidence = { "ARCH-X-1": { file: "a.md", hash: "t1" } };
  const adopt = (diagrams) => adoptMapExport({ evidence, diagrams });
  // verifies: REQ-DIAGRAM-1213#CASE-1
  adopt({});
  test("diagram: a page no engine serves offers no drawing", show() === "");
  adopt({ "ARCH-X-1": { svg, hash: "h1", old: true } });
  const seen = show();
  // verifies: REQ-DIAGRAM-1211#CASE-2
  test("diagram: shown as an image, named an illustration, and old when it is",
    seen.includes('src="data:image/svg+xml') && !seen.includes("<svg") && seen.includes("Only an illustration")
    && seen.includes("changed after this drawing") && !seen.includes("Edit the diagram"));
  globalThis.window.__REQMAP_SERVER__ = "tok";
  test("diagram: the served page edits it", show().includes("Edit the diagram"));
  // verifies: REQ-DIAGRAM-1211#CASE-3
  adopt({ "ARCH-X-1": { svg: other, hash: "h1", old: false } });
  test("diagram: one from another program is only shown",
    show().includes("another program") && !show().includes("Edit the diagram"));
  // verifies: REQ-DIAGRAM-1213#CASE-2
  adopt({});
  test("diagram: offered to every rung but the code one",
    show().includes("Add a diagram") && show({ level: "system" }).includes("Add a diagram")
    && show({ level: adaptNode({ id: "X", title: "x" }).level }).includes("Add a diagram")
    && show({ level: "code" }) === "");
  // verifies: REQ-DIAGRAM-1213#CASE-5
  const kept = globalThis.fetch, sent = [];
  let reply = { ok: true, json: async () => ({ hash: "h2" }) };
  globalThis.fetch = async (path, req) => { sent.push([path, JSON.parse(req.body)]); return reply; };
  await saveDiagram("ARCH-X-1", svg);
  test("diagram: a save names what the page read, and the page shows it",
    sent[0][0] === "/diagram" && sent[0][1].was === "" && sent[0][1].text === "t1"
    && DIAGRAMS["ARCH-X-1"].hash === "h2" && show().includes("Edit the diagram"));
  reply = { ok: true, json: async () => ({ why: "moved on" }) };
  const why = await saveDiagram("ARCH-X-1", "").then(() => "", (e) => e.message);
  const big = await saveDiagram("ARCH-X-1", "x".repeat(70000)).then(() => "", (e) => e.message);
  test("diagram: a refused save says why and changes nothing",
    why === "moved on" && big.includes("too large") && sent.length === 2 && DIAGRAMS["ARCH-X-1"].svg === svg);
  globalThis.fetch = kept;
  delete globalThis.window.__REQMAP_SERVER__;
  adoptMapExport({ ...json, nodes: json.nodes.map(adaptNode) });
}
