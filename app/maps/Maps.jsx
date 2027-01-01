// implements: REQ-MAPSPREVIEW-1226
// implements: REQ-EXPLORE-1233
import { useState } from "react";
import { Focus } from "./Focus.jsx";
import { Trace } from "./Trace.jsx";
import { Ripple } from "./Ripple.jsx";
import { graphFor, Impact } from "../src/next/Impact.jsx";
import { useI18n } from "../src/lib/i18n.jsx";
import "./preview.css";

export function Maps({ rows, initialId, repo, dismiss }) {
  const { t } = useI18n();
  const graph = graphFor(rows);
  const [id, setId] = useState(initialId ?? rows[0]?.id);
  const [mode, setMode] = useState("Focus");
  const [part, setPart] = useState(null);
  const [paused, setPaused] = useState(false);
  const [list, setList] = useState(false);
  const r = graph.byId.get(id);
  const switchMode = (name) => {
    setPart(null);
    setList(false);
    setMode(name);
  };
  const select = (next) => { setId(next); switchMode("Focus"); };
  if (!rows.length) return <p>{t("No requirements available.")}</p>;
  if (!r) return <main className="maps-preview">
    <h1>{t("Unknown requirement")} · {id}</h1>
    <a href="./maps.html">{t("Choose a requirement")}</a>
  </main>;
  const impact = mode === "Impact";
  const emptyImpact = impact && !graph.dependents.has(id);
  const fromHere = dismiss && id === initialId;
  return <main className={"maps-preview" + (paused ? " paused" : "")} data-theme="dark">
    <header>
      <strong>{t("Explore Map")} <span>{t("Experimental")}</span></strong>
      <nav aria-label={t("Map views")}>
        {["Focus", "Trace", "Impact"].map((name) =>
          <button key={name} type="button" aria-pressed={name === mode}
            onClick={() => switchMode(name)}>{name}</button>)}
      </nav>
      {dismiss ? <button className="map-exit" type="button" onClick={dismiss}
        aria-label={t("Close map")}>×</button> : <span>{repo}</span>}
    </header>
    <div className="map-heading">
      <div>
        <select aria-label={t("Requirement")} value={id} onChange={(e) => select(e.target.value)}>
          {rows.map((n) => <option key={n.id} value={n.id}>{n.id}</option>)}
        </select>
        <h1>{r.title}</h1>
      </div>
      <div className="map-tools">
        {mode !== "Focus" && !emptyImpact && <button type="button" onClick={() => setList(!list)}>
          {list ? t("Diagram") : t("List")}</button>}
        {!list && !emptyImpact && <button className="map-motion" type="button"
          onClick={() => setPaused(!paused)}>{paused ? t("Play") : t("Pause")}</button>}
      </div>
    </div>
    {mode === "Focus" && <Focus r={r} part={part} setPart={setPart} />}
    {mode === "Trace" && <Trace key={id} r={r} select={select} graph={graph} list={list} />}
    {impact && (list || emptyImpact
      ? <Impact key={id} id={id} graph={graph} preview={!dismiss} />
      : <Ripple key={id} r={r} graph={graph} select={select} showList={() => setList(true)} />)}
    <footer>
      {dismiss && id !== initialId
        ? <button type="button" onClick={() => select(initialId)}>← {initialId}</button>
        : <span>{impact ? t("Declared dependents") : t("Select a node for details")}</span>}
      {fromHere ? <button type="button" onClick={dismiss}>{t("Back to requirement")}</button>
        : <a href={(dismiss ? "" : "./") + "#/req/" + encodeURIComponent(id)}>{t("Open requirement")} ↗</a>}
    </footer>
  </main>;
}
