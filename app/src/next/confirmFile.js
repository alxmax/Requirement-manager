// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1190
/* `status: confirmed`, written into the requirement files by the page.
 *
 * Opened by `sync --open`, the page asks the engine that serves it. Opened as a
 * file, it can write only in a browser with the File System Access API, and
 * only into a folder the reader picks. The answer is the reader's, so it holds only
 * for the text they read: a file whose text is no longer the one on the page is
 * left alone. Nothing but the word after `status:` changes. */
import { EVIDENCE, REPO } from "../lib/data.js";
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
export const canConfirm = (id) => (served() || canWrite()) && !!(EVIDENCE[id] || {}).hash;

/** The requirement `id` in a file's text: `{start, head, body}`, `head` being
 * its frontmatter. A file can hold several. */
export function blockOf(text, id) {
  const starts = [...text.matchAll(BLOCK_RE)].map((m) => m.index);
  for (let i = 0; i < starts.length; i += 1) {
    const block = text.slice(starts[i], starts[i + 1]);
    const close = block.indexOf("\n---", 3);
    const head = block.slice(0, close);
    if (close > 0 && new RegExp(`^id:[ \\t]*${id}[ \\t]*\\r?$`, "m").test(head)) {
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
  const status = /^status:[ \t]*([\w-]+)/m.exec(block.head);
  if (status && status[1] === to) return { text };
  if (!status || status[1] !== from) return { why: "Its status is no longer the one on this page." };
  if (await textHash(block.body) !== hash) {
    return { why: "Its text changed after this page was built. Run sync and read it again." };
  }
  const at = block.start + status.index + status[0].length - from.length;
  return { text: text.slice(0, at) + to + text.slice(at + from.length) };
}

/* The folder, chosen once: kept for this page, and in the browser for the next
 * one, where a single "allow" replaces choosing it again. */
let folder = null;
export const needsFolder = () => !served() && !folder;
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

/** Move the status of each of `ids` in its own file, to confirmed unless told
 * otherwise. `{written: [id], refused: [{id, why}]}`. Cancelling the folder picker
 * throws its AbortError, and nothing is written. */
export async function confirmAll(ids, from = "draft", to = "confirmed") {
  if (served()) {
    return ask("/status", { from, to,
      items: ids.map((id) => ({ id, hash: EVIDENCE[id].hash })) });
  }
  const dir = await requirementsFolder();
  const written = [], refused = [];
  for (const id of ids) {
    const { file, hash } = EVIDENCE[id];
    try {
      const handle = await fileIn(dir, file);
      const bytes = await (await handle.getFile()).arrayBuffer();
      const text = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(bytes);
      const out = await moveStatus(text, id, hash, from, to);
      if (out.why) { refused.push({ id, why: out.why }); continue; }
      if (out.text !== text) {
        const to = await handle.createWritable();
        await to.write(out.text);
        await to.close();
      }
      written.push(id);
    } catch (e) {
      refused.push({ id, why: e.name === "NotFoundError"
        ? "The file is not in the folder you chose." : String(e.message || e) });
    }
  }
  return { written, refused };
}

/** For the smoke test, which chooses a folder of its own. */
export const forgetFolder = () => { folder = null; };
