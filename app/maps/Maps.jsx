// implements: REQ-MAPSPREVIEW-1226
import { useMemo, useState } from "react";
import { Focus } from "./Focus.jsx";
import { buildGraph, focusOf, impactOf } from "./graph.js";

// Both lists are usable before the graphical layouts are connected.
function Trace({ graph, r, select }) {
  const below = graph.children.get(r.id);
  return <section className="map-list">
    <h2>{below ? "Requirements below " + r.id : "Direct links for " + r.id}</h2>
    {[...(below || [r.id])].map((id) => {
      const child = graph.byId.get(id);
      const { code, tests } = focusOf(child);
      return <details key={id}>
        <summary>{id} · {child.title} ({code.length} code, {tests.length} test links)</summary>
        <button type="button" onClick={() => select(id)}>Focus on {id}</button>
        <h3>Implementation</h3>
        <pre>{code.join("\n") || "No links"}</pre>
        <h3>Tests</h3>
        <pre>{tests.join("\n") || "No links"}</pre>
      </details>;
    })}
  </section>;
}

function Impact({ graph, r, select }) {
  const { levels, previous } = useMemo(() => impactOf(graph, r.id), [graph, r.id]);
  return <section className="map-list">
    <h2>Potential impact · {previous.size}</h2>
    <p>{previous.size ? "Review these dependents before changing " + r.id + "."
      : "No other requirement in this export depends on " + r.id + "."}</p>
    {levels.map((ids, i) => <div key={i}>
      <h3>{i === 0 ? "Direct" : "Distance " + (i + 1)} · {ids.length}</h3>
      {ids.map((id) => <button type="button" key={id} onClick={() => select(id)}>
        {id} · {graph.byId.get(id).title}
        {i > 0 && <small> via {previous.get(id)}</small>}
      </button>)}
    </div>)}
  </section>;
}

export function Maps({ rows, initialId, repo }) {
  const graph = useMemo(() => buildGraph(rows), [rows]);
  const [id, setId] = useState(initialId);
  const [mode, setMode] = useState("Focus");
  const [part, setPart] = useState(null);
  const [paused, setPaused] = useState(false);
  const r = graph.byId.get(id) || rows[0];
  const select = (next) => {
    setId(next);
    setMode("Focus");
    setPart(null);
  };
  if (!r) return <p>No requirements available.</p>;
  return <main className="maps-preview" data-theme="dark">
    <header>
      <strong>Requirement Manager <span>/ Maps</span></strong>
      <nav aria-label="Map views">
        {["Focus", "Trace", "Impact"].map((name) =>
          <button key={name} type="button" aria-pressed={name === mode}
            onClick={() => { setPart(null); setMode(name); }}>{name}</button>)}
      </nav>
      <span>{repo}</span>
    </header>
    <div className="map-heading">
      <div>
        <select aria-label="Requirement" value={r.id} onChange={(e) => select(e.target.value)}>
          {rows.map((n) => <option key={n.id} value={n.id}>{n.id}</option>)}
        </select>
        <h1>{r.title}</h1>
      </div>
      {mode === "Focus" && <button className="map-motion" type="button"
        onClick={() => setPaused(!paused)}>{paused ? "Play" : "Pause"}</button>}
    </div>
    {mode === "Focus" && <Focus r={r} part={part} setPart={setPart} paused={paused} />}
    {mode === "Trace" && <Trace r={r} select={select} graph={graph} />}
    {mode === "Impact" && <Impact r={r} select={select} graph={graph} />}
    <footer>
      <span>{mode === "Focus" ? "Select a node for details" : "Local preview"}</span>
      <a href={"./#/req/" + encodeURIComponent(r.id)}>Open requirement</a>
    </footer>
  </main>;
}
