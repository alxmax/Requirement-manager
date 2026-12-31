// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1197
/* One open question: the options to choose from, room for another answer, and
 * the button that sends it into the requirement's file. */
import { useId, useState } from "react";
import { REQ_BY_ID } from "../lib/data.js";
import { canAnswer } from "./confirmFile.js";
import { answerText, readQuestion } from "./questions.js";
import { Back, FolderNote, Prose, Title, useWords } from "./text.jsx";

const STAYS = "It stays as it is";

/* What to offer beside the author's own options, at most four in all. */
function offered(ask, t) {
  const say = (text) => ({ letter: "", text: t(text), best: false });
  if (ask.options.some((o) => o.letter)) return ask.options;
  if (ask.options.length) return [...ask.options, say(STAYS)];
  return ask.asks ? [say("Yes"), say("No"), say(STAYS)]
    : [say(STAYS), say("It is settled, nothing to do")];
}

export function AskCard({ item, open, send, later, back }) {
  const { t } = useWords();
  const ask = readQuestion(item.q), options = offered(ask, t);
  const [on, setOn] = useState([]), [typed, setTyped] = useState("");
  const [busy, setBusy] = useState(false);
  const name = useId();
  const pick = (i) => setOn(!ask.many ? [i]
    : on.includes(i) ? on.filter((n) => n !== i) : [...on, i].sort());
  const text = answerText(on.map((i) => options[i]), typed);
  const submit = async (e) => {
    e.preventDefault();
    if (!text || busy) return;
    setBusy(true);
    if (!await send(text)) setBusy(false);
  };
  return (
    <article className="nx-card nx-card-main">
      <div className="nx-only-narrow"><Back go={back} /></div>
      <div className="nx-card-top"><span className="nx-id">{item.id}</span></div>
      <p className="nx-why"><Title r={item.r} /></p>
      <h2 className="nx-ask-q"><Prose text={ask.text} /></h2>
      {item.bugs.length > 0 && <p className="nx-note"><b>{t("Open bugs name this requirement:")}</b>{" "}
        {item.bugs.map((b) => `${b.id} (${b.prio})`).join(", ")}</p>}
      {item.also.filter((id) => !REQ_BY_ID[id]).map((id) => <p className="nx-refused" key={id}>
        {t("No requirement has the id {id} in this map.", { id })}</p>)}
      {ask.around && <p className="nx-around-q"><Prose text={ask.around} /></p>}
      <form onSubmit={submit}>
        <fieldset className="nx-options">
          <legend>{t(ask.many ? "Choose one or more" : "Choose an answer")}</legend>
          {options.map((o, i) => (
            <label className="nx-option" key={i}>
              <input type={ask.many ? "checkbox" : "radio"} name={name} checked={on.includes(i)}
                onChange={() => pick(i)} />
              {o.letter && <b>{o.letter.toUpperCase()}</b>}
              <span><Prose text={o.text} links={false} />
                {o.best && <em>{t("Recommended")}</em>}</span>
            </label>))}
        </fieldset>
        {ask.why && <p className="nx-note"><b>{t("Why it is recommended:")}</b>{" "}
          <Prose text={ask.why} /></p>}
        {ask.notes && ask.notes.split("\n").map((n, i) => (
          <p className="nx-note" key={i}><Prose text={n.replace(/^\*([^*]+)\*/, "$1")} /></p>))}
        <label className="nx-own">
          <span>{t(on.length ? "Add something, if you want" : "Or write your own answer")}</span>
          <textarea rows={3} maxLength={1500} value={typed}
            onChange={(e) => setTyped(e.target.value)}
            onKeyDown={(e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) submit(e); }} />
        </label>
        <div className="nx-actions">
          <button type="submit" className="nx-btn nx-primary" disabled={!text || busy}>
            {t("Send")}</button>
          <button type="button" className="nx-btn" onClick={() => open(item.id)}>
            {t("See the code and tests")}</button>
          <button type="button" className="nx-btn nx-bare" onClick={later}>{t("Later")}</button>
          {canAnswer(item) && <FolderNote />}
        </div>
      </form>
    </article>
  );
}
