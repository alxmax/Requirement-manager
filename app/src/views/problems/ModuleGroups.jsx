// implements: ARCH-VIEWER-007
// implements: REQ-VIEWER-1167
import { Fragment, useMemo, useState } from "react";
import { REQUIREMENTS } from "../../lib/data.js";
import { useI18n } from "../../lib/i18n.jsx";
import { groupByModule, moduleFinder } from "../../lib/modules.js";
import { groupOpen, nextOpenAll, toggleAllLabel } from "./BugsPanel.jsx";

/** One module: its name, its count per mark in `order`, its rows. */
function ModuleGroup({ g, order, open }) {
  const { t } = useI18n();
  const marks = order.filter((k) => g.marks[k]);
  return (
    <details className="bug-group" open={open}>
      <summary>
        <b>{g.label || t("No module")}</b>
        {g.key && g.key !== g.label && <span className="prob-id">{g.key}</span>}
        <span className="bug-mix">
          {marks.map((k) => <span key={k}>{t(k)} {g.marks[k]}</span>)}
        </span>
      </summary>
      {g.rows.map((r) => <Fragment key={r.key}>{r.node}</Fragment>)}
    </details>
  );
}

/** Rows `{ key, id, marks, urgent, node }` under their modules, in the Bugs
 * tab's form; the plain list when the map names no modules. `print` opens
 * every group and leaves the button out. */
export function ModuleGroups({ rows, order, print = false,
  initialOpenAll = null }) {
  const { t } = useI18n();
  const find = useMemo(() => moduleFinder(REQUIREMENTS), [REQUIREMENTS]);
  // null leaves each group to its default; a press remounts them (gen)
  const [openAll, setOpenAll] = useState(initialOpenAll);
  const [gen, setGen] = useState(0);
  if (!find) return rows.map((r) => <Fragment key={r.key}>{r.node}</Fragment>);
  const groups = groupByModule(rows, find);
  const toggle = () => { setOpenAll(nextOpenAll(openAll)); setGen(gen + 1); };
  return (
    <>
      {!print && groups.length > 1 && (
        <div className="bug-bar">
          <button type="button" className="btn btn-ghost bug-export"
            onClick={toggle}>{t(toggleAllLabel(openAll))}</button>
        </div>
      )}
      {groups.map((g) => (
        <ModuleGroup key={`${g.key}:${gen}`} g={g} order={order}
          open={print || groupOpen(openAll, groups.length === 1 || g.urgent)} />
      ))}
    </>
  );
}
