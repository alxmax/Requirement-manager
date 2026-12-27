// implements: ARCH-REVIEWUI-082
// implements: REQ-VIEWER-943
/* Words, dates and requirement prose, shared by every screen of the review UI. */
import { Fragment } from "react";
import { REQ_BY_ID, GENERATED_AT } from "../lib/data.js";
import { useI18n, dateLocale } from "../lib/i18n.jsx";
import { Command } from "./Command.jsx";
import { needsFolder, ownFolder, stopsOf } from "./confirmFile.js";
import { tokens } from "./diff.js";
import { readQuestion } from "./questions.js";
import { WORDS } from "./strings.js";
import { Icon } from "../lib/icons.jsx";

/** Why the browser is about to ask for a folder, and how to never be asked. */
export function FolderNote() {
  const { t } = useI18n();
  if (!needsFolder()) return null;
  return (
    <div className="nx-note">
      {ownFolder()
        ? <>{t("The browser will ask once for this folder:")} <code>{ownFolder()}</code></>
        : t("This is a copy, so it does not know where its repository is. The browser will ask for the requirements folder.")}
      {" "}{t("Not asked when you open the page with:")} <Command /></div>
  );
}

/** Why a draft cannot be confirmed yet, one line for each reason.
 * implements: REQ-REVIEWUI-1204 */
export function Stops({ id }) {
  const { t } = useI18n();
  const why = stopsOf(id);
  if (!why.length) return null;
  return (
    <div className="nx-box nx-todo">
      <div className="nx-line"><b className="nx-text">
        {t("It cannot be confirmed yet:")}</b></div>
      {why.map((x) => <div className="nx-line" key={x}>
        <span className="nx-text"><Prose text={t(x)} /></span></div>)}
    </div>
  );
}

/** The questions about a draft that nobody has answered, before the yes: an answer
 * can change what is being confirmed. They do not turn the button off.
 * implements: REQ-REVIEWUI-1207 */
export function Asked({ asks, toAsk }) {
  const { t } = useI18n();
  if (!asks.length) return null;
  return (
    <div className="nx-box nx-asked">
      <div className="nx-line"><span className="nx-text">
        <b>{t(asks.length === 1 ? "One question about it is still open." : "{n} questions about it are still open.",
          { n: asks.length })}</b>{" "}
        {t("The answer can change its rules, so answer first if you can.")}</span></div>
      {asks.map((i) => <button type="button" className="nx-row" key={i.key} onClick={() => toAsk(i.key)}>
        <span className="nx-row-t"><Prose text={readQuestion(i.q).text} links={false} /></span>
        <span className="nx-row-m">{t("Answer")}</span></button>)}
    </div>
  );
}

/** `t`, plus `count(3, "rule")` and `day("2026-12-22")` in the reader's language. */
export function useWords() {
  const { t, locale, setLocale } = useI18n();
  const count = (n, noun) => {
    const [one, many] = (WORDS[noun] || {})[locale] || WORDS[noun].en;
    // Romanian puts "de" after a number ending in 20-99 or 00
    const de = locale === "ro" && n > 0 && (n % 100 === 0 || n % 100 > 19) ? "de " : "";
    return `${n} ${n === 1 ? one : de + many}`;
  };
  const day = (iso, short) => {
    const [y, m, d] = String(iso).slice(0, 10).split("-").map(Number);
    if (!y || !m || !d) return "";
    const now = Number(String(GENERATED_AT || "").slice(0, 4)) || new Date().getFullYear();
    return new Intl.DateTimeFormat(dateLocale(locale), {
      day: "numeric", month: short ? "short" : "long",
      ...(y === now ? {} : { year: "numeric" }),
    }).format(new Date(y, m - 1, d));
  };
  return { t, locale, setLocale, count, day };
}

const OP = { "-": "del", "+": "ins" };

/** Requirement text: code spans in the code face, `[[ID]]` and an id written
 * as code as links. `parts` comes from a comparison and carries its marks. */
export function Prose({ text, parts, links = true }) {
  const list = parts || tokens(text);
  const runs = [];
  list.forEach((p, i) => {
    const last = runs[runs.length - 1];
    const kind = p.kind === "link" || (p.kind === "code" && REQ_BY_ID[p.text] && links)
      ? "link" : p.kind;
    if (last && kind === "word" && last.kind === "word" && last.op === p.op) {
      last.text += p.text + p.space;
    } else runs.push({ ...p, kind, text: p.text + (kind === "word" ? p.space : ""), i });
  });
  return runs.map((p, n) => {
    const Mark = OP[p.op] || "span", next = runs[n + 1];
    const marked = !!OP[p.op];
    const inside = marked && next && next.op === p.op;
    let body = marked && !inside ? p.text.trimEnd() : p.text;
    const own = p.kind === "word" ? (body === p.text ? "" : " ") : p.space;
    // at the end of a sentence the old word has no space, and "50" and "70" would read 5070
    const gap = own || (marked && next && OP[next.op] && !inside ? " " : "");
    if (p.kind === "code") body = <code>{p.text}</code>;
    if (p.kind === "link") {
      const r = REQ_BY_ID[p.text];
      body = r && links
        ? <a className="nx-ref" title={p.text} href={"#/req/" + p.text}>
            {r.title.replace(/`/g, "")}</a>
        : <code>{p.text}</code>;
    }
    return (
      <Fragment key={p.i}>
        <Mark className={marked ? "nx-" + OP[p.op] : undefined}>
          {body}{inside ? gap : ""}</Mark>{inside ? "" : gap}
      </Fragment>
    );
  });
}

/** A requirement's title, its code spans in the code face. */
export const Title = ({ r }) => <Prose text={r.title} links={false} />;

export function Back({ go }) {
  const { t } = useWords();
  return <button type="button" className="nx-link nx-back" onClick={go}>
    <Icon name="chevron-left" />{t("Back")}</button>;
}
