// implements: REQ-EXPLORE-1233
import { useMemo, useState } from "react";
import { useI18n } from "../src/lib/i18n.jsx";
import { reviewOf, routeTo } from "../src/lib/impact.js";
import { ringsOf } from "./graph.js";

// Route long links in the gap between rings so they cannot cut through
// the centre or an unrelated node.
function connector({ x, y, angle, radius, parent }) {
  if (!parent.radius) return "M 50 50 L " + x + " " + y;
  const mid = (radius + parent.radius) / 2;
  const point = (a) => [50 + mid * Math.sin(a), 50 - mid * Math.cos(a)].join(" ");
  const sweep = Math.sin(angle - parent.angle) > 0 ? 1 : 0;
  return ["M", parent.x, parent.y, "L", point(parent.angle),
    "A", mid, mid, 0, 0, sweep, point(angle), "L", x, y].join(" ");
}

export function Ripple({ r, graph, select, showList }) {
  const { t } = useI18n();
  const review = useMemo(() => reviewOf(graph, r.id), [graph, r.id]);
  const { previous, levels, hints, missing } = review;
  const rings = ringsOf(review, r.id);
  const [active, setActive] = useState(levels[0][0]);
  const [run, setRun] = useState(0);
  const route = routeTo(previous, active);
  const nodes = rings.flatMap(({ nodes }) => nodes);
  const chosen = graph.byId.get(active);
  const label = (id) => {
    const { status } = graph.byId.get(id);
    return id + (status === "confirmed" ? "" : " · " + t(status === "deprecated" ? "Retired" : "Draft"));
  };
  return <section className="map-impact">
    <div className="map-orbit">
      <svg viewBox="0 0 100 100" aria-hidden="true">
        {rings.map(({ radius, nodes }, i) => <g key={i} className={"ring-" + i}>
          <circle cx="50" cy="50" r={radius} />
          {nodes.map((node) =>
            <path key={node.id} d={connector(node)} className={route.includes(node.id) ? "lit" : ""} />)}
        </g>)}
        <circle key={run} cx="50" cy="50" r="44" className="map-wave" />
      </svg>
      <button type="button" className="map-hub" title={r.id} onClick={() => select(r.id)}>
        {r.id}</button>
      {rings.map(({ nodes }, i) => nodes.map(({ id, x, y, number }) =>
        <button type="button" key={id} className={"map-dot ring-" + i}
          style={{ left: x + "%", top: y + "%" }} aria-label={label(id)} title={label(id)}
          aria-pressed={active === id} onClick={() => setActive(id)}>{number}</button>))}
    </div>
    <div className="map-legend">
      <strong>{t("Declared dependents")} · {previous.size}</strong>
      <div className="map-readout" aria-live="polite">
        <code>{label(active)}</code><div>{chosen.title}</div>
        <small>{t("Depends on")} · {route.join(" → ")}</small>
        <button type="button" onClick={() => select(active)}>{t("Focus on {id}", { id: active })} ↗</button>
      </div>
      <div className="map-index">
        {rings.map(({ nodes }, i) => <div key={i} className={"ring-" + i}>
          <strong>{i ? t("Distance {n}", { n: i + 1 }) : t("Direct")} · {levels[i].length}</strong>
          {nodes.map(({ id, number }) => <button key={id} type="button"
            aria-pressed={active === id} onClick={() => setActive(id)}>
            <b>{number}</b> {label(id)}</button>)}
        </div>)}
      </div>
      {nodes.length < previous.size && <small>{t("Showing {n} of {total}", { n: nodes.length, total: previous.size })}</small>}
      {missing.length > 0 && <small>{t("Unresolved references")} · {missing.join(", ")}</small>}
      <div><button type="button" onClick={showList}>
        {t("Show all {n}", { n: previous.size })} · {t("Review hints")} ({hints.length})</button>
        <button type="button" className="map-motion" onClick={() => setRun(run + 1)}>{t("Replay")}</button>
      </div>
    </div>
  </section>;
}
