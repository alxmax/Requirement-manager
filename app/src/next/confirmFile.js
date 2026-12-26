// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1190
/* `status: confirmed`, written into the requirement files by the page.
 *
 * A page can write only in a browser with the File System Access API, and only
 * into a folder the reader picks. The answer is the reader's, so it holds only
 * for the text they read: a file whose text is no longer the one on the page is
 * left alone. Nothing but the word after `status:` changes. */
import { EVIDENCE } from "../lib/data.js";
import { canWrite } from "../lib/bugFile.js";

const BLOCK_RE = /^---[ \t]*\r?\n(?=id:)/gm;

/** Whether this page can write the answer for `id`: the browser allows it and
 * the page knows the file and the text it was built from. */
export const canConfirm = (id) => canWrite() && !!(EVIDENCE[id] || {}).hash;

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

/** `{text}` with `id` confirmed, or `{why}` with the reason it was not. */
export async function confirmIn(text, id, hash) {
  const block = blockOf(text, id);
  if (!block) return { why: "The file does not hold this requirement." };
  const status = /^status:[ \t]*([\w-]+)/m.exec(block.head);
  if (status && status[1] === "confirmed") return { text };
  if (!status || status[1] !== "draft") {
    return { why: "Its status is no longer draft." };
  }
  if (await textHash(block.body) !== hash) {
    return { why: "Its text changed after this page was built. Run sync and read it again." };
  }
  const at = block.start + status.index + status[0].length - "draft".length;
  return { text: text.slice(0, at) + "confirmed" + text.slice(at + "draft".length) };
}

let folder = null;   // chosen once per page

async function requirementsFolder() {
  if (folder) return folder;
  // the id makes the browser open where the reader last chose
  const dir = await window.showDirectoryPicker({ id: "reqmap", mode: "readwrite" });
  try { await dir.getFileHandle("_map.json"); } catch {
    throw new Error("Choose the requirements folder, the one that holds _map.json.");
  }
  folder = dir;
  return dir;
}

async function fileIn(dir, path) {
  const parts = path.split("/");
  const inside = parts.slice(parts.lastIndexOf(dir.name) + 1);
  let at = dir;
  for (const name of inside.slice(0, -1)) at = await at.getDirectoryHandle(name);
  return at.getFileHandle(inside[inside.length - 1]);
}

/** Confirm each of `ids` in its own file, reading every file first.
 * `{written: [id], refused: [{id, why}]}`. Cancelling the folder picker
 * throws its AbortError, and nothing is written. */
export async function confirmAll(ids) {
  const dir = await requirementsFolder();
  const written = [], refused = [];
  for (const id of ids) {
    const { file, hash } = EVIDENCE[id];
    try {
      const handle = await fileIn(dir, file);
      const bytes = await (await handle.getFile()).arrayBuffer();
      const text = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(bytes);
      const out = await confirmIn(text, id, hash);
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
