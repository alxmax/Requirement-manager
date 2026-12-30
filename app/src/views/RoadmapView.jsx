// implements: ARCH-VIEWER-007
/* RoadmapView — the dated Plan. Zoom is remembered per reader:
   it shrinks the chart and its scroll extent together. */
import { useEffect } from "react";
import {
  TARGETS, ROADMAP, HISTORY, BRANCH, TODOS,
} from "../lib/data.js";
import { useI18n, dateLocale } from "../lib/i18n.jsx";
import { useDragPan } from "../lib/useDragPan.js";
import {
  ZoomControl, useCanvasZoom, clampZoom, ZOOM_DEFAULT, ZOOM_MIN,
  ZOOM_MAX,
} from "../lib/canvasZoom.jsx";
import { PlanGantt } from "./roadmap/PlanGantt.jsx";
import { isoLocal } from "../lib/timeline.js";

const ZOOM_KEY = "reqmap.roadmap.zoom";

/* Guarded the way i18n.jsx guards its own: SSR (the smoke test) has no window,
 * and a file:// viewer in a hardened browser throws on the accessor itself. */
function readStored(key, parse, fallback) {
  try {
    if (typeof window === "undefined" || !window.localStorage) return fallback;
    const v = parse(window.localStorage.getItem(key));
    return v == null ? fallback : v;
  } catch { return fallback; }
}

const parseZoom = (v) => {
  const n = Number(v);
  return Number.isFinite(n) && n >= ZOOM_MIN && n <= ZOOM_MAX
    ? Math.round(n) : null;
};

function formatDue(iso, locale) {
  try {
    const d = new Date(`${iso}T12:00:00`);
    return d.toLocaleDateString(dateLocale(locale),
                                { day: "numeric", month: "short",
                                  year: "numeric" });
  } catch { return iso; }
}

/* Today is the reader's local day, the one the chart's ruler marks: a UTC
 * date disagrees with it for hours on either side of midnight.
 * implements: REQ-PLANDAYS-1021 */
export function nextDue(targets, now = new Date()) {
  const today = isoLocal(now);
  const ms = targets?.milestones || {};
  return Object.entries(ms)
    .map(([name, meta]) => ({ ms: name, due: meta?.due }))
    .filter((x) => x.due && x.due >= today)
    .sort((a, b) => a.due.localeCompare(b.due))[0];
}

/** Open work on the Roadmap, whichever plan the repo keeps: `TODO.md` items and
 * `ROADMAP.md` horizons. Counting only TODOS read 0 the day this repo retired its
 * own TODO.md, with ten open horizon items one click away. */
export function openPlanCount() {
  return TODOS.filter((item) => !item.done).length
    + ROADMAP.filter((item) => !item.done
      && ["now", "next", "later"].includes(item.horizon)).length;
}

function Summary({ due, t, locale }) {
  if (!due) return null;
  return (
    <span style={{
      fontSize: 11, color: "var(--fg-faint)", marginLeft: "auto",
    }}>
      {t("next {ms} · due {date}",
        { ms: due.ms, date: formatDue(due.due, locale) })}
    </span>
  );
}

const TOOLBAR = {
  display: "flex", alignItems: "center", gap: 18, flexWrap: "wrap",
  padding: "10px 20px", borderBottom: "1px solid var(--border)",
  background: "var(--bg-raised)", flexShrink: 0,
};

/* `initialZoom` lets a host (or a render test) preset the scale, the
 * same seam `I18nProvider` opens with `initialLocale`; otherwise the
 * chart remembers the reader's last choice. The roadmap items are
 * carried for the Plan's detail panel, which looks up a selected bar's
 * note by `req` (REQ-VIEWER-999).
 * implements: REQ-VIEWER-984 */
export function RoadmapView(props) {
  const { openSpec, initialZoom } = props;
  const { t, locale } = useI18n();
  const history = props.initialHistory || HISTORY;
  const { zoom, setZoom, canvasRef } = useCanvasZoom({
    storageKey: ZOOM_KEY,
    initialZoom: initialZoom != null ? clampZoom(initialZoom)
      : readStored(ZOOM_KEY, parseZoom, ZOOM_DEFAULT),
  });
  const { onMouseDown, onClickCapture } = useDragPan(canvasRef);
  const due = nextDue(TARGETS);
  // The chart starts months back: open it with today two thirds across,
  // so the last weeks show beside the next ones.
  // implements: REQ-VIEWER-1170
  useEffect(() => {
    const el = canvasRef.current;
    const today = el && el.querySelector("[data-today]");
    if (!today) return;
    const box = el.getBoundingClientRect();
    el.scrollLeft += today.getBoundingClientRect().left - box.left
      - box.width / 3 * 2;
  }, []);

  return (
    <div className="main"
         style={{
           display: "flex", flexDirection: "column", overflow: "hidden",
         }}>
      <div style={TOOLBAR}>
        <ZoomControl zoom={zoom} setZoom={setZoom} />
        <Summary due={due} t={t} locale={locale} />
      </div>
      <div ref={canvasRef} onMouseDown={onMouseDown}
           onClickCapture={onClickCapture}
           className="canvas pan"
           style={{
             flex: 1, minHeight: 0, overflow: "auto", padding: "24px 20px",
           }}>
        <div style={{ zoom: zoom / 100 }}>
          <PlanGantt planning={TARGETS} history={history}
                     roadmap={props.initialRoadmap || ROADMAP}
                     todos={props.initialTodos || TODOS}
                     branch={props.initialBranch || BRANCH}
                     locale={locale} t={t} zoom={100} openSpec={openSpec} />
        </div>
      </div>
    </div>
  );
}
