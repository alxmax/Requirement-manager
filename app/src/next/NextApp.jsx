// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1186
/* The review UI's shell: where the reader is (kept in the address, so the
 * browser's own Back works), search, the handled items and the classic views
 * that are reused as they are. */
import { useEffect, useMemo, useRef, useState } from "react";
import { REQUIREMENTS, REQ_BY_ID, REPO } from "../lib/data.js";
import { searchRequirements } from "../lib/search.js";
import { LOCALES } from "../lib/i18n.jsx";
import { Icon, Logomark } from "../lib/icons.jsx";
import { readTheme, storeTheme } from "../lib/theme.js";
import { ProblemsView, computeProblems } from "../views/ProblemsView.jsx";
import { RoadmapView } from "../views/RoadmapView.jsx";
import { CommandsView } from "../views/CommandsView.jsx";
import { QuestionsView } from "../views/QuestionsView.jsx";
import { ReportView } from "../views/ReportView.jsx";
import { Title, useWords } from "./text.jsx";
import { Inbox } from "./Inbox.jsx";
import { AllView } from "./AllView.jsx";
import { ReqPage, Status } from "./ReqPage.jsx";
import { evidenceOf, inboxItems, readDone, storeDone } from "./model.js";
import "./next.css";

const OTHER = ["roadmap", "questions", "problems", "report", "commands"];
const NAMES = { roadmap: "Roadmap", questions: "Questions", problems: "Problems",
  report: "Report", commands: "Commands" };
const REQ_RE = /^#\/req\/([A-Za-z0-9][A-Za-z0-9_.-]*)$/;

function readRoute() {
  try {
    const hash = window.location.hash || "", m = REQ_RE.exec(hash);
    if (m) return { view: "req", id: m[1] };
    const v = hash.replace(/^#\//, "");
    return { view: v === "all" || OTHER.includes(v) ? v : "inbox" };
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

function More({ view, classic }) {
  const { t } = useWords();
  const [on, setOn] = useState(false);
  const box = useRef(null);
  useEffect(() => {
    if (!on) return undefined;
    const close = (e) => {
      if (e.key === "Escape" || (e.type === "mousedown" && !box.current.contains(e.target))) {
        setOn(false);
      }
    };
    document.addEventListener("mousedown", close);
    document.addEventListener("keydown", close);
    return () => {
      document.removeEventListener("mousedown", close);
      document.removeEventListener("keydown", close);
    };
  }, [on]);
  return (
    <div className="nx-more-m" ref={box}>
      <button type="button" className={"nx-tab" + (OTHER.includes(view) ? " is-on" : "")}
        aria-expanded={on} onClick={() => setOn(!on)}>
        {OTHER.includes(view) ? t(NAMES[view]) : t("More")}
        <Icon name="chevron-right" size={16} /></button>
      {on && <div className="nx-menu">
        {OTHER.map((v) => <button type="button" key={v}
          onClick={() => { setOn(false); go(v); }}>{t(NAMES[v])}</button>)}
        <hr />
        <button type="button" onClick={classic}>{t("Classic view")}</button>
      </div>}
    </div>
  );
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

function Results({ q, open, mine }) {
  const { t, count } = useWords();
  const all = useMemo(() => find(q), [q]);
  return (
    <main className="nx-page">
      <p className="nx-sub">{!all.length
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

function Tray({ items, done, undo, copy }) {
  const { t, count } = useWords();
  const [copied, setCopied] = useState(0);
  if (!done.length) return null;
  const mine = done.map((k) => items.find((i) => i.key === k)).filter(Boolean);
  const sure = mine.filter((i) => i.g === "edited" || i.g === "fresh");
  const text = mine.map((i) => (sure.includes(i)
    ? `- ${evidenceOf(i.id).file || i.id}: set \`status: confirmed\` on ${i.id}`
    : `- ${i.id}: ${i.todo}`)).join("\n");
  return (
    <footer className="nx-tray">
      <span>{sure.length
        ? t("To confirm: {x}. This page cannot write files, so copy the edits and apply them.",
          { x: count(sure.length, "requirement") })
        : t("Nothing confirmed yet, {n} on your list.", { n: mine.length })}</span>
      <button type="button" className="nx-btn" onClick={undo}>{t("Undo last")}</button>
      <button type="button" className="nx-btn nx-light"
        onClick={() => { copy(text); setCopied(done.length); }}>
        {copied === done.length ? t("Copied") : t("Copy the edits")}</button>
    </footer>
  );
}

const copy = (text) => {
  try { navigator.clipboard.writeText(text).catch(() => {}); } catch { /* not fatal */ }
};

function Bar({ view, q, setQ, left, theme, flip, classic, first }) {
  const { t, locale, setLocale } = useWords();
  const tab = (v, long, short, n) => (
    <button type="button" className={"nx-tab" + (view === v && !q ? " is-on" : "")}
      aria-current={view === v ? "page" : undefined}
      onClick={() => { setQ(""); go(v); }}>
      <span className="nx-wide-only">{t(long)}</span>
      <span className="nx-only-narrow">{t(short)}</span> {n}</button>);
  return (
    <header className="nx-bar">
      <div className="nx-brand"><Logomark size={26} />
        <span className="nx-wide-only">Requirement Manager<small>{REPO}</small></span></div>
      <nav aria-label="Main">
        {tab("inbox", "Inbox", "Inbox", left)}
        {tab("all", "All requirements", "All", REQUIREMENTS.length)}
        <More view={view} classic={classic} />
      </nav>
      <div className="nx-search">
        <Icon name="search" />
        <input type="text" value={q} aria-label={t("Search requirements")}
          placeholder={t("Search a rule, a file or a test")}
          onChange={(e) => setQ(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Escape") setQ("");
            if (e.key === "Enter" && first) first();
          }} />
        {q && <button type="button" className="nx-quiet" onClick={() => setQ("")}>
          {t("Clear")}</button>}
      </div>
      <select aria-label={t("Language")} value={locale}
        onChange={(e) => setLocale(e.target.value)}>
        {LOCALES.map((l) => <option key={l.code} value={l.code}>{l.label}</option>)}
      </select>
      <button type="button" className="nx-icon" aria-label={t("toggle theme")} onClick={flip}>
        <Icon name={theme === "light" ? "moon" : "sun"} /></button>
    </header>
  );
}

export default function NextApp({ classic = () => {}, initialRoute }) {
  const { t } = useWords();
  const [q, setQ] = useState("");
  const route = useRoute(initialRoute, () => setQ(""));
  const items = useMemo(inboxItems, [REQUIREMENTS]);
  const problems = useMemo(computeProblems, [REQUIREMENTS]);
  const [done, setDone] = useState(() => readDone(items));
  const [sel, setSel] = useState(
    () => (items.find((i) => !readDone(items).includes(i.key)) || {}).key);
  const [detail, setDetail] = useState(false);
  const [theme, setTheme] = useState(readTheme);
  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  const keepDone = (next) => { setDone(next); storeDone(next); };
  const after = (key, gone) => {
    const at = items.findIndex((i) => i.key === key);
    const left = items.filter((i) => i.key !== key && !gone.includes(i.key));
    return (left.find((i) => items.indexOf(i) > at) || left[0]
      || (gone.includes(key) ? {} : { key })).key;
  };
  const agree = (key) => {
    const next = [...done.filter((k) => k !== key), key];
    keepDone(next); setSel(after(key, next)); setDetail(!!after(key, next));
    if (route.view === "inbox") window.scrollTo(0, 0); else go("inbox");
  };
  const pick = (key) => {
    if (done.includes(key)) keepDone(done.filter((k) => k !== key));
    setSel(key);
  };
  const undo = () => { setSel(done[done.length - 1]); keepDone(done.slice(0, -1)); };
  const open = (id) => { setQ(""); go("req/" + id); };
  const draftOf = (id) => items.find((i) => i.id === id && (i.g === "edited" || i.g === "fresh"));
  const mine = (r) => { const i = draftOf(r.id); return !!i && done.includes(i.key); };
  const back = () => (window.history.length > 1 ? window.history.back() : go("inbox"));
  const { view } = route, r = view === "req" ? REQ_BY_ID[route.id] : null;
  const legacy = OTHER.includes(view);
  const searching = q.trim().length > 1;

  return (
    <div className={"nx" + (done.length ? " has-tray" : "")}>
      <Bar view={view} q={q} setQ={setQ} theme={theme} classic={classic}
        left={items.filter((i) => !done.includes(i.key)).length}
        first={searching ? () => { const h = find(q)[0]; if (h) open(h.r.id); } : null}
        flip={() => {
          const next = theme === "light" ? "dark" : "light";
          setTheme(next); storeTheme(next);
        }} />
      {searching && <Results q={q} open={open} mine={mine} />}
      {!searching && view === "inbox" && <Inbox items={items} done={done} sel={sel}
        detail={detail} setDetail={setDetail} pick={pick} agree={agree} open={open}
        later={() => { setSel(after(sel, done)); window.scrollTo(0, 0); }} />}
      {!searching && view === "all" && <AllView open={open} mine={mine} />}
      {!searching && r && <ReqPage key={r.id} r={r} item={draftOf(r.id)} mine={mine(r)}
        back={back} copy={copy} agree={() => agree(draftOf(r.id).key)} />}
      {!searching && view === "req" && !r && <main className="nx-page">
        <button type="button" className="nx-link" onClick={() => go("inbox")}>{t("Back")}</button>
        <p className="nx-sub">{t("No requirement has the id {id} in this map.",
          { id: route.id })}</p></main>}
      {!searching && legacy && <div className="nx-legacy">
        {view === "roadmap" && <RoadmapView openSpec={open} />}
        {view === "questions" && <QuestionsView openSpec={open} />}
        {view === "problems" && <ProblemsView openSpec={open} problems={problems} />}
        {view === "report" && <ReportView openSpec={open} />}
        {view === "commands" && <CommandsView />}
      </div>}
      {!legacy && <Tray items={items} done={done} undo={undo} copy={copy} />}
    </div>
  );
}
