// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1187
/* Where a reader can go, always on screen: a sidebar beside the page, and on a
 * phone a tab bar under it whose last tab opens the same list. */
import { useEffect, useRef } from "react";
import { REQUIREMENTS, REPO } from "../lib/data.js";
import { LOCALES } from "../lib/i18n.jsx";
import { Icon, Logomark } from "../lib/icons.jsx";
import { useWords } from "./text.jsx";

/* The inbox and its parts; the key is the address, `g` the group it holds. */
export const LISTS = {
  inbox: { name: "Everything waiting", g: null },
  broken: { name: "Blocked", g: "broken" },
  changed: { name: "To confirm again", g: "edited" },
  unconfirmed: { name: "New, to confirm", g: "fresh" },
  ask: { name: "Questions", g: "ask" },
  open: { name: "Tests", g: "loose" },
};
export const REUSED = ["roadmap", "report", "problems", "questions", "commands"];

const SECTIONS = [
  ["To do", [["inbox", "inbox", "blue"], ["broken", "triangle-alert", "red"],
    ["changed", "pencil", "amber"], ["unconfirmed", "eye", "purple"],
    ["ask", "circle-help", "blue"], ["open", "circle-check", "green"]]],
  ["Project", [["all", "grid", "blue"], ["roadmap", "calendar", "red"],
    ["report", "file-text", "grey"]]],
  ["Details", [["problems", "triangle-alert", "amber"],
    ["questions", "search", "purple"], ["commands", "terminal", "grey"]]],
];
const NAMES = { all: "All requirements", roadmap: "Roadmap", report: "Report",
  problems: "Problems", questions: "Text checks", commands: "Commands" };
export const nameOf = (view) => (LISTS[view] || {}).name || NAMES[view];

export function SearchField({ q, setQ, first, focus }) {
  const { t } = useWords();
  const box = useRef(null);
  useEffect(() => { if (focus) box.current.focus(); }, [focus]);
  return (
    <div className="nx-search">
      <Icon name="search" size={16} />
      <input ref={box} type="text" value={q} aria-label={t("Search requirements")}
        placeholder={t("Search")} title={t("Search a rule, a file or a test")}
        onChange={(e) => setQ(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === "Escape") setQ("");
          if (e.key === "Enter" && first) first();
        }} />
      {q && <button type="button" aria-label={t("Clear")} onClick={() => setQ("")}>
        <Icon name="x" size={16} /></button>}
    </div>
  );
}

export function Sidebar({ at, go, left, counts, search, theme, flip, classic, shown }) {
  const { t, locale, setLocale } = useWords();
  const count = (v) => (LISTS[v] ? left(LISTS[v].g) : v === "all" ? REQUIREMENTS.length
    : counts[v] ?? null);
  return (
    <aside className={"nx-nav" + (shown ? " is-shown" : "")}>
      <div className="nx-brand"><Logomark size={28} />
        <span>Requirement Manager<small>{REPO}</small></span></div>
      {search}
      <nav aria-label={t("Menu")}>
        {SECTIONS.map(([title, rows]) => (
          <div className="nx-nav-s" key={title}>
            <h2>{t(title)}</h2>
            {rows.filter(([v]) => v !== "broken" || count(v) > 0).map(([v, icon, hue]) => (
              <button type="button" key={v} className={"nx-nav-i" + (LISTS[v] && v !== "inbox" ? " is-part" : "")}
                aria-current={at === v ? "page" : undefined} onClick={() => go(v)}>
                <span className={"nx-tile is-" + hue}><Icon name={icon} size={15} stroke={2} /></span>
                <span>{t(nameOf(v))}</span>
                {count(v) !== null && <b>{count(v)}</b>}
              </button>))}
          </div>))}
      </nav>
      <div className="nx-nav-f">
        <div className="nx-langs" role="group" aria-label={t("Language")}>
          {LOCALES.map((l) => <button type="button" key={l.code} title={l.name}
            aria-pressed={l.code === locale} onClick={() => setLocale(l.code)}>{l.label}</button>)}
        </div>
        <button type="button" className="nx-icon" aria-label={t("toggle theme")}
          title={t("toggle theme")} onClick={flip}>
          <Icon name={theme === "light" ? "moon" : "sun"} /></button>
        <button type="button" className="nx-quiet" onClick={classic}>{t("Classic view")}</button>
      </div>
    </aside>
  );
}

export function TabBar({ at, go, left, menu, setMenu }) {
  const { t } = useWords();
  const tab = (key, icon, name, on, act, badge) => (
    <button type="button" key={key} aria-current={on ? "page" : undefined} onClick={act}>
      <span><Icon name={icon} size={22} />{badge > 0 && <b>{badge}</b>}</span>{t(name)}</button>);
  const to = (v) => () => { setMenu(false); go(v); };
  return (
    <nav className="nx-tabs" aria-label={t("Menu")}>
      {tab("inbox", "inbox", "To do", !menu && !!LISTS[at], to("inbox"), left(null))}
      {tab("all", "grid", "Requirements", !menu && at === "all", to("all"))}
      {tab("search", "search", "Search", !menu && at === "search", to("search"))}
      {tab("menu", "menu", "Menu", menu || REUSED.includes(at), () => setMenu(!menu))}
    </nav>
  );
}
