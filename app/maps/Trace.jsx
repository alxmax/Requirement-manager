// implements: REQ-EXPLORE-1233
import { useState } from "react";
import { useI18n } from "../src/lib/i18n.jsx";
import { Locations } from "../src/next/Impact.jsx";
import { filesOf, focusOf } from "./graph.js";

const SIZE = 5;
function Pager({ page, count, go }) {
  const { t } = useI18n();
  const last = Math.ceil(count / SIZE);
  if (last < 2) return null;
  return <div className="map-pager">
    <button type="button" aria-label={t("Previous")} disabled={!page} onClick={() => go(page - 1)}>‹</button>
    <span>{page + 1} / {last}</span>
    <button type="button" aria-label={t("Next")} disabled={page + 1 === last} onClick={() => go(page + 1)}>›</button>
  </div>;
}

function Wires({ paths, from, active }) {
  return <svg className="map-wires" aria-hidden="true" viewBox="0 0 100 100" preserveAspectRatio="none">
    {paths.map(({ role }, i) => {
      const d = "M 0 " + from + " C 50 " + from + " 50 " + (10 + 20*i) + " 100 " + (10 + 20*i);
      return <g key={i} className={role || "rule"} opacity={active == null || i === active ? 1 : .24}>
        <path d={d} />
        {(active == null || i === active) && <path d={d} className="map-pulse" pathLength="100" />}
      </g>;
    })}
  </svg>;
}

export function Trace({ r, graph, select, list }) {
  const { t } = useI18n();
  const [index, setIndex] = useState(0);
  const [filePage, setFilePage] = useState(0);
  const [detail, setDetail] = useState(null);
  const children = graph.children.get(r.id);
  const ids = [...(children || [r.id])];
  const child = graph.byId.get(ids[index]);
  const start = index - index % SIZE;
  const subset = ids.slice(start, start + SIZE).map((id) => graph.byId.get(id));
  const files = filesOf(child);
  const shown = files.slice(filePage * SIZE, (filePage + 1) * SIZE);
  const choose = (i) => { setIndex(i); setFilePage(0); setDetail(null); };
  const focus = (id) => <button type="button" onClick={() => select(id)}>{t("Focus on {id}", { id })}</button>;
  if (list) return <section className="map-list">
    <h2>{t("Trace")} · {r.id}</h2>
    {ids.map((id) => {
      const item = graph.byId.get(id);
      const { code, tests } = focusOf(item);
      return <details key={id}>
        <summary>{id} · {item.title}</summary>
        {focus(id)}
        <h3>{t("Implementation")} · {code.length}</h3>
        <Locations items={[...new Set(code)]} />
        <h3>{t("Test links")} · {tests.length}</h3>
        <Locations items={[...new Set(tests)]} />
      </details>;
    })}
  </section>;
  return <section className={children ? "map-route" : "map-route map-leaf"}>
    {children && <>
      <div className="map-origin">{t("Requirement")}<code>{r.id}</code>{focus(r.id)}</div>
      <Wires paths={subset} from={50} active={index - start} />
    </>}
    <div className="map-lane">
      <strong>{children ? t("Children") : t("Requirement")} · {ids.length}</strong>
      {subset.map((node, i) =>
        <button type="button" className="map-stop rule" key={node.id} title={node.title}
          aria-pressed={node === child} onClick={() => choose(start + i)}>
          <code>{node.id}</code><span>{node.title}</span>
        </button>)}
      <Pager count={ids.length} page={start / SIZE} go={(page) => choose(page * SIZE)} />
    </div>
    <Wires paths={shown} from={10 + 20 * (index - start)} />
    <div className="map-lane">
      <strong>{t("Files")} · {files.length}</strong>
      {!files.length && <span>{t("No member locations")}</span>}
      {shown.map(({ role, file, items }, i) =>
        <button type="button" key={role + file} className={"map-stop " + role} title={file}
          aria-pressed={i === detail} onClick={() => setDetail(i === detail ? null : i)}>
          <code>{t(role === "code" ? "Code" : "Tests")} · {items.length}</code>
          <span>{file.split(/[/\\]/).pop()}</span>
        </button>)}
      <Pager count={files.length} page={filePage} go={(page) => { setFilePage(page); setDetail(null); }} />
    </div>
    <div className="map-inspect" aria-live="polite">
      <div><code>{child.id}</code> · {child.title}
        {shown[detail] && <Locations items={shown[detail].items} />}</div>
      {focus(child.id)}
    </div>
  </section>;
}
