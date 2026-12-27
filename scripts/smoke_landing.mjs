// Browser smoke test for the GitHub Pages landing page. Run with
// node --test scripts/smoke_landing.mjs (Node 22+, for the global WebSocket).
// test_landing.mjs reads the files; this one loads docs/ in headless Chrome over
// HTTP and fails on what only a real browser shows: an exception while mounting
// or scrolling, a console error, a local file that does not load, a sculpture
// that never mounted. No packages: Chrome is driven over the DevTools protocol.
// CHROME_PATH picks the browser, LANDING_DOCS another docs/ tree.
import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { createServer } from "node:http";
import { extname, join, normalize, resolve } from "node:path";
import { after, before, test } from "node:test";
import { fileURLToPath } from "node:url";
import { startChrome } from "./headless_chrome.mjs";

const docs = resolve(
  process.env.LANDING_DOCS || fileURLToPath(new URL("../docs/", import.meta.url)),
);
const types = {
  ".html": "text/html", ".css": "text/css", ".js": "text/javascript",
  ".svg": "image/svg+xml", ".woff2": "font/woff2", ".pdf": "application/pdf",
  ".png": "image/png", ".json": "application/json",
};

let server, chrome, origin;
before(async () => {
  server = createServer((req, res) => {
    // Chrome's own probe at the server root; on Pages that root is not this project.
    if (req.url === "/favicon.ico") return res.writeHead(204).end();
    const path = normalize(join(docs, decodeURIComponent(new URL(req.url, "http://x").pathname)));
    const file = path.endsWith("\\") || path.endsWith("/") ? join(path, "index.html") : path;
    if (!file.startsWith(docs) || !existsSync(file)) return res.writeHead(404).end();
    res.writeHead(200, { "content-type": types[extname(file)] || "application/octet-stream" });
    res.end(readFileSync(file));
  });
  await new Promise((ok) => server.listen(0, "127.0.0.1", ok));
  origin = "http://127.0.0.1:" + server.address().port;
  chrome = await startChrome();
});

after(async () => {
  server?.close();
  await chrome?.close();
});

const pause = (ms) => new Promise((ok) => setTimeout(ok, ms));

async function visit({ width, height, mobile, scheme }) {
  const { send, listeners } = chrome;
  const { targetId } = await send("Target.createTarget", { url: "about:blank" });
  const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
  const call = (method, params) => send(method, params, sessionId);
  const problems = [];
  const page = origin + "/index.html";
  let loaded, committed = false;
  const onLoad = new Promise((ok) => (loaded = ok));
  const listen = ({ method, params, sessionId: from }) => {
    if (from !== sessionId) return;
    // The load event counts only once the main frame holds the page: a late one
    // from the initial about:blank would start scrolling before the page exists.
    if (method === "Page.frameNavigated" && !params.frame.parentId)
      committed = params.frame.url === page;
    if (method === "Page.loadEventFired" && committed) loaded();
    if (method === "Runtime.exceptionThrown") {
      const d = params.exceptionDetails;
      problems.push("exception: " + (d.exception?.description || d.text));
    }
    if (method === "Runtime.consoleAPICalled" && ["error", "assert"].includes(params.type)) {
      const text = params.args.map((a) => a.value ?? a.description).join(" ");
      problems.push("console." + params.type + ": " + text);
    }
    // Only this page's own files: the videos and the map link live elsewhere.
    const url = params?.entry?.url || "";
    const ours = !url || url.startsWith(origin);
    if (method === "Log.entryAdded" && params.entry.level === "error" && ours)
      problems.push("log: " + params.entry.text + (url ? " " + url : ""));
  };
  listeners.add(listen);
  try {
    for (const domain of ["Page", "Runtime", "Log"]) await call(domain + ".enable");
    await call("Emulation.setDeviceMetricsOverride", {
      width, height, mobile, deviceScaleFactor: mobile ? 3 : 1,
    });
    await call("Emulation.setTouchEmulationEnabled", {
      enabled: mobile, maxTouchPoints: mobile ? 5 : 1,
    });
    await call("Emulation.setEmulatedMedia", {
      features: [{ name: "prefers-color-scheme", value: scheme }],
    });
    await call("Page.navigate", { url: page });
    let timer;
    await Promise.race([onLoad, new Promise((ok, fail) => {
      timer = setTimeout(() => fail(new Error("the page did not load in 20 s")), 20000);
    })]).finally(() => clearTimeout(timer));
    // Let the first frames run, then scroll through the story to drive the scroll handler.
    await pause(800);
    for (const at of [0.25, 0.5, 0.75, 1]) {
      await call("Runtime.evaluate", {
        expression: `scrollTo(0, ${at} * document.documentElement.scrollHeight)`,
      });
      await pause(250);
    }
    const { result } = await call("Runtime.evaluate", {
      returnByValue: true,
      expression: `({
        planes: document.querySelectorAll("#sculpture .plane").length,
        scenes: document.querySelectorAll("#scenes button").length,
        videos: document.querySelectorAll("#videos .walkthroughs article").length,
      })`,
    });
    return { problems, dom: result.value };
  } finally {
    listeners.delete(listen);
    await send("Target.closeTarget", { targetId });
  }
}

for (const [name, viewport] of [
  ["desktop, light theme", { width: 1440, height: 900, mobile: false, scheme: "light" }],
  ["phone with touch, dark theme", { width: 390, height: 844, mobile: true, scheme: "dark" }],
]) {
  test("the landing page mounts and scrolls cleanly: " + name, async () => {
    const { problems, dom } = await visit(viewport);
    assert.deepEqual(problems, []);
    assert.equal(dom.planes, 3, "the sculpture's three planes");
    assert.ok(dom.scenes > 0, "scene buttons");
    assert.ok(dom.videos > 0, "playable walkthroughs");
  });
}
