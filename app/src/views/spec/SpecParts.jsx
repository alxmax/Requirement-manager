// implements: ARCH-VIEWER-007
// implements: REQ-BUGS-1131
import { Fragment } from "react";
import {
  BUGS, REVISIONS, REQ_BY_ID, coverageDetail, exemptReason,
} from "../../lib/data.js";
import { useI18n } from "../../lib/i18n.jsx";
import { mdInline, reqLinkProps } from "../../lib/ui.jsx";

export function parseTranslatedBlocks(text) {
  const lines = String(text || "").split("\n");
  const blocks = [];
  lines.forEach((raw) => {
    const line = raw.trim();
    if (!line) return;
    if (line.startsWith(">")) {
      const body = line.replace(/^>\s?/, "");
      const last = blocks[blocks.length - 1];
      if (last && last.kind === "quote") last.lines.push(body);
      else blocks.push({ kind: "quote", lines: [body] });
      return;
    }
    if (line.startsWith("- ")) {
      const body = line.slice(2);
      const last = blocks[blocks.length - 1];
      if (last && last.kind === "list") last.lines.push(body);
      else blocks.push({ kind: "list", lines: [body] });
      return;
    }
    const last = blocks[blocks.length - 1];
    if (last && (last.kind === "list" || last.kind === "quote") && /^\s/.test(raw)) {
      last.lines[last.lines.length - 1] += " " + line;
      return;
    }
    blocks.push({ kind: "para", lines: [line] });
  });
  return blocks;
}

export function TranslatedProse({ text, onNav, skipQuote = false }) {
  const blocks = parseTranslatedBlocks(text);
  return (
    <>
      {blocks.map((b, i) => {
        if (b.kind === "quote")
          return skipQuote ? null : <p className="blockquote" key={i}>{b.lines.join(" ")}</p>;
        if (b.kind === "list")
          return (
            <ul key={i} {...reqLinkProps(onNav)}>
              {b.lines.map((l, j) => <li key={j} dangerouslySetInnerHTML={{ __html: mdInline(l) }} />)}
            </ul>
          );
        return <p className="spec-para" key={i} {...reqLinkProps(onNav)}
                  dangerouslySetInnerHTML={{ __html: mdInline(b.lines[0]) }} />;
      })}
    </>
  );
}

export function CovStrip({ r }) {
  const { t } = useI18n();
  const { state, measured, clauses, covered, gap } = coverageDetail(r);
  const segs = [];
  if (measured) for (let i = 0; i < clauses; i++) segs.push(i < covered ? "on" : (state === "partial" ? "gap" : "off"));
  let label;
  if (state === "exempt") label = t(exemptReason(r));
  else if (measured) label = t("{a} / {b} criteria verified", { a: covered, b: clauses });
  else if (state === "tested") label = t("acceptance test linked · no per-criterion tags");
  else label = t("no acceptance test linked");
  return (
    <div className="cov-strip">
      <div className="cov-row">
        <span className={"cov-badge cov-" + state}><span className="cd" />{state}</span>
        <span className="cov-count">{label}</span>
        {measured && <div className="cov-bar">{segs.map((s, i) => <span key={i} className={"cseg " + s} />)}</div>}
      </div>
      {gap && state === "partial" && <div className="cov-gap">gap · {gap}</div>}
    </div>
  );
}

export function SpecNavItem({ x, cur, setSelId }) {
  const on = cur === x.id;
  const st = x.status;
  const sc = st === "draft" ? "var(--status-draft)"
    : st === "deprecated" ? "var(--fg-faint)"
    : st === "confirmed" ? "transparent" : "var(--status-draft)";
  const tint = st === "draft" ? "var(--status-draft-bg)" : "transparent";
  return (
    <button onClick={() => setSelId(x.id)} title={st} style={{
      display: "flex", gap: 9, alignItems: "flex-start", textAlign: "left",
      padding: "7px 10px 7px 9px", border: "none",
      borderLeft: `3px solid ${on ? "var(--accent)" : (sc === "transparent" ? "transparent" : sc)}`,
      borderRadius: "0 var(--radius-1) var(--radius-1) 0", cursor: "pointer", width: "100%", marginBottom: "3px",
      background: on ? "var(--accent-soft)" : tint,
      color: on ? "var(--accent)" : "var(--fg-secondary)",
    }}>
      <span style={{ width: 7, height: 7, borderRadius: "999px", background: sc, flex: "none", marginTop: 5 }} />
      <span style={{ display: "flex", flexDirection: "column", gap: 2, minWidth: 0 }}>
        <span style={{ font: "var(--text-id)", color: "inherit" }}>{x.id}</span>
        <span style={{ font: "var(--text-small)", color: on ? "var(--accent)" : "var(--fg-muted)", fontSize: 12 }}>{x.title}</span>
      </span>
    </button>
  );
}

export function SpecMeta({ r, t, onNav }) {
  return (
    <div className="spec-meta">
      <span className="mk-val">{r.id}</span>
      <span className="mk-sep">|</span>
      <span className="mk-key">{t("level")}</span>
      <span className="mk-val">{r.level || "architecture"}</span>
      {r.milestone && <>
        <span className="mk-sep">|</span>
        <span className="mk-key">{t("milestone")}</span>
        <span className="mk-val">{r.milestone}</span>
      </>}
      {r.deps.length > 0 && <span className="mk-deps">
        <span className="mk-key">{t("depends on")}</span>
        <span className="mk-val">{r.deps.map((d, i) => (
          // The comma lives INSIDE a nowrap item, and the line may only break
          // at the space after it: a button is an atomic inline, so a bare
          // ", " text node before it let the browser wrap with the comma
          // stranded at the start of the next line.
          <Fragment key={d}>{i > 0 ? " " : ""}<span className="dep-item">{REQ_BY_ID[d] ? <button className="dep-link" onClick={() => onNav && onNav(d)}>{d}</button> : <span className="wikilink off" title="not in this map">{d}</span>}{i < r.deps.length - 1 ? "," : ""}</span></Fragment>
        ))}</span>
      </span>}
    </div>
  );
}

/** The open bugs whose row names this requirement, highest priority first.
 * The engine writes `reqs` on each bug; an older map has none, and shows
 * nothing here. */
export function bugsNaming(id, bugs = BUGS) {
  return bugs.filter((b) => (b.reqs || []).includes(id))
    .sort((a, b) => (a.prio + a.id).localeCompare(b.prio + b.id));
}

export function BugsSection({ r, t }) {
  const bugs = bugsNaming(r.id);
  if (!bugs.length) return null;
  return (
    <div className="sec">
      <div className="eyebrow warn">{t("Open bugs")} ({bugs.length})</div>
      {bugs.map((b) => (
        <div className="member" key={b.id}>
          <b>{b.prio}</b> {b.id} — {b.title}
          {b.where && <span style={{ color: "var(--fg-muted)" }}> · {b.where}</span>}
        </div>
      ))}
    </div>
  );
}

/* How the contract changed, newest first: what each revision removed and
 * added, and where git's answer stops. Nothing renders when the page was
 * built without `sync --history`.  implements: REQ-REVISION-1159 */
export function HistorySection({ r, t }) {
  const h = REVISIONS[r.id];
  if (!h) return null;
  const head = <div className="eyebrow">{t("History — contract revisions")}</div>;
  if (!h.available) {
    return (
      <div className="sec">{head}
        <div className="member">{t("unavailable")} ({h.reason})</div>
      </div>
    );
  }
  const revs = h.revisions || [];
  const end = h.trail_end;
  const gone = end ? end.gone_in_same_commit || [] : [];
  return (
    <div className="sec history-sec">{head}
      <div className="member">
        {revs.length} {t("revision(s) over")} {h.commits} {t("commit(s)")}
      </div>
      {h.uncommitted && (
        <div className="member warn">
          {t("working tree: the contract differs from")} r{revs.length}
        </div>
      )}
      {revs.slice().reverse().map((v, i) => (
        <details className="rev" key={v.rev} open={i === 0}>
          <summary>
            <b>r{v.rev}</b> {v.date} <code>{v.commit}</code> {v.subject}
            {v.status && <span className="rev-status"> [{v.status}]</span>}
          </summary>
          {v.removed.map((u, k) => (
            <div className="rev-del" key={"d" + k}>{"− " + u}</div>))}
          {v.added.map((u, k) => (
            <div className="rev-add" key={"a" + k}>{"+ " + u}</div>))}
        </details>
      ))}
      {end && (
        <div className="member">
          {t("trail ends at")} <code>{end.commit}</code>:{" "}
          {end.file_created ? t("the file was created here")
            : t("this id is not in the file before it")}
          {gone.length > 0 && <>; {t("deleted in the same commit")}: {gone.join(", ")}</>}
        </div>
      )}
    </div>
  );
}
