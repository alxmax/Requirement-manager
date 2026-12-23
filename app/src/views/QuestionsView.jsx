// implements: ARCH-VIEWER-007
// implements: REQ-VIEWER-1101
// implements: REQ-VIEWER-1114
// implements: REQ-VIEWER-1145
// implements: REQ-VIEWER-1151
// implements: REQ-VIEWER-1152
// implements: REQ-VIEWER-1167
import { useState } from "react";
import { REQUIREMENTS } from "../lib/data.js";
import { Icon } from "../lib/icons.jsx";
import { useI18n } from "../lib/i18n.jsx";
import {
  Pill, statusKind, mdInline, mdQuestion, reqLinkProps, pressable,
} from "../lib/ui.jsx";
import {
  openQuestions, isObserved, isAuditFinding, clarifyQuestions,
} from "../lib/tree.js";
import { ChipRow, ProblemRow } from "./problems/ProblemsPanels.jsx";
import { ModuleGroups } from "./problems/ModuleGroups.jsx";
import {
  PrintDoc, usePrinting, downloadXlsx, exportName,
} from "../lib/exportDoc.jsx";
import { questionRows } from "../lib/exportRows.js";

const ANSWER_FIX = "Answer it: fold the answer into the Description and "
  + "delete the bullet, or keep it under the question as "
  + "`*Answer (YYYY-MM-DD):* …`.";

/** Verify-intent rows, one per requirement, holding only the bullets of one
 * origin: observed in code, or asked by a person. */
export function verifyRows(origin) {
  const out = [];
  REQUIREMENTS.forEach((r) => {
    if (r.status === "deprecated") return;   // retired: nothing to answer
    const qs = openQuestions(r)       // an audit's findings are not questions
      .filter((q) => !isAuditFinding(q))
      .filter((q) => isObserved(q) === (origin === "code"));
    if (!qs.length) return;
    out.push({ id: r.id, title: r.title, sev: "QUESTION", status: r.status,
      questions: qs, fix: ANSWER_FIX });
  });
  return out;
}

/* What a `clarify` question rests on, strongest first: a section that is
 * absent, two numbers that disagree, a word on a list (ADR-0070). Each basis
 * is one priority: High, Medium, Low. */
const BASIS_ORDER = { structure: 0, count: 1, wording: 2 };
export const PRIO_OF_BASIS = { structure: "high", count: "medium",
  wording: "low" };
export const basisOf = (q) => (BASIS_ORDER[q.basis] !== undefined ? q.basis
  : q.severity === "blocking" ? "structure" : "wording");
/** High, Medium or Low for a `clarify` question. A person's Verify-intent
 * question is High and an Observed one Medium (their tabs carry them). */
export const priorityOf = (q) => PRIO_OF_BASIS[basisOf(q)];

/** Every open question, by origin. `clarify` rows carry the records the
 * map holds, strongest basis first inside each requirement. */
export function computeQuestions() {
  const clarify = [];
  REQUIREMENTS.forEach((r) => {
    const qs = r.status === "deprecated" ? [] : clarifyQuestions(r);
    if (!qs.length) return;
    clarify.push({ id: r.id, title: r.title, status: r.status,
      questions: [...qs].sort((a, b) => BASIS_ORDER[basisOf(a)]
        - BASIS_ORDER[basisOf(b)]) });
  });
  return { code: verifyRows("code"), person: verifyRows("person"), clarify };
}

/** The rail's count: every Verify-intent question (High or Medium), and
 * every `clarify` question that is not Low. */
export function questionCount(qs = computeQuestions()) {
  const n = (rows) => rows.reduce((a, r) => a + r.questions.length, 0);
  return n(qs.code) + n(qs.person) + qs.clarify.reduce((a, r) => a
    + r.questions.filter((q) => basisOf(q) !== "wording").length, 0);
}

/** The tabs, in order, each with what it keeps and its count: All, then
 * one per priority. A person's question is High, an Observed one Medium; Low
 * holds every word-list question and filters by rule. */
export function questionTabs(qs = computeQuestions()) {
  const all = qs.clarify.flatMap((r) => r.questions);
  const n = (keep) => all.filter(keep).length;
  const tabs = [
    { key: "all", label: "All", verify: ["person", "code"], keep: () => true },
    { key: "high", label: "High", verify: ["person"],
      keep: (q) => priorityOf(q) === "high" },
    { key: "medium", label: "Medium", verify: ["code"],
      keep: (q) => priorityOf(q) === "medium" },
    { key: "low", label: "Low", rules: true,
      keep: (q) => priorityOf(q) === "low" },
  ];
  tabs.forEach((tab) => {
    if (tab.n === undefined) {
      tab.n = n(tab.keep) + (tab.verify || []).reduce(
        (a, o) => a + qs[o].reduce((b, r) => b + r.questions.length, 0), 0);
    }
  });
  return tabs;
}

/** How many questions the tab prints under `keep`, a rule filter included.
 * implements: REQ-VIEWER-1151 */
export function countKept(qs, tab, keep) {
  const verify = (tab.verify || []).flatMap((o) => qs[o])
    .reduce((n, r) => n + r.questions.length, 0);
  return verify
    + qs.clarify.reduce((n, r) => n + r.questions.filter(keep).length, 0);
}

const MUTED = { color: "var(--fg-muted)", font: "var(--text-small)" };
const BADGE = { marginRight: 6, padding: "1px 6px" };
const COUNT = {
  marginLeft: 6, opacity: .7, fontFamily: "var(--font-mono)", fontSize: 11,
};

function ClarifyList({ qs }) {
  const { t } = useI18n();
  return (
    <ul className="finding-qs">
      {qs.map((q, j) => (
        <li key={j}>
          <span className={"prob-sev basis-" + basisOf(q)}
            style={BADGE}>{t(priorityOf(q))}</span>
          <code>{q.rule}</code> · {q.where}
          {q.quote && <div style={MUTED}>“{q.quote}”</div>}
          <div>{q.question}</div>
          <div className="prob-fix">
            <Icon name="arrow-right" size={13} /> {q.suggest}
          </div>
        </li>
      ))}
    </ul>
  );
}

export function ClarifyRow({ row, keep, pick, picked }) {
  const qs = row.questions.filter(keep);
  if (!qs.length) return null;
  return (
    <div className={"prob-row question-row" + (picked ? " picked" : "")}
      {...pressable(() => pick(row.id))}>
      <span className="prob-sev sev-QUESTION">clarify</span>
      <div className="prob-body">
        <div className="prob-head">
          <span className="prob-id">{row.id}</span>
          <span className="prob-title">{row.title}</span>
          <Pill kind={statusKind(row.status)}>{row.status}</Pill>
        </div>
        <ClarifyList qs={qs} />
      </div>
    </div>
  );
}

/** The chosen requirement's questions on this tab, beside the text they are
 * about: its Description clauses and its Cases. Opening the requirement is
 * a button, never the click that chose it. */
export function QuestionPanel({ id, questions, openSpec, close, t }) {
  const { tab, keep, qs } = questions;
  const r = REQUIREMENTS.find((x) => x.id === id);
  if (!r) return null;
  const asked = (tab.verify || []).flatMap((o) =>
    (qs[o].find((row) => row.id === id) || { questions: [] }).questions);
  const row = qs.clarify.find((x) => x.id === id);
  const clarify = row ? row.questions.filter(keep) : [];
  const md = (fmt) => (c, i) => (
    <li key={i} dangerouslySetInnerHTML={{ __html: fmt(c) }} />);
  return (
    <aside className="q-panel">
      <div className="prob-head">
        <span className="prob-id">{r.id}</span>
        <Pill kind={statusKind(r.status)}>{r.status}</Pill>
      </div>
      <h3>{r.title}</h3>
      {/* first, so a long requirement never pushes them out of sight */}
      <div className="q-panel-actions">
        <button className="btn btn-secondary" onClick={() => openSpec(r.id)}>
          {t("Open requirement")} <Icon name="arrow-right" size={13} />
        </button>
        <button className="btn btn-ghost" onClick={close}>{t("Close")}</button>
      </div>
      {asked.length > 0 && (
        <ul className="finding-qs q-asked" {...reqLinkProps(openSpec)}>
          {asked.map(md(mdQuestion))}
        </ul>
      )}
      {clarify.length > 0 && <ClarifyList qs={clarify} />}
      <div className="eyebrow">{t("Description")}</div>
      <ul {...reqLinkProps(openSpec)}>{(r.contract || []).map(md(mdInline))}</ul>
      <div className="eyebrow">{t("Cases")}</div>
      {r.gwt
        ? <div className="gwt">
            {r.gwt.split("\n").map((ln, i) => <div key={i}>{ln}</div>)}
          </div>
        : <ul {...reqLinkProps(openSpec)}>{(r.acc || []).map(md(mdInline))}</ul>}
    </aside>
  );
}

/** The rows of one tab by module: the person's and the code's questions it
 * shows, then each requirement's `clarify` questions it keeps. */
function QuestionList({ qs, tab, keep, openSpec, pick, setPick, print }) {
  const { t } = useI18n();
  const asked = (tab.verify || []).flatMap((o) => qs[o].map((p) => ({
    key: o + p.id, id: p.id,
    marks: { [o === "person" ? "high" : "medium"]: p.questions.length },
    node: <ProblemRow p={p} openSpec={openSpec} t={t}
      onPick={setPick} picked={pick === p.id} /> })));
  const clarify = qs.clarify.filter((r) => r.questions.some(keep)).map((r) => {
    const marks = {};
    r.questions.filter(keep).forEach((q) => {
      marks[priorityOf(q)] = (marks[priorityOf(q)] || 0) + 1;
    });
    return { key: r.id, id: r.id, marks,
      node: <ClarifyRow row={r} keep={keep} pick={setPick}
        picked={pick === r.id} /> };
  });
  return <ModuleGroups rows={[...asked, ...clarify]} print={print}
    order={["high", "medium", "low"]} />;
}

const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);

/** The tab's questions as a spreadsheet: priority, requirement, question,
 * answer options. */
export function questionSheet(qs, tab, keep, t) {
  return {
    name: t("Questions"),
    header: [t("Priority"), t("Requirement"), t("Question"), t("Answer options")],
    rows: questionRows(qs, { keep, verify: tab.verify || [], priorityOf })
      .map(([p, ...rest]) => [cap(t(p)), ...rest]),
    widths: [10, 22, 70, 60],
  };
}

/** The tab bar's right end: how many High questions are open, and the two
 * exports of the tab. */
function QuestionsLegend({ high, empty, t, pdf, xlsx }) {
  return (
    <div className="tab-legend">
      {high > 0
        ? <>
            <Icon name="triangle-alert" size={14}
              style={{ color: "var(--status-error)" }} />
            {" "}{t("{n} high priority open", { n: high })}
          </>
        : <>
            <Icon name="shield-check" size={14}
              style={{ color: "var(--status-confirmed)" }} />
            {" "}{t("no high priority question")}
          </>}
      <button type="button" className="btn btn-ghost" disabled={empty}
        onClick={pdf}>
        <Icon name="file-text" size={14} /> {t("Export PDF")}
      </button>
      <button type="button" className="btn btn-ghost" disabled={empty}
        onClick={xlsx}>
        {t("Export XLSX")}
      </button>
    </div>
  );
}

const OPTIONAL_NOTE = "A word on a list matched. Often not a real gap; read "
  + "it when you have time.";

export function QuestionsView({ openSpec, initialTab = "all",
  initialPick = null }) {
  const { t } = useI18n();
  const qs = computeQuestions();
  const tabs = questionTabs(qs);
  const [key, setKey] = useState(
    tabs.some((tab) => tab.key === initialTab) ? initialTab : "all");
  const [rule, setRule] = useState(null);
  const [pick, setPick] = useState(initialPick);
  const [printing, setPrinting] = usePrinting();
  const tab = tabs.find((x) => x.key === key);
  const high = (tabs.find((x) => x.key === "high") || {}).n || 0;
  const keep = (q) => tab.keep(q) && (!rule || q.rule === rule);
  const rules = {};
  if (tab.rules) {
    qs.clarify.forEach((r) => r.questions.filter(tab.keep).forEach((q) => {
      rules[q.rule] = (rules[q.rule] || 0) + 1;
    }));
  }
  return (
    <div className="main">
      <div className="tabbar">
        {tabs.map((x) => (
          <button key={x.key} className={"tab" + (key === x.key ? " on" : "")}
            onClick={() => { setKey(x.key); setRule(null); }}>
            {t(x.label)}<span style={COUNT}>{x.n}</span>
          </button>
        ))}
        <QuestionsLegend high={high} empty={tab.n === 0} t={t}
          pdf={() => setPrinting(true)}
          xlsx={() => downloadXlsx(exportName("questions", "xlsx"),
            questionSheet(qs, tab, keep, t))} />
      </div>
      <div className={pick ? "q-split" : undefined}>
      <div className="problems">
        {tab.rules && tab.n > 0 && (
          <>
            <div className="prob-chip" style={{ cursor: "default" }}>
              {t(OPTIONAL_NOTE)}
            </div>
            <ChipRow counts={rules} total={tab.n} value={rule}
              setValue={setRule} label={(k) => k} />
          </>
        )}
        <QuestionList qs={qs} tab={tab} keep={keep} openSpec={openSpec}
          pick={pick} setPick={setPick} />
        {tab.n === 0 && (
          <div className="prob-empty">
            <Icon name="shield-check" size={26}
              style={{ color: "var(--cov-tested)" }} />
            <div><b>{t("No open questions here.")}</b></div>
          </div>
        )}
      </div>
      {pick && (
        <QuestionPanel id={pick} questions={{ tab, keep, qs }}
          openSpec={openSpec} close={() => setPick(null)} t={t} />
      )}
      </div>
      {printing && (
        <PrintDoc title={t("Open questions")}
          meta={[t(tab.label), rule, t("{n} questions", { n: countKept(qs, tab, keep) })]}>
          <div className="problems">
            <QuestionList qs={qs} tab={tab} keep={keep} openSpec={() => {}}
              pick={() => {}} setPick={() => {}} print />
          </div>
        </PrintDoc>
      )}
    </div>
  );
}
