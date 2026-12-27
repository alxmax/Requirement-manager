// implements: ARCH-DIAGRAM-084
// implements: REQ-DIAGRAM-1212
/* A requirement's diagram as data, and the one SVG file it is kept in. No DOM:
 * the board draws with it, the page saves with it, and the smoke test reads it.
 *
 * The file holds the drawing twice: as shapes, for anything that shows an SVG,
 * and as JSON in <metadata>, for opening it here again. The engine accepts only
 * the elements and attributes `toSvg` writes (`diagrams.py`), so a new one has
 * to be allowed there too. */

export const VERSION = 1;
export const MAX_BOXES = 11;
export const SIZES = [2, 4, 8];
export const SHAPES = ["pen", "line", "arrow", "rect", "ellipse"];
export const INKS = { "#d6402b": "red", "#1746c7": "blue", "#2f7d46": "green", "#a87400": "yellow", "#6b7280": "grey" };
/* The file has to look the same on GitHub and in either theme, so it brings its
 * own paper and ink instead of the page's colour tokens. */
const PAPER = "#f6f0e2", INK = "#24201a", SOFT = "#5a5345", NOTE = "#ffe9a3";
const NOTE_W = 210;
export const STYLE = `text{font-family:"Segoe UI",system-ui,sans-serif;fill:${INK}}`
  + `.box rect{fill:#fffdf8;stroke:${INK};stroke-width:1.8}.box .p{font-size:13px;fill:${SOFT}}`
  + `.box .h{font-size:15px;font-weight:600}.link path{fill:none;stroke:${SOFT};stroke-width:1.6}`
  + ".ink path{fill:none;stroke-linecap:round;stroke-linejoin:round}"
  + `.note rect{fill:${NOTE};stroke:#a87400}.note text{font-size:14px}`
  + Object.keys(INKS).map((c) => `.c${c.slice(1)} rect{stroke:${c}}`).join("");

export const blank = () => ({ v: VERSION, boxes: [], links: [], notes: [], inks: [] });
export const isBlank = (m) => !m.boxes.length && !m.notes.length && !m.inks.length;

const num = (v) => typeof v === "number" && Number.isFinite(v) && Math.abs(v) < 1e6;
const str = (v) => typeof v === "string" && v.length < 2000;
const list = (l, ok) => Array.isArray(l) && l.every((x) => x && /^\w+$/.test(x.id) && ok(x));

export function valid(m) {
  return !!m && m.v === VERSION
    && list(m.boxes, (b) => [b.x, b.y, b.w, b.h].every(num) && str(b.t) && (!b.c || b.c in INKS))
    && m.boxes.length <= MAX_BOXES
    && list(m.links, (l) => [l.a, l.b].every((id) => m.boxes.some((b) => b.id === id)))
    && list(m.notes, (n) => num(n.x) && num(n.y) && str(n.t))
    && list(m.inks, (k) => SHAPES.includes(k.kind) && k.c in INKS && SIZES.includes(k.w)
      && Array.isArray(k.pts) && k.pts.length > 1
      && k.pts.every((p) => Array.isArray(p) && p.length === 2 && p.every(num)));
}

const CODES = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" };
// a control character has no place in XML, and one pasted in would break the file
export const esc = (s) => s.replace(/[\u0000-\u0008\u000b-\u001f\ufffe\uffff]/g, "").replace(/[&<>"]/g, (c) => CODES[c]);
const unesc = (s) => s.replace(/&(lt|gt|quot|amp);/g, (m) => Object.keys(CODES).find((c) => CODES[c] === m));

function wrap(text, n) {
  return text.split("\n").flatMap((line) => line.split(/\s+/)
    .flatMap((w) => w.match(new RegExp(`.{1,${n}}`, "gu")) || [""])
    .reduce((out, w) => {
      const last = out[out.length - 1], next = (last + " " + w).trim();
      if (last && next.length > n) out.push(w); else out[out.length - 1] = next;
      return out;
    }, [""]));
}

/** A box's first line is its title, the rest explains it. */
function boxLines(b) {
  const [head, ...rest] = b.t.split("\n"), fits = (w) => Math.max(6, Math.floor((b.w - 28) / w));
  return { head: wrap(head, fits(8.4)), rest: rest.length ? wrap(rest.join("\n"), fits(6.9)) : [] };
}
export function boxHeight(b) {
  const l = boxLines(b);
  return Math.max(b.h, l.head.length * 20 + l.rest.length * 18 + 26);
}
const noteLines = (n) => wrap(n.t, 26);
const noteHeight = (n) => noteLines(n).length * 20 + 18;

const at = (v) => Math.round(v * 10) / 10;

export function inkPath(k) {
  const a = k.pts[0], b = k.pts[k.pts.length - 1];
  const x = Math.min(a[0], b[0]), y = Math.min(a[1], b[1]);
  const w = at(Math.abs(a[0] - b[0])), h = at(Math.abs(a[1] - b[1]));
  if (k.kind === "rect") return `M${x} ${y}h${w}v${h}h${-w}z`;
  if (k.kind === "ellipse") {
    const arc = `a${at(w / 2)} ${at(h / 2)} 0 1 0 `;
    return `M${x} ${at(y + h / 2)}${arc}${w} 0${arc}${-w} 0`;
  }
  const line = "M" + k.pts.map((p) => p.join(" ")).join("L");
  if (k.kind !== "arrow") return line;
  const turn = Math.atan2(b[1] - a[1], b[0] - a[0]), size = 8 + k.w * 2.5;
  return line + [2.6, -2.6].map((r) => `M${b.join(" ")}L${at(b[0] + Math.cos(turn + r) * size)} `
    + at(b[1] + Math.sin(turn + r) * size)).join("");
}

/** Right angles from the nearer side of one box to the facing side of the other. */
function linkPath(a, b) {
  const ah = boxHeight(a), bh = boxHeight(b);
  const from = [a.x + a.w / 2, a.y + ah / 2], to = [b.x + b.w / 2, b.y + bh / 2];
  const dx = to[0] - from[0], dy = to[1] - from[1];
  const beside = b.x > a.x + a.w || a.x > b.x + b.w, apart = b.y > a.y + ah || a.y > b.y + bh;
  const flat = beside && !(apart && Math.abs(dy) > Math.abs(dx) * 1.6);
  const s = (flat ? Math.sign(dx) : Math.sign(dy)) || 1;
  if (flat) {
    const x = at(from[0] + s * a.w / 2), end = at(to[0] - s * b.w / 2), y = at(to[1]);
    return `M${x} ${at(from[1])}H${at((x + end) / 2)}V${y}H${end}`
      + `M${at(end - s * 9)} ${y - 5}L${end} ${y}L${at(end - s * 9)} ${y + 5}`;
  }
  const y = at(from[1] + s * ah / 2), end = at(to[1] - s * bh / 2), x = at(to[0]);
  return `M${at(from[0])} ${y}V${at((y + end) / 2)}H${x}V${end}`
    + `M${x - 5} ${at(end - s * 9)}L${x} ${end}L${x + 5} ${at(end - s * 9)}`;
}

/** The shapes, back to front: `[{id, kind, markup, hit}]`, `hit` being the path
 * the board widens so that a thin line can be picked. */
export function shapes(m) {
  const box = (id) => m.boxes.find((b) => b.id === id);
  const say = (x, y, cls, s) => `<text x="${at(x)}" y="${at(y)}"${cls ? ` class="${cls}"` : ""}>${esc(s)}</text>`;
  return [
    ...m.links.map((l) => {
      const d = linkPath(box(l.a), box(l.b));
      return { id: l.id, kind: "link", markup: `<path d="${d}"/>`, hit: d };
    }),
    ...m.boxes.map((b) => {
      const l = boxLines(b), below = b.y + 27 + l.head.length * 20;
      return { id: b.id, kind: "box" + (b.c ? ` c${b.c.slice(1)}` : ""),
        markup: `<rect x="${b.x}" y="${b.y}" width="${b.w}" height="${boxHeight(b)}" rx="9"/>`
          + l.head.map((s, i) => say(b.x + 14, b.y + 26 + i * 20, "h", s)).join("")
          + l.rest.map((s, i) => say(b.x + 14, below + i * 18, "p", s)).join("") };
    }),
    ...m.notes.map((n) => ({ id: n.id, kind: "note",
      markup: `<rect x="${n.x}" y="${n.y}" width="${NOTE_W}" height="${noteHeight(n)}"/>`
        + noteLines(n).map((s, i) => say(n.x + 12, n.y + 23 + i * 20, "", s)).join("") })),
    ...m.inks.map((k) => ({ id: k.id, kind: "ink", hit: inkPath(k),
      markup: `<path d="${inkPath(k)}" stroke="${k.c}" stroke-width="${k.w}"/>` })),
  ];
}

/** `[x, y, width, height]` around everything, with a margin. */
export function bounds(m) {
  const pts = [...m.boxes.flatMap((b) => [[b.x, b.y], [b.x + b.w, b.y + boxHeight(b)]]),
    ...m.notes.flatMap((n) => [[n.x, n.y], [n.x + NOTE_W, n.y + noteHeight(n)]]),
    ...m.inks.flatMap((k) => k.pts)];
  if (!pts.length) return [0, 0, 640, 400];
  const side = (i) => {
    const v = pts.map((p) => p[i]), low = v.reduce((a, b) => Math.min(a, b));
    return [at(low - 30), at(v.reduce((a, b) => Math.max(a, b)) - low + 60)];
  };
  const [x, w] = side(0), [y, h] = side(1);
  return [x, y, w, h];
}

export function toSvg(m) {
  const [x, y, w, h] = bounds(m);
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${x} ${y} ${w} ${h}" width="${w}" height="${h}">`
    + `<metadata>${esc(JSON.stringify(m))}</metadata><style>${STYLE}</style>`
    + `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${PAPER}"/>`
    + shapes(m).map((s) => `<g class="${s.kind}">${s.markup}</g>`).join("") + "</svg>";
}

/** The drawing in a file made here, or null: an SVG from another program, or
 * from a later version of this one, is shown and not edited. */
export function fromSvg(svg) {
  const held = /<metadata>([\s\S]*?)<\/metadata>/.exec(svg);
  try {
    const m = JSON.parse(unesc(held[1]));
    return valid(m) ? m : null;
  } catch { return null; }
}

/** A pen stroke without the points that add under `slack` to its shape. */
export function simpler(pts, slack = 0.7) {
  if (pts.length < 3) return pts;
  const [a, b] = [pts[0], pts[pts.length - 1]], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
  let far = 0, i = 0;
  pts.forEach((p, n) => {
    const off = len ? Math.abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / len
      : Math.hypot(p[0] - a[0], p[1] - a[1]);
    if (off > far) { far = off; i = n; }
  });
  return far <= slack ? [a, b]
    : [...simpler(pts.slice(0, i + 1), slack).slice(0, -1), ...simpler(pts.slice(i), slack)];
}
