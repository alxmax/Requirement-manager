// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1184
/* What moved in a requirement's text, and the dates to look back through. */
import { useState } from "react";
import { Prose, useWords } from "./text.jsx";

const DATES = 6;

export function ChangeLines({ lines }) {
  const { t } = useWords();
  return lines.map((l, i) => (
    <div className={"nx-line nx-" + l.tag.toLowerCase()} key={i}>
      <span className="nx-tag">{t(l.tag)}</span>
      <span className="nx-text"><Prose parts={l.parts} /></span>
    </div>
  ));
}

/** The rules that moved, then the cases that moved with them. */
export function Changes({ changes, first }) {
  const { t } = useWords();
  const { rules, cases } = changes;
  const named = first ? (l) => ({ ...l, tag: "New" }) : (l) => l;
  if (!rules.length && !cases.length) {
    return <p className="nx-note">
      {t("Nothing in the rules or the cases changed in this version.")}</p>;
  }
  return (
    <div className="nx-changes">
      {rules.length > 0 && <div className="nx-box">
        <ChangeLines lines={rules.map(named)} /></div>}
      {cases.length > 0 && <>
        <h4>{t("Cases")}</h4>
        <div className="nx-box"><ChangeLines lines={cases.map(named)} /></div>
      </>}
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
