// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1190
/* `status: confirmed`, written into the requirement files by the page.
 *
 * Opened by `sync --open`, the page asks the engine that serves it. Opened as a
 * file, it can write only in a browser with the File System Access API, and
 * only into a folder the reader picks. The answer is the reader's, so it holds only
 * for the text they read: a file whose text is no longer the one on the page is
 * left alone. Nothing but the word after `status:` changes. */
import { DIAGRAMS, EVIDENCE, REPO } from "../lib/data.js";
import { canWrite } from "../lib/bugFile.js";

const BLOCK_RE = /^---[ \t]*\r?\n(?=id:)/gm;

const token = () => (typeof window === "undefined" ? "" : window.__REQMAP_SERVER__ || "");
export const served = () => !!token();

async function ask(path, body) {
  const res = await fetch(path, { method: "POST", body: JSON.stringify(body),
    headers: { "Content-Type": "application/json", "X-Reqmap-Token": token() } })
    .catch(() => { throw new Error("The engine no longer answers. Run sync --open again."); });
  const out = await res.json();
  if (!res.ok) throw new Error(out.why);
  return out;
}

/** Rebuild the map; the page then has to be loaded again. */
export const rebuild = () => ask("/sync", {});

/** Whether this page can write the answer for `id`: something can write, and
 * the page knows the file and the text it was built from. */
const writes = () => served() || canWrite();
export const canAnswer = (item) => writes() && item.lines.length > 0;
export const canConfirm = (id) => writes() && !!(EVIDENCE[id] || {}).hash;

/* What the engine says about an empty part, for somebody who reads no markdown. */
const PLAIN = {
  "no '## Description' section": "It has no rule yet.",
  "no '## Cases' section": "It has no case yet.",
  "'## Description' section present but has no clauses": "It has no rule yet.",
  "'## Cases' section present but has no criteria": "It has no case yet.",
};

/** Why `id` cannot be confirmed yet; the engine worked it out.
 * implements: REQ-REVIEWUI-1204
 * implements: REQ-REVIEWUI-1206 */
export const stopsOf = (id) => ((EVIDENCE[id] || {}).stops || [])
  .map((x) => PLAIN[x] || (/ unwritten TODO /.test(x) ? "Part of its text is not written yet." : x))
  .filter((x, i, all) => all.indexOf(x) === i);

/** Whether the gate asks `r` for a code tag of its own that it does not have. */
export const owesCode = (r) => stopsOf(r.id).includes("No code points to it.")
  || (r.risks || []).some((x) => x.signal === "unimplemented");

/** Why nothing can be written for `id`, as the tray shows it. `cmd` where
 * opening the page through the engine is the way out. */
export function whyNot(id) {
  if (!(EVIDENCE[id] || {}).hash) {
    return { id, cmd: true, why: "This page does not know where the text stands in your files. Open it again with:" };
  }
  return writes()
    ? { id, why: "The page cannot tell where this question stands in its file. Answer it there, under the question." }
    : { id, cmd: true, why: "This browser does not let a page write files; Chrome and Edge do. Opened with this command, the page writes in any browser, because the engine does it:" };
}

/** `text` with its fenced examples blanked, every offset kept. A fence that
 * never closes hides nothing. The engine's `_fence_transition`, ported. */
function unfenced(text) {
  let fence = null;
  const out = text.split("\n").map((raw) => {
    const line = raw.replace(/\t/g, "    "), said = line.trim();
    const indent = line.length - line.trimStart().length;
    if (fence && said && indent <= fence.item) fence = null;
    const item = fence ? null : /^(?:(?:[-*+]|\d{1,9}[.)])\s+)+/.exec(said);
    const m = /^(`{3,}|~{3,})(.*)$/.exec(item ? said.slice(item[0].length) : said);
    if (!m) return fence ? " ".repeat(raw.length) : raw;
    if (fence) {
      if (m[1][0] === fence.mark[0] && m[1].length >= fence.mark.length && !m[2].trim()) fence = null;
    } else if (m[1][0] === "`" && m[2].includes("`")) return raw;
    else fence = { mark: m[1], item: item ? indent : -1 };
    return " ".repeat(raw.length);
  }).join("\n");
  return fence ? text : out;
}

/** The requirement `id` in a file's text: `{start, head, body}`, `head` being
 * its frontmatter. A file can hold several; the first may open with a byte
 * order mark or a blank line, and need not name its id first. */
export function blockOf(text, id) {
  const starts = [...unfenced(text).matchAll(BLOCK_RE)].map((m) => m.index);
  const top = /^\s*(?=---)/.exec(text);
  if (top && starts[0] !== top[0].length) starts.unshift(top[0].length);
  const own = new RegExp(`^id:[ \\t]*(["']?)${id.replace(/[^\w-]/g, "\\$&")}\\1[ \\t]*(?:[ \\t]#.*)?\\r?$`, "m");
  for (let i = 0; i < starts.length; i += 1) {
    const block = text.slice(starts[i], starts[i + 1]);
    const close = block.indexOf("\n---", 3);
    const head = block.slice(0, close);
    if (close > 0 && own.test(head)) {
      return { start: starts[i], head, body: block.slice(close + 4) };
    }
  }
  return null;
}

/** The engine's `text_hash`, ported. */
export async function textHash(body) {
  const bytes = new TextEncoder().encode(body.replace(/\r\n/g, "\n").trim());
  const sum = await crypto.subtle.digest("SHA-256", bytes);
  return [...new Uint8Array(sum)].map((b) => b.toString(16).padStart(2, "0"))
    .join("").slice(0, 16);
}

/** `{text}` with the status of `id` moved from `from` to `to`, or `{why}` with
 * the reason it was not. */
export async function moveStatus(text, id, hash, from, to) {
  const block = blockOf(text, id);
  if (!block) return { why: "The file does not hold this requirement." };
  const status = /^[ \t]*status:[ \t]*["']?([\w-]+)/m.exec(block.head);
  if (status && status[1] === to) return { text };
  if (!status || status[1] !== from) return { why: "Its status is no longer the one on this page." };
  if (await textHash(block.body) !== hash) {
    return { why: "Its text changed after this page was built. Run sync and read it again." };
  }
  const at = block.start + status.index + status[0].length - from.length;
  return { text: text.slice(0, at) + to + text.slice(at + from.length) };
}

const ANSWER_RE = /^\s+(?:-\s+)?\*Answer \(/;

/** The engine's `write_answer`, ported: `{text, line}` or `{why}`. */
export function answerIn(text, id, lines, { text: said, line, day }) {
  const block = blockOf(text, id);
  if (!block) return { why: "The file does not hold this requirement." };
  const all = text.split("\n"), bare = all.map((s) => s.trimEnd());
  const first = text.slice(0, block.start).split("\n").length - 1;
  const last = first + (block.head + "\n---" + block.body).split("\n").length;
  const spots = [];
  for (let i = first; i + lines.length <= last; i += 1) {
    if (lines.every((s, n) => bare[i + n] === s)) spots.push(i);
  }
  if (spots.length !== 1) {
    return { why: "The question is no longer in the file as this page shows it." };
  }
  const after = spots[0] + lines.length;
  if (line !== undefined) {
    if (bare[after] !== line) {
      return { why: "The answer is no longer in the file as this page wrote it." };
    }
    all.splice(after, 1);
    // the file did not end in a line break
    if (after === all.length) all[after - 1] = all[after - 1].replace(/\r$/, "");
    return { text: all.join("\n"), line };
  }
  const words = said.replace(/<!--|-->/g, " ").trim().split(/\s+/).join(" ").slice(0, 2000);
  if (!words) return { why: "The answer is empty." };
  if (after < last && ANSWER_RE.test(bare[after] || "")) {
    return { why: "The question already has an answer in the file." };
  }
  const now = new Date(), two = (n) => String(n).padStart(2, "0");
  const date = day || `${now.getFullYear()}-${two(now.getMonth() + 1)}-${two(now.getDate())}`;
  const put = `${/^\s*/.exec(lines[0])[0]}  *Answer (${date}):* ${words} <!-- reqmap:apply -->`;
  const crlf = all[after - 1].endsWith("\r") || (after === all.length && all[0].endsWith("\r"));
  if (after === all.length && crlf) { all[after - 1] += "\r"; all.push(put); }
  else all.splice(after, 0, put + (crlf ? "\r" : ""));
  return { text: all.join("\n"), line: put };
}

/* The folder, chosen once: kept for this page, and in the browser for the next
 * one, where a single "allow" replaces choosing it again. */
let folder = null;
export const needsFolder = () => !served() && !folder;

/** The folder this page lies in, as the reader's system writes it, when it is
 * the map in its own place. "" for a copy, which cannot know its repository. */
export function ownFolder(at = (typeof window !== "undefined" && window.location) || {}) {
  const m = at.protocol === "file:" && /^(.*)\/_map\.html$/.exec(decodeURIComponent(at.pathname));
  if (!m) return "";
  if (at.host) return "\\\\" + at.host + m[1].replace(/\//g, "\\");     // a network share
  return /^\/[A-Za-z]:/.test(m[1]) ? m[1].slice(1).replace(/\//g, "\\") : m[1];
}
const NAME = () => "folder:" + (REPO || "local");

function store(mode, act) {
  return new Promise((resolve) => {
    try {
      const open = indexedDB.open("reqmap", 1);
      open.onupgradeneeded = () => open.result.createObjectStore("kept");
      open.onerror = () => resolve(null);
      open.onsuccess = () => {
        const ask = act(open.result.transaction("kept", mode).objectStore("kept"));
        ask.onsuccess = () => resolve(ask.result);
        ask.onerror = () => resolve(null);
      };
    } catch { resolve(null); }
  });
}

const holdsMap = (dir) => dir.getFileHandle("_map.json").then(() => true, () => false);

async function requirementsFolder() {
  if (folder) return folder;
  const kept = await store("readonly", (s) => s.get(NAME()));
  try {
    if (kept && await kept.requestPermission({ mode: "readwrite" }) === "granted"
      && await holdsMap(kept)) {
      folder = kept;
      return folder;
    }
  } catch { /* a folder that moved is chosen again */ }
  // the id makes the browser open where the reader last chose
  const dir = await window.showDirectoryPicker({ id: "reqmap", mode: "readwrite" });
  if (!await holdsMap(dir)) {
    throw new Error("Choose the requirements folder, the one that holds _map.json.");
  }
  folder = dir;
  store("readwrite", (s) => s.put(dir, NAME()));
  return dir;
}

async function fileIn(dir, path) {
  const parts = path.split("/");
  const inside = parts.slice(parts.lastIndexOf(dir.name) + 1);
  let at = dir;
  for (const name of inside.slice(0, -1)) at = await at.getDirectoryHandle(name);
  return at.getFileHandle(inside[inside.length - 1]);
}

/** Run `change(text)`, which gives `{text}` or `{why}`, over the file of `id`.
 * Returns "" once the file holds the new text, else why it does not. */
async function edit(dir, id, change) {
  try {
    const handle = await fileIn(dir, EVIDENCE[id].file);
    const bytes = await (await handle.getFile()).arrayBuffer();
    const text = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(bytes);
    const out = await change(text);
    if (out.why) return out.why;
    if (out.text !== text) {
      const to = await handle.createWritable();
      await to.write(out.text);
      await to.close();
    }
    return "";
  } catch (e) {
    return e.name === "NotFoundError"
      ? "The file is not in the folder you chose." : String(e.message || e);
  }
}

/** Move the status of each of `ids` in its own file, to confirmed unless told
 * otherwise. `{written: [id], refused: [{id, why}]}`. Cancelling the folder picker
 * throws its AbortError, and nothing is written. */
export async function confirmAll(ids, from = "draft", to = "confirmed") {
  const stopped = to === "confirmed" ? ids.filter((id) => stopsOf(id).length) : [];
  const refused = stopped.map((id) => ({ id, why: stopsOf(id)[0] }));
  const free = ids.filter((id) => !stopped.includes(id));
  if (!free.length) return { written: [], refused };
  if (served()) {
    const out = await ask("/status", { from, to,
      items: free.map((id) => ({ id, hash: EVIDENCE[id].hash })) });
    return { written: out.written, refused: refused.concat(out.refused) };
  }
  const dir = await requirementsFolder();
  const written = [];
  for (const id of free) {
    const why = await edit(dir, id, (text) => moveStatus(text, id, EVIDENCE[id].hash, from, to));
    if (why) refused.push({ id, why }); else written.push(id);
  }
  return { written, refused };
}

const MAX_ASKED = 1 << 16;       // the engine's MAX_BODY
const sizeOf = (asked) => new TextEncoder().encode(JSON.stringify(asked)).length;

/* `items` in runs that each fit in one request. */
function runsOf(items) {
  const runs = [[]];
  items.forEach((i) => {
    const run = runs[runs.length - 1];
    if (run.length && sizeOf({ items: [...run, i] }) > MAX_ASKED - 1024) runs.push([i]);
    else run.push(i);
  });
  return runs;
}

/** Put the `text` of each of `items` under the question its `lines` hold, or take
 * its answer `line` away again. `{line}` or `{why}` for each; one refused stops
 * none of the others.
 * implements: REQ-REVIEWUI-1198
 * implements: REQ-REVIEWUI-1231 */
export async function sendAnswers(items) {
  const out = [];
  if (served()) {
    for (const run of runsOf(items)) {
      const asked = run.map((i) => ({ ...i, hash: EVIDENCE[i.id].hash }));
      const got = await ask("/answer", { items: asked }).then((x) => x.items,
        (e) => run.map(() => ({ why: String(e.message || e) })));
      // the reader's own answer is no text they missed
      got.forEach((x, n) => { if (!x.why) EVIDENCE[run[n].id].hash = x.hash; });
      out.push(...got);
    }
    return out;
  }
  const dir = await requirementsFolder();
  for (const i of items) out.push(await answerFile(dir, i));
  return out;
}

/** One answer, written or taken back: its line, or an Error saying why not. */
export async function sendAnswer(id, lines, { text, line }) {
  const [got] = await sendAnswers([{ id, lines, text, line }]);
  if (got.why) throw new Error(got.why);
  return got.line;
}

async function answerFile(dir, { id, lines, text, line }) {
  const own = EVIDENCE[id];
  let put = line, now = own.hash;
  const why = await edit(dir, id, async (file) => {
    const known = await textHash((blockOf(file, id) || { body: "" }).body) === own.hash;
    const out = answerIn(file, id, lines, { text, line });
    if (out.text === undefined) return out;
    put = out.line;
    if (known) now = await textHash(blockOf(out.text, id).body);
    return out;
  });
  if (why) return { why };
  own.hash = now;
  return { line: put };
}

/** Only the engine writes a drawing, and none for a code requirement.
 * implements: REQ-DIAGRAM-1213 */
export const canDraw = (r) => served() && r.level !== "code" && !!(EVIDENCE[r.id] || {}).hash;

/** Save `svg` as the drawing of `id`, "" to take it away, or throw why not.
 * implements: REQ-DIAGRAM-1210 */
export async function saveDiagram(id, svg) {
  const asked = { id, svg, was: (DIAGRAMS[id] || {}).hash || "", text: EVIDENCE[id].hash };
  if (sizeOf(asked) > MAX_ASKED) {
    throw new Error("The drawing is too large to save. Erase some of the pen strokes.");
  }
  const out = await ask("/diagram", asked);
  if (out.why) throw new Error(out.why);
  if (svg) DIAGRAMS[id] = { svg, hash: out.hash, old: false }; else delete DIAGRAMS[id];
}

/** For the smoke test, which chooses a folder of its own. */
export const forgetFolder = () => { folder = null; };
