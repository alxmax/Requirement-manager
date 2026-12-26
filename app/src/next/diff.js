// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1184
/* Word-by-word comparison of two versions of a requirement's text.
 *
 * git gives whole clauses removed and added; a reader wants the word that
 * moved. A removed clause is paired with the added one it resembles most, and
 * the pair becomes one line with the old words struck and the new ones marked. */
const TOKEN_RE = /(`[^`]+`|\[\[[^\]]+\]\]|[^\s`[]+|\[)(\s*)/g;
const SAME = 0.45;       // below this two clauses are not versions of one another
const MAX_TOKENS = 700;  // the table is quadratic; a longer pair is shown whole

/** `[{text, kind, space}]`: kind is "code", "link" or "word". */
export function tokens(text) {
  const out = [];
  const plain = String(text || "").replace(/\*\*/g, "");
  for (const m of plain.matchAll(TOKEN_RE)) {
    const raw = m[1];
    const kind = raw[0] === "`" ? "code" : raw.startsWith("[[") ? "link" : "word";
    out.push({ kind, space: m[2] ? " " : "",
      text: kind === "code" ? raw.slice(1, -1)
        : kind === "link" ? raw.slice(2, -2) : raw });
  }
  return out;
}

/** Longest common subsequence of two token lists, as one list whose items
 * carry `op`: "=" kept, "-" removed, "+" added; and how alike they are. */
export function compare(a, b) {
  const x = tokens(a), y = tokens(b), n = x.length, m = y.length;
  if (!n || !m || n > MAX_TOKENS || m > MAX_TOKENS) return { same: 0, parts: [] };
  const w = m + 1, best = new Uint16Array((n + 1) * w);
  for (let i = n - 1; i >= 0; i--) {
    for (let j = m - 1; j >= 0; j--) {
      best[i * w + j] = x[i].text === y[j].text ? best[(i + 1) * w + j + 1] + 1
        : Math.max(best[(i + 1) * w + j], best[i * w + j + 1]);
    }
  }
  const parts = [];
  let i = 0, j = 0;
  while (i < n || j < m) {
    if (i < n && j < m && x[i].text === y[j].text) {
      parts.push({ ...y[j], op: "=" }); i++; j++;
    } else if (i < n && (j === m || best[(i + 1) * w + j] >= best[i * w + j + 1])) {
      parts.push({ ...x[i++], op: "-" });
    } else parts.push({ ...y[j++], op: "+" });
  }
  return { same: (2 * best[0]) / (n + m), parts };
}

const all = (text, op) => tokens(text).map((p) => ({ ...p, op }));

/** Lines a reader can scan: `{tag, text, parts}` with tag "Edited", "Added" or
 * "Removed"; `text` is the clause as it stands now, null for a removed one. */
export function clauseChanges(removed, added) {
  const left = [...removed], edited = [], fresh = [];
  added.forEach((text) => {
    let hit = null;
    left.forEach((old) => {
      const d = compare(old, text);
      if (d.same > SAME && (!hit || d.same > hit.same)) hit = { ...d, old };
    });
    if (hit) {
      left.splice(left.indexOf(hit.old), 1);
      if (hit.parts.some((p) => p.op !== "=")) {
        edited.push({ tag: "Edited", text, parts: hit.parts });
      }
    } else fresh.push({ tag: "Added", text, parts: all(text, "+") });
  });
  return [...edited, ...fresh,
    ...left.map((text) => ({ tag: "Removed", text: null, parts: all(text, "-") }))];
}

const CASE_LABEL = /^((?:CASE|AC)-(\d+))\b/;
const DASH = /^[—–:-]+$/;
export const plain = (text) => String(text || "").replace(/[^\p{L}\p{N}]+/gu, " ").trim().toLowerCase();
const shown = (line) => line.parts.map((p) => p.op + plain(p.text)).join("|");

/** The rule and case lines of one change, each said once: a case carries its
 * `label` and number apart from its text, and one that only repeats a rule's
 * change is folded into that rule as `also`.
 * implements: REQ-REVIEWUI-1188 */
export function foldCases(rules, cases) {
  const by = new Map(rules.map((l) => [shown(l), { ...l, also: [] }]));
  const kept = [];
  cases.forEach((line) => {
    const m = CASE_LABEL.exec((line.parts[0] || {}).text || "");
    if (!m) { kept.push(line); return; }
    const rest = line.parts.slice(1);
    if (rest[0] && DASH.test(rest[0].text)) rest.shift();
    const own = { ...line, label: m[1], n: Number(m[2]), parts: rest };
    const rule = by.get(shown(own));
    if (rule) rule.also.push(own); else kept.push(own);
  });
  return { rules: [...by.values()], cases: kept };
}

const STEPS = ["Given", "When", "Then"];

/** A case's words as `[{word, parts}]`: what comes before the first step has
 * no word. Steps count only in their own order, so "Then" inside a sentence
 * does not open one. */
export function stepsOf(parts) {
  const out = [{ word: "", parts: [] }];
  let next = 0;
  parts.forEach((p) => {
    const at = STEPS.indexOf(p.text);
    if (p.kind === "word" && p.op !== "-" && at >= next) {
      next = at + 1; out.push({ word: p.text, parts: [] });
    } else out[out.length - 1].parts.push(p);
  });
  return out.filter((s) => s.parts.length);
}
