// implements: ARCH-BUGS-078
// implements: REQ-BUGS-1121
// implements: REQ-BUGS-1122
// implements: REQ-BUGS-1123
// implements: REQ-BUGS-1129
// implements: REQ-VIEWER-1151
// implements: REQ-VIEWER-1152
import { useMemo, useState } from "react";
import { createPortal } from "react-dom";
import {
  BUGS, BUGS_FIXED, FORGE, REPO, REQUIREMENTS,
} from "../../lib/data.js";
import {
  fixedIn, fixedSince, medianDays, pageOf, weekly, weekOf,
} from "../../lib/bugStats.js";
import { Icon } from "../../lib/icons.jsx";
import { BugChart } from "./BugChart.jsx";
import { pressable } from "../../lib/ui.jsx";
import { useI18n } from "../../lib/i18n.jsx";
import {
  bugCommand, canWrite, moduleFile, saveBug,
} from "../../lib/bugFile.js";
import { ChipRow } from "./ProblemsPanels.jsx";
import {
  PrintSheet, usePrinting, downloadXlsx, exportName,
} from "../../lib/exportDoc.jsx";
import { bugRows } from "../../lib/exportRows.js";

const PAGE_SIZE = 25;
const PRIOS = ["P0", "P1", "P2", "P3", "P4"];
const PRIO_NAME = { P0: "critical", P1: "high", P2: "medium", P3: "low",
  P4: "minor" };
const SEV = { P0: "ERROR", P1: "ERROR", P2: "WARN", P3: "REVIEW", P4: "REVIEW" };
const COUNT = {
  marginLeft: 6, opacity: .7, fontFamily: "var(--font-mono)", fontSize: 11,
};
/** The reader's own day: `toISOString` alone is UTC, a day behind at night. */
const today = () => {
  const now = new Date();
  return new Date(now - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
};
const shortDate = (d) => (d || "").split("-").reverse().join(".");

/** What the form offers as a module: every module with a bug, and every
 * capability the map names, so a repository with no bugs still has a list. */
export function moduleChoices(bugs, requirements) {
  const capabilities = requirements
    .filter((r) => r.level === "architecture" && r.status !== "deprecated")
    .map((r) => r.title);
  return [...new Set([...bugs.map((b) => b.module), ...capabilities])].sort();
}

export function BugForm({ modules, add, close, error }) {
  const { t } = useI18n();
  const [f, setF] = useState({ title: "", module: "", prio: "P2",
    date: today(), where: "", why: "" });
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });
  const ready = f.title.trim() && moduleFile(f.module);
  return (
    <form className="bug-form" onSubmit={(e) => {
      e.preventDefault();
      if (ready) add({ ...f, title: f.title.trim(), module: f.module.trim() });
    }}>
      <label className="bug-wide">{t("What is broken")}
        <input value={f.title} onChange={set("title")} autoFocus />
      </label>
      <label>{t("Module")}
        <input list="bug-modules" value={f.module} onChange={set("module")} />
        <datalist id="bug-modules">
          {modules.map((m) => <option key={m} value={m} />)}
        </datalist>
      </label>
      <label>{t("Priority")}
        <select value={f.prio} onChange={set("prio")}>
          {PRIOS.map((p) => (
            <option key={p} value={p}>{p} · {t(PRIO_NAME[p])}</option>
          ))}
        </select>
      </label>
      <label>{t("Date")}
        <input type="date" value={f.date} onChange={set("date")} />
      </label>
      <label>{t("Where (file:line)")}
        <input value={f.where} onChange={set("where")} />
      </label>
      <label className="bug-wide">{t("Why it matters")}
        <textarea rows={2} value={f.why} onChange={set("why")} />
      </label>
      {error && <div className="bug-wide bug-error">{t(error)}</div>}
      <div className="q-panel-actions">
        <button className="btn btn-secondary" type="submit" disabled={!ready}>
          {t("Save bug")}
        </button>
        <button className="btn btn-ghost" type="button" onClick={close}>
          {t("Cancel")}
        </button>
      </div>
    </form>
  );
}

/** Expand / Collapse all: what a press leads to, the button's label, and
 * whether a group opens. `null` leaves a group to its own default.
 * implements: REQ-BUGS-1121 */
export const nextOpenAll = (openAll) => openAll !== true;
export const toggleAllLabel = (openAll) => (openAll === true
  ? "Collapse all" : "Expand all");
export const groupOpen = (openAll, fallback) => openAll ?? fallback;

const inOrder = (rows) => [...rows].sort((a, b) => a.prio.localeCompare(b.prio));
const located = (b) => b.file + (b.line ? `:${b.line}` : "");
/** What each priority means, in the colours the rows use, and what `*` is.
 * implements: REQ-BUGS-1121 */
export function PrioLegend() {
  const { t } = useI18n();
  return (
    <div className="bug-legend" aria-label={t("Priorities")}>
      <span className="bug-legend-h">{t("Priorities")}:</span>
      {PRIOS.map((p) => (
        <span key={p} className="bug-legend-i">
          <span className={"prob-sev sev-" + SEV[p]}>{p}</span> {t(PRIO_NAME[p])}
        </span>
      ))}
      <span className="bug-legend-i">
        <b>*</b> {t("estimated, not yet confirmed by a user")}
      </span>
    </div>
  );
}

const prioMix = (rows) => PRIOS.filter((p) => rows.some((b) => b.prio === p))
  .map((p) => [p, rows.filter((b) => b.prio === p).length]);

function BugFields({ b }) {
  const { t } = useI18n();
  return (
    <>
      {b.why && <p><b>{t("Why it matters")}:</b> {b.why}</p>}
      {b.where && <p><b>{t("Where")}:</b> <code>{b.where}</code></p>}
      {b.source && <p><b>{t("Source")}:</b> {b.source}</p>}
      {b.file && <p><b>{t("File")}:</b> <code>{located(b)}</code></p>}
    </>
  );
}

const commitOf = (row) => (row.commit && FORGE
  ? <a href={`${FORGE}/commit/${encodeURIComponent(row.commit)}`}
    target="_blank" rel="noreferrer"><code>{row.commit}</code></a>
  : row.commit ? <code>{row.commit}</code> : null);

function FixedLine({ row }) {
  const { t } = useI18n();
  const facts = [row.date && `${t("Found")} ${shortDate(row.date)}`,
    row.fixed && `${t("Fixed")} ${shortDate(row.fixed)}`,
    row.version && `${t("Version")} ${row.version}`].filter(Boolean);
  return (
    <div className="bug-fixed-row">
      <div><b>{row.prio} {row.id}</b> · {row.title}</div>
      <div className="bug-fixed-facts">
        {facts.join(" · ")} {commitOf(row)} {row.note ? `· ${row.note}` : ""}
      </div>
    </div>
  );
}

/** Previous and next under a list; nothing when it fits on one page. */
function Pager({ at, setPage }) {
  const { t } = useI18n();
  if (at.pages < 2) return null;
  return (
    <div className="bug-pager">
      <button className="btn btn-ghost" disabled={at.page === 0}
        onClick={() => setPage(at.page - 1)}>{t("Previous page")}</button>
      <span>{t("Page {n} of {m}", { n: at.page + 1, m: at.pages })}</span>
      <button className="btn btn-ghost" disabled={at.page === at.pages - 1}
        onClick={() => setPage(at.page + 1)}>{t("Next page")}</button>
    </div>
  );
}

/** Closed bugs and what they add up to: found against fixed by week, what was
 * still open then, and the median time to fix. The rows themselves wait for a
 * week or a search: a long register is not a list anyone reads top to bottom. */
export function BugHistory({ open, fixed, query }) {
  const { t } = useI18n();
  const [week, setWeek] = useState(null);
  const [page, setPage] = useState(0);
  if (!fixed.length) {
    return <div className="prob-empty"><b>{t("No bug has been closed yet.")}</b></div>;
  }
  const q = query.trim().toLowerCase();
  const closing = new Set(fixed.filter((r) => r.fixed)
    .map((r) => weekOf(r.fixed)));
  const pick = (w) => { setWeek(week === w ? null : w); setPage(0); };
  const chosen = q ? fixed.filter(
    (r) => `${r.id} ${r.title}`.toLowerCase().includes(q))
    : week ? fixedIn(fixed, week) : [];
  const at = pageOf([...chosen].reverse(), page, PAGE_SIZE);
  const weeks = weekly(open, fixed);
  return (
    <>
      <table className="bug-weeks">
        <thead><tr>
          <th>{t("Week")}</th><th>{t("Found")}</th><th>{t("Fixed")}</th>
          <th>{t("Still open")}</th>
        </tr></thead>
        <tbody>{weeks.map((w) => (
          <tr key={w.week}>
            <td>
              <button className="bug-week" aria-pressed={week === w.week}
                disabled={!closing.has(w.week)} onClick={() => pick(w.week)}>
                {shortDate(w.week)}
              </button>
            </td>
            <td>{w.found}</td><td>{w.fixed}</td>
            <td>{w.open}</td>
          </tr>
        ))}</tbody>
      </table>
      <BugChart weeks={weeks} chosen={week} pick={pick} dateOf={shortDate}
        canPick={(w) => closing.has(w)} />
      <div className="bug-medians">
        <b>{t("Median days to fix")}</b>
        <div>{t("By priority")}: {medianDays(fixed, "prio")
          .map(([name, days]) => `${name} ${days}`).join(" · ")}</div>
      </div>
      {at.rows.map((r) => <FixedLine key={r.id} row={r} />)}
      {!q && !week && (
        <div className="bug-medians">{t("Pick a week to see its bugs.")}</div>
      )}
      {q && !chosen.length && (
        <div className="prob-empty"><b>{t("No bugs found.")}</b></div>
      )}
      <Pager at={at} setPage={setPage} />
    </>
  );
}

/** The list as it goes on paper: every group open, every field out. Mounted
 * under <body> only while printing, and the print stylesheet hides the rest. */
export function BugReport({ groups, keys, scope, fixed = [] }) {
  const { t } = useI18n();
  const total = keys.reduce((n, k) => n + groups[k].length, 0);
  const head = [t("{n} bugs", { n: total }), today(), scope];
  return (
    <PrintSheet className="bug-report" dated={false}
      title={`${REPO ? `${REPO}: ` : ""}${t("Known bugs")}`} meta={head}>
      {keys.map((k) => (
        <section key={k}>
          <h2>{k}</h2>
          <p>{prioMix(groups[k]).map(([p, n]) => `${p} ${n}`).join(" · ")}</p>
          {inOrder(groups[k]).map((b) => (
            <div className="bug-print-row" key={b.id}>
              <span className={"prob-sev sev-" + SEV[b.prio]}>
                {b.prio}{b.estimated ? "*" : ""}
              </span>
              <div>
                <div className="bug-print-title">
                  <span className="ref">{b.ref}</span>{b.title}
                  {b.date ? ` · ${shortDate(b.date)}` : ""}
                </div>
                <BugFields b={b} />
              </div>
            </div>
          ))}
        </section>
      ))}
      {fixed.length > 0 && (
        <section>
          <h2>{t("Fixed in the last 30 days")}</h2>
          {fixed.map((r) => <FixedLine key={r.id} row={r} />)}
        </section>
      )}
    </PrintSheet>
  );
}

export function BugRow({ b, open, toggle }) {
  const { t } = useI18n();
  return (
    <div className={"prob-row bug-row" + (open ? " picked" : "")}
      {...pressable(toggle)}>
      <div className="bug-left">
        <span className={"prob-sev sev-" + SEV[b.prio]}>
          {b.prio}{b.estimated ? "*" : ""}
        </span>
        {b.date && <span className="bug-date">{shortDate(b.date)}</span>}
      </div>
      <div className="prob-body">
        <div className="prob-head">
          <span className="prob-id">{b.ref}</span>
          {b.added && <span className="bug-own">{t("added, run sync")}</span>}
        </div>
        <div className={"bug-title" + (open ? "" : " clamped")}>{b.title}</div>
        {open && (
          <div className="bug-more" onClick={(e) => e.stopPropagation()}>
            <BugFields b={b} />
          </div>
        )}
      </div>
    </div>
  );
}

function BugGroup({ label, rows, defaultOpen, pick, setPick }) {
  const [page, setPage] = useState(0);
  const at = pageOf(inOrder(rows), page, PAGE_SIZE);
  return (
    <details className="bug-group" open={defaultOpen}>
      <summary>
        <b>{label}</b><span style={COUNT}>{rows.length}</span>
        <span className="bug-mix">
          {prioMix(rows).map(([p, n]) => <span key={p}>{p} {n}</span>)}
        </span>
      </summary>
      {at.rows.map((b) => (
        <BugRow key={b.id} b={b} open={pick === b.id}
          toggle={() => setPick(pick === b.id ? null : b.id)} />
      ))}
      <Pager at={at} setPage={setPage} />
    </details>
  );
}

/** The bugs a search and a priority keep, counted per priority before the
 * priority filter and grouped by module in natural order. */
export function filterBugs(all, query, prio) {
  const q = query.trim().toLowerCase();
  const hay = (b) => `${b.ref} ${b.title} ${b.where || ""}`.toLowerCase();
  const found = all.filter((b) => !q || hay(b).includes(q));
  const counts = {};
  found.forEach((b) => { counts[b.prio] = (counts[b.prio] || 0) + 1; });
  const groups = {};
  found.filter((b) => !prio || b.prio === prio)
    .forEach((b) => { (groups[b.module] = groups[b.module] || []).push(b); });
  const keys = Object.keys(groups).sort(
    (a, b) => a.localeCompare(b, undefined, { numeric: true }));
  return { q, found, counts, groups, keys };
}

/** Open / Fixed, shown only when the register holds a row. */
function ViewToggle({ view, setView, openCount }) {
  const { t } = useI18n();
  if (!BUGS_FIXED.length) return null;
  return (
    <div className="bug-views">
      {["open", "fixed"].map((v) => (
        <button key={v} aria-pressed={view === v}
          className={"btn " + (view === v ? "btn-secondary" : "btn-ghost")}
          onClick={() => setView(v)}>
          {t(v === "open" ? "Open" : "Fixed")}
          <span style={COUNT}>
            {v === "open" ? openCount : BUGS_FIXED.length}
          </span>
        </button>
      ))}
    </div>
  );
}

/** The command to run when this browser cannot write the file itself. */
function CommandHint({ command }) {
  const { t } = useI18n();
  return (
    <div className="bug-form">
      <div className="bug-wide">
        {t("This browser cannot write to the repository. Run this "
          + "command, then `sync`:")}
      </div>
      <code className="bug-wide bug-command">{command}</code>
    </div>
  );
}

/** One group per module, or a line saying why there is none. */
function BugGroups({ filtered, total, ui, narrowed }) {
  const { t } = useI18n();
  const { openAll, gen, pick, setPick } = ui;
  const { groups, keys } = filtered;
  if (!keys.length) {
    return (
      <div className="prob-empty">
        <b>{t(total ? "No bugs found." : "No known bugs yet.")}</b>
      </div>
    );
  }
  return keys.map((k) => (
    <BugGroup key={`${k}:${gen}`} label={k} rows={groups[k]}
      defaultOpen={groupOpen(openAll, keys.length === 1 || narrowed)}
      pick={pick} setPick={setPick} />
  ));
}

/** A priority as the sheet writes it: the code, then its name ("P2 - Medium"),
 * the estimate's star kept on the code. */
export function prioLabel(prio, t) {
  const code = prio.replace(/\*$/, "");
  const name = PRIO_NAME[code] && t(PRIO_NAME[code]);
  return name ? `${prio} - ${name.charAt(0).toUpperCase()}${name.slice(1)}` : prio;
}

/** The bugs as a spreadsheet: priority, requirement, description. */
export function bugSheet(bugs, t) {
  return { name: t("Bugs"),
    header: [t("Priority"), t("Requirement"), t("Description")],
    rows: bugRows(bugs).map(([p, ...rest]) => [prioLabel(p, t), ...rest]),
    widths: [14, 22, 80] };
}

/** Search, Add bug and the two exports of what the filter shows. */
function BugBar({ query, setQuery, empty, add, pdf, xlsx }) {
  const { t } = useI18n();
  return (
    <div className="bug-bar">
      <input className="bug-search" placeholder={t("Search bugs")}
        value={query} onChange={(e) => setQuery(e.target.value)} />
      <button className="btn btn-secondary" onClick={add}>
        <Icon name="plus" size={13} /> {t("Add bug")}
      </button>
      <button className="btn btn-ghost bug-export" disabled={empty} onClick={pdf}>
        {t("Export PDF")}
      </button>
      <button className="btn btn-ghost" disabled={empty} onClick={xlsx}>
        {t("Export XLSX")}
      </button>
    </div>
  );
}

/** The filter in force, as the printed report's header names it. */
export const reportScope = (prio, query) =>
  [prio, query.trim()].filter(Boolean).join(" · ");

/** What adding a bug leads to: without the File System Access API the
 * `sync --bug` command; with it, the saved row marked as waiting for `sync`,
 * or the error. A cancelled folder picker is no error and keeps the form. */
export async function addOutcome(bug, write, save) {
  if (!write) return { command: bugCommand(bug), close: true };
  try {
    const { ref, file } = await save(bug);
    return { row: { ...bug, id: `new:${file}:${ref}`, ref, file, added: true },
      close: true };
  } catch (e) {
    return { error: e.name === "AbortError" ? null : e.message, close: false };
  }
}

/** Known bugs by module, the only grouping. `added` holds what this page
 * wrote, which the map cannot carry until the next `sync`. */
export function BugsPanel({ added, setAdded }) {
  const { t } = useI18n();
  const [prio, setPrio] = useState(null);
  const [query, setQuery] = useState("");
  const [adding, setAdding] = useState(false);
  const [pick, setPick] = useState(null);
  const [error, setError] = useState(null);
  const [command, setCommand] = useState(null);
  const [printing, setPrinting] = usePrinting();
  const [view, setView] = useState("open");
  // Expand / Collapse all: null leaves each group to its default; a press
  // remounts the groups (gen) open or closed.  implements: REQ-BUGS-1121
  const [openAll, setOpenAll] = useState(null);
  const [gen, setGen] = useState(0);
  const toggleAll = () => { setOpenAll(nextOpenAll(openAll)); setGen(gen + 1); };
  const all = useMemo(() => [...added, ...BUGS], [added]);
  const modules = useMemo(
    () => moduleChoices(all, REQUIREMENTS), [all]);
  const add = async (bug) => {
    setError(null);
    const out = await addOutcome(bug, canWrite(), saveBug);
    if (out.command) setCommand(out.command);
    if (out.row) setAdded([out.row, ...added]);
    if (out.error) setError(out.error);
    if (out.close) setAdding(false);
  };
  const filtered = filterBugs(all, query, prio);
  const { q, found, counts, groups, keys } = filtered;
  return (
    <>
      <BugBar query={query} setQuery={setQuery} empty={keys.length === 0}
        add={() => setAdding(!adding)} pdf={() => setPrinting(true)}
        xlsx={() => downloadXlsx(exportName("bugs", "xlsx"),
          bugSheet(keys.flatMap((k) => groups[k]), t))} />
      <ViewToggle view={view} setView={setView} openCount={all.length} />
      {view === "fixed" && <BugHistory open={all} fixed={BUGS_FIXED}
        query={query} />}
      {view === "open" && adding && <BugForm modules={modules} add={add} error={error}
        close={() => setAdding(false)} />}
      {view === "open" && command && <CommandHint command={command} />}
      {view === "open" && <ChipRow counts={counts} total={found.length}
        value={prio} setValue={setPrio} label={(k) => k}
        end={keys.length > 0 && (
          <button type="button" className="btn btn-ghost bug-toggle-all"
            onClick={toggleAll}>
            {t(toggleAllLabel(openAll))}
          </button>
        )} />}
      {view === "open" && <PrioLegend />}
      {view === "open" && <BugGroups filtered={filtered} total={all.length}
        ui={{ openAll, gen, pick, setPick }}
        narrowed={Boolean(q) || Boolean(prio)} />}
      {printing && createPortal(
        <BugReport groups={groups} keys={keys}
          fixed={fixedSince(BUGS_FIXED, today())}
          scope={reportScope(prio, query)} />,
        document.body)}
    </>
  );
}
