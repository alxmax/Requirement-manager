// implements: REQ-MAPSPREVIEW-1226
// Read adaptNode's shape. Keep hierarchy and change impact on separate axes.
// Build each reverse index from the declared edges, even on older exports
// without the redundant usedBy / satisfiedBy lists.
export function buildGraph(rows) {
  const byId = new Map(rows.map((r) => [r.id, r]));
  const children = new Map(), dependents = new Map();

  function add(index, parent, child) {
    if (parent === child || !byId.has(parent)) return;
    if (!index.has(parent)) index.set(parent, new Set());
    index.get(parent).add(child);
  }

  for (const r of byId.values()) {
    for (const id of r.satisfies) add(children, id, r.id);
    for (const id of r.deps) add(dependents, id, r.id);
  }
  return { byId, children, dependents };
}

// A member is a location, not a file, an executed test or a pass verdict.
export function focusOf(r) {
  const locations = (role) => r.members
    .filter((m) => m?.role === role && typeof m.loc === "string" && m.loc)
    .map((m) => m.loc);
  return {
    rule: r.contract,
    docs: r.acc,
    code: locations("implements"),
    tests: locations("tested-by"),
  };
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
