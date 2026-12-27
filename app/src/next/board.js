// implements: ARCH-DIAGRAM-084
// implements: REQ-DIAGRAM-1213
/* The drawing board: free drawing over boxes that keep their links. Plain DOM,
 * so a drag redraws one SVG and React never hears of it. `mountBoard` fills an
 * element and gives back `{fail, destroy}`. */
import {
  INKS, MAX_BOXES, SHAPES, SIZES, STYLE, bounds, boxHeight, inkPath, shapes, simpler,
} from "./drawing.js";

const TOOLS = {
  select: ["Select and move", "V", "M5 3l13 9-6 1-3 6z"],
  hand: ["Move the board", "H", "M12 3v18M3 12h18M9 6l3-3 3 3M9 18l3 3 3-3M6 9l-3 3 3 3M18 9l3 3-3 3"],
  box: ["New box", "B", "M4 7h16v10H4zM12 10v4M10 12h4"],
  link: ["Link two boxes", "C", "M3 5h6v5H3zM15 14h6v5h-6zM9 8h3v9h3"],
  note: ["Note", "N", "M4 4h16v11l-5 5H4zM8 9h8M8 13h5"],
  pen: ["Pen", "P", "M4 20l2-6L17 3l4 4L10 18z"],
  line: ["Line", "L", "M4 20L20 4"],
  arrow: ["Arrow", "A", "M4 20L20 4M11 4h9v9"],
  rect: ["Frame", "R", "M4 5h16v14H4z"],
  ellipse: ["Ellipse", "O", "M12 5c5 0 9 3 9 7s-4 7-9 7-9-3-9-7 4-7 9-7z"],
  erase: ["Eraser", "E", "M9 20l-6-6L14 3l7 7L11 20zM8 9l7 7"],
};
const KINDS = ["boxes", "links", "notes", "inks"];
const at = (v) => Math.round(v * 10) / 10;
const copy = (m) => JSON.parse(JSON.stringify(m));

/** With Shift: a square or a circle, or a line at a multiple of 45 degrees. */
function straight(kind, a, p) {
  const dx = p[0] - a[0], dy = p[1] - a[1];
  if (kind === "rect" || kind === "ellipse") {
    const s = Math.max(Math.abs(dx), Math.abs(dy));
    return [a[0] + (Math.sign(dx) || 1) * s, a[1] + (Math.sign(dy) || 1) * s];
  }
  const len = Math.hypot(dx, dy), turn = Math.round(Math.atan2(dy, dx) / (Math.PI / 4)) * Math.PI / 4;
  return [a[0] + Math.cos(turn) * len, a[1] + Math.sin(turn) * len];
}

export function mountBoard(root, { model, title, t, done, cancel, keep }) {
  let M = copy(model), past = [], future = [], tool = "select", sel = null, G = null;
  let editing = null, hush = 0, last = {}, leaving = false;
  const pen = { c: Object.keys(INKS)[0], w: SIZES[1] }, cam = { x: 0, y: 0, k: 1 };
  const start = JSON.stringify(M), stop = new AbortController();
  const on = (el, name, fn, more = {}) => el.addEventListener(name, fn, { signal: stop.signal, ...more });
  root.innerHTML = `<header><h2></h2>${[["undo", "Undo"], ["redo", "Redo"], ["fit", "Fit"],
    ["cancel", "Cancel"], ["done", "Save"]].map(([k, s]) => (
    `<button type="button" class="nx-btn${k === "done" ? " nx-primary" : ""}" data-do="${k}">${t(s)}</button>`)).join("")}</header>
    <div class="nx-board-bad" role="alert" hidden><span></span><button type="button" class="nx-btn" data-do="keep">${t("Download the drawing")}</button></div>
    <div class="nx-board-stage"><svg tabindex="0" role="application" aria-label="${t("Drawing board")}"><style>${STYLE}</style><g></g></svg>
      <div class="nx-board-bar is-tools" role="toolbar" aria-label="${t("Tools")}">${Object.entries(TOOLS).map(([k, [name, key, d]]) => (
        `<button type="button" data-tool="${k}" title="${t(name)} (${key})" aria-label="${t(name)}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg></button>`)).join("")}</div>
      <div class="nx-board-bar is-pens" role="group" aria-label="${t("Colour and width")}">${Object.entries(INKS).map(([c, name]) => (
        `<button type="button" data-c="${c}" title="${t(name)}" aria-label="${t(name)}"><i style="height:16px;background:${c}"></i></button>`)).join("")}${SIZES.map((w, i) => (
        `<button type="button" data-w="${w}" aria-label="${t(["thin", "medium", "thick"][i])}"><i style="height:${w}px;background:currentColor"></i></button>`)).join("")}</div>
      <p class="nx-board-count"></p><p class="nx-board-say" role="status"></p></div>
    <textarea aria-label="${t("Text")}" hidden></textarea>`;
  const $ = (q) => root.querySelector(q), stage = $(".nx-board-stage"), svg = $(".nx-board-stage > svg");
  const layer = $(".nx-board-stage > svg > g"), typed = $("textarea");
  $("h2").textContent = title;

  const get = (id) => KINDS.flatMap((k) => M[k]).find((x) => x.id === id);
  const isBox = (id) => M.boxes.some((b) => b.id === id);
  const uid = (p) => p + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
  const snap = () => JSON.stringify(M);
  const say = (text) => {
    $(".nx-board-say").textContent = text; clearTimeout(hush);
    hush = setTimeout(() => { $(".nx-board-say").textContent = ""; }, 7000);
  };
  const view = () => layer.setAttribute("transform", `translate(${cam.x} ${cam.y}) scale(${cam.k})`);

  function draw(extra = "") {
    const own = get(sel), grip = isBox(sel) && own;
    layer.innerHTML = shapes(M).map((s) => (
      `<g class="${s.kind}${s.id === sel ? " is-sel" : ""}" data-id="${s.id}">${s.markup}`
      + `${s.hit ? `<path class="hit" d="${s.hit}"/>` : ""}</g>`)).join("")
      + (grip ? `<rect class="grip" x="${grip.x + grip.w - 8}" y="${grip.y + boxHeight(grip) - 8}" width="14" height="14" rx="3"/>` : "")
      + extra;
    view();
    stage.dataset.tool = tool;
    $('[data-do="undo"]').disabled = !past.length;
    $('[data-do="redo"]').disabled = !future.length;
    if (leaving) { leaving = false; $('[data-do="cancel"]').textContent = t("Cancel"); }
    $(".nx-board-count").textContent = t("{a} of {b} boxes", { a: M.boxes.length, b: MAX_BOXES });
    root.querySelectorAll("[data-tool]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.tool === tool));
    const styled = own && (own.kind || isBox(sel)) ? own : null, now = styled || pen;
    $(".is-pens").hidden = !SHAPES.includes(tool) && !styled;
    root.querySelectorAll("[data-c]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.c === now.c));
    root.querySelectorAll("[data-w]").forEach((b) => {
      b.setAttribute("aria-pressed", +b.dataset.w === now.w); b.hidden = isBox(sel);
    });
  }
  function commit(before) {
    if (before !== snap()) { past.push(before); past = past.slice(-100); future = []; }
    draw();
  }
  function change(f) { const before = snap(); f(); commit(before); }
  function travel(from, to) {
    if (!from.length) return;
    to.push(snap()); M = JSON.parse(from.pop()); sel = null; draw();
  }
  function fit() {
    const r = stage.getBoundingClientRect(), [x, y, w, h] = bounds(M), left = 72, top = 60;
    cam.k = Math.min(1.5, Math.max(0.2, Math.min((r.width - left - 10) / w, (r.height - top - 20) / h)));
    cam.x = left + (r.width - left - w * cam.k) / 2 - x * cam.k;
    cam.y = top + (r.height - top - h * cam.k) / 2 - y * cam.k;
    view();
  }
  function setTool(next) {
    if (next === "box" && M.boxes.length >= MAX_BOXES) {
      say(t("That is {n} boxes, the most a diagram can hold. Split it in two.", { n: MAX_BOXES }));
      return;
    }
    tool = next; sel = null; draw();
  }
  function remove(id) {
    KINDS.forEach((k) => { M[k] = M[k].filter((x) => x.id !== id && x.a !== id && x.b !== id); });
    if (sel === id) sel = null;
  }

  const world = (e) => {
    const r = stage.getBoundingClientRect();
    return [at((e.clientX - r.left - cam.x) / cam.k), at((e.clientY - r.top - cam.y) / cam.k)];
  };
  const under = (e) => {
    const hit = document.elementFromPoint(e.clientX, e.clientY);
    const own = hit && layer.contains(hit) && hit.closest("[data-id]");
    return own ? own.dataset.id : null;
  };
  on(stage, "pointerdown", (e) => {
    if (G || e.target.closest(".nx-board-bar")) return;
    closeEdit(); svg.focus({ preventScroll: true });
    const p = world(e), id = under(e);
    G = { kind: "pan", id, p, x: e.clientX, y: e.clientY, cx: cam.x, cy: cam.y, before: snap(), by: e.pointerId };
    if (e.button || tool === "hand") return;
    if (SHAPES.includes(tool)) { G.kind = "draw"; G.ink = { kind: tool, ...pen, pts: [p] }; }
    else if (tool === "erase") { G.kind = "erase"; if (id) { remove(id); draw(); } }
    else if (tool === "box" || tool === "note") G.kind = tool;
    else if (tool === "link") { if (isBox(id)) G.kind = "link"; }
    else if (e.target.closest(".grip")) { G.kind = "size"; G.id = sel; G.from = copy(get(sel)); }
    else if (id && !M.links.some((l) => l.id === id)) { G.kind = "move"; G.from = copy(get(id)); }
  });
  on(window, "pointermove", (e) => {
    if (!G || e.pointerId !== G.by) return;
    const dx = e.clientX - G.x, dy = e.clientY - G.y, p = world(e), own = get(G.id);
    if (!G.moved && Math.hypot(dx, dy) < 4) return;
    G.moved = true;
    const sx = dx / cam.k, sy = dy / cam.k;
    if (G.kind === "pan") { cam.x = G.cx + dx; cam.y = G.cy + dy; view(); }
    else if (G.kind === "move") {
      if (own.pts) own.pts = G.from.pts.map((q) => [at(q[0] + sx), at(q[1] + sy)]);
      else { own.x = at(G.from.x + sx); own.y = at(G.from.y + sy); }
      draw();
    } else if (G.kind === "size") {
      own.w = Math.max(110, at(G.from.w + sx)); own.h = Math.max(50, at(G.from.h + sy)); draw();
    } else if (G.kind === "draw") {
      const k = G.ink, a = k.pts[0], q = k.pts[k.pts.length - 1];
      if (k.kind !== "pen") k.pts = [a, (e.shiftKey ? straight(k.kind, a, p) : p).map(at)];
      else if (Math.hypot(p[0] - q[0], p[1] - q[1]) * cam.k > 2) k.pts.push(p);
      if (k.pts.length > 1) draw(`<g class="ink"><path d="${inkPath(k)}" stroke="${k.c}" stroke-width="${k.w}"/></g>`);
    } else if (G.kind === "link") {
      draw(`<g class="ink"><path class="nx-board-aim" d="M${own.x + own.w / 2} ${own.y + boxHeight(own) / 2}L${p.join(" ")}"/></g>`);
    } else if (G.kind === "erase") { const id = under(e); if (id) { remove(id); draw(); } }
  });
  function drop(e, lost) {
    if (!G) return;
    const g = G; G = null;
    if (lost) { M = JSON.parse(g.before); draw(); return; }
    if (g.kind === "draw") {
      if (g.ink.pts.length < 2) { draw(); return; }
      if (g.ink.kind === "pen") g.ink.pts = simpler(g.ink.pts);
      change(() => M.inks.push({ id: uid("i"), ...g.ink }));
    } else if (g.kind === "erase" || (g.moved && (g.kind === "move" || g.kind === "size"))) commit(g.before);
    else if (g.kind === "box" || g.kind === "note") {
      const own = g.kind === "box"
        ? { id: uid("b"), x: at(g.p[0] - 90), y: at(g.p[1] - 35), w: 180, h: 70, t: t("New box") }
        : { id: uid("n"), x: g.p[0], y: g.p[1], t: t("Note") };
      change(() => M[g.kind === "box" ? "boxes" : "notes"].push(own));
      tool = "select"; sel = own.id; draw(); edit(own.id);
    } else if (g.kind === "link") {
      const to = under(e);
      if (!isBox(to) || to === g.id) { draw(); say(t("Drag from one box to another to link them.")); }
      else if (M.links.some((l) => l.a === g.id && l.b === to)) { draw(); say(t("They are already linked this way.")); }
      else change(() => M.links.push({ id: uid("l"), a: g.id, b: to }));
    } else if (!g.moved && tool === "select") {
      sel = g.id; draw();
      if (g.id && last.id === g.id && Date.now() - last.at < 400) edit(g.id);
      last = { id: g.id, at: Date.now() };
    }
  }
  on(window, "pointerup", (e) => { if (G && e.pointerId === G.by) drop(e); });
  on(window, "pointercancel", (e) => { if (G && e.pointerId === G.by) drop(e, true); });
  on(stage, "wheel", (e) => {
    e.preventDefault();
    const r = stage.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
    const k = Math.min(4, Math.max(0.2, cam.k * Math.exp(-e.deltaY * 0.0015)));
    cam.x = x - (x - cam.x) * k / cam.k; cam.y = y - (y - cam.y) * k / cam.k; cam.k = k; view();
  }, { passive: false });

  function edit(id) {
    const own = get(id), r = stage.getBoundingClientRect();
    if (!own || own.t === undefined) return;
    editing = id; typed.value = own.t; typed.hidden = false;
    typed.style.left = Math.max(8, Math.min(window.innerWidth - 260, own.x * cam.k + cam.x + r.left)) + "px";
    typed.style.top = Math.max(8, Math.min(window.innerHeight - 95, own.y * cam.k + cam.y + r.top)) + "px";
    typed.focus(); typed.select();
    say(t("The first line is the title. Enter keeps it, Shift+Enter starts a new line."));
  }
  function closeEdit(save = true) {
    if (!editing) return;
    const own = get(editing), text = typed.value.trim().slice(0, 1900);
    editing = null; typed.hidden = true;
    if (save && own && text) change(() => { own.t = text; });
  }
  on(typed, "keydown", (e) => {
    e.stopPropagation();
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); closeEdit(); svg.focus(); }
    if (e.key === "Escape") { closeEdit(false); svg.focus(); }
  });
  on(typed, "blur", () => closeEdit());

  const acts = {
    undo: () => travel(past, future), redo: () => travel(future, past), fit,
    keep: () => keep(copy(M)),
    done: () => done(copy(M), snap() !== start),
    // a drawing is work: the first Cancel over a changed one only asks
    cancel: () => {
      if (leaving || snap() === start) { cancel(); return; }
      leaving = true; $('[data-do="cancel"]').textContent = t("Discard the changes");
    },
  };
  on(root, "click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    if (b.dataset.do) { closeEdit(); acts[b.dataset.do](); }
    else if (b.dataset.tool) setTool(b.dataset.tool);
    else {
      const set = b.dataset.c ? { c: b.dataset.c } : { w: +b.dataset.w }, own = get(sel);
      if (own) change(() => Object.assign(own, set)); else { Object.assign(pen, set); draw(); }
    }
  });
  on(document, "keydown", (e) => {
    const key = e.key.toLowerCase();
    if (e.key === "Tab") {          // the board covers the page, so Tab stays in it
      const all = [...root.querySelectorAll("button, svg[tabindex]")].filter((b) => !b.disabled && b.getClientRects().length);
      const edge = e.shiftKey ? all[0] : all[all.length - 1];
      if (document.activeElement === edge || !root.contains(document.activeElement)) {
        e.preventDefault(); all[e.shiftKey ? all.length - 1 : 0].focus();
      }
      return;
    }
    if (e.ctrlKey || e.metaKey) {
      if (key === "y" || (key === "z" && e.shiftKey)) travel(future, past);
      else if (key === "z") travel(past, future); else return;
      e.preventDefault(); return;
    }
    if (e.altKey) return;
    if (key === "escape") { if (G) drop(e, true); else setTool("select"); }
    else if ((key === "delete" || key === "backspace") && sel) change(() => remove(sel));
    else if (key === "f") fit();
    else {
      const found = Object.keys(TOOLS).find((k) => TOOLS[k][1].toLowerCase() === key);
      if (found) setTool(found);
    }
  });
  on(window, "resize", fit);
  draw(); fit(); svg.focus({ preventScroll: true });
  return {
    fail: (why) => { $(".nx-board-bad").hidden = !why; $(".nx-board-bad span").textContent = why; },
    destroy: () => { stop.abort(); clearTimeout(hush); root.innerHTML = ""; },
  };
}
