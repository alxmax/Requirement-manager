// tested-by: REQ-REVIEWUI-1231 @integration
// Browser smoke test for the table of questions. Run with
// node --test scripts/smoke_asks.mjs (Node 22+). It serves a small repository with
// the real engine (`sync`, then the `--open` server), ticks answers on the vendored
// viewer and reads the files. PYTHON picks the interpreter, ASK_SHOTS a folder for
// screenshots.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { after, before, test } from "node:test";
import { fileURLToPath } from "node:url";
import { startChrome } from "./headless_chrome.mjs";

const scripts = fileURLToPath(new URL("../plugin-full/scripts/", import.meta.url));
const SERVE = "import sys, reqmap\nfrom reqmap_engine import openpage\n"
  + "sys.argv = ['reqmap.py', 'sync', '--reqs', sys.argv[1], '--code', sys.argv[2]]\n"
  + "reqmap.main()\ns = openpage.PageServer(sys.argv[3], sys.argv[5], 0)\n"
  + "print('PORT', s.server_address[1], flush=True)\ns.serve_forever()\n";
const requirement = (id, asked) => `---\nid: ${id}\nstatus: draft\nlayer: feature\nowner: t\n---\n\n`
  + `# Rule ${id}\n\n## Description\n> Why.\n\nEvery bullet below is binding.\n- The desk answers.\n\n`
  + "## Cases\nCASE-1 - one\n  Given  a reader\n  When   they ask\n  Then   it answers\n\n"
  + `## Verify intent\n\n${asked}\n`;
const CLEAR = "- **Does this rule hold on Sundays?**\n  a) Yes: nothing changes.\n"
  + "  b) No: it waits until Monday. *(recommended)*\n  *Default:* stays b).\n"
  + "  *Recommendation source:* the desk rules of 2026-03.\n";
const THREE = CLEAR.replace("  *Default:*", "  c) It asks the reader.\n  *Default:*");

let chrome, engine, repo, call, problems;
const file = (id) => join(repo, "requirements", id + ".md");
const answers = (id) => readFileSync(file(id), "utf8").match(/\*Answer .*/g) || [];

before(async () => {
  repo = mkdtempSync(join(tmpdir(), "asks-smoke-"));
  mkdirSync(join(repo, "requirements"));
  for (const id of ["LIB-A-1", "LIB-A-2", "LIB-A-3"]) writeFileSync(file(id), requirement(id, CLEAR));
  writeFileSync(file("LIB-A-4"), requirement("LIB-A-4", THREE));
  writeFileSync(file("LIB-A-5"), requirement("LIB-A-5", "- What happens on a holiday?\n"));
  const python = process.env.PYTHON || (process.platform === "win32" ? "python" : "python3");
  engine = spawn(python, ["-X", "utf8", "-c", SERVE, join(repo, "requirements"), repo], { cwd: scripts });
  const port = await new Promise((ok, fail) => {
    let said = "";
    const hear = (chunk) => { said += chunk; const m = /PORT (\d+)/.exec(said); if (m) ok(m[1]); };
    engine.stdout.on("data", hear); engine.stderr.on("data", hear);
    engine.on("error", fail);
    engine.on("exit", () => fail(new Error("the engine stopped:\n" + said)));
  });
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
  await size(1280, 900);
  await call("Page.navigate", { url: `http://127.0.0.1:${port}/#/ask` });
  await until("!!document.querySelector('.nx-table')", "the table");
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
async function run(expression) {
  const { result, exceptionDetails } = await call("Runtime.evaluate",
    { expression, returnByValue: true, awaitPromise: true });
  if (exceptionDetails) throw new Error(exceptionDetails.exception?.description);
  return result.value;
}
async function until(expression, what) {
  for (let i = 0; i < 100; i += 1) {
    if (await run(expression)) return;
    await new Promise((ok) => setTimeout(ok, 50));
  }
  assert.fail("never happened: " + what);
}
async function shot(name) {
  if (!process.env.ASK_SHOTS) return;
  const { data } = await call("Page.captureScreenshot", { captureBeyondViewport: true });
  writeFileSync(join(process.env.ASK_SHOTS, name + ".png"), Buffer.from(data, "base64"));
}
const row = (n) => `document.querySelectorAll('.nx-table tbody tr')[${n}]`;
const tick = (n, box) => run(`${row(n)}.querySelectorAll('input')[${box}].click()`);
const SEND = "document.querySelector('.nx-table .nx-primary')";

test("ticked rows are written together, and a row left alone is not", async () => {
  await shot("table");
  assert.equal(await run(`document.querySelectorAll('.nx-table input:checked').length`), 0);
  assert.equal(await run(`${SEND}.disabled`), true);
  await tick(0, 0);
  await tick(1, 0); await tick(1, 1);             // a change of mind keeps one tick in the row
  await tick(2, 0); await tick(2, 0);             // and a second click takes it off
  assert.equal(await run(`document.querySelectorAll('.nx-table input:checked').length`), 2);
  assert.match(await run(`${SEND}.textContent`), /\(2\)/);
  await shot("ticked");
  await run(`${SEND}.click()`);
  await until(`${row(0)}.classList.contains('is-done')`, "the answers were sent");
  assert.match(answers("LIB-A-1").join(), /^\*Answer \([\d-]+\):\* b\) No: it waits until Monday <!-- reqmap:apply -->$/);
  assert.match(answers("LIB-A-2").join(), /\* a\) Yes: nothing changes </);
  assert.deepEqual([answers("LIB-A-3"), answers("LIB-A-4")], [[], []]);
  assert.match(await run("document.querySelector('.nx-tray').textContent"), /files: 2\./);
  await shot("sent");
});

test("an answered row can be undone, and answered again", async () => {
  const before = readFileSync(file("LIB-A-2"), "utf8");
  await run(`${row(1)}.querySelector('td button').click()`);
  await until(`!${row(1)}.classList.contains('is-done')`, "the answer was taken back");
  assert.deepEqual(answers("LIB-A-2"), []);
  await tick(1, 1); await run(`${SEND}.click()`);
  await until(`${row(1)}.classList.contains('is-done')`, "the second answer");
  assert.equal(readFileSync(file("LIB-A-2"), "utf8"), before);
});

test("a question that changed in its file keeps the others going, and says why", async () => {
  writeFileSync(file("LIB-A-3"), readFileSync(file("LIB-A-3"), "utf8").replace("on Sundays", "on Mondays"));
  await tick(2, 0); await tick(3, 0); await run(`${SEND}.click()`);
  await until(`${row(3)}.classList.contains('is-done')`, "the row that could be written");
  assert.equal(answers("LIB-A-4").length, 1);
  assert.match(await run("document.querySelector('.nx-tray').textContent"), /LIB-A-3.*no longer in the file/);
  assert.equal(await run(`${row(2)}.querySelectorAll('input')[0].checked`), true);   // the tick stays
});

test("a row opens the card, with its context and a field, also on a phone", async () => {
  await size(390, 800);
  await run(`${row(2)}.querySelector('th button').click()`);
  await until("/on Sundays/.test((document.querySelector('.nx-card-main .nx-ask-q') || {}).textContent)", "the card");
  assert.equal(await run("!!document.querySelector('.nx-card-main textarea')"), true);
  assert.equal(await run("getComputedStyle(document.querySelector('.nx-table')).display"), "none");
  await run("document.querySelector('.nx-card-main .nx-back').click()");
  await until("getComputedStyle(document.querySelector('.nx-table')).display !== 'none'", "the table again");
  await shot("phone");
  assert.equal(await run("document.documentElement.scrollWidth <= innerWidth"), true);
  assert.deepEqual(problems, []);
});
