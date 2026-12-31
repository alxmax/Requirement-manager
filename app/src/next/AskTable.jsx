// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1231
/* The questions that can be answered without opening them: one row each, the
 * recommended answer beside the other one, sent together. Nothing is ticked for
 * the reader, and a row they leave alone stays open. */
import { useState } from "react";
import { REQ_BY_ID } from "../lib/data.js";
import { FolderNote, Prose, Title, useWords } from "./text.jsx";
import { answerText, readQuestion } from "./questions.js";

const SHOWN = 40;

function Tick({ on, flip, children }) {
  return <label className="nx-tick"><input type="checkbox" checked={on} onChange={flip} />
    <span>{children}</span></label>;
}

function Row({ item, on, flip, sent, open, unsend }) {
  const { t } = useWords(), letter = (on || {}).letter;
  const ask = readQuestion(item.q);
  const best = ask.options.find((o) => o.best), rest = ask.options.filter((o) => !o.best);
  const also = item.also.map((id) => REQ_BY_ID[id]);
  return (
    <tr className={sent ? "is-done" : undefined}>
      <th scope="row">
        {sent ? <Prose text={ask.text} links={false} /> : <button type="button" className="nx-link"
          onClick={open}><Prose text={ask.text} links={false} /></button>}
        <small><Title r={item.r} /></small>
        {also.length > 0 && <small>{t("Also decides:")}{" "}
          {also.map((r, n) => <span key={r.id}>{n > 0 && ", "}<Title r={r} /></span>)}</small>}
      </th>
      {sent ? <td colSpan={2}>{t("Answered")}{" "}
        <button type="button" className="nx-link" onClick={unsend}>{t("Undo the answer")}</button></td>
        : <>
          <td data-head={t("Recommended")}>
            <Tick on={letter === best.letter} flip={() => flip(best)}><Prose text={best.text} links={false} />
              <small><Prose text={item.source} links={false} /></small></Tick></td>
          <td data-head={t("Something else")}>{rest.length === 1
            ? <Tick on={letter === rest[0].letter} flip={() => flip(rest[0])}>
                <Prose text={rest[0].text} links={false} /></Tick>
            : <button type="button" className="nx-btn" onClick={open}>
                {t("See the {n} other answers", { n: rest.length })}</button>}</td>
        </>}
    </tr>
  );
}

export function AskTable({ items, written, sendAll, unsend, pick }) {
  const { t } = useWords();
  const [on, setOn] = useState({}), [all, setAll] = useState(false), [busy, setBusy] = useState(false);
  const shown = all ? items : items.slice(0, SHOWN);
  const ticked = items.filter((i) => on[i.key] && !written.includes(i.key));
  const flip = (key, o) => setOn({ ...on, [key]: (on[key] || {}).letter === o.letter ? null : o });
  const send = async () => {
    setBusy(true);
    const gone = await sendAll(ticked.map((item) => ({ item, text: answerText([on[item.key]], "") })));
    setOn((now) => ({ ...now, ...Object.fromEntries(gone.map((k) => [k, null])) }));
    setBusy(false);
  };
  return (
    <section className="nx-card nx-table">
      <h2 className="nx-h2">{t("With a recommended answer")}</h2>
      <p className="nx-sub">{t("Tick the answer you want in each row. Nothing is ticked for you, and a row you leave alone stays open. Open a question to read more about it.")}</p>
      <table>
        <thead><tr><th scope="col">{t("Question")}</th><th scope="col">{t("Recommended")}</th>
          <th scope="col">{t("Something else")}</th></tr></thead>
        <tbody>{shown.map((i) => <Row key={i.key} item={i} on={on[i.key]} flip={(o) => flip(i.key, o)}
          sent={written.includes(i.key)} open={() => pick(i.key)} unsend={() => unsend(i.key)} />)}</tbody>
      </table>
      {items.length > shown.length && <button type="button" className="nx-btn"
        onClick={() => setAll(true)}>{t("Show all {n}", { n: items.length })}</button>}
      <div className="nx-actions">
        <button type="button" className="nx-btn nx-primary" disabled={!ticked.length || busy}
          onClick={send}>{t("Send the ticked answers ({n})", { n: ticked.length })}</button>
        <FolderNote />
      </div>
    </section>
  );
}
