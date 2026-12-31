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
