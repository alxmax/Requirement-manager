// Headless Chrome over the DevTools protocol, for the browser smoke tests. No
// packages: Node 22+ has the WebSocket. CHROME_PATH picks the browser.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { existsSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { delimiter, join } from "node:path";

function findChrome() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  const fixed = {
    win32: [
      join(process.env.PROGRAMFILES || "C:/Program Files", "Google/Chrome/Application/chrome.exe"),
      join(process.env["PROGRAMFILES(X86)"] || "C:/Program Files (x86)",
        "Google/Chrome/Application/chrome.exe"),
    ],
    darwin: ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"],
  }[process.platform];
  const names = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"];
  const onPath = (process.env.PATH || "").split(delimiter)
    .flatMap((dir) => names.map((name) => join(dir, name)));
  return (fixed || onPath).find(existsSync);
}

/** `{send(method, params, sessionId), listeners, close()}` of a new browser. */
export async function startChrome() {
  let chrome, profile, browser, nextId = 0;
  const pending = new Map(), listeners = new Set();

  function send(method, params = {}, sessionId) {
    const id = ++nextId;
    browser.send(JSON.stringify({ id, method, params, sessionId }));
    return new Promise((ok, fail) => pending.set(id, { ok, fail, method }));
  }

  async function close() {
    browser?.close();
    if (chrome && chrome.exitCode === null) {
      const exited = new Promise((ok) => chrome.on("exit", ok));
      chrome.kill();
      await exited;
    }
    try {
      rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
    } catch {
      // A Chrome helper can outlive the browser on Windows: the profile is only temp.
    }
  }

  const exe = findChrome();
  assert.ok(exe, "no Chrome found: set CHROME_PATH");
  profile = mkdtempSync(join(tmpdir(), "reqmap-smoke-"));
  const args = ["--headless=new", "--remote-debugging-port=0", "--user-data-dir=" + profile,
    "--no-first-run", "--no-default-browser-check", "about:blank"];
  // Ubuntu 24.04+ blocks the unprivileged user namespaces Chrome's sandbox needs.
  if (process.platform === "linux") args.unshift("--no-sandbox");
  chrome = spawn(exe, args, { stdio: ["ignore", "ignore", "pipe"] });
  const endpoint = await new Promise((ok, fail) => {
    let err = "";
    const timer = setTimeout(() => fail(new Error("Chrome did not start:\n" + err)), 30000);
    chrome.stderr.on("data", (chunk) => {
      err += chunk;
      const m = err.match(/DevTools listening on (ws:\/\/\S+)/);
      if (m) clearTimeout(timer), ok(m[1]);
    });
    chrome.on("exit", (code) => fail(new Error("Chrome exited " + code + ":\n" + err)));
    // A CHROME_PATH that does not exist or cannot run: spawn reports it here, not on exit.
    chrome.on("error", (e) => (clearTimeout(timer), fail(new Error("cannot run " + exe + ": "
      + e.message))));
  });
  browser = new WebSocket(endpoint);
  await new Promise((ok, fail) => ((browser.onopen = ok), (browser.onerror = fail)));
  browser.onmessage = ({ data }) => {
    const msg = JSON.parse(data);
    const call = pending.get(msg.id);
    if (call) {
      pending.delete(msg.id);
      if (msg.error) call.fail(new Error(call.method + ": " + msg.error.message));
      else call.ok(msg.result);
    } else for (const listen of listeners) listen(msg);
  };
  return { send, listeners, close };
}
