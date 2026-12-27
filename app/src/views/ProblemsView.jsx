// implements: ARCH-VIEWER-007
// implements: REQ-VIEWER-977
// implements: REQ-VIEWER-1084
// implements: REQ-BUGS-1121
// implements: REQ-CHECK-1133
// implements: REQ-VIEWER-1151
// implements: REQ-VIEWER-1167
import { useState } from "react";
import { createPortal } from "react-dom";
import {
  REQUIREMENTS, coverageOf, DESIGN, HEALTH, BUGS,
} from "../lib/data.js";
import { Icon } from "../lib/icons.jsx";
import { useI18n } from "../lib/i18n.jsx";
import { danglingTags } from "../lib/gateLines.js";
import { BugsPanel } from "./problems/BugsPanel.jsx";
import {
  ProblemTabBar, DesignProblemsPanel, HealthPanel, ProblemRow,
  ProblemsEmpty, onlyUnconfirmed, gateRowsForHealth,
} from "./problems/ProblemsPanels.jsx";
import { ModuleGroups } from "./problems/ModuleGroups.jsx";
import { PrintSheet, usePrinting } from "../lib/exportDoc.jsx";

/** The Export PDF line above the Health and Design panels. */
function PanelExport({ setPrinting, t }) {
  return (
    <div className="bug-bar">
      <button type="button" className="btn btn-ghost bug-export"
        onClick={() => setPrinting(true)}>
        <Icon name="file-text" size={14} /> {t("Export PDF")}
      </button>
    </div>
  );
}

const SEV = {
  unimplemented: {
    sev: "ERROR",
    msg: "No implementing member — orphan. The gate blocks the build.",
    fix: "Add an `implements:` tag, or author the requirement.",
  },
  untested: {
    sev: "WARN", msg: "Confirmed, but no `tested-by:` member is linked.",
    fix: "Add a test tag, or set `test_exempt:` to silence.",
  },
  "unverified-intent": {
    sev: "WARN", msg: "Has open `## Verify intent` question(s).",
    fix: "Answer each one (`sync` lists them in _findings.md), then fold "
      + "the answer into the Description or delete the bullet.",
  },
  unreviewed: {
    sev: "REVIEW",
    msg: "Drafted from code by extract — intent not yet validated.",
    fix: "Review it, then set `status: confirmed` in its frontmatter.",
  },
};

export function computeProblems() {
  const out = [];
  REQUIREMENTS.forEach((r) => (r.risks || []).forEach((rk) => {
    const m = SEV[rk.signal]; if (!m) return;
    out.push({
      id: r.id, title: r.title, signal: rk.signal, sev: m.sev, msg: m.msg,
      fix: m.fix,
      loc: (r.members[0] && r.members[0].loc) || (r.impl && r.impl[0]) || "",
    });
  }));
  REQUIREMENTS.forEach((r) => {
    const cov = coverageOf(r);
    const flagged = (r.risks || []).length > 0;
    if (cov === "partial") {
      out.push({ id: r.id, title: r.title, signal: "partial", sev: "WARN",
        msg: (`Partial coverage — ${r.covered}/${r.clauses} criteria `
          + `verified. ${r.gap || ""}`).trim(),
        fix: "Tag a test `# verifies: <id>#CASE-N` for the uncovered "
          + "criterion, or write one.",
        loc: (r.members.find((m) => m.role === "tested-by") || {}).loc
          || "" });
    } else if (cov === "untested" && r.status !== "draft" && !flagged) {
      out.push({ id: r.id, title: r.title, signal: "untested", sev: "WARN",
        msg: "Untested — no live acceptance test, or a `tested-by` range "
          + "that no longer resolves (stale ref).",
        fix: "Add a test, repair the stale `tested-by` ref, or set "
          + "`test_exempt:`.",
        loc: (r.members.find((m) => m.role === "tested-by") || {}).loc
          || "" });
    }
  });
  // A tag that names no requirement has no node to hang a risk on, so it comes
  // from the gate's own lines, which the map carries even when `sync` failed.
  danglingTags(HEALTH).forEach(({ id }) => {
    out.push({ id, title: "", signal: "dangling", sev: "ERROR",
      noSpec: true, msg: "Code is tagged with this id, but no requirement "
        + "has it.",
      fix: "Add the requirement, correct the tag, or remove it.", loc: "" });
  });
  const design = (DESIGN && Array.isArray(DESIGN.findings))
    ? DESIGN.findings : [];
  const advice = (DESIGN && DESIGN.advice) || {};
  design.forEach((f) => {
    out.push({
      id: f.file,
      title: (f.name && f.name !== f.file) ? `${f.kind} · ${f.name}` : f.kind,
      signal: "design", sev: "DESIGN", noSpec: true, msg: f.detail,
      fix: advice[f.kind]
        || "Advisory: a shape worth a look, never a defect; `ask "
          + "--design` names it.",
      loc: `${f.file}:${f.line}` });
  });
  const order = { ERROR: 0, WARN: 1, REVIEW: 2, DESIGN: 3 };
  return out.sort(
    (a, b) => order[a.sev] - order[b.sev] || a.id.localeCompare(b.id));
}

/** The Design or the Health tab on paper, narrowed to the `chip` chosen on
 * screen, which the header names.  implements: REQ-VIEWER-1151 */
export function PanelSheet({ filter, chip, byPillar, advice, health, gateRows }) {
  const { t } = useI18n();
  const design = filter === "DESIGN";
  const found = Object.entries(byPillar)
    .reduce((n, [k, rows]) => n + (!chip || k === chip ? rows.length : 0), 0);
  return (
    <PrintSheet title={t(design ? "Design" : "Health")}
      meta={design ? [chip, t("{n} findings", { n: found })] : [chip && t(chip)]}>
      <div className="problems">
        {design
          ? <DesignProblemsPanel byPillar={byPillar} advice={advice}
              initialPillar={chip} />
          : <HealthPanel health={health} openSpec={() => {}} gateRows={gateRows}
              initialAxis={chip} />}
      </div>
    </PrintSheet>
  );
}

/* Tabs that render a panel of their own instead of the problem list. */
const PANELS = new Set(["DESIGN", "HEALTH", "BUGS"]);

export function ProblemsView({
  openSpec, problems, initialFilter = "ALL", initialAddedBugs = [],
}) {
  const { t } = useI18n();
  const [filter, setFilter] = useState(initialFilter);
  const [addedBugs, setAddedBugs] = useState(initialAddedBugs);
  // the chip chosen on Health or Design, which the printed copy keeps
  const [chip, setChip] = useState(null);
  const [printing, setPrinting] = usePrinting();
  const all = (problems || computeProblems()).filter((p) => p.sev !== "DESIGN");
  const counts = all.reduce((a, p) => {
    a[p.sev] = (a[p.sev] || 0) + 1;
    return a;
  }, { all: all.length });
  const design = (DESIGN && Array.isArray(DESIGN.findings))
    ? DESIGN.findings : [];
  const advice = (DESIGN && DESIGN.advice) || {};
  const byPillar = design.reduce((a, f) => {
    (a[f.pillar] = a[f.pillar] || []).push(f);
    return a;
  }, {});
  const health = (HEALTH && Array.isArray(HEALTH.unhealthy))
    ? HEALTH : null;
  const healthRows = health
    ? health.unhealthy.filter((u) => !onlyUnconfirmed(u)) : [];
  const gateRows = gateRowsForHealth(healthRows, all);
  const shown = filter === "ALL" ? all : all.filter((p) => p.sev === filter);
  // the gate's own count when the map carries it: a row's severity knows
  // neither `gate_exempt:` nor the rules that have no row here
  const errors = HEALTH && typeof HEALTH.gate_errors === "number"
    ? HEALTH.gate_errors : counts.ERROR || 0;
  const gateMsg = errors > 0
    ? <>
        <Icon name="triangle-alert" size={14}
              style={{ color: "var(--status-error)" }} />
        {" "}{t("gate blocks the build — {n} error", { n: errors })}
      </>
    : <>
        <Icon name="shield-check" size={14}
              style={{ color: "var(--status-confirmed)" }} />
        {" "}{t("gate passes")}
      </>;

  return (
    <div className="main">
      <ProblemTabBar filter={filter} gateMsg={gateMsg}
                     setFilter={(k) => { setFilter(k); setChip(null); }}
                     counts={{ ...counts, design: design.length,
                       bugs: BUGS.length + addedBugs.length,
                       health: health
                         ? healthRows.length + (health.exempt_ids || []).length
                           + gateRows.length
                         : null }} />
      <div className="problems">
        {(filter === "DESIGN" || (filter === "HEALTH" && health))
          && <PanelExport setPrinting={setPrinting} t={t} />}
        {filter === "DESIGN"
          && <DesignProblemsPanel byPillar={byPillar} advice={advice}
                                  onPick={setChip} />}
        {filter === "HEALTH" && health
          && <HealthPanel health={health} openSpec={openSpec}
                          gateRows={gateRows} onPick={setChip} />}
        {filter === "BUGS"
          && <BugsPanel added={addedBugs} setAdded={setAddedBugs} />}
        {!PANELS.has(filter) && (
          <ModuleGroups order={["ERROR", "WARN", "REVIEW"]}
            rows={shown.map((p, i) => ({
              key: i, id: p.id, marks: { [p.sev]: 1 }, urgent: p.sev === "ERROR",
              node: <ProblemRow p={p} openSpec={openSpec} t={t} /> }))} />
        )}
        {!PANELS.has(filter) && shown.length === 0
          && <ProblemsEmpty filter={filter} t={t}
               elsewhere={{ d: design.length,
                 b: BUGS.length + addedBugs.length }} />}
      </div>
      {printing && createPortal(
        <PanelSheet {...{ filter, chip, byPillar, advice, health, gateRows }} />,
        document.body)}
    </div>
  );
}
