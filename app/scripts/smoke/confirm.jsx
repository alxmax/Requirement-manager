// tested-by: REQ-REVIEWUI-1190
/* Render smoke test, part: the confirmation the page writes into the files. */
import { adoptMapExport } from "../../src/lib/data.js";
import { adaptNode } from "../../src/lib/loadData.js";
import { confirmAll, forgetFolder, moveStatus, textHash } from "../../src/next/confirmFile.js";
import { json, test } from "./harness.jsx";

const block = (id, text, status = "draft") => `---\nid: ${id}\nstatus: ${status}   # mine\n---\n\n${text}\n\n`;

/** A folder on the disk `files`, as the browser hands one over. */
const folder = (files) => ({ name: "requirements", getFileHandle: async (name) => {
  if (!(name in files)) throw Object.assign(new Error(name), { name: "NotFoundError" });
  return {
    getFile: async () => ({ arrayBuffer: async () => new TextEncoder().encode(files[name]).buffer }),
    createWritable: async () => ({ write: async (t) => { files[name] = t; }, close: async () => {} }),
  };
} });

export async function confirmChecks() {
  test("confirm: the page hashes a text as the engine does",
    await textHash("\r\n# A\r\n\r\n- one\r\n") === "5ab384f0c0a5f6ae");
  // verifies: REQ-REVIEWUI-1190#CASE-1
  const two = (block("X-1", "# One\n- status: draft") + block("X-2", "# Two")).replace(/\n/g, "\r\n");
  const done = await moveStatus(two, "X-2", await textHash("# Two"),
    "draft", "confirmed");
  test("confirm: only the second status of a file moves, line endings kept",
    done.text === two.replace("id: X-2\r\nstatus: draft", "id: X-2\r\nstatus: confirmed")
    && done.text !== two);
  const kept = globalThis.window.showDirectoryPicker;
  const files = { "_map.json": "{}", "A.md": block("X-1", "# One"), "B.md": block("X-2", "# Two, edited"),
    "C.md": block("X-3", "# Three", "deprecated") };
  const before = { ...files };
  const hash = async (t) => textHash(t);
  adoptMapExport({ evidence: {
    "X-1": { file: "requirements/A.md", hash: await hash("# One") },
    "X-2": { file: "requirements/B.md", hash: await hash("# Two") },
    "X-3": { file: "requirements/C.md", hash: await hash("# Three") } } });
  // verifies: REQ-REVIEWUI-1190#CASE-3
  forgetFolder();
  globalThis.window.showDirectoryPicker = async () => folder({ "A.md": files["A.md"] });
  const wrong = await confirmAll(["X-1"]).then(() => "", (e) => e.message);
  globalThis.window.showDirectoryPicker = async () => {
    throw Object.assign(new Error("no"), { name: "AbortError" }); };
  const cancelled = await confirmAll(["X-1"]).then(() => "", (e) => e.name);
  test("confirm: a wrong folder and a cancelled choice write nothing",
    wrong.includes("requirements folder") && cancelled === "AbortError"
    && JSON.stringify(files) === JSON.stringify(before));
  // verifies: REQ-REVIEWUI-1190#CASE-2
  globalThis.window.showDirectoryPicker = async () => folder(files);
  const out = await confirmAll(["X-1", "X-2", "X-3"]);
  test("confirm: a text that moved on, or is no draft, is left alone with the reason",
    out.written.join() === "X-1" && files["A.md"].includes("status: confirmed   # mine")
    && files["B.md"] === before["B.md"] && files["C.md"] === before["C.md"]
    && out.refused[0].why.includes("read it again") && out.refused[1].why.includes("no longer the one"));
  // verifies: REQ-REVIEWUI-1190#CASE-4
  const undone = await confirmAll(["X-1"], "confirmed", "draft");
  test("confirm: undoing gives the file back as it was",
    undone.written.join() === "X-1" && files["A.md"] === before["A.md"]);
  globalThis.window.showDirectoryPicker = kept;
  forgetFolder();
  adoptMapExport({ ...json, nodes: json.nodes.map(adaptNode) });
}
