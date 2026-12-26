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
import { RoadmapView } from "../views/RoadmapView.jsx";
import { CommandsView } from "../views/CommandsView.jsx";
import { QuestionsView } from "../views/QuestionsView.jsx";
import { ReportView } from "../views/ReportView.jsx";
import { Back, Title, useWords } from "./text.jsx";
import { Inbox } from "./Inbox.jsx";
import { AllView } from "./AllView.jsx";
import { ReqPage, Status } from "./ReqPage.jsx";
import {
  LISTS, nameOf, REUSED, SearchField, Sidebar, TabBar,
} from "./Menu.jsx";
import { canConfirm, confirmAll } from "./confirmFile.js";
import { evidenceOf, inboxItems, readKeys, storeKeys } from "./model.js";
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

/** What the reader agreed to and is not in the files yet, and what became of
 * the last write. */
function Tray({ items, done, written, undo, copy, wrote }) {
  const { t, count } = useWords();
  const [copied, setCopied] = useState(0);
  const [out, setOut] = useState(null);
  const [busy, setBusy] = useState(false);
  const mine = done.filter((k) => !written.includes(k))
    .map((k) => items.find((i) => i.key === k)).filter(Boolean);
  const sure = mine.filter(isDraft);
  const direct = sure.length > 0 && sure.every((i) => canConfirm(i.id));
  if (!mine.length && !out) return null;
  const text = mine.map((i) => (isDraft(i)
    ? `- ${evidenceOf(i.id).file || i.id}: set \`status: confirmed\` on ${i.id}`
    : `- ${i.id}: ${i.todo}`)).join("\n");
  const write = async () => {
    setBusy(true);
    try {
      const res = await confirmAll(sure.map((i) => i.id));
      wrote(sure.filter((i) => res.written.includes(i.id)).map((i) => i.key));
      setOut(res);
    } catch (e) {
      setOut(e.name === "AbortError" ? null
        : { written: [], refused: [{ id: "", why: String(e.message || e) }] });
    }
    setBusy(false);
  };
  return (
    <footer className="nx-tray">
      <div>
        {out && out.written.length > 0 && <p><Icon name="check" size={16} stroke={2.5} />{" "}
          {t("Written: {x}. Run sync, so the map shows it.",
            { x: count(out.written.length, "requirement") })}</p>}
        {out && out.refused.map((r) => <p key={r.id} className="nx-refused">
          <b>{r.id}</b> {t(r.why)}</p>)}
        {mine.length > 0 && <p>{!sure.length
          ? t("Nothing confirmed yet, {n} on your list.", { n: mine.length })
          : direct ? t("To confirm: {x}.", { x: count(sure.length, "requirement") })
            : t("To confirm: {x}. This page cannot write files, so copy the edits and apply them.",
              { x: count(sure.length, "requirement") })}</p>}
      </div>
      {mine.length > 0 && <button type="button" className="nx-btn" onClick={undo}>
        {t("Undo last")}</button>}
      {mine.length > 0 && <button type="button" className={"nx-btn" + (direct ? "" : " nx-light")}
        onClick={() => { copy(text); setCopied(mine.length); }}>
        {copied === mine.length ? t("Copied") : t("Copy the edits")}</button>}
      {direct && <button type="button" className="nx-btn nx-light" disabled={busy}
        title={t("Choose the requirements folder once; only the status line changes.")}
        onClick={write}>{t("Write to the files")}</button>}
      {!mine.length && <button type="button" className="nx-btn" onClick={() => setOut(null)}>
        {t("Close")}</button>}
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
  // the menu keeps marking the list a requirement was opened from
  const home = useRef(route.view === "req" ? "all" : route.view);
  if (route.view !== "req") home.current = route.view;
  const [done, setDone] = useState(() => readKeys("done", items));
  const [written, setWritten] = useState(() => readKeys("written", items));
  const [sel, setSel] = useState((items.find((i) => !done.includes(i.key)) || {}).key);
  const [detail, setDetail] = useState(false);
  const [theme, setTheme] = useState(readTheme);
  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  const keepDone = (next) => { setDone(next); storeKeys("done", next); };
  const after = (key, gone) => {
    const at = items.findIndex((i) => i.key === key);
    const g = LISTS[home.current] && LISTS[home.current].g;
    const left = items.filter((i) => i.key !== key && !gone.includes(i.key) && (!g || i.g === g));
    return (left.find((i) => items.indexOf(i) > at) || left[0]
      || (gone.includes(key) ? {} : { key })).key;
  };
  const agree = (key) => {
    const next = [...done.filter((k) => k !== key), key];
    keepDone(next); setSel(after(key, next)); setDetail(!!after(key, next));
    if (LISTS[route.view]) window.scrollTo(0, 0);
    else go(LISTS[home.current] ? home.current : "inbox");
  };
  const pick = (key) => {
    if (written.includes(key)) { open(items.find((i) => i.key === key).id); return; }
    if (done.includes(key)) keepDone(done.filter((k) => k !== key));
    setSel(key);
  };
  const undo = () => {
    const last = done.filter((k) => !written.includes(k)).pop();
    setSel(last); keepDone(done.filter((k) => k !== last));
  };
  const wrote = (keys) => {
    const next = [...written, ...keys];
    setWritten(next); storeKeys("written", next);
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
  const cur = (list.find((i) => i.key === sel && waits(i)) || list.find(waits) || {}).key;
  const move = (v) => { setMenu(false); setQ(""); setDetail(false); go(v); };
  const field = (focus) => <SearchField q={q} setQ={setQ} focus={focus}
    first={() => { const h = find(q)[0]; if (h) open(h.r.id); }} />;

  return (
    <div className={"nx" + (done.length > written.length ? " has-tray" : "") + (menu ? " has-menu" : "")}>
      <Sidebar at={searching ? null : view === "req" ? home.current : view} go={move}
        left={left} search={field(false)} theme={theme} classic={classic} shown={menu}
        flip={() => {
          const next = theme === "light" ? "dark" : "light";
          setTheme(next); storeTheme(next);
        }} />
      <div className="nx-main">
        {searching && <Results q={q} open={open} mine={mine} field={field(view === "search")} />}
        {!searching && LISTS[view] && <Inbox key={view} items={list} done={done} written={written} sel={cur}
          title={only ? LISTS[view].name : null} g={only}
          detail={detail} setDetail={setDetail} pick={pick} agree={agree} open={open}
          later={() => { setSel(after(cur, done)); window.scrollTo(0, 0); }} />}
        {!searching && view === "all" && <AllView open={open} mine={mine} />}
        {!searching && r && <ReqPage key={r.id} r={r} item={draftOf(r.id)} mine={mine(r)}
          back={back} copy={copy} agree={() => agree(draftOf(r.id).key)} />}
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
          written={written} undo={undo} copy={copy} wrote={wrote} />}
      </div>
      <TabBar at={searching ? "search" : view === "req" ? home.current : view} go={move}
        left={left} menu={menu} setMenu={setMenu} />
    </div>
  );
}
