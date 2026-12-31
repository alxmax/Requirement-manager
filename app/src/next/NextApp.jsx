// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1186
/* The review UI's shell: where the reader is (kept in the address, so the
 * browser's own Back works), search, the handled items and the classic views
 * that are reused as they are. */
import { useEffect, useMemo, useRef, useState } from "react";
import { REQUIREMENTS, REQ_BY_ID } from "../lib/data.js";
import { Icon } from "../lib/icons.jsx";
import { searchRequirements } from "../lib/search.js";
import { readTheme, storeTheme } from "../lib/theme.js";
import { ProblemsView, computeProblems } from "../views/ProblemsView.jsx";
import { RoadmapView, openPlanCount } from "../views/RoadmapView.jsx";
import { CommandsView } from "../views/CommandsView.jsx";
import { QuestionsView, questionTabs } from "../views/QuestionsView.jsx";
import { ReportView } from "../views/ReportView.jsx";
import { Command } from "./Command.jsx";
import { Back, Title, useWords } from "./text.jsx";
import { Inbox } from "./Inbox.jsx";
import { AllView } from "./AllView.jsx";
import { ReqPage, Status } from "./ReqPage.jsx";
import {
  LISTS, nameOf, REUSED, SearchField, Sidebar, TabBar,
} from "./Menu.jsx";
import { canAnswer, canConfirm, confirmAll, rebuild, sendAnswer, sendAnswers, served, whyNot } from "./confirmFile.js";
import { evidenceOf, inboxItems, readAnswers, readKeys, storeKeys } from "./model.js";
import "./next.css";

const REQ_RE = /^#\/req\/([A-Za-z0-9][A-Za-z0-9_.-]*)$/;

function readRoute() {
  try {
    const hash = window.location.hash || "", m = REQ_RE.exec(hash);
    if (m) return { view: "req", id: m[1] };
    const v = hash.replace(/^#\//, "");
    return { view: v === "search" || nameOf(v) ? v : "inbox" };
  } catch { return { view: "inbox" }; }
}
const go = (path) => { window.location.hash = "#/" + path; };

function useRoute(initial, moved) {
  const [route, setRoute] = useState(initial || readRoute);
  useEffect(() => {
    const apply = () => { setRoute(readRoute()); moved(); window.scrollTo(0, 0); };
    window.addEventListener("hashchange", apply);
    return () => window.removeEventListener("hashchange", apply);
  }, []);
  return route;
}

function fits(r, q) {
  const words = q.toLowerCase().split(/\s+/).filter(Boolean);
  const ev = evidenceOf(r.id);
  const files = r.members.map((m) => m.loc)
    .concat(Object.values(ev.tests || {}).flat().map((x) => x.name));
  const hit = files.find((f) => words.every((w) => f.toLowerCase().includes(w)));
  return hit || null;
}

/** The registry's own search, then what only the files and tests can answer. */
export function find(q) {
  const text = searchRequirements(REQUIREMENTS, q, { top: 12 })
    .map((h) => ({ r: h.req, why: h.req.id }));
  const seen = new Set(text.map((h) => h.r.id));
  const files = q.trim().length < 3 ? [] : REQUIREMENTS.filter((r) => !seen.has(r.id))
    .map((r) => ({ r, why: fits(r, q) })).filter((h) => h.why);
  return /[_./]/.test(q) ? files.concat(text) : text.concat(files);
}

function Results({ q, open, mine, field }) {
  const { t, count } = useWords();
  const asked = q.trim().length > 1;
  const all = useMemo(() => (asked ? find(q) : []), [q]);
  return (
    <main className="nx-page">
      <h1 className="nx-h1">{t("Search")}</h1>
      <div className="nx-only-narrow">{field}</div>
      <p className="nx-sub">{!asked ? t("Search a rule, a file or a test") : !all.length
        ? t("Nothing matches all of these words. Try fewer.")
        : all.length > 12 ? t("The 12 closest of {n}", { n: all.length })
          : count(all.length, "match")}</p>
      {all.length > 0 && <div className="nx-list nx-results">
        {all.slice(0, 12).map(({ r, why }) => (
          <button type="button" className="nx-row" key={r.id} onClick={() => open(r.id)}>
            <span className="nx-row-t"><b><Title r={r} /></b><small>{why}</small></span>
            <Status r={r} mine={mine(r)} />
          </button>))}
      </div>}
    </main>
  );
}

const isDraft = (i) => i.g === "edited" || i.g === "fresh";
const inAFile = (i) => isDraft(i) || !!i.q;

/** What just happened to a file, with the way back; else the tasks the reader
 * took on, which no page can do for them. */
function Tray({ items, done, written, undo, note, setNote, takeBack, unsend }) {
  const { t } = useWords();
  const [busy, setBusy] = useState(false);
  const mine = done.filter((k) => !written.includes(k) && items.some((i) => i.key === k));
  const refresh = async () => {
    setBusy(true);
    try { await rebuild(); window.location.reload(); } catch (e) {
      setBusy(false); setNote({ why: String(e.message || e) });
    }
  };
  if (!note) {
    return mine.length > 0 && <footer className="nx-tray">
      <p>{t("On your list: {n}.", { n: mine.length })}</p>
      <button type="button" className="nx-btn" onClick={undo}>{t("Put the last one back")}</button>
    </footer>;
  }
  return (
    <footer className="nx-tray" role="status">
      {note.why
        ? <div className="nx-refused">{note.id && <b>{note.id} </b>}{t(note.why)}
            {note.cmd && <> <Command /></>}</div>
        : note.many ? <div><p>{t("Answers written to the files: {n}.", { n: note.many })}</p>
            {note.bad.map((x, n) => <p className="nx-refused" key={n}><b>{x.id}</b> {t(x.why)}</p>)}</div>
        : <p><Icon name="check" size={16} stroke={2.5} /> <b>{note.id}</b>{" "}
          {t(note.sent ? "has your answer, in its file." : note.unsent ? "has an open question again."
            : note.back ? "is a draft again, in its file." : "is confirmed, in its file.")}{" "}
          {busy ? t("Updating the map …") : !served() && t("Run sync when you finish.")}</p>}
      {note.sent && <button type="button" className="nx-btn" disabled={busy}
        onClick={() => unsend(note.sent)}>{t("Undo the answer")}</button>}
      {!note.why && !note.back && !note.sent && !note.unsent && !note.many && <button type="button" className="nx-btn" disabled={busy}
        onClick={() => takeBack(note.id)}>{t("Undo the confirmation")}</button>}
      {!note.why && served() && <button type="button" className="nx-btn" disabled={busy}
        title={t("Reads the files again. Do it once, when you finish.")}
        onClick={refresh}>{t("Update the map")}</button>}
      <button type="button" className="nx-btn nx-bare" onClick={() => setNote(null)}>
        {t("Close")}</button>
    </footer>
  );
}

const copy = (text) => {
  try { navigator.clipboard.writeText(text).catch(() => {}); } catch { /* not fatal */ }
};

export default function NextApp({ classic = () => {}, initialRoute }) {
  const { t } = useWords();
  const [q, setQ] = useState("");
  const route = useRoute(initialRoute, () => setQ(""));
  const items = useMemo(inboxItems, [REQUIREMENTS]);
  const problems = useMemo(computeProblems, [REQUIREMENTS]);
  /* Each number is the one its screen opens on. The report and the commands hold
   * nothing to work through, so they have none. */
  const counts = useMemo(() => ({ roadmap: openPlanCount(),
    problems: problems.filter((p) => p.sev !== "DESIGN").length,
    questions: questionTabs()[0].n }), [REQUIREMENTS]);
  // the menu keeps marking the list a requirement was opened from
  const home = useRef(route.view === "req" ? "all" : route.view);
  if (route.view !== "req") home.current = route.view;
  const [written, setWritten] = useState(() => readKeys("written", items));
  // a yes that reached no file is not kept as one
  const [done, setDone] = useState(() => readKeys("done", items).filter((k) => (
    written.includes(k) || !inAFile(items.find((i) => i.key === k)))));
  const [answers, setAnswers] = useState(() => readAnswers(items));
  const [sel, setSel] = useState((items.find((i) => !done.includes(i.key) && !i.table) || {}).key);
  const [detail, setDetail] = useState(false);
  const [theme, setTheme] = useState(readTheme);
  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  const [note, setNote] = useState(null);
  const keepWritten = (next) => { setWritten(next); storeKeys("written", next); };
  const keepDone = (next) => { setDone(next); storeKeys("done", next); };
  const after = (key, gone) => {
    const at = items.findIndex((i) => i.key === key);
    const g = LISTS[home.current] && LISTS[home.current].g;
    const left = items.filter((i) => i.key !== key && !gone.includes(i.key) && !i.table && (!g || i.g === g));
    return (left.find((i) => items.indexOf(i) > at) || left[0]
      || (gone.includes(key) ? {} : { key })).key;
  };
  const handled = (key) => {
    const next = [...done.filter((k) => k !== key), key];
    keepDone(next); setSel(after(key, next)); setDetail(!!after(key, next));
    if (LISTS[route.view]) window.scrollTo(0, 0);
    else go(LISTS[home.current] ? home.current : "inbox");
  };
  /* A yes goes into the file at once. When it cannot, nothing is marked, and the
   * reader sees why. */
  const write = async (item) => {
    try {
      const res = await confirmAll([item.id]);
      if (!res.written.length) { setNote(res.refused[0]); return false; }
      keepWritten([...written, item.key]); setNote({ id: item.id });
      return true;
    } catch (e) {
      setNote(e.name === "AbortError"
        ? { why: "No folder was chosen, so nothing was confirmed." }
        : { why: String(e.message || e) });
      return false;
    }
  };
  const agree = async (key) => {
    const item = items.find((i) => i.key === key);
    if (isDraft(item) && canConfirm(item.id)) {
      if (await write(item)) handled(key);
    } else if (isDraft(item)) {
      setNote(whyNot(item.id));
    } else { setNote(null); handled(key); }
  };
  const takeBack = async (id) => {
    const { key } = draftOf(id);
    const res = await confirmAll([id], "confirmed", "draft").catch((e) => (
      { written: [], refused: [{ id, why: String(e.message || e) }] }));
    if (!res.written.length) { setNote(res.refused[0]); return; }
    keepWritten(written.filter((k) => k !== key));
    keepDone(done.filter((k) => k !== key));
    setSel(key); setNote({ id, back: true });
  };
  /* An answer goes under its question, in the file. True once it is there. */
  const keepAnswers = (next) => { setAnswers(next); storeKeys("answers", next); };
  const answer = async (item, text) => {
    if (!canAnswer(item)) {
      setNote(whyNot(item.id));
      return false;
    }
    try {
      const line = await sendAnswer(item.id, item.lines, { text });
      keepAnswers({ ...answers, [item.key]: line });
      keepWritten([...written, item.key]); setNote({ id: item.id, sent: item.key });
      handled(item.key);
      return true;
    } catch (e) {
      setNote(e.name === "AbortError" ? { why: "No folder was chosen, so nothing was sent." }
        : { id: item.id, why: String(e.message || e) });
      return false;
    }
  };
  /* The ticked rows of the table, together. Returns the keys that were written. */
  const sendAll = async (rows) => {
    if (!canAnswer(rows[0].item)) { setNote(whyNot(rows[0].item.id)); return []; }
    try {
      const got = await sendAnswers(rows.map(({ item, text }) => (
        { id: item.id, lines: item.lines, text })));
      const put = rows.flatMap(({ item }, n) => (got[n].why ? [] : [[item.key, got[n].line]]));
      const bad = rows.flatMap(({ item }, n) => (got[n].why ? [{ id: item.id, why: got[n].why }] : []));
      const keys = put.map(([key]) => key);
      keepAnswers({ ...answers, ...Object.fromEntries(put) });
      keepWritten([...written, ...keys]); keepDone([...done, ...keys]);
      setNote(keys.length ? { many: keys.length, bad } : bad[0]);
      return keys;
    } catch (e) {
      setNote({ why: e.name === "AbortError" ? "No folder was chosen, so nothing was sent."
        : String(e.message || e) });
      return [];
    }
  };
  const unsend = async (key) => {
    const item = items.find((i) => i.key === key);
    try {
      await sendAnswer(item.id, item.lines, { line: answers[key] });
      keepWritten(written.filter((k) => k !== key));
      keepDone(done.filter((k) => k !== key));
      if (!item.table) setSel(key);
      setNote({ id: item.id, unsent: true });
    } catch (e) { setNote({ id: item.id, why: String(e.message || e) }); }
  };
  const pick = (key) => {
    if (written.includes(key) && answers[key]) {   // its tray offers the way back
      setNote({ id: items.find((i) => i.key === key).id, sent: key }); return;
    }
    if (written.includes(key)) { open(items.find((i) => i.key === key).id); return; }
    if (done.includes(key)) keepDone(done.filter((k) => k !== key));
    setSel(key);
  };
  const undo = () => {
    const last = done.filter((k) => !written.includes(k)).pop();
    setSel(last); keepDone(done.filter((k) => k !== last));
  };
  const open = (id) => { setQ(""); go("req/" + id); };
  const draftOf = (id) => items.find((i) => i.id === id && (i.g === "edited" || i.g === "fresh"));
  const mine = (r) => { const i = draftOf(r.id); return !!i && done.includes(i.key); };
  const back = () => (window.history.length > 1 ? window.history.back() : go("inbox"));
  const { view } = route, r = view === "req" ? REQ_BY_ID[route.id] : null;
  const searching = q.trim().length > 1 || view === "search";
  const left = (g) => items.filter((i) => !done.includes(i.key) && (!g || i.g === g)).length;
  const [menu, setMenu] = useState(false);
  const only = (LISTS[view] || LISTS[home.current] || LISTS.inbox).g;
  const list = only ? items.filter((i) => i.g === only) : items;
  const waits = (i) => !done.includes(i.key);
  const cur = (list.find((i) => i.key === sel && waits(i)) || list.find((i) => waits(i) && !i.table) || {}).key;
  const asksOf = (id) => items.filter((i) => i.q && (i.id === id || i.also.includes(id)) && waits(i));
  const toAsk = (key) => {
    setSel(key); setDetail(true); window.scrollTo(0, 0);
    if (!LISTS[view] || (only && only !== "ask")) go("ask");
  };
  const move = (v) => { setMenu(false); setQ(""); setDetail(false); go(v); };
  const field = (focus) => <SearchField q={q} setQ={setQ} focus={focus}
    first={() => { const h = find(q)[0]; if (h) open(h.r.id); }} />;

  return (
    <div className={"nx" + (note || done.length > written.length ? " has-tray" : "") + (menu ? " has-menu" : "")}>
      <Sidebar at={searching ? null : view === "req" ? home.current : view} go={move}
        left={left} counts={counts} search={field(false)} theme={theme} classic={classic} shown={menu}
        flip={() => {
          const next = theme === "light" ? "dark" : "light";
          setTheme(next); storeTheme(next);
        }} />
      <div className="nx-main">
        {searching && <Results q={q} open={open} mine={mine} field={field(view === "search")} />}
        {!searching && LISTS[view] && <Inbox key={view} items={list} done={done} written={written} sel={cur}
          title={only ? LISTS[view].name : null} g={only}
          detail={detail} setDetail={setDetail} pick={pick} agree={agree} answer={answer} open={open}
          asksOf={asksOf} toAsk={toAsk} sendAll={sendAll} unsend={unsend} toTable={() => move("ask")}
          later={() => { setSel(after(cur, done)); window.scrollTo(0, 0); }} />}
        {!searching && view === "all" && <AllView open={open} mine={mine} />}
        {!searching && r && <ReqPage key={r.id} r={r} item={draftOf(r.id)} mine={mine(r)}
          inFile={!!draftOf(r.id) && written.includes(draftOf(r.id).key)} takeBack={takeBack}
          back={back} copy={copy} asks={asksOf(r.id)} toAsk={toAsk} agree={() => agree(draftOf(r.id).key)} />}
        {!searching && view === "req" && !r && <main className="nx-page">
          <Back go={() => go("inbox")} />
          <p className="nx-sub">{t("No requirement has the id {id} in this map.",
            { id: route.id })}</p></main>}
        {!searching && REUSED.includes(view) && <div className="nx-legacy">
          {view === "roadmap" && <RoadmapView openSpec={open} />}
          {view === "questions" && <QuestionsView openSpec={open} />}
          {view === "problems" && <ProblemsView openSpec={open} problems={problems} />}
          {view === "report" && <ReportView openSpec={open} />}
          {view === "commands" && <CommandsView />}
        </div>}
        {!REUSED.includes(view) && <Tray items={items} done={done}
          written={written} undo={undo} note={note} setNote={setNote} takeBack={takeBack}
          unsend={unsend} />}
      </div>
      <TabBar at={searching ? "search" : view === "req" ? home.current : view} go={move}
        left={left} menu={menu} setMenu={setMenu} />
    </div>
  );
}
