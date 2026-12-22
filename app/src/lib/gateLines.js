// implements: REQ-CHECK-1133
// implements: REQ-VIEWER-1153
/* The one reader of the gate's lines a map carries. The engine's lines hold no
 * rule code, so a dangling tag is recognised by its text. */
const DANGLING_RE = /^dangling tag: code references (\S+)/;

/** [{line, id}] for every dangling tag the health record names. */
export function danglingTags(health) {
  const lines = health && Array.isArray(health.gate_error_lines)
    ? health.gate_error_lines : [];
  return lines.map((line) => ({ line, id: (DANGLING_RE.exec(line) || [])[1] }))
    .filter((d) => d.id);
}
