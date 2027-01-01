// tested-by: REQ-DIAGRAM-1213 @integration
// Browser smoke test for a requirement's drawing board. Run with
// node --test scripts/smoke_board.mjs (Node 22+). It serves a two-requirement
// repository with the real engine (`sync`, then the `--open` server) and draws on
// the vendored viewer with a mouse, because gestures exist only in a browser.
// PYTHON picks the interpreter, BOARD_SHOTS a folder for screenshots.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { after, before, test } from "node:test";
import { fileURLToPath } from "node:url";
import { startChrome } from "./headless_chrome.mjs";

const scripts = fileURLToPath(new URL("../plugin-full/scripts/", import.meta.url));
const requirement = (id, level, more = "") => `---\nid: ${id}\nstatus: draft\nlevel: ${level}\n`
  + `layer: feature\nowner: t\n${more}---\n\n# Orders\n\n## Description\n> Why.\n\n`
  + "Every bullet below is binding.\n- `order` keeps each order once.\n\n## Cases\n"
  + "- CASE-1 — one\n  - Given an order\n  - When it is sent\n  - Then it is kept\n";
const SERVE = "import sys, reqmap\nfrom reqmap_engine import openpage\n"
  + "sys.argv = ['reqmap.py', 'sync', '--reqs', sys.argv[1], '--code', sys.argv[2]]\n"
  + "reqmap.main()\ns = openpage.PageServer(sys.argv[3], sys.argv[5], 0)\n"
  + "print('PORT', s.server_address[1], flush=True)\ns.serve_forever()\n";

let chrome, engine, repo, file, origin, call, problems;

before(async () => {
  repo = mkdtempSync(join(tmpdir(), "board-smoke-"));
  const reqs = join(repo, "requirements");
  file = join(reqs, "diagrams", "ARCH-X-1.svg");
  mkdirSync(reqs);
  writeFileSync(join(reqs, "ARCH-X-1.md"), requirement("ARCH-X-1", "architecture"));
  writeFileSync(join(reqs, "REQ-X-2.md"), requirement("REQ-X-2", "code", "satisfies: [ARCH-X-1]\n"));
  const python = process.env.PYTHON || (process.platform === "win32" ? "python" : "python3");
  engine = spawn(python, ["-X", "utf8", "-c", SERVE, reqs, repo], { cwd: scripts });
  const port = await new Promise((ok, fail) => {
    let said = "";
    const hear = (chunk) => { said += chunk; const m = /PORT (\d+)/.exec(said); if (m) ok(m[1]); };
    engine.stdout.on("data", hear); engine.stderr.on("data", hear);
    engine.on("error", fail);
    engine.on("exit", () => fail(new Error("the engine stopped:\n" + said)));
  });
  origin = `http://127.0.0.1:${port}`;
  chrome = await startChrome();
  const { targetId } = await chrome.send("Target.createTarget", { url: "about:blank" });
  const { sessionId } = await chrome.send("Target.attachToTarget", { targetId, flatten: true });
  call = (method, params) => chrome.send(method, params, sessionId);
  problems = [];
  chrome.listeners.add(({ method, params }) => {
    if (method === "Runtime.exceptionThrown") problems.push(params.exceptionDetails.exception?.description);
    if (method === "Runtime.consoleAPICalled" && params.type === "error") problems.push(params.args[0]?.value);
  });
  for (const domain of ["Page", "Runtime"]) await call(domain + ".enable");
  await size(1280, 860);
});

after(async () => {
  await chrome?.close();
  if (engine && engine.exitCode === null) {
    const gone = new Promise((ok) => engine.on("close", ok));
    engine.kill(); await gone;
  }
  rmSync(repo, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
});

const size = (width, height) => call("Emulation.setDeviceMetricsOverride",
  { width, height, mobile: false, deviceScaleFactor: 1 });
const pause = (ms) => new Promise((ok) => setTimeout(ok, ms));

async function run(expression) {
  const { result, exceptionDetails } = await call("Runtime.evaluate",
    { expression, returnByValue: true, awaitPromise: true });
  if (exceptionDetails) throw new Error(exceptionDetails.exception?.description);
  return result.value;
}
async function until(expression, what) {
  for (let i = 0; i < 100; i += 1) { if (await run(expression)) return; await pause(50); }
  assert.fail("never happened: " + what);
}
async function open(id) {
  await call("Page.navigate", { url: "about:blank" });
  await call("Page.navigate", { url: `${origin}/#/req/${id}` });
  await until("!!document.querySelector('.nx-pair')", "the requirement's page");
}
const mouse = (type, [x, y], more = {}) => call("Input.dispatchMouseEvent",
  { type, x, y, button: "left", buttons: type === "mouseReleased" ? 0 : 1, clickCount: 1, ...more });
async function click(at, times = 1) {
  for (let n = 1; n <= times; n += 1) {
    await mouse("mousePressed", at, { clickCount: n }); await mouse("mouseReleased", at, { clickCount: n });
  }
}
async function drag(...points) {
  await mouse("mousePressed", points[0]);
  for (const p of points.slice(1)) await mouse("mouseMoved", p);
  await mouse("mouseReleased", points.at(-1));
}
async function key(name, modifiers = 0) {
  const text = name === "Enter" ? "\r" : name.length === 1 && !modifiers ? name : undefined;
  await call("Input.dispatchKeyEvent", { type: "keyDown", key: name, text, modifiers,
    windowsVirtualKeyCode: name === "Enter" ? 13 : undefined });
  await call("Input.dispatchKeyEvent", { type: "keyUp", key: name, modifiers });
}
const press = (what) => run(`document.querySelector('[data-do="${what}"]').click()`);
const count = (css) => run(`document.querySelectorAll(${JSON.stringify(css)}).length`);
const middle = (css) => run(`(() => { const r = document.querySelector(${JSON.stringify(css)}).getBoundingClientRect();
  return [r.x + r.width / 2, r.y + r.height / 2]; })()`);
async function shot(name) {
  if (!process.env.BOARD_SHOTS) return;
  const { data } = await call("Page.captureScreenshot", {});
  writeFileSync(join(process.env.BOARD_SHOTS, name + ".png"), Buffer.from(data, "base64"));
}
async function box(at, text) {
  await key("b"); await click(at);
  if (text) await call("Input.insertText", { text });
  await key("Enter");
}
const STAGE = ".nx-board-stage", closed = `!document.querySelector("${STAGE}")`;
const saved = () => readFileSync(file, "utf8");

test("a drawing is made, saved and shown", async () => {
  // verifies: REQ-DIAGRAM-1213#CASE-3
  await open("REQ-X-2");
  assert.equal(await count(".nx-draw"), 0, "a code requirement offers none");
  await open("ARCH-X-1");
  await run("document.querySelector('.nx-draw').click()");
  await box([400, 300], "Shop\ntakes the order");
  await box([800, 300], "Payment");
  await key("c"); await drag([400, 300], [600, 320], [800, 300]);
  await key("p"); await drag([350, 450], [400, 480], [450, 450], [500, 480]);
  await key("a"); await drag([600, 520], [650, 480], [760, 420]);
  await key("n"); await click([420, 560]); await call("Input.insertText", { text: "once a day" }); await key("Enter");
  assert.deepEqual([await count(".box"), await count(".link"), await count(".ink"), await count(".note")], [2, 1, 2, 1]);
  await key("z", 2); assert.equal(await run("document.querySelector('.note').textContent"), "Note");
  await key("y", 2); await shot("board");
  await press("done"); await until(closed, "the board closes after a save");
  await until("document.querySelector('.nx-diagram img')?.naturalWidth > 100", "the picture loads");
  assert.match(saved(), /data-text="[0-9a-f]{16}".*takes the order.*once a day/s);
  await shot("page");
});

test("one click leaves the picture alone, two open it, and nothing changed is nothing written", async () => {
  // verifies: REQ-DIAGRAM-1213#CASE-4
  const held = saved();
  await open("ARCH-X-1");
  await until("document.querySelector('.nx-diagram img')?.naturalWidth > 100", "the picture is there after a reload");
  await run("document.querySelector('.nx-diagram').scrollIntoView()");
  const at = await middle(".nx-diagram img");
  await click(at); await pause(500);
  assert.equal(await count(STAGE), 0);
  await click(at, 2); await until("!" + closed, "a double click opens the board");
  await key("b"); await click([900, 700]); await key("Escape"); await key("z", 2);
  await press("done"); await until(closed, "the board closes");
  assert.equal(saved(), held);
});

test("a save the engine refuses keeps the drawing on the board", async () => {
  // verifies: REQ-DIAGRAM-1213#CASE-5
  const other = saved().replace("once a day", "twice a day");
  writeFileSync(file, other);
  await run("document.querySelector('.nx-diagram button').click()");
  await box([900, 650], "Mine");
  await press("done");
  await until("!document.querySelector('.nx-board-bad').hidden", "the reason is shown");
  assert.match(await run("document.querySelector('.nx-board-bad').textContent"), /changed after.*Download/s);
  assert.equal(await count(".box"), 3);
  assert.equal(saved(), other);
  await shot("refused");
  await press("cancel"); assert.equal(await count(STAGE), 1, "the first Cancel only asks");
  await press("cancel"); await until(closed, "the second one leaves");
});

test("the twelfth box is refused, and an emptied board takes the file away", async () => {
  // verifies: REQ-DIAGRAM-1213#CASE-6
  await open("ARCH-X-1");
  await run("document.querySelector('.nx-diagram button').click()");
  for (let i = 0; i < 9; i += 1) await box([250 + 100 * i, 700], "B" + i);
  assert.equal(await count(".box"), 11);
  await key("b"); await click([700, 640]);
  assert.equal(await count(".box"), 11);
  assert.match(await run("document.querySelector('.nx-board-say').textContent"), /11 boxes/);
  await size(390, 780); await pause(150); await shot("phone"); await size(1280, 860);
  for (let left = await count("[data-id]"); left; left = await count("[data-id]")) {
    await key("Escape");
    await run(`(() => { const r = document.querySelector('.nx-board-stage [data-id="' +
      [...document.querySelectorAll(".nx-board-stage [data-id]")].at(-1).dataset.id + '"]');
      const e = r.querySelector(".hit") || r.querySelector("rect"); const m = e.getScreenCTM();
      const p = e.getPointAtLength(1).matrixTransform(m);
      window.__at = [p.x, p.y]; })()`);
    await click(await run("window.__at")); await key("Delete");
    assert.ok(await count("[data-id]") < left, "one fewer");
  }
  await press("done"); await until(closed, "the board closes");
  assert.equal(existsSync(file), false);
  assert.equal(await count(".nx-draw"), 1);
});

// tested-by: REQ-EXPLORE-1233 @integration
test("Explore Map closes the active dialog and restores the original review", async () => {
  await open("ARCH-X-1");
  await click(await middle(".nx-explore"));
  await until("!!document.querySelector('.map-overlay[open]')", "map opens");
  await click(await middle(".map-tile.rule"));
  await until("!!document.querySelector('.map-board dialog[open]')", "rule details open");
  const escape = async () => {
    for (const type of ["keyDown", "keyUp"]) {
      await call("Input.dispatchKeyEvent", { type, key: "Escape", windowsVirtualKeyCode: 27 });
    }
  };
  await escape();
  await until("!document.querySelector('.map-board dialog')", "only the inner dialog closes");
  assert.equal(await count(".map-overlay[open]"), 1);
  await click(await middle(".maps-preview nav button:nth-child(2)"));
  await until("!!document.querySelector('.map-inspect')", "Trace opens");
  await click(await middle(".map-inspect button"));
  await until("document.querySelector('.map-heading select')?.value === 'REQ-X-2'", "child in Focus");
  await escape();
  await until("!document.querySelector('.map-overlay')", "map closes");
  assert.equal(await run("location.hash"), "#/req/ARCH-X-1");
  assert.equal(await run("document.activeElement.matches('.nx-explore')"), true);
});

test("nothing went wrong in the page meanwhile", () => assert.deepEqual(problems, []));
