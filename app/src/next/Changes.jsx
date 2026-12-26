// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1184
// implements: REQ-REVIEWUI-1188
/* What moved in a requirement's text, and the dates to look back through. */
import { useState } from "react";
import { Icon } from "../lib/icons.jsx";
import { stepsOf } from "./diff.js";
import { evidenceOf, perCase } from "./model.js";
import { Prose, useWords } from "./text.jsx";

const DATES = 6;

export const testLabel = (x) => (x.name || x.loc.split("/").pop()).replace(/_/g, "_\u200b");

/** The tests behind a case as it stands now; nothing for a page or a
 * requirement that does not tie tests to single cases. */
function Tests({ r, label }) {
  const { t } = useWords();
  if (!r || !perCase(r)) return null;
  const tests = evidenceOf(r.id).tests[label] || [];
  return (
    <span className="nx-proof">
      <Icon name={tests.length ? "check" : "minus"} size={16} stroke={2.25}
        className={tests.length ? "nx-ok" : "nx-no"} />
      <span>{tests.length ? tests.map((x, i) => (
        <span key={i} title={x.loc}><code>{testLabel(x)}</code>
          {i < tests.length - 1 ? ", " : ""}</span>))
        : t("No test is tied to this case")}</span>
    </span>
  );
}

function CaseText({ parts }) {
  const { t } = useWords();
  return stepsOf(parts).map((s, i) => (s.word
    ? <span className="nx-step" key={i}><b>{t(s.word)}</b>
        <span><Prose parts={s.parts} /></span></span>
    : <span className="nx-case-t" key={i}><Prose parts={s.parts} /></span>));
}

/** `r` is given only for the text as it stands now: today's tests say nothing
 * about an older version. */
export function ChangeLines({ lines, r }) {
  const { t } = useWords();
  return lines.map((l, i) => (
    <div className={"nx-line nx-" + l.tag.toLowerCase()} key={i}>
      <span className="nx-tag">
        {l.n && <b>{t("Case {n}", { n: l.n })}</b>}{t(l.tag)}</span>
      <span className="nx-text">
        {l.n ? <CaseText parts={l.parts} /> : <Prose parts={l.parts} />}
        {l.n && l.text && <Tests r={r} label={l.label} />}
        {(l.also || []).map((c) => (
          <span className="nx-also" key={c.label}>
            {t("Case {n} says the same.", { n: c.n })}
            {c.text && <Tests r={r} label={c.label} />}</span>))}
      </span>
    </div>
  ));
}

/** The rules that moved, then the cases that moved with them. */
export function Changes({ changes, first, r }) {
  const { t } = useWords();
  const { rules, cases } = changes;
  const named = first ? (l) => ({ ...l, tag: "New" }) : (l) => l;
  if (!rules.length && !cases.length) {
    return <p className="nx-note">
      {t("Nothing in the rules or the cases changed in this version.")}</p>;
  }
  const part = (lines, one, many, why) => lines.length > 0 && (
    <section>
      <h4>{t(lines.length === 1 ? one : many)} <span>{t(why)}</span></h4>
      <div className="nx-box"><ChangeLines lines={lines.map(named)} r={r} /></div>
    </section>);
  return (
    <div className="nx-changes">
      {part(rules, "Rule", "Rules", "what it must do")}
      {part(cases, "Case", "Cases", "how that is checked")}
    </div>
  );
}

export function Dates({ versions, at, pick }) {
  const { t, day } = useWords();
  const [older, setOlder] = useState(false);
  const shown = older ? versions : versions.slice(0, DATES);
  // two revisions on one day are told apart by their order in it
  const label = (v) => {
    const same = versions.filter((x) => !x.since && x.date === v.date);
    return day(v.date) + (same.length > 1
      ? ` (${same.length - same.indexOf(v)})` : "");
  };
  return (
    <div className="nx-dates" role="group" aria-label={t("How it got here")}>
      {shown.map((v, i) => (
        <button type="button" key={v.key} aria-pressed={i === at}
          className="nx-chip" onClick={() => pick(i)}>
          {v.since ? t("Since {d}", { d: day(v.since) }) : label(v)}
        </button>
      ))}
      {!older && versions.length > DATES && (
        <button type="button" className="nx-quiet" onClick={() => setOlder(true)}>
          {t("Older")} ({versions.length - DATES})
        </button>
      )}
    </div>
  );
}
