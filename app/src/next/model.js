// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1182
/* What the review UI shows, worked out from the map: which requirements wait
 * for a person and why, what changed since each was confirmed, and how the
 * corpus is grouped. Pure; every function reads the live registry bindings. */
import {
  REQUIREMENTS, REQ_BY_ID, REVISIONS, EVIDENCE, HEALTH, REPO, coverageOf,
} from "../lib/data.js";
import { computeProblems } from "../views/ProblemsView.jsx";
import { bugsNaming } from "../views/spec/SpecParts.jsx";
import { openQuestions, isObserved, isAuditFinding } from "../lib/tree.js";
import { clauseChanges, foldCases, plain } from "./diff.js";
import { alsoDecides, isClear, readQuestion } from "./questions.js";

const CASE_RE = /^(?:CASE|AC)-\d+\b|^Scenario:/;
const BOILERPLATE = /^Every bullet below is binding/;
export const isCase = (u) => CASE_RE.test(u);
const isRule = (u) => !isCase(u) && !BOILERPLATE.test(u);

/** Newest first; empty when the page was built without `--evidence`. */
export function revisionsOf(id) {
  const h = REVISIONS[id];
  return h && h.available ? [...h.revisions].reverse() : [];
}

/** What git could tell the page: "ok", "" when it was built without
 * `--evidence`, or git's own reason (a shallow clone) for having none.
 * Without it nobody can say whether a draft was confirmed before. */
export function historyState() {
  const all = Object.values(REVISIONS);
  if (all.some((h) => h.available)) return "ok";
  return all.length ? all[0].reason || "?" : "";
}

export const evidenceOf = (id) => ({ code: [], tests: {}, file: "", ...EVIDENCE[id] });
export const confirmedAt = (id) => (REVISIONS[id] || {}).confirmed || null;

const split = (removed, added) => foldCases(
  clauseChanges(removed.filter(isRule), added.filter(isRule)),
  clauseChanges(removed.filter(isCase), added.filter(isCase)));

/** The net change over several revisions: a clause that came and went again
 * inside them is not a change. */
export function changesSince(id, rev) {
  const removed = new Set(), added = new Set();
  [...revisionsOf(id)].reverse().filter((v) => v.rev > rev).forEach((v) => {
    v.removed.forEach((u) => { if (!added.delete(u)) removed.add(u); });
    v.added.forEach((u) => { if (!removed.delete(u)) added.add(u); });
  });
  return split([...removed], [...added]);
}

export const changesIn = (v) => split(v.removed, v.added);

/** `[{key, date, subject, changes}]`: what the history buttons open. The first
 * is everything since the confirmation, when that is more than one revision. */
export function versionsOf(id) {
  const revs = revisionsOf(id), sure = confirmedAt(id);
  const after = sure ? revs.filter((v) => v.rev > sure.rev).length : 0;
  const list = revs.map((v) => ({ key: "r" + v.rev, first: v.rev === 1,
    date: v.date, subject: v.subject, commit: v.commit, changes: () => changesIn(v) }));
  return after > 1
    ? [{ key: "since", since: sure.date, date: sure.date, subject: "",
         changes: () => changesSince(id, sure.rev) }, ...list]
    : list;
}

const LOOSE = {
  untested: "It is confirmed and built, but no test checks it. Write one, or say why it needs none.",
  partial: "Some of its cases have no test. Tag the test that covers them, or write it.",
  unimplemented: "It is confirmed, but no code points to it. Tag the code, or write it.",
  dangling: "Code carries this tag, but no requirement has the id. Correct the tag, or write the requirement.",
};
const SHORT = { untested: "No test", partial: "Case without test",
  unimplemented: "No code", dangling: "Unknown tag" };

const latest = (id) => (revisionsOf(id)[0] || {}).date || "";
/* The key a handled item is remembered under: a later edit makes a new one,
 * also on a page that carries no history. */
const stamp = (r) => r.id + "@" + ((revisionsOf(r.id)[0] || {}).hash || evidenceOf(r.id).hash || "");

/** One item per open question of a live requirement, an audit's findings left
 * out. `lines` is where the file holds it, empty when the page cannot tell.
 * `table` marks one that can be answered without opening it; those come last.
 * implements: REQ-REVIEWUI-1197 */
function questionItems() {
  const items = REQUIREMENTS.filter((r) => r.status !== "deprecated").flatMap((r) => {
    const held = evidenceOf(r.id).asks || [];
    return openQuestions(r)
      .filter((q) => !isAuditFinding(q) && (r.status === "confirmed" || !isObserved(q)))
      .map((q) => {
        const { lines, source } = held.find((a) => a.q === q) || { lines: [] };
        const bugs = bugsNaming(r.id), also = alsoDecides(q).filter((id) => id !== r.id);
        const urgent = bugs.some((b) => /^P[0-2]$/.test(b.prio));
        return { key: r.id + "?" + q.slice(0, 160), id: r.id, r, g: "ask", q, lines, source,
          bugs, also, meta: bugs.length ? bugs[0].prio : "",
          table: !!source && !urgent && also.every((id) => REQ_BY_ID[id])
            && isClear(readQuestion(q)) };
      });
  }).sort(byWait);
  return [...items.filter((i) => !i.table), ...items.filter((i) => i.table)];
}

/* What holds up the most comes first: the worst open bug that names it, how many
 * requirements it settles, a draft that waits for it.
 * implements: REQ-REVIEWUI-1232 */
const byWait = (a, b) => (a.meta || "P9").localeCompare(b.meta || "P9")
  || b.also.length - a.also.length
  || (b.r.status === "draft") - (a.r.status === "draft") || a.id.localeCompare(b.id);

/** Everything that waits for a person, in reading order.
 * `g` is the group: broken, edited, fresh, ask, loose. */
export function inboxItems() {
  const drafts = REQUIREMENTS.filter((r) => r.status === "draft");
  const byDate = (a, b) => latest(b.id).localeCompare(latest(a.id)) || a.id.localeCompare(b.id);
  const wait = drafts.sort(byDate).map((r) => {
    const sure = confirmedAt(r.id);
    const change = sure ? changesSince(r.id, sure.rev) : null;
    const n = change ? change.rules.length + change.cases.length : 0;
    return { key: stamp(r), id: r.id, r, g: n ? "edited" : "fresh", change, sure,
      date: latest(r.id) };
  });
  const loose = [], seen = new Set();
  computeProblems().forEach((p) => {
    if (!LOOSE[p.signal] || seen.has(p.id)) return;
    const r = REQ_BY_ID[p.id];
    if (r && r.status === "draft") return;
    seen.add(p.id);
    loose.push({ key: p.id + "@" + p.signal, id: p.id, r, signal: p.signal,
      g: p.sev === "ERROR" ? "broken" : "loose", meta: SHORT[p.signal],
      todo: LOOSE[p.signal] });
  });
  const of = (g, list) => list.filter((i) => i.g === g);
  return [...of("broken", loose), ...of("edited", wait), ...of("fresh", wait),
    ...questionItems(), ...of("loose", loose)];
}

export const gateErrors = () => (HEALTH && typeof HEALTH.gate_errors === "number"
  ? HEALTH.gate_errors : 0);

/* ---- cases ---------------------------------------------------------------- */
const STEP_RE = /^\s*(Given|When|Then|And|But)\b\s*(.*)$/i;

/* The one case of an atomic requirement: the engine sends it as a single line. */
function scenario(line) {
  const said = /^Scenario:\s*(.*)$/s.exec(line);
  if (!said) return { label: "", title: line, steps: [] };
  const [title, ...rest] = said[1].split(/(?:^|\s+)(Given|When|Then|And|But)\s+/);
  const steps = [];
  for (let i = 0; i < rest.length; i += 2) steps.push([rest[i], rest[i + 1]]);
  return { label: "", title, steps };
}

/** `[{label, title, steps: [[word, text]], tests}]` from the authored text. */
export function casesOf(r) {
  const tests = evidenceOf(r.id).tests || {};
  const out = [];
  (r.gwt || "").split("\n").forEach((line) => {
    const s = line.trim();
    if (!s) return;
    const head = /^((?:CASE|AC)-\d+)\b\s*[—–:-]*\s*(.*)$/.exec(s);
    if (head) { out.push({ label: head[1], title: head[2], steps: [] }); return; }
    const step = STEP_RE.exec(line);
    if (!out.length) out.push({ label: "", title: "", steps: [] });
    const now = out[out.length - 1];
    if (step) now.steps.push([step[1][0].toUpperCase() + step[1].slice(1).toLowerCase(), step[2]]);
    else if (now.steps.length) now.steps[now.steps.length - 1][1] += " " + s;
    else now.title = (now.title + " " + s.replace(/^- /, "")).trim();
  });
  if (!out.length) (r.acc || []).forEach((a) => out.push(scenario(a)));
  return out.map((c) => ({ ...c, tests: tests[c.label] || [] }));
}

/** The number of the rule a case only repeats, or 0. */
export const repeats = (r, c) => (c.steps.length || !c.title ? 0
  : r.contract.findIndex((u) => plain(u) === plain(c.title)) + 1);

/** Whether the repository ties tests to single cases for this requirement. */
export const perCase = (r) => Object.keys(evidenceOf(r.id).tests || {}).length > 0;
export const membersOf = (r, role) => (r.members || []).filter((m) => m.role === role);

/* ---- areas ----------------------------------------------------------------- */
const MIN_AREAS = 5;

const parentOf = (r) => (r.satisfies || []).find((p) => REQ_BY_ID[p] && p !== r.id);
function childMap() {
  const kids = new Map();
  REQUIREMENTS.forEach((r) => {
    const p = parentOf(r);
    if (p) kids.set(p, [...(kids.get(p) || []), r]);
  });
  return kids;
}

/** `[{key, title, head, sets}]`, each set one capability and what is under it.
 * The tree is opened from the top until it gives at least five areas, so a
 * corpus with one root and a corpus with three both split into parts a person
 * recognises. A corpus with no tree is grouped by the area in its ids.
 * implements: REQ-REVIEWUI-1185 */
export function areasOf() {
  const kids = childMap();
  if (!kids.size) {
    const by = new Map();
    REQUIREMENTS.forEach((r) => by.set(r.area, [...(by.get(r.area) || []), r]));
    return [...by].map(([key, list]) => ({ key, title: key, head: null, sets: [list] }));
  }
  let heads = REQUIREMENTS.filter((r) => !parentOf(r));
  while (heads.length < MIN_AREAS && heads.some((r) => kids.has(r.id))) {
    heads = heads.flatMap((r) => kids.get(r.id) || [r]);
  }
  const under = (r, seen = new Set()) => (seen.has(r.id) ? [] : (seen.add(r.id),
    [r, ...(kids.get(r.id) || []).flatMap((k) => under(k, seen))]));
  const areas = heads.filter((r) => kids.has(r.id)).map((r) => ({
    key: r.id, title: r.title, head: r,
    sets: (kids.get(r.id) || []).map((k) => under(k)),
  }));
  const placed = new Set(areas.flatMap((a) => [a.key, ...a.sets.flat().map((r) => r.id)]));
  // the roots opened, the heads with nothing under them, and any parents in a loop
  const single = REQUIREMENTS.filter((r) => !placed.has(r.id));
  return single.length
    ? [...areas, { key: "", title: null, head: null, sets: [single] }] : areas;
}

export function familyOf(r) {
  const kids = childMap(), up = REQ_BY_ID[parentOf(r)];
  // every link counts here, though a tree gives a requirement one place only
  const own = REQUIREMENTS.filter((k) => k !== r && (k.satisfies || []).includes(r.id));
  const parents = [...new Set(r.satisfies || [])].map((p) => REQ_BY_ID[p]).filter((p) => p && p !== r);
  return { parents, made: own,
    near: own.length || !up ? [] : (kids.get(up.id) || []).filter((k) => k.id !== r.id) };
}

/* ---- handled items, kept between visits ------------------------------------ */
const STORE = (what) => `reqmap.review.${what}.${REPO || "local"}`;
/** The kept keys that still name an item of this map: "done" for what the
 * reader handled, "written" for what is already in the files. */
export function readKeys(what, items) {
  try {
    const kept = JSON.parse(window.localStorage.getItem(STORE(what)) || "[]");
    const live = new Set(items.map((i) => i.key));
    return Array.isArray(kept) ? kept.filter((k) => live.has(k)) : [];
  } catch { return []; }
}
export function storeKeys(what, keys) {
  try { window.localStorage.setItem(STORE(what), JSON.stringify(keys)); } catch { /* not fatal */ }
}
/** `{item key: the line in the file}`, for taking an answer back. */
export function readAnswers(items) {
  try {
    const kept = JSON.parse(window.localStorage.getItem(STORE("answers")) || "{}");
    return Object.fromEntries(items.filter((i) => typeof kept[i.key] === "string")
      .map((i) => [i.key, kept[i.key]]));
  } catch { return {}; }
}
export { coverageOf };
