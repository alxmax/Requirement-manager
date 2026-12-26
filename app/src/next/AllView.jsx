// implements: ARCH-REVIEWUI-082
// implements: REQ-REVIEWUI-1185
/* Every requirement, by area: a square for each, so the drafts and the retired
 * ones stand out before a single row is read. */
import { useMemo, useState } from "react";
import { REQUIREMENTS } from "../lib/data.js";
import { Icon } from "../lib/icons.jsx";
import { Title, useWords } from "./text.jsx";
import { areasOf } from "./model.js";
import { STATUS } from "./ReqPage.jsx";

const FILTERS = [["all", "All"], ["confirmed", "Confirmed (many)"],
  ["draft", "Draft (many)"], ["deprecated", "Retired (many)"]];
const known = (s) => (STATUS[s] ? s : "draft");

function Area({ a, on, toggle, keep, open, mine }) {
  const { t, count } = useWords();
  const flat = a.sets.flat(), rows = (a.head ? [a.head] : []).concat(flat);
  const shown = rows.filter(keep);
  const drafts = rows.filter((r) => r.status === "draft" && !mine(r)).length;
  const status = (r) => (mine(r) ? "confirmed" : known(r.status));
  if (!shown.length) return null;
  const nested = a.sets.some((s) => s.length > 1);
  return (
    <section className="nx-area">
      <button type="button" aria-expanded={on} onClick={toggle}>
        <span className="nx-area-h">
          <span className="nx-h3">{a.head ? <Title r={a.head} /> : a.title || t("The project as a whole")}</span>
          {drafts > 0 && <span className="nx-drafts">{count(drafts, "draft")}</span>}
          <span className="nx-count">{shown.length}</span>
          <Icon name="chevron-right" className={on ? "is-open" : ""} />
        </span>
        <span className="nx-dots" aria-hidden="true">
          {(nested ? (a.head ? [[a.head]] : []).concat(a.sets) : [rows]).map((s, i) => (
            <span key={i}>{s.map((r) => <i key={r.id}
              className={"is-" + status(r) + (keep(r) ? "" : " is-off")} />)}</span>))}
        </span>
      </button>
      {on && <div className="nx-area-b">
        {a.head && keep(a.head) && <Row r={a.head} name={t("What this area is for")}
          top status={status(a.head)} open={open} />}
        {a.sets.flatMap((s) => s.map((r, i) => keep(r) && <Row key={r.id} r={r}
          top={!nested || i === 0} status={status(r)} open={open} />))}
      </div>}
    </section>
  );
}

function Row({ r, name, top, status, open }) {
  const { t } = useWords();
  return (
    <button type="button" className={"nx-req" + (top ? "" : " is-under")}
      onClick={() => open(r.id)}>
      <span>{name || <Title r={r} />}</span>
      {status !== "confirmed" && <span className={"nx-req-s is-" + status}>
        {t(STATUS[status])}</span>}
    </button>
  );
}

export function AllView({ open, mine }) {
  const { t } = useWords();
  const areas = useMemo(areasOf, [REQUIREMENTS]);
  const [status, setStatus] = useState("all");
  const [on, setOn] = useState(null);
  const keep = (r) => status === "all" || known(r.status) === status;
  const n = (s) => REQUIREMENTS.filter((r) => s === "all" || known(r.status) === s).length;
  return (
    <main className="nx-page">
      <h1 className="nx-h1">{t("All requirements")}</h1>
      <div className="nx-seg" role="group" aria-label={t("Status")}>
        {FILTERS.map(([k, label]) => (
          <button type="button" key={k} aria-pressed={status === k}
            onClick={() => setStatus(k)}>{t(label).replace(" (many)", "")} {n(k)}</button>))}
      </div>
      <div className="nx-legend nx-dots">
        {Object.entries(STATUS).map(([k, label]) => (
          <span key={k}><i className={"is-" + k} />{t(label)}</span>))}
      </div>
      {areas.map((a) => <Area key={a.key} a={a} on={on === a.key} keep={keep} open={open}
        mine={mine} toggle={() => setOn(on === a.key ? null : a.key)} />)}
    </main>
  );
}
