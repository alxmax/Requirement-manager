// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1183
/* One requirement on one screen: what was agreed, what the code does, how it
 * is checked, and how the text got here. */
import { useRef, useState } from "react";
import { EVIDENCE } from "../lib/data.js";
import { clarifyQuestions } from "../lib/tree.js";
import { bugsNaming } from "../views/spec/SpecParts.jsx";
import { Icon } from "../lib/icons.jsx";
import { Command } from "./Command.jsx";
import { Diagram } from "./Diagram.jsx";
import { Asked, Back, Prose, Stops, Title, useWords } from "./text.jsx";
import { owesCode, stopsOf } from "./confirmFile.js";
import { Changes, ChangeLines, Dates, testLabel } from "./Changes.jsx";
import {
  casesOf, evidenceOf, familyOf, historyState, membersOf, perCase, repeats, versionsOf,
} from "./model.js";

export const STATUS = { confirmed: "Confirmed", draft: "Draft", deprecated: "Retired" };
const hasEvidence = () => Object.values(EVIDENCE).some((e) => e.code);
const base = (loc) => loc.split("/").pop();

export function Status({ r, mine }) {
  const { t } = useWords();
  const s = mine ? "confirmed" : r.status;
  return <span className={"nx-status is-" + s}>
    {mine ? t("Confirmed by you") : t(STATUS[s] || "Draft")}</span>;
}

function Agreed({ r, change }) {
  const { t, count } = useWords();
  const moved = change ? change.rules : [];
  const [rest, setRest] = useState(false);
  const marked = new Map(moved.filter((l) => l.text).map((l) => [l.text, l]));
  const gone = moved.filter((l) => !l.text);
  const other = r.contract.length - r.contract.filter((u) => marked.has(u)).length;
  const short = marked.size > 0 && other > 0;
  const rules = r.contract.map((u, i) => [u, i]).filter(([u]) => !short || rest || marked.has(u));
  return (
    <section className="nx-card">
      <h2 className="nx-h3">{t("What was agreed")}</h2>
      {r.intent && <p className="nx-why"><Prose text={r.intent} /></p>}
      <ol className="nx-rules">
        {rules.map(([u, i]) => (
          <li key={i}><span className="nx-num">{i + 1}</span>
            <span className="nx-text">
              <Prose text={u} parts={(marked.get(u) || {}).parts} />
            </span></li>
        ))}
      </ol>
      {gone.length > 0 && <div className="nx-box"><ChangeLines lines={gone} /></div>}
      {short && <button type="button" className="nx-btn nx-wide" aria-expanded={rest}
        onClick={() => setRest(!rest)}>
        {rest ? t("Show only what changed")
          : t("Show the rest ({x})", { x: count(other, "rule") })}</button>}
    </section>
  );
}

function Code({ r, made }) {
  const { t, count } = useWords();
  const box = useRef(null);
  const [places, setPlaces] = useState(false);
  const { code } = evidenceOf(r.id);
  const hits = membersOf(r, "implements");
  const files = new Set(hits.map((m) => m.loc.replace(/:\d+$/, ""))).size;
  const jump = (i) => {
    const part = box.current.children[i];
    box.current.scrollTo({ top: part.offsetTop - box.current.offsetTop, behavior: "smooth" });
  };
  return (
    <section className="nx-card nx-code">
      <h2 className="nx-h3">{t("What the code does")}</h2>
      {code.length > 1 && <div className="nx-places">
        {code.map((x, i) => (
          <button type="button" key={x.loc} title={x.loc} onClick={() => jump(i)}>
            {x.name || base(x.loc)}</button>))}
      </div>}
      {code.length > 0 && <div className="nx-code-b" ref={box} tabIndex={0}
        aria-label={t("What the code does")}>
        {code.map((x) => (
          <section key={x.loc}>
            <div className="nx-loc">{x.loc}</div>
            {x.whole && <p className="nx-note">
              {t("The tag covers the whole file. This is how it starts.")}</p>}
            <pre>{x.text}</pre>
            {!x.whole && x.more > 0 && <p className="nx-note">
              {t("{x} more", { x: count(x.more, "line") })}</p>}
          </section>))}
      </div>}
      {!code.length && hits.length > 0 && !hasEvidence() && <div className="nx-note">
        {t("The page has no code in it. Run this to add it:")} <Command /></div>}
      {hits.length === 0
        ? <p className="nx-note">{made && owesCode(r)
          ? t("No code points to it, and the gate asks for that. The code is in the requirements under it.")
          : made
          ? t("No code of its own. The code is in the requirements under it.")
          : t("No code points to it.")}</p>
        : <button type="button" className="nx-more" aria-expanded={places}
            onClick={() => setPlaces(!places)}>
            {t("All places")}: {t("{x}, in {y}",
              { x: count(hits.length, "place"), y: count(files, "file") })}</button>}
      {places && <ul className="nx-locs">
        {hits.map((m, i) => <li key={i}>{m.loc}</li>)}</ul>}
    </section>
  );
}

function CaseItem({ c, n, on, toggle, measured, same }) {
  const { t } = useWords();
  const ok = c.tests.length > 0;
  return (
    <div className={"nx-case" + (on ? " is-on" : "")}>
      <button type="button" aria-expanded={on} onClick={toggle}>
        {measured && <Icon name={ok ? "check" : "minus"} size={18}
          stroke={2.25} className={ok ? "nx-ok" : "nx-no"} />}
        <span>{c.title && !same ? <Prose text={c.title} links={false} />
          : t("Case {n}", { n: (/\d+$/.exec(c.label) || [n + 1])[0] })}
          {same > 0 && <small>{t("Says the same as rule {n}.", { n: same })}</small>}
          {!c.title && !on && <small><Prose text={(c.steps.find(([w]) => w === "Then")
            || c.steps[0] || ["", ""])[1]} links={false} /></small>}</span>
      </button>
      {on && <div className="nx-case-b">
        <dl>{c.steps.map(([word, text], i) => (
          <div key={i}><dt>{t(word)}</dt><dd><Prose text={text} /></dd></div>))}</dl>
        {measured && (ok ? c.tests.map((x, i) => (
          <div className="nx-test" key={i}><b>{testLabel(x)}</b>
            <span>{x.loc}</span></div>))
          : <div className="nx-test"><span>{t("No test is tied to this case")}</span></div>)}
      </div>}
    </div>
  );
}

function Checked({ r }) {
  const { t } = useWords();
  const cases = casesOf(r), measured = perCase(r);
  const firstOpen = measured ? Math.max(0, cases.findIndex((c) => !c.tests.length)) : 0;
  const [on, setOn] = useState(firstOpen);
  const tests = membersOf(r, "tested-by");
  return (
    <section className="nx-card">
      <h2 className="nx-h3">{t("How it is checked")}</h2>
      <p className="nx-note">{!cases.length ? t("It has no cases.")
        : measured ? t("Cases with a test: {a} of {b}.",
          { a: cases.filter((c) => c.tests.length).length, b: cases.length })
          : r.covered > 0 ? t("Cases with a test: {a} of {b}.", { a: r.covered, b: r.clauses })
          : tests.length ? t("Tests are tied to the whole requirement, not to single cases.")
            : t("No test is linked to it.")}</p>
      {cases.map((c, i) => <CaseItem key={i} c={c} n={i} on={i === on} measured={measured}
        same={repeats(r, c)}
        toggle={() => setOn(i === on ? -1 : i)} />)}
      {!measured && tests.length > 0 && <ul className="nx-locs">
        {tests.map((m, i) => <li key={i}>{m.loc}</li>)}</ul>}
    </section>
  );
}

function History({ r }) {
  const { t } = useWords();
  const versions = versionsOf(r.id).filter((v) => !v.since);
  const [at, setAt] = useState(0);
  const v = versions[at];
  if (!v) return null;
  return (
    <section className="nx-card nx-raised">
      <div className="nx-card-top">
        <h2 className="nx-h3">{t("How it got here")}</h2>
        <Dates versions={versions} at={at} pick={setAt} />
      </div>
      <p className="nx-note">{v.subject} <code>{v.commit}</code></p>
      <Changes changes={v.changes()} first={v.first} />
    </section>
  );
}

/** The open bugs whose row names this requirement.
 * implements: REQ-BUGS-1131 */
function Bugs({ id }) {
  const { t } = useWords();
  const bugs = bugsNaming(id);
  if (!bugs.length) return null;
  return (
    <section className="nx-box nx-todo">
      <div className="nx-line"><h2 className="nx-h4">{t("Open bugs")}</h2></div>
      {bugs.map((b) => (
        <div className="nx-line" key={b.id}>
          <span className="nx-tag"><b>{b.prio}</b></span>
          <span className="nx-text">{b.title}
            <small className="nx-bug-at">{b.id}{b.where ? " · " + b.where : ""}</small></span>
        </div>))}
    </section>
  );
}

const Links = ({ title, list }) => list.length > 0 && (
  <div><h2 className="nx-h4">{title}</h2>
    {list.map((k) => <a className="nx-link" key={k.id} href={"#/req/" + k.id}>
      <Title r={k} /></a>)}</div>);

function Around({ r, family }) {
  const { t, count } = useWords();
  const [all, setAll] = useState(false), [hints, setHints] = useState(false);
  const near = family.made.length ? family.made : family.near;
  const asks = clarifyQuestions(r).map((q) => q.question);
  const shown = all ? near : near.slice(0, 12);
  return (
    <section className="nx-around">
      <Links title={t("Part of")} list={family.parents} />
      <Links title={family.made.length ? t("Made of") : t("Next to it")} list={shown} />
      {near.length > 12 && <button type="button" className="nx-quiet"
        onClick={() => setAll(!all)}>
        {all ? t("Show fewer") : t("Show all {n}", { n: near.length })}</button>}
      {asks.length > 0 && <div>
        <button type="button" className="nx-quiet" aria-expanded={hints}
          onClick={() => setHints(!hints)}>
          {t(hints ? "Hide {x}" : "Show {x}", { x: count(asks.length, "hint") })}</button>
        {hints && <ul className="nx-asks">{asks.map((q, i) => (
          <li key={i}><Prose text={q} /></li>))}</ul>}
      </div>}
    </section>
  );
}

export function ReqPage({ r, item, mine, inFile, takeBack, back, agree, copy, asks, toAsk }) {
  const { t, count, day } = useWords();
  const [asked, setAsked] = useState(false);
  const family = familyOf(r);
  const change = item && item.g === "edited" ? item.change : null;
  const moved = change ? change.rules.length + change.cases.length : 0;
  // the gate asks no code of these two, so neither does the question
  const codeless = r.layer === "need" || r.layer === "aggregate";
  const ask = () => {
    copy(`Read ${evidenceOf(r.id).file || "the requirements folder"}, requirement ${r.id}. `
      + (codeless ? "For each rule, say which requirements under it cover it, and what is missing. "
        : "For each rule, say whether the code and tests linked to it do what it says, with "
          + "file and line. ") + "Do not change the status.");
    setAsked(true);
  };
  return (
    <main className="nx-page">
      <Back go={back} />
      <div className="nx-title">
        <h1 className="nx-h1"><Title r={r} /></h1>
        <Status r={r} mine={mine} />
        <span className="nx-id">{r.id}</span>
      </div>
      {item && !mine && <section className="nx-review">
        <p>{change
          ? t(codeless ? "{x} changed on {d}. Is this still what you want?"
            : "{x} changed on {d}. Does the code still do what the text says?",
          { x: count(moved, "change"), d: day(item.date) })
          : historyState() !== "ok"
            ? t(codeless ? "This is a draft. Is this what you want?"
              : "This is a draft. Does the code do what the text says?")
            : t(codeless ? "Nobody has confirmed this one yet. Is this what you want?"
              : "Nobody has confirmed this one yet. Does the code do what the text says?")}</p>
        <div className="nx-actions">
          <button type="button" className="nx-btn nx-primary" onClick={agree}
            disabled={stopsOf(r.id).length > 0}>
            {t("I agree, confirm it")}</button>
          <button type="button" className="nx-btn" onClick={ask}>
            {asked ? t("Prompt copied") : t("Have an assistant check it")}</button>
        </div>
      </section>}
      {item && !mine && <Stops id={r.id} />}
      {item && !mine && <Asked asks={asks} toAsk={toAsk} />}
      {inFile && <section className="nx-review is-ok">
        <p>{t("You confirmed it, and its file says so. Run sync, so the map shows it.")}</p>
        <button type="button" className="nx-btn" onClick={() => takeBack(r.id)}>
          {t("Undo the confirmation")}</button>
      </section>}
      <Bugs id={r.id} />
      <Diagram key={r.id} r={r} />
      <div className="nx-pair">
        <div>
          <Agreed r={r} change={change} />
          <Checked r={r} />
        </div>
        <Code r={r} made={family.made.length > 0} />
      </div>
      <History r={r} />
      <Around r={r} family={family} />
    </main>
  );
}
