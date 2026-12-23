// implements: REQ-VIEWER-1170
/* The reader's theme, kept across visits. Guarded like the language: a
 * file:// page in a hardened browser can throw on the accessor itself. */
const KEY = "reqmap.viewer.theme";

export function readTheme() {
  try {
    return window.localStorage.getItem(KEY) === "dark" ? "dark" : "light";
  } catch { return "light"; }
}

export function storeTheme(theme) {
  try { window.localStorage.setItem(KEY, theme); } catch { /* not fatal */ }
}
