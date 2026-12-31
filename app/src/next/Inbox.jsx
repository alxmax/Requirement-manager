// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1182
/* The list of what waits for a person, and one item at a time beside it. */
import { useState } from "react";
import { HEALTH, REQUIREMENTS, GENERATED_AT } from "../lib/data.js";
import { Command } from "./Command.jsx";
import { Asked, Back, FolderNote, Prose, Stops, Title, useWords } from "./text.jsx";
import { AskCard } from "./AskCard.jsx";
import { AskTable } from "./AskTable.jsx";
import { Changes, Dates } from "./Changes.jsx";
import { canConfirm, stopsOf } from "./confirmFile.js";
import { readQuestion } from "./questions.js";
import { gateErrors, historyState, versionsOf } from "./model.js";

const SHOWN = 8, ASKED = 12;      // rows of a group before "Show all"
const GROUPS = [
  ["broken", "Broken: the gate stops here",
    "Fix these first. Nothing passes until they are gone."],
  ["edited", "To confirm again",
    "You confirmed these, then the text changed. Read only what moved."],
  ["fresh", "New, to confirm", "Nobody has confirmed these yet. Read them whole."],
  ["ask", "Questions", "Only a person can answer these. Choose, or write your own answer."],
  ["loose", "Tests", "Confirmed, but a test or the code is missing."],
];

function Group({ title, sub, items, sel, done, written, pick, most = SHOWN, always }) {
  const { t, day } = useWords();
  const at = items.findIndex((i) => i.key === sel);
  const [all, setAll] = useState(!title && !always);
  const long = items.length > most + 1;
  const shown = long && !all ? items.filter((_i, n) => n < most || n === at) : items;
  return (
    <section>
      {title && <><h2 className="nx-h3">{t(title)}</h2>
        <p className="nx-note">{t(sub)}</p></>}
      <div className="nx-list">
        {shown.map((i) => {
          const over = done.includes(i.key);
          return (
            <button type="button" key={i.key} aria-pressed={i.key === sel}
              className={"nx-row" + (over ? " is-done" : "")}
              onClick={() => pick(i.key)}>
              <span className="nx-row-t">{i.q ? <><b><Prose text={readQuestion(i.q).text} links={false} /></b>
                <small><Title r={i.r} /></small></>
                : i.r ? <Title r={i.r} /> : i.id}</span>
              <span className="nx-row-m">
                {written.includes(i.key) ? t(i.q ? "Answered" : "Confirmed") : over ? t("Done") : i.meta ? t(i.meta) : i.date ? day(i.date, true) : ""}
              </span>
            </button>
          );
        })}
        {(title || always) && long && (
          <button type="button" className="nx-row nx-row-more" onClick={() => setAll(!all)}>
            {all ? t("Show fewer") : t("Show all {n}", { n: items.length })}
          </button>
        )}
      </div>
    </section>
  );
}

function DraftBody({ item, v, at }) {
  const { t, day } = useWords();
  if (!v) {
    return item.r.contract.length > 0 && (
      <>
        <h3 className="nx-h3">{t("What you would be confirming")}</h3>
        <div className="nx-box">
          {item.r.contract.map((u, i) => (
            <div className="nx-line" key={i}>
              <span className="nx-num">{i + 1}</span>
              <span className="nx-text"><Prose text={u} /></span>
            </div>
          ))}
        </div>
      </>
    );
  }
  const title = at === 0
    ? t("What changed since {d}, when you confirmed it", { d: day(item.sure.date) })
    : v.first ? t("First written on {d}", { d: day(v.date) })
      : t("What changed on {d}", { d: day(v.date) });
  return (
    <>
      <h3 className="nx-h3">{title}</h3>
      {at > 0 && v.subject && <p className="nx-note">{v.subject}</p>}
      <Changes changes={v.changes()} first={v.first} r={at === 0 ? item.r : null} />
    </>
  );
}

function LooseBody({ item }) {
  const { t } = useWords();
  return (
    <>
      <h3 className="nx-h3">{t("What to do")}</h3>
      <div className="nx-box nx-todo">
        <div className="nx-line"><span className="nx-text">{t(item.todo)}</span></div>
      </div>
    </>
  );
}

function Card({ item, asks, toAsk, open, agree, later, back }) {
  const { t } = useWords();
  const r = item.r, draft = item.g === "edited" || item.g === "fresh";
  const versions = item.g === "edited" ? versionsOf(item.id) : [];
  const [at, setAt] = useState(0);
  return (
    <article className="nx-card nx-card-main">
      <div className="nx-only-narrow"><Back go={back} /></div>
      <div className="nx-card-top">
        <span className="nx-id">{item.id}</span>
        {versions.length > 1 && <Dates versions={versions} at={at} pick={setAt} />}
      </div>
      <h2 className="nx-h2">{r ? <Title r={r} /> : item.id}</h2>
      {r && r.intent && <p className="nx-why"><Prose text={r.intent} /></p>}
      {draft ? <DraftBody item={item} v={versions[at]} at={at} /> : <LooseBody item={item} />}
      {draft && <Stops id={item.id} />}
      {draft && <Asked asks={asks} toAsk={toAsk} />}
      <div className="nx-actions">
        <button type="button" className="nx-btn nx-primary" onClick={agree}
          disabled={draft && stopsOf(item.id).length > 0}>
          {draft ? t("I agree, confirm it") : t("I will do it")}</button>
        {r && <button type="button" className="nx-btn" onClick={() => open(r.id)}>
          {t("See the code and tests")}</button>}
        <button type="button" className="nx-btn nx-bare" onClick={later}>{t("Later")}</button>
        {draft && canConfirm(item.id) && <FolderNote />}
      </div>
    </article>
  );
}

export function Inbox({ title: name, g: only, items, done, written, sel, detail, setDetail, pick, agree, answer, later, open, asksOf, toAsk, sendAll, unsend, toTable }) {
  const { t, count, day } = useWords();
  const table = items.filter((i) => i.table), waits = table.filter((i) => !done.includes(i.key)).length;
  const left = items.filter((i) => !done.includes(i.key)).length;
  const now = items.find((i) => i.key === sel && !done.includes(i.key));
  const errors = gateErrors(), known = historyState();
  const gate = !HEALTH ? "" : errors
    ? t("The gate stops: {x}.", { x: count(errors, "error") })
    : t("The gate passes: {x}, 0 errors.", { x: count(REQUIREMENTS.length, "requirement") });
  return (
    <main className={"nx-page nx-inbox" + (detail ? " is-detail" : "")}>
      <header className="nx-top">
        <div>
          <h1 className="nx-h1">{name ? t(name) : left === 0 ? t("Nothing is waiting")
            : left === 1 ? t("1 thing needs you")
              : t("{n} things need you", { n: left, x: count(left, "thing") })}</h1>
          <p className="nx-sub">{name ? t(GROUPS.find(([k]) => k === only)[2]) : gate}{" "}
            {only === "ask" && waits > 0 && t("{a} to read, {b} with a recommended answer.", { a: left - waits, b: waits })}
            {!name && GENERATED_AT && t("Map from {d}", { d: day(GENERATED_AT) }) + "."}</p>
        </div>
        {items.length > 0 && <div className="nx-meter">
          <div><span>{t("Handled in this visit")}</span>
            <span>{t("{a} of {b}", { a: items.length - left, b: items.length })}</span></div>
          <progress max={items.length} value={items.length - left} />
        </div>}
      </header>
      {known !== "ok" && REQUIREMENTS.length > 0 && (
        <div className="nx-hint">
          {known ? t("Git gives no history here ({why}), so the page cannot say what changed. For a shallow clone, run this first:", { why: known })
            : t("The page has no history in it. Run this to see what changed:")}{" "}
          {known ? <code>git fetch --unshallow</code> : <Command />}</div>)}
      {(now || !only || !waits) && <div className="nx-split">
        <div className="nx-side">
          {GROUPS.map(([g, title, sub]) => {
            const list = items.filter((i) => i.g === g && !i.table);
            const plain = g === "fresh" && known !== "ok";
            return list.length > 0 && (
              <Group key={g} title={name ? null : plain ? "Drafts to read" : title}
                sub={plain ? "Read the text, then the code." : sub}
                items={list} sel={now ? sel : null} done={done} written={written}
                most={g === "ask" ? ASKED : SHOWN} always={g === "ask"}
                pick={(k) => { pick(k); setDetail(true); }} />);
          })}
          {!only && waits > 0 && <button type="button" className="nx-btn" onClick={toTable}>
            {t("Questions with a recommended answer: {n}", { n: waits })}</button>}
        </div>
        {now && now.q
          ? <AskCard key={now.key} item={now} open={open} later={later}
              send={(text) => answer(now, text)} back={() => setDetail(false)} />
          : now
          ? <Card key={now.key} item={now} asks={asksOf(now.id)} toAsk={toAsk} open={open} agree={() => agree(now.key)}
              later={later} back={() => setDetail(false)} />
          : <article className="nx-card nx-card-main nx-empty">
              <h2 className="nx-h2">{t(waits ? "Only the questions with a recommended answer are left" : "Nothing else needs you")}</h2>
            </article>}
      </div>}
      {only === "ask" && table.length > 0 && <AskTable items={table} written={written}
        sendAll={sendAll} unsend={unsend}
        pick={(k) => { pick(k); setDetail(true); window.scrollTo(0, 0); }} />}
    </main>
  );
}
