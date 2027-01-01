// implements: REQ-IMPACT-1229
// implements: REQ-PROOF-1230
import { useMemo, useRef, useState, useSyncExternalStore } from "react";
import { EVIDENCE, EVIDENCE_COMMIT, EVIDENCE_FORGE, REQUIREMENTS } from "../lib/data.js";
import { buildGraph, reviewOf, routeTo } from "../lib/impact.js";
import { caseResult, readReport, sourceLink } from "../lib/proof.js";
import { useI18n } from "../lib/i18n.jsx";
import { casesOf } from "./model.js";
import "./impact.css";

// The adopted export is replaced as a unit. Reuse its indexes across specs.
const graphs = new WeakMap(), reports = new WeakMap();
export function graphFor(rows) {
  if (!graphs.has(rows)) graphs.set(rows, buildGraph(rows));
  return graphs.get(rows);
}

export function Locations({ items, names }) {
  return <ul className="im-paths">{items.map((loc, i) => {
    const href = sourceLink(EVIDENCE_FORGE, EVIDENCE_COMMIT, loc);
    return <li key={loc}>{names?.[i] && <span>{names[i]} · </span>}<code>{href
      ? <a href={href} target="_blank" rel="noopener noreferrer">{loc}</a> : loc}</code></li>;
  })}</ul>;
}

function Evidence({ r, report, preview, selected }) {
  const { t } = useI18n();
  const cases = casesOf(r).filter((c) => c.tests.length);
  const links = (role) => [...new Set(r.members.filter((m) =>
    m?.role === role && typeof m.loc === "string" && m.loc).map((m) => m.loc))];
  const code = links("implements"), tests = links("tested-by");
  return <div className="im-proof">
    {(preview || !selected) && <a className="im-open" href={(preview ? "./" : "") + "#/req/" + encodeURIComponent(r.id)}>
      {t("Open requirement")} · {r.id} ↗</a>}
    {EVIDENCE[r.id]?.file && <code>{EVIDENCE[r.id].file}</code>}
    {code.length > 0 && <details><summary>{t("Implementation")} · {code.length}</summary>
      <Locations items={code} /></details>}
    {tests.length > 0 && <details><summary>{t("Test links")} · {tests.length}</summary>
      <Locations items={tests} /></details>}
    {!code.length && !tests.length && <span>{t("No member locations")}</span>}
    {cases.length > 0 && <div>
      <strong>{t("Tests by case")}</strong>
      {cases.map((c) => {
        const status = caseResult(report, r.id, c.label, c.tests);
        return <details key={c.label}>
          <summary>{c.label} · {c.title}
            <b className="im-state" data-result={status}>{t(status || "Linked")}</b>
          </summary>
          <Locations items={c.tests.map((x) => x.loc)} names={c.tests.map((x) => x.name)} />
        </details>;
      })}
    </div>}
  </div>;
}

function Report({ report, setReport }) {
  const { t } = useI18n();
  const input = useRef(null);
  if (!EVIDENCE_COMMIT) return <p>{t("For test results, run sync --evidence in a clean checkout.")}</p>;
  const change = async (e) => {
    const file = e.target.files[0], el = e.target;
    if (!file) return;
    el.value = "";
    el.disabled = true;
    setReport(null);
    try {
      const next = readReport(JSON.parse(await file.text()), EVIDENCE_COMMIT);
      if (input.current === el) setReport(next);
    } catch {
      if (input.current === el) setReport({ error: "Invalid gate report" });
    } finally { el.disabled = false; }
  };
  return <div className="im-report">
    <code title={EVIDENCE_COMMIT}>{EVIDENCE_COMMIT.slice(0, 12)}</code>
    <label>{t("Load gate JSON")} <input type="file" ref={input} accept=".json" onChange={change} /></label>
    <span role="status">{report?.error ? t(report.error) : report?.index &&
      t("Report for this revision")}</span>
    {report && <button type="button" onClick={() => setReport(null)}>{t("Clear")}</button>}
  </div>;
}

function Row({ r, reason, children, report, preview, selected }) {
  const { t } = useI18n();
  const [open, setOpen] = useState(false);
  return <div className="im-row">
    <button className="im-toggle" type="button" aria-expanded={open} onClick={() => setOpen(!open)}>
      <code>{r.id}</code>
      <span>{r.title}{r.status !== "confirmed" && <small> · {t(r.status === "deprecated" ? "Retired" : "Draft")}</small>}</span>
      <small>{reason}</small>
    </button>
    {open && <div className="im-body">{children}
      <Evidence r={r} report={report} preview={preview} selected={selected} /></div>}
  </div>;
}

function Route({ previous, id }) {
  const { t } = useI18n();
  return <p>{t("Depends on")} · <code>{routeTo(previous, id).join(" → ")}</code></p>;
}

// The spec and the map can both be open on the same export.
const listeners = new Set();
function subscribe(fn) {
  listeners.add(fn);
  return () => listeners.delete(fn);
}
const currentReport = () => reports.get(EVIDENCE);
function setReport(next) {
  reports.set(EVIDENCE, next);
  listeners.forEach((notify) => notify());
}

export function Impact({ id, graph = graphFor(REQUIREMENTS), preview = false }) {
  const { t } = useI18n();
  const [all, setAll] = useState(false);
  const report = useSyncExternalStore(subscribe, currentReport, currentReport);
  const review = useMemo(() => reviewOf(graph, id), [graph, id]);
  if (!review) return <p>{t("Unknown requirement")} · {id}</p>;
  const { levels, previous, hints, missing } = review;
  const current = graph.byId.get(id);
  const retired = [], visible = levels.map((ids) => ids.filter((key) => {
    if (graph.byId.get(key).status !== "deprecated") return true;
    retired.push(key);
    return false;
  }));
  const common = { report, preview };
  const dependent = (key) => <Row key={key} r={graph.byId.get(key)} {...common}
    reason={previous.get(key) === id ? t("Direct") : t("via {id}", { id: previous.get(key) })}>
    <Route id={key} previous={previous} />
  </Row>;
  return <section className="im-panel">
    <h2>{t("Declared dependents")} · {previous.size}</h2>
    {!previous.size && <p>{t("No declared dependents in this export.")}</p>}
    {missing.length > 0 && <p>{t("Unresolved references")} · {missing.join(", ")}</p>}
    <Row selected r={current} reason={t("Evidence")} {...common} />
    {visible.map((ids, i) => ids.length > 0 && <div key={i}>
      <h3>{i ? t("Distance {n}", { n: i + 1 }) : t("Direct")} · {ids.length}</h3>
      {ids.map(dependent)}
    </div>)}
    {retired.length > 0 && <details><summary>{t("Retired")} · {retired.length}</summary>
      {retired.map(dependent)}</details>}
    {hints.length > 0 && <div>
      <h3>{t("Review hints")} · {hints.length}</h3>
      <p>{t("These clues are separate from declared dependencies.")}</p>
      {(all ? hints : hints.slice(0, 3)).map(({ id: key, locs, consumers }) =>
        <Row key={key} r={graph.byId.get(key)} {...common}
          reason={locs ? t("Also tagged here") : t("Review parent")}>
          {locs ? <Locations items={locs} /> : <>
            <p><code>{id}</code> {t("satisfies")} <code>{key}</code></p>
            <p>{t("Confirmed direct dependents of the parent")} · {consumers.length}</p>
            <div className="im-consumers">{consumers.map((child) =>
              <a key={child} href={(preview ? "./" : "") + "#/req/" + encodeURIComponent(child)}>{child}</a>)}</div>
          </>}
        </Row>)}
      {hints.length > 3 && <button type="button" aria-expanded={all} onClick={() => setAll(!all)}>
        {all ? t("Show fewer") : t("Show all {n}", { n: hints.length })}</button>}
    </div>}
    <p>{t("Links show traceability. Run results require a matching report.")}</p>
    <Report report={report} setReport={setReport} />
  </section>;
}

export function ImpactPanel({ id }) {
  const { t } = useI18n();
  const [open, setOpen] = useState(false);
  return <section className="im-wrap">
    <button className="im-toggle" type="button" aria-expanded={open} onClick={() => setOpen(!open)}>
      {t("Impact and evidence")}
    </button>
    {open && <Impact id={id} />}
  </section>;
}
