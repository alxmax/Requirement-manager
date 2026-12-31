// implements: REQ-MAPSPREVIEW-1226
// implements: REQ-IMPACT-1229
// Read adaptNode's shape. Keep hierarchy and change impact on separate axes.
// Build each reverse index from the declared edges, even on older exports
// without the redundant usedBy / satisfiedBy lists.
export function buildGraph(rows) {
  const byId = new Map(rows.map((r) => [r.id, r]));
  const children = new Map(), dependents = new Map(), at = new Map();

  function add(index, parent, child) {
    if (parent === child || !byId.has(parent)) return;
    if (!index.has(parent)) index.set(parent, new Set());
    index.get(parent).add(child);
  }

  for (const r of byId.values()) {
    for (const id of r.satisfies) add(children, id, r.id);
    for (const id of r.deps) add(dependents, id, r.id);
    if (r.status !== "confirmed" || r.level !== "code") continue;
    for (const m of r.members) {
      if (m?.role !== "implements" || typeof m.loc !== "string" ||
          !/^.+:[1-9]\d*$/.test(m.loc)) continue;
      if (!at.has(m.loc)) at.set(m.loc, new Set());
      at.get(m.loc).add(r.id);
    }
  }
  return { byId, children, dependents, at };
}

// One predecessor per reachable node, never a copy of every path. A cycle
// cannot put the starting requirement into its own impact set.
export function impactOf(graph, root) {
  const levels = [], previous = new Map();
  if (!graph.byId.has(root)) return { levels, previous };
  let frontier = [root];
  while (frontier.length) {
    const next = [];
    for (const id of frontier) {
      for (const child of graph.dependents.get(id) || []) {
        if (child === root || previous.has(child)) continue;
        previous.set(child, id);
        next.push(child);
      }
    }
    if (next.length) levels.push(next);
    frontier = next;
  }
  return { levels, previous };
}

// A route reads in declaration order: dependent -> prerequisite -> selection.
// Reconstruct only the path the reader opened, even on a very long chain.
export function routeTo(previous, id) {
  const path = [id];
  while (previous.has(id)) path.push(id = previous.get(id));
  return path;
}

// Keep context out of the dependency traversal. One peer can share several
// locations. A parent can have many consumers, so offer just the parent.
export function reviewOf(graph, id) {
  const r = graph.byId.get(id);
  if (!r) return null;
  const { levels, previous } = impactOf(graph, id);
  const seen = new Map();
  for (const m of r.members) {
    if (m?.role !== "implements") continue;
    const peers = graph.at.get(m.loc);
    if (!peers?.has(id)) continue;
    for (const peer of peers) {
      if (peer === id) continue;
      if (!seen.has(peer)) seen.set(peer, new Set());
      seen.get(peer).add(m.loc);
    }
  }
  const hints = Array.from(seen, ([peer, locs]) => ({ id: peer, locs: [...locs] }));
  for (const parent of new Set(r.satisfies)) {
    if (parent === id || graph.byId.get(parent)?.status !== "confirmed") continue;
    const consumers = [...(graph.dependents.get(parent) || [])].filter(
      (child) => child !== id && graph.byId.get(child).status === "confirmed");
    if (consumers.length) hints.push({ id: parent, consumers });
  }
  const missing = [...new Set([...r.satisfies, ...r.deps])].filter(
    (ref) => typeof ref === "string" && !graph.byId.has(ref));
  return { levels, previous, hints, missing };
}
