// implements: ARCH-VIEWER-007
/* Requirement Manager dataset.
 *
 * Empty until `loadData()` (see loadData.js) adopts the engine's `_map.json`
 * export. There is no built-in demo: with no map the app says so instead of
 * showing invented requirements (ADR-0065). Importers use named imports —
 * these are ES live bindings, so a reassignment is seen everywhere. */

// ---- live bindings: reassigned by setRegistry() / setRepo() ----------------
export let REQUIREMENTS = [];
export let REQ_EDGES = [];
export let REQ_BY_ID = {};
// owner/repo the loaded map describes (engine-emitted); null = no engine data,
// header falls back to a generic label.
export let REPO = null;
export let TODOS = [];
/* Known bugs by module, from `requirements/bugs/` and the repository's own
 * `BUG_SOURCES`. Empty for a repository that keeps none.
 * implements: REQ-BUGS-1121 */
export let BUGS = [];
/* The register: closed bugs with when, in which version and commit, and how
 * a repository's own bug tables are shaped, for the page's writes.
 * implements: REQ-BUGS-1129 */
export let BUGS_FIXED = [];
export let BUG_FORMAT = {};
export let FORGE = null;
// `MAP_LANGUAGE` from requirements/_config.json, `en` when absent. It
// sets the viewer's DEFAULT locale; a reader's own choice
// (localStorage) still wins, because a preference beats a default.
// implements: REQ-MAPSTAMP-1125
export let LANGUAGE = "en";
// The CLI as data, straight off _map.json (generated from the engine's command
// registry). Empty when a map produced before v4.0.0 carries none.
export let COMMANDS = [];
/* The engine's own `health` and `design` records, verbatim. Deliberately NOT
 * recomputed here: `next` already prints these two numbers, and a second
 * definition in JavaScript is how the CLI and the viewer come to disagree
 * about how the repo is doing. Null until a map carrying them is loaded —
 * an older map has neither key, and the rail then shows nothing rather than
 * an invented zero.  implements: REQ-VIEWER-969 */
export let HEALTH = null;
export let DESIGN = null;
/* Planning sidecar from requirements/_planning.json (legacy: `targets`
 * key). Lanes, bars, milestone due dates and the release cadence. Null
 * until loaded. */
export let TARGETS = null;
/* ROADMAP.md's horizon plan, as the engine parsed it: one entry per
 * `- [ ]` / `- [x]` item under Now / Next / Later / Not now, with its
 * `req:` and `unpark:`. Empty for a repo with no ROADMAP.md and for
 * any map written before v7.6.0, which is what gates the Horizons
 * mode off — absent is NOT an empty plan, it is no plan file.
 * implements: REQ-VIEWER-999 */
export let ROADMAP = [];
/* What already shipped, one row per calendar month, derived by the engine from
 * CHANGELOG.md. Facts, not plan — the Gantt draws it left of the today line.
 * implements: REQ-HISTORY-1081 */
export let HISTORY = [];
/* The map's `trace` block (ADR-0091): coverage of the code by the trace,
 * tested-by suggestions by tier, corpus hygiene, a repository's own design
 * rules. Absent from an older map.  implements: REQ-MAP-1144 */
export let TRACE = null;
/* The branch git was on when the map was written, when it could say.
 * Absent is not a wrong answer — a detached HEAD or no work tree both
 * read as unknown, and the band keeps its former label.
 * implements: REQ-PLANBRANCH-1011 */
export let BRANCH = null;
/* Which build this page is: `_map.html` carries the time, and any map the
 * engine version. Nothing renders for a map with neither.
 * implements: REQ-MAPSTAMP-1124 */
export let ENGINE_VERSION = null;
/* Each requirement's contract revisions, read from git by `sync --history`
 * and written into `_map.html` only, never `_map.json` (ADR-0099). Empty
 * when the page was built without it: the spec then shows no history.
 * implements: REQ-REVISION-1159 */
export let REVISIONS = {};
export let GENERATED_AT = null;
/* The code and the tests behind each requirement, `{id: {file, code, tests}}`,
 * written into `_map.html` only by `sync --evidence`. Empty without it.
 * implements: ARCH-REVIEWUI-082 */
export let EVIDENCE = {};
// implements: REQ-PROOF-1230
export let EVIDENCE_COMMIT = null;
export let EVIDENCE_FORGE = null;
/* `{reqs, root}`: the engine's path from the requirements and from the code
 * root, in `_map.html` only. implements: REQ-REVIEWUI-1203 */
export let ENGINE_PLACE = null;
/* `{id: {svg, hash, old}}`, the drawing beside a requirement, in `_map.html`
 * only; the page `sync --open` serves brings the files as they are now.
 * implements: REQ-DIAGRAM-1211 */
export let DIAGRAMS = {};

function derive() {
  REQ_EDGES = REQUIREMENTS.flatMap(r => (r.deps || []).map(d => [r.id, d]));
  // no prototype: `constructor` is an id no map holds, not one it has
  REQ_BY_ID = Object.assign(Object.create(null),
    Object.fromEntries(REQUIREMENTS.map(r => [r.id, r])));
}
derive();

/** Adopt one engine `_map.json` export — the single entry point
 *  loadData uses. */
export function adoptMapExport(data) {
  // implements: REQ-VIEWER-969
  if (!data || typeof data !== "object") return;
  if (Array.isArray(data.nodes)) { REQUIREMENTS = data.nodes; derive(); }
  if ("repo" in data) REPO = data.repo || null;
  if ("language" in data) {
    LANGUAGE = ["ro", "de", "both"].includes(data.language)
      ? data.language : "en";
  }
  if ("todos" in data) TODOS = Array.isArray(data.todos) ? data.todos : [];
  BUGS = Array.isArray(data.bugs) ? data.bugs : [];
  BUGS_FIXED = Array.isArray(data.bugs_fixed) ? data.bugs_fixed : [];
  BUG_FORMAT = data.bug_format || {};
  FORGE = data.forge || null;
  if ("roadmap" in data) {
    ROADMAP = Array.isArray(data.roadmap) ? data.roadmap : [];
  }
  if ("history" in data) {
    HISTORY = Array.isArray(data.history) ? data.history : [];
  }
  if ("branch" in data) {
    BRANCH = (typeof data.branch === "string" && data.branch)
      ? data.branch : null;
  }
  ENGINE_VERSION = data.engine_version || null;
  EVIDENCE_COMMIT = typeof data.evidence_commit === "string" &&
    /^(?:[a-f0-9]{40}|[a-f0-9]{64})$/.test(data.evidence_commit) ? data.evidence_commit : null;
  EVIDENCE_FORGE = typeof data.evidence_forge === "string" ? data.evidence_forge : null;
  REVISIONS = (data.revisions && typeof data.revisions === "object")
    ? data.revisions : {};
  GENERATED_AT = data.generated_at || null;
  EVIDENCE = (data.evidence && typeof data.evidence === "object")
    ? data.evidence : {};
  ENGINE_PLACE = (data.engine_place && typeof data.engine_place.root === "string")
    ? data.engine_place : null;
  DIAGRAMS = (typeof window !== "undefined" && window.__REQMAP_DIAGRAMS__)
    || data.diagrams || {};
  if ("commands" in data) {
    COMMANDS = Array.isArray(data.commands) ? data.commands : [];
  }
  const health = data.health, design = data.design;
  HEALTH = (health && typeof health.score === "number") ? health : null;
  DESIGN = (design && typeof design.score === "number") ? design : null;
  TRACE = (data.trace && typeof data.trace === "object"
    && data.trace.coverage) ? data.trace : null;
  const planning = data.planning || data.targets;
  TARGETS = (planning && typeof planning === "object") ? planning : null;
}

/* ---- coverage --------------------------------------------------------------
   This is a TEST axis and nothing else. `status: draft` is a REVIEW state
   and is shown by the status pill; folding it in here reported a draft with
   twenty tests as "untested" — a whole corpus of 55 read untested until it
   was promoted, and `health` jumped 0 → 96 without a single test being
   written.
   `clauses`/`covered`/`gap` are emitted by the engine (per labelled
   criterion) or not at all: absent means NOT MEASURED, and nothing here may
   substitute a number of its own. The previous fallback took `clauses` from
   the CONTRACT line count and `covered` from the tested-by badge, so a
   requirement with three real tests displayed "0 / 8 clauses covered". */
export function coverageOf(r) {
  if (r.status === "deprecated") return "exempt";
  if (r.test_exempt) return "exempt";
  // covered by an edge, not by code
  if (r.layer === "need" || r.layer === "aggregate") return "exempt";
  const hasImpl = r.members.some(m => m.role === "implements");
  const hasTest = r.members.some(m => m.role === "tested-by");
  if (!hasImpl) return "untested";       // orphan — nothing to cover
  // engine-measured per-criterion data
  if (r.covered != null && r.clauses) {
    return r.covered >= r.clauses
      ? "tested" : (r.covered > 0 ? "partial" : "untested");
  }
  return hasTest ? "tested" : "untested";
}

/* Why a requirement is exempt — three different reasons that used to render
   as one ("test-exempt — skipped by the gate"), including for a `need` that
   carries real tests and no `test_exempt` at all. */
export function exemptReason(r) {
  if (r.status === "deprecated") return "deprecated — skipped by the gate";
  if (r.test_exempt) return "test-exempt — skipped by the gate";
  if (r.layer === "need") {
    return "satisfied by other requirements — no code of its own";
  }
  if (r.layer === "aggregate") {
    return "covered by its dependencies — no code of its own";
  }
  return "";
}

export function coverageDetail(r) {
  const state = coverageOf(r);
  const measured = r.covered != null && r.clauses != null;
  return {
    state, measured, gap: r.gap,
    clauses: measured ? r.clauses : 0,
    covered: measured ? r.covered : 0,
  };
}
