// implements: REQ-MAPSPREVIEW-1226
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

// implements: REQ-EXPLORE-1233
// Keep identical basenames in separate folders and different roles distinct.
export function filesOf(r) {
  const links = focusOf(r);
  return ["code", "tests"].flatMap((role) => {
    const files = new Map();
    for (const loc of links[role]) {
      const file = loc.replace(/:\d+$/, "");
      if (!files.has(file)) files.set(file, new Set());
      files.get(file).add(loc);
    }
    return Array.from(files, ([file, items]) => ({ role, file, items: [...items] }));
  });
}

// Keep the diagram legible on a phone. A visible node must have a visible
// path to the root. The full Impact list has no diagram limits.
export function ringsOf({ levels, previous }, root) {
  const placed = new Map([[root, { x: 50, y: 50 }]]);
  const rings = [];
  for (const [i, level] of levels.slice(0, 3).entries()) {
    const ids = level.filter((id) => placed.has(previous.get(id))).slice(0, [11, 16, 22][i]);
    if (!ids.length) break;
    const radius = levels.length === 1 ? 36 : levels.length === 2 ? 23 + i * 19 : 18 + i * 13;
    const nodes = ids.map((id, j) => {
      const angle = 2 * Math.PI * j / ids.length + i * .12;
      const node = { id, angle, radius, number: placed.size, parent: placed.get(previous.get(id)),
        x: 50 + radius * Math.sin(angle), y: 50 - radius * Math.cos(angle) };
      placed.set(id, node);
      return node;
    });
    rings.push({ radius, nodes });
  }
  return rings;
}
