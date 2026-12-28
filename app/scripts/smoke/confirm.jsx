// tested-by: REQ-REVIEWUI-1190
/* Render smoke test, part: the confirmation the page writes into the files. */
import { openCommand } from "../../src/next/Command.jsx";
import { adoptMapExport, EVIDENCE } from "../../src/lib/data.js";
import { adaptNode } from "../../src/lib/loadData.js";
import { renderToString } from "react-dom/server";
import { Stops } from "../../src/next/text.jsx";
import { confirmAll, forgetFolder, stopsOf, moveStatus, textHash, blockOf, answerIn, sendAnswer, ownFolder } from "../../src/next/confirmFile.js";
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
  const moved = async (text, id, body) => {
    const hash = await textHash(body), out = await moveStatus(text, id, hash, "draft", "confirmed");
    const back = await moveStatus(out.text || "", id, hash, "confirmed", "draft");
    return !out.why && back.text === text && blockOf(out.text, id).head.includes("confirmed");
  };
  const one = block("X-1", "# One"), later = block("X-2", "# Two");
  const shows = "# One\n\n```\n---\nid: X-9\n---\n```\n\nafter";
  test("confirm: the page finds a requirement wherever the engine does",
    await moved("\uFEFF" + one, "X-1", "# One") && await moved("\n" + one + later, "X-2", "# Two")
    && await moved(block("X-1", shows) + later, "X-1", shows)
    && await moved(one.replace("id: X-1\n", "owner: t\nid: X-1\n") + later, "X-1", "# One")
    && await moved(one.replace("id: X-1", 'id: "X-1"  # main') + later, "X-1", "# One")
    && blockOf(block("Xy1", "a") + block("X.1", "b"), "X.1").body.includes("b"));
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
  // tested-by: REQ-REVIEWUI-1204
  // verifies: REQ-REVIEWUI-1204#CASE-3
  const stopped = { "X-1": { file: "requirements/A.md", hash: await hash("# One"), stops: ["No code points to it."] } };
  adoptMapExport({ evidence: stopped });
  const barred = await confirmAll(["X-1"]);
  test("confirm: what the gate would refuse is not written, and the page says why",
    !barred.written.length && barred.refused[0].why === "No code points to it."
    && files["A.md"] === before["A.md"]
    && renderToString(<Stops id="X-1" />).includes("cannot be confirmed yet")
    && renderToString(<Stops id="X-2" />) === "");
  // tested-by: REQ-REVIEWUI-1206
  // verifies: REQ-REVIEWUI-1206#CASE-2
  adoptMapExport({ evidence: { "X-1": { ...stopped["X-1"],
    stops: ["'## Cases' section present but has no criteria"] } } });
  const empty = await confirmAll(["X-1"]), card = renderToString(<Stops id="X-1" />);
  test("confirm: an empty draft is not written, and the page says so without markdown",
    !empty.written.length && empty.refused[0].why === "It has no case yet."
    && files["A.md"] === before["A.md"] && card.includes("It has no case yet.") && !card.includes("##"));
  adoptMapExport({ evidence: { "X-1": { ...stopped["X-1"],
    stops: ["no '## Description' section", "no '## Cases' section"] } } });
  adoptMapExport({ evidence: { ...EVIDENCE, "X-2": { stops: ["'## Description' still holds 1 unwritten TODO clause(s)",
    "'## Cases' still holds 2 unwritten TODO case(s)"] } } });
  test("confirm: the scaffold's unwritten lines are named once, without markdown",
    stopsOf("X-2").join() === "Part of its text is not written yet.");
  const bareCard = renderToString(<Stops id="X-1" />);
  test("confirm: a draft without the two sections is told so without markdown",
    bareCard.includes("It has no rule yet.") && bareCard.includes("It has no case yet.")
    && !bareCard.includes("##"));
  // tested-by: REQ-REVIEWUI-1198 @unit
  // verifies: REQ-REVIEWUI-1198#CASE-1
  const asked = "- Who pays?\n  a) the buyer\n  b) the shop";
  const lines = asked.split("\n");
  files["A.md"] = block("X-1", "# One\n\n## Verify intent\n\n" + asked + "\n\n## Notes").replace(/\n/g, "\r\n");
  const unasked = files["A.md"];
  adoptMapExport({ evidence: { "X-1": { file: "requirements/A.md",
    hash: await hash("# One\n\n## Verify intent\n\n" + asked + "\n\n## Notes") } } });
  const put = await sendAnswer("X-1", lines, { text: " b) the shop\n <!-- x --> now " });
  const answered = files["A.md"];
  const agreed = await confirmAll(["X-1"]);
  await confirmAll(["X-1"], "confirmed", "draft");
  await sendAnswer("X-1", lines, { line: put });
  test("answer: one dated line under the question, confirming still works, and it can be taken back",
    /^ {2}\*Answer \(\d{4}-\d\d-\d\d\):\* b\) the shop x now <!-- reqmap:apply -->$/.test(put)
    && answered === unasked.replace("b) the shop\r\n", "b) the shop\r\n" + put + "\r\n")
    && agreed.written.join() === "X-1" && files["A.md"] === unasked);
  const bare = unasked.slice(0, unasked.indexOf("\r\n\r\n## Notes")), last = answerIn(bare, "X-1", lines, { text: "b" });
  test("answer: taken back from the end of a file with no last line break",
    answerIn(last.text, "X-1", lines, { line: last.line }).text === bare);
  // verifies: REQ-REVIEWUI-1198#CASE-2
  test("answer: a question that changed, or is answered, gets none",
    !!answerIn(unasked.replace("Who pays", "Who paid"), "X-1", lines, { text: "x" }).why
    && !!answerIn(answered, "X-1", lines, { text: "x" }).why
    && !!answerIn(unasked, "X-1", lines, { text: "  " }).why);
  const at = (pathname) => ownFolder({ protocol: "file:", pathname });
  test("confirm: the page names the folder it lies in, and a copy names none",
    at("/C:/Work/My%20repo/requirements/_map.html") === "C:\\Work\\My repo\\requirements"
    && at("/home/me/repo/requirements/_map.html") === "/home/me/repo/requirements"
    && at("/C:/Users/me/Downloads/map_copy.html") === ""
    && ownFolder({ protocol: "file:", host: "srv", pathname: "/share/r/requirements/_map.html" })
      === "\\\\srv\\share\\r\\requirements");
  // verifies: REQ-REVIEWUI-1203#CASE-1
  const place = { reqs: "../scripts/reqmap.py", root: "scripts/reqmap.py" };
  test("command: whole paths where the page lies in its repository",
    openCommand(place, "C:\\Work\\My repo\\requirements").text
      === 'python -X utf8 "C:\\Work\\My repo\\scripts\\reqmap.py" sync --open --reqs "C:\\Work\\My repo\\requirements"'
    && openCommand({ reqs: "reqmap.py", root: "requirements/reqmap.py" }, "/r/requirements", false).text
      === 'python3 -X utf8 "/r/requirements/reqmap.py" sync --open --reqs "/r/requirements"');
  // verifies: REQ-REVIEWUI-1203#CASE-2
  const loose = openCommand(place, "", true), none = openCommand(null, "", false);
  test("command: relative in a copy, and honest without the engine",
    loose.text === "python -X utf8 scripts/reqmap.py sync --open" && loose.note.includes("folder")
    && none.note.includes("not in this repository"));
  globalThis.window.showDirectoryPicker = kept;
  forgetFolder();
  adoptMapExport({ ...json, nodes: json.nodes.map(adaptNode) });
}
