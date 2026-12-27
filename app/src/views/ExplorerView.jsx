// implements: ARCH-VIEWER-007
// implements: REQ-VIEWER-945
// implements: REQ-VIEWER-1151
import { useEffect, useMemo, useRef, useState } from "react";
import { REQUIREMENTS, REQ_BY_ID } from "../lib/data.js";
import { SpecDoc, ENFORCED } from "./SpecDoc.jsx";
import { Icon } from "../lib/icons.jsx";
import { useI18n } from "../lib/i18n.jsx";
import { treeKey } from "../lib/keys.js";
import {
  LEVELS, LEVEL_LABEL, LEVEL_SHORT, levelOf, buildHierarchy, ancestorsOf,
  defaultExpanded, allExpanded, keepSetFor, flattenTree, hasOpenQuestions,
} from "../lib/tree.js";
import { ExplorerFilters } from "./explorer/ExplorerFilters.jsx";
import { Neighborhood } from "./explorer/Neighborhood.jsx";
import { PrintDoc, usePrinting } from "../lib/exportDoc.jsx";

function isOrphan(r) {
  return !!ENFORCED[r.status] && r.layer !== "need" && r.layer !== "aggregate"
    && !(r.members || []).some((m) => m.role === "implements");
}

function statusDot(s) {
  return s === "confirmed" ? "var(--status-confirmed)"
    : s === "deprecated" ? "var(--fg-faint)"
    : "var(--status-draft)";
}

function Row({ row, selected, tabStop, onSelect, onToggle }) {
  const { t } = useI18n();
  const r = row.r;
  const lvl = levelOf(r);
  const cls = ["ex-row", selected ? "sel" : "", row.context ? "ctx" : ""]
    .join(" ").trim();
  const n = row.childCount;
  const chip = row.codeChildren === n
    ? t(n === 1 ? "{n} clause" : "{n} clauses", { n })
    : t(n === 1 ? "{n} child" : "{n} children", { n });
  return (
    <div className={cls} data-req-row={r.id}
      role="treeitem" aria-level={row.depth + 1} aria-selected={selected}
      aria-expanded={row.hasChildren ? !!row.expanded : undefined}
      tabIndex={tabStop ? 0 : -1}
      style={{ paddingLeft: 6 + row.depth * 16 }}
      onClick={() => onSelect(r.id)}>
      {row.hasChildren
        ? <button type="button" tabIndex={-1}
            className={"ex-caret" + (row.expanded ? " open" : "")}
            aria-label={row.expanded ? "collapse" : "expand"}
            onClick={(e) => { e.stopPropagation(); onToggle(r.id); }}>
            <Icon name="chevron-right" size={13} />
          </button>
        : <span className="ex-caret empty" />}
      <span className={"ex-lvl lvl-" + lvl} title={LEVEL_LABEL[lvl]}>
        {LEVEL_SHORT[lvl]}
      </span>
      <span className="ex-label">
        <span className="ex-id">{r.id}</span>
        <span className="ex-title" title={r.title}>{r.title}</span>
      </span>
      <span className="ex-glyphs">
        {hasOpenQuestions(r) && (
          <span className="ex-q" title="has an open verify-intent question">
            ?
          </span>
        )}
        {row.hasChildren && !row.expanded && (
          <span className="ex-count">{chip}</span>
        )}
        <span className="ex-dot" title={r.status}
              style={{ background: statusDot(r.status) }} />
      </span>
    </div>
  );
}

function LinkGroup({ label, ids, count, onNav, emptyLabel }) {
  return (
    <div className="ex-link-group">
      <div className="ex-link-label">
        {label}{count != null && <span className="ex-link-n">{count}</span>}
      </div>
      {ids.length
        ? <div className="ex-link-ids">{ids.map((id) => (REQ_BY_ID[id]
          ? <button type="button" key={id} className="dep-link"
                    onClick={() => onNav(id)}>
              {id}
            </button>
          : <span key={id} className="wikilink off" title="not in this map">
              {id}
            </span>
        ))}</div>
        : <div className="ex-link-empty">{emptyLabel}</div>}
    </div>
  );
}

function ExplorerLinks({ sel, h, setSelId, t }) {
  if (!sel) return null;
  const kids = h.childrenOf[sel.id] || [];
  const parents = h.parentOf[sel.id]
    ? [h.parentOf[sel.id]] : (sel.satisfies || []);
  return (
    <div className="sec ex-links">
      <div className="eyebrow">{t("Links — traceability")}</div>
      <LinkGroup label={t("satisfies (up)")} ids={parents} onNav={setSelId}
                 emptyLabel={t("— top of the trace")} />
      <LinkGroup label={t("satisfied by (down)")} ids={kids}
                 count={kids.length} onNav={setSelId}
                 emptyLabel={t("— nothing decomposes this")} />
      <LinkGroup label={t("depends on (out)")} ids={sel.deps || []}
                 onNav={setSelId}
                 emptyLabel={t("— no outgoing dependency")} />
      <LinkGroup label={t("used by (in)")} ids={sel.usedBy || []}
                 onNav={setSelId}
                 emptyLabel={t("— nothing depends on this")} />
    </div>
  );
}

/** A key-set toggler: `flip(setter)(key)` adds the key when absent and
 *  removes it when set. */
const flip = (setter) => (key) => setter((prev) => {
  const next = Object.assign({}, prev);
  if (next[key]) delete next[key]; else next[key] = true;
  return next;
});

/** The filter state, reset whenever the host focuses a status or the
 *  orphans. */
export function useExplorerFilters(focus, clearFocus) {
  const [level, setLevel] = useState({});
  const focused = () => (focus && focus !== "orphan" ? { [focus]: true } : {});
  const [status, setStatus] = useState(focused);
  const [onlyQuestions, setOnlyQuestions] = useState(false);
  const [onlyOrphans, setOnlyOrphans] = useState(focus === "orphan");
  // set when a chip cleared the focus itself: that change must not reset the
  // chips, or the one just clicked is lost
  const held = useRef(false);
  useEffect(() => {
    if (held.current) { held.current = false; return; }
    setOnlyOrphans(focus === "orphan");
    setStatus(focused());
  }, [focus]);
  return {
    level, status, onlyQuestions, onlyOrphans, setOnlyQuestions,
    setOnlyOrphans,
    clearFocus: clearFocus && (() => { held.current = !!focus; clearFocus(); }),
    flipLevel: flip(setLevel), flipStatus: flip(setStatus),
  };
}

const anyOn = (set) => Object.keys(set).some((k) => set[k]);

/** The ids the filters keep, or null when nothing filters. */
function useMatched(f) {
  const anyLevel = anyOn(f.level), anyStatus = anyOn(f.status);
  return useMemo(() => {
    if (!anyLevel && !anyStatus && !f.onlyQuestions && !f.onlyOrphans) {
      return null;
    }
    return REQUIREMENTS.filter((r) =>
      (!anyLevel || f.level[levelOf(r)]) &&
      (!anyStatus || f.status[r.status]) &&
      (!f.onlyQuestions || hasOpenQuestions(r)) &&
      (!f.onlyOrphans || isOrphan(r))
    ).map((r) => r.id);
  }, [anyLevel, anyStatus, f.onlyQuestions, f.onlyOrphans, f.level, f.status]);
}

/** Expand the selection's ancestors and scroll its row into view. */
function useRevealSelection(h, selKey, setExpanded, listRef, rows) {
  useEffect(() => {
    if (!selKey || !h.byId[selKey]) return;
    const chain = ancestorsOf(h, selKey);
    if (!chain.length) return;
    setExpanded((prev) => {
      if (chain.every((a) => prev[a])) return prev;
      const next = Object.assign(Object.create(null), prev);
      chain.forEach((a) => { next[a] = true; });
      return next;
    });
  }, [selKey, h]);
  useEffect(() => {
    if (!selKey || !listRef.current) return;
    const sel = '[data-req-row="' + selKey.replace(/"/g, '\\"') + '"]';
    const el = listRef.current.querySelector(sel);
    if (el && el.scrollIntoView) el.scrollIntoView({ block: "nearest" });
  }, [selKey, rows]);
}

/** One tab stop for the outline, then the arrows.
 * implements: REQ-VIEWER-1170 */
function treeKeys(rows, selKey, setSelId, toggle) {
  const stop = rows.some((row) => row.id === selKey)
    ? selKey : (rows[0] || {}).id;
  const onTreeKey = (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const act = e.key === "Enter" || e.key === " "
      ? { select: stop } : treeKey(rows, stop, e.key);
    if (!act) return;
    e.preventDefault();
    if (act.toggle) { toggle(act.toggle); return; }
    setSelId(act.select);
    const el = [...e.currentTarget.children]
      .find((c) => c.dataset.reqRow === act.select);
    if (el) el.focus();
  };
  return { stop, onTreeKey };
}

function Breadcrumb({ h, sel, setSelId }) {
  const crumbs = sel ? ancestorsOf(h, sel.id) : [];
  if (!sel || !crumbs.length) return null;
  return (
    <div className="ex-crumbs">
      {crumbs.map((id) => (
        <span key={id}>
          <button type="button" className="ex-crumb"
                  onClick={() => setSelId(id)}>
            {(h.byId[id] && h.byId[id].title) || id}
          </button>
          <span className="ex-crumb-sep">/</span>
        </span>
      ))}
      <span className="ex-crumb cur">{sel.id}</span>
    </div>
  );
}

export function ExplorerView({ selId, setSelId, focus = null, clearFocus }) {
  const { t } = useI18n();
  const h = useMemo(() => buildHierarchy(REQUIREMENTS), [REQUIREMENTS]);
  const [expanded, setExpanded] = useState(() => defaultExpanded(h));
  const filters = useExplorerFilters(focus, clearFocus);
  const listRef = useRef(null);
  useEffect(() => { setExpanded(defaultExpanded(h)); }, [h]);

  const matched = useMatched(filters);
  const keep = useMemo(
    () => (matched ? keepSetFor(h, matched) : null), [h, matched],
  );
  const rows = useMemo(
    () => flattenTree(h, { expanded, keep }), [h, expanded, keep],
  );
  // no id opens the first requirement; an id the map lacks opens none
  const sel = (selId ? REQ_BY_ID[selId] : REQUIREMENTS[0]) || null;
  const selKey = sel ? sel.id : null;
  useRevealSelection(h, selKey, setExpanded, listRef, rows);

  const tree = {
    shown: rows.length, total: REQUIREMENTS.length, flat: h.flat,
    onExpandAll: () => setExpanded(allExpanded(h)),
    onCollapseAll: () => setExpanded(Object.create(null)),
  };
  const toggle = (id) => setExpanded((prev) => {
    const next = Object.assign(Object.create(null), prev);
    if (next[id]) delete next[id]; else next[id] = true;
    return next;
  });
  const { stop, onTreeKey } = treeKeys(rows, selKey, setSelId, toggle);
  const head = <Breadcrumb h={h} sel={sel} setSelId={setSelId} />;
  const [printing, setPrinting] = usePrinting();
  const exportPdf = (
    <button type="button" className="btn btn-ghost spec-export"
      title={t("Export PDF")} onClick={() => setPrinting(true)}>
      <Icon name="file-text" size={13} /> PDF
    </button>
  );
  return (
    <div className="main explorer">
      <div className="ex-pane">
        <ExplorerFilters filters={filters} tree={tree} />
        <div className="ex-rows" ref={listRef} role="tree"
             aria-label={t("Explorer")} onKeyDown={onTreeKey}>
          {rows.map((row) => (
            <Row key={row.id} row={row} selected={selKey === row.id}
                 tabStop={stop === row.id}
                 onSelect={setSelId}
                 onToggle={toggle} />
          ))}
          {rows.length === 0 && (
            <div className="ex-none">
              {t("No requirement matches these filters.")}
            </div>
          )}
        </div>
      </div>
      <div className="ex-detail">
        {sel
          ? <SpecDoc r={sel} onNav={setSelId} head={head} actions={exportPdf}
              after={
                <>
                  <Neighborhood sel={sel} onNav={setSelId} />
                  <ExplorerLinks sel={sel} h={h} setSelId={setSelId} t={t} />
                </>
              } />
          : <div className="ex-none">
              {selId
                ? <><code>{selId}</code> {t("not in this map")}</>
                : t("No requirement selected.")}
            </div>}
      </div>
      {printing && sel && (
        <PrintDoc title={`${sel.id} · ${sel.title}`}
          meta={[sel.status, sel.layer, sel.level]}>
          <SpecDoc r={sel} onNav={() => {}} head={head} after={
            <ExplorerLinks sel={sel} h={h} setSelId={() => {}} t={t} />} />
        </PrintDoc>
      )}
    </div>
  );
}
