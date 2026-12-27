// implements: REQ-VIEWER-1170
/* What a key does to a list, as plain functions: the views hold the focus,
 * these hold the rule, so the smoke test can check it without a DOM. */

/** The search hit marked after `key`; the ends wrap. */
export function moveHit(key, at, count) {
  if (key === "ArrowDown") return (at + 1) % count;
  if (key === "ArrowUp") return (at + count - 1) % count;
  return at;
}

/** What `key` does in the outline: `{ select }`, `{ toggle }` or null. Right
 *  opens a closed row, then steps in; left closes an open one, then steps out
 *  to its parent. A `fixed` row, open under a filter, cannot close. */
export function treeKey(rows, id, key) {
  const at = rows.findIndex((r) => r.id === id);
  const row = rows[at];
  const to = (i) => (rows[i] ? { select: rows[i].id } : null);
  if (key === "Home") return to(0);
  if (key === "End") return to(rows.length - 1);
  if (!row) return key === "ArrowDown" ? to(0) : null;
  if (key === "ArrowDown") return to(at + 1);
  if (key === "ArrowUp") return to(at - 1);
  if (key === "ArrowRight" && row.hasChildren) {
    return row.expanded ? to(at + 1) : { toggle: id };
  }
  if (key === "ArrowLeft") {
    if (row.hasChildren && row.expanded && !row.fixed) return { toggle: id };
    for (let i = at - 1; i >= 0; i--) {
      if (rows[i].depth < row.depth) return to(i);
    }
  }
  return null;
}
