// implements: REQ-MAPSPREVIEW-1226
import { useEffect, useRef } from "react";
import { useI18n } from "../src/lib/i18n.jsx";
import { Locations } from "../src/next/Impact.jsx";
import { focusOf } from "./graph.js";

const PARTS = {
  rule: ["Rule", "Contract clauses", "M5 2h10l5 5v15H5z M15 2v6h5 M9 12h7 M9 16h5"],
  docs: ["Docs", "Acceptance criteria", "M2 5h8l2 2h10v13H2z M2 10h20"],
  code: ["Code", "Implementation links", "M6 6 1 12l5 6 M18 6l5 6-5 6 M15 3 9 21"],
  tests: ["Tests", "Test links", "M7 3h10q4 0 4 4v10q0 4-4 4H7q-4 0-4-4V7q0-4 4-4 M7 12l4 4 6-7"],
};

function Mark() {
  return <svg viewBox="0 0 64 58" aria-hidden="true">
    <rect x="3" y="3" width="27" height="22" rx="5" stroke="currentColor" strokeWidth="5" fill="none" />
    <rect x="38" y="33" width="26" height="22" rx="5" fill="currentColor" />
    <path d="M17 14 49 43" stroke="var(--map-link)" strokeLinecap="round" strokeWidth="5" />
  </svg>;
}

function Details({ r, part, values, dismiss }) {
  const { t } = useI18n();
  const dialog = useRef(null);
  useEffect(() => {
    const el = dialog.current;
    el.showModal();
    return () => el.close();
  }, []);
  const title = PARTS[part] ? t(PARTS[part][1]) : r.title;
  return <dialog ref={dialog} onCancel={dismiss} aria-label={title}
    onClick={(e) => { if (e.target === e.currentTarget) dismiss(); }}>
    <article>
      <button type="button" className="close" onClick={dismiss}>{t("Close")}</button>
      <code>{r.id}</code>
      <h2>{title}</h2>
      {part === "core" && <>
        <p>{r.level} · {r.status}</p>
        <p>{r.intent}</p>
        {r.clarify.filter((q) => q?.question).map((q, i) =>
          <p key={i}>{q.question}</p>)}
      </>}
      {part === "tests" && <p>{t("These are links to tests. Run the tests to check the results.")}</p>}
      {part === "docs" && r.gwt ? <pre>{r.gwt}</pre>
        : values && (values.length
          ? part === "code" || part === "tests" ? <Locations items={[...new Set(values)]} />
          : <ol>{values.map((s, i) => <li key={i}>{s}</li>)}</ol>
          : <p>{t("No entries in this export.")}</p>)}
    </article>
  </dialog>;
}

export function Focus({ r, part, setPart }) {
  const { t } = useI18n();
  const groups = focusOf(r);
  return <div className="map-board">
    <div className="map-plane">
      <svg className="map-cables" aria-hidden="true" viewBox="0 0 1000 600" preserveAspectRatio="none">
        {Object.keys(PARTS).map((key, index) => {
          const left = index % 2 === 0;
          const top = index < 2;
          const d = "M 500 300 C " + (left ? 310 : 690) + " 300 " +
            (left ? 300 : 700) + (top ? " 108 " : " 492 ") +
            (left ? 155 : 845) + (top ? " 108" : " 492");
          return <g key={key} className={key} fill="none" stroke="currentColor">
            <path d={d} strokeWidth="12" opacity=".22" />
            <path d={d} strokeWidth="5" opacity=".73" />
            <path d={d} strokeWidth="8" pathLength="100" className="map-pulse"
              style={{ animationDelay: "-" + (index + 1) * 0.73 + "s",
                animationDirection: left ? "reverse" : "normal" }} />
          </g>;
        })}
      </svg>
      {Object.entries(PARTS).map(([key, [label, title, path]]) => (
        <button type="button" key={key} className={"map-tile " + key} onClick={() => setPart(key)}
          aria-label={t(title) + " (" + groups[key].length + ")"} title={t(title)}>
          <small>{groups[key].length}</small>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"
            strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={path} /></svg>
          <span>{t(label)}</span>
        </button>
      ))}
      <button type="button" className="map-tile core" aria-label={t("Details for {id}", { id: r.id })}
        title={r.id} onClick={() => setPart("core")}><Mark /></button>
    </div>
    {part && <Details r={r} part={part} values={groups[part]} dismiss={() => setPart(null)} />}
  </div>;
}
