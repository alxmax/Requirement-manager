// implements: ARCH-VIEWER-007
// implements: REQ-VIEWER-1167
/* Which module a requirement belongs to, and rows put under their module.
 * Pure: the Problems and Questions pages share it, no component in here. */
import { ancestorsOf, buildHierarchy, levelOf } from "./tree.js";

/** `id => { key, label } | null` for a registry, or null when the registry
 * names no modules. A module is the nearest system need the id is or sits
 * under, when the requirements below sit under two needs or more; an id with
 * no need above keeps its architecture requirement. With fewer needs it is
 * the architecture requirement. A corpus with no code level below an
 * architecture one has no such tree, so its areas are its modules, when it
 * has two or more. */
export function moduleFinder(reqs) {
  const h = buildHierarchy(reqs);
  const nearest = (id, level) => [...ancestorsOf(h, id), id].reverse()
    .find((x) => levelOf(h.byId[x]) === level);
  const above = (id) => nearest(id, "architecture");
  const needs = new Set(reqs.filter((r) => levelOf(r) !== "system")
    .map((r) => nearest(r.id, "system")).filter(Boolean));
  if (needs.size > 1) {
    return (id) => {
      const m = h.byId[id] && (nearest(id, "system") || above(id));
      return m ? { key: m, label: h.byId[m].title } : null;
    };
  }
  if (reqs.some((r) => levelOf(r) === "code" && above(r.id))) {
    return (id) => {
      const m = h.byId[id] && above(id);
      return m ? { key: m, label: h.byId[m].title } : null;
    };
  }
  if (new Set(reqs.map((r) => r.area)).size < 2) return null;
  return (id) => {
    const r = h.byId[id];
    return r && r.area ? { key: r.area, label: r.area } : null;
  };
}

/** Rows `{ id, marks, urgent }` under their modules, each row's order kept.
 * A group holding an urgent row comes first, the rows of no module last, and
 * the rest in natural order. `marks` are added up per group. */
export function groupByModule(rows, find) {
  const groups = new Map();
  rows.forEach((row) => {
    const m = find(row.id) || { key: "", label: "" };
    if (!groups.has(m.key)) {
      groups.set(m.key, { ...m, rows: [], marks: {}, urgent: false });
    }
    const g = groups.get(m.key);
    g.rows.push(row);
    g.urgent = g.urgent || Boolean(row.urgent);
    Object.entries(row.marks).forEach(([k, n]) => {
      g.marks[k] = (g.marks[k] || 0) + n;
    });
  });
  return [...groups.values()].sort((a, b) => b.urgent - a.urgent
    || !a.key - !b.key
    || a.label.localeCompare(b.label, undefined, { numeric: true })
    || a.key.localeCompare(b.key));
}
