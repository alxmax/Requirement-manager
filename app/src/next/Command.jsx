// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1203
/* The command that opens this page through the engine, whole: the interpreter,
 * the engine's real path, and a button that copies it. */
import { useState } from "react";
import { ENGINE_PLACE } from "../lib/data.js";
import { useI18n } from "../lib/i18n.jsx";
import { ownFolder } from "./confirmFile.js";

const join = (folder, rel) => {
  const sep = folder.includes("\\") ? "\\" : "/";
  const parts = folder.split(sep);
  rel.split("/").forEach((p) => { if (p === "..") parts.pop(); else if (p !== ".") parts.push(p); });
  return parts.join(sep);
};

/** `{text, note}`: absolute when the page lies in its own repository, else as
 * it is run from the repository's folder. */
export function openCommand(place = ENGINE_PLACE, own = ownFolder(),
  windows = typeof navigator !== "undefined" && /Win/.test(navigator.userAgent || "")) {
  const python = windows || /^[A-Za-z]:/.test(own) ? "python" : "python3";
  if (!place) {
    return { text: `${python} reqmap.py sync --open`,
      note: "The engine is not in this repository: put the folder it is in before reqmap.py, or ask your assistant to open the review page." };
  }
  if (own) {
    return { text: `${python} -X utf8 "${join(own, place.reqs)}" sync --open --reqs "${own}"`, note: "" };
  }
  const path = /[^\w./-]/.test(place.root) ? `"${place.root}"` : place.root;
  return { text: `${python} -X utf8 ${path} sync --open`, note: "Run it in the repository's folder." };
}

export function Command() {
  const { t } = useI18n();
  const [done, setDone] = useState(false);
  const { text, note } = openCommand();
  const copy = () => {
    try { navigator.clipboard.writeText(text).then(() => setDone(true), () => {}); } catch { /* it can be selected */ }
  };
  return (
    <span className="nx-cmd">
      <code>{text}</code>
      <button type="button" onClick={copy}>{t(done ? "Copied" : "Copy")}</button>
      {note && <small>{t(note)}</small>}
    </span>
  );
}
