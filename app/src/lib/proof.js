// implements: REQ-PROOF-1230
// Only construct remote links for a pinned, repo-relative GitHub location.
// A local path or an unrecognised forge stays selectable plain text.
export function sourceLink(forge, commit, location) {
  const match = /^(.+):([1-9]\d*)$/.exec(location);
  if (!match || !/^https:\/\/github\.com\/[\w-]+\/[\w.-]+$/.test(forge) ||
      !/^(?:[a-f0-9]{40}|[a-f0-9]{64})$/.test(commit)) return null;
  const parts = match[1].split("/");
  if (parts.some((p) => !p || p === "." || p === ".." || /[:\\]/.test(p))) return null;
  return forge + "/blob/" + commit + "/" + parts.map(encodeURIComponent).join("/") + "#L" + match[2];
}

// Import a gate JSON report, never raw JUnit. The engine already resolves
// test names, ambiguous matches and revisions. Do not retain source or paths
// unrelated to the report's cases in browser storage.
const states = ["failed", "unclear", "not in the report", "skipped", "passed"];
export function readReport(json, commit) {
  const results = json?.results;
  if (!Array.isArray(results?.cases)) return { error: "Invalid gate report" };
  if (!commit || results.commit !== commit || results.state !== "current")
    return { error: "The report does not match this snapshot" };
  const index = new Map();
  for (const row of results.cases) {
    if (typeof row?.id !== "string" || typeof row.case !== "string" || !Array.isArray(row.tests))
      return { error: "Invalid gate report" };
    if (!index.has(row.id)) index.set(row.id, new Map());
    const cases = index.get(row.id);
    if (cases.has(row.case)) return { error: "Duplicate case in report" };
    const locations = new Set();
    let worst = states.length;
    for (const test of row.tests) {
      const rank = states.indexOf(test?.status);
      if (rank < 0 || typeof test.loc !== "string" || !test.loc || locations.has(test.loc))
        return { error: "Invalid gate report" };
      locations.add(test.loc);
      worst = Math.min(worst, rank);
    }
    const status = states[worst] || "no test";
    if (status !== row.status) return { error: "Invalid gate report" };
    cases.set(row.case, { locations, status });
  }
  return { index };
}

export function caseResult(report, id, label, tests) {
  if (!report?.index) return null;
  const row = report.index.get(id)?.get(label);
  if (!row) return "No result";
  if (!tests.length || row.locations.size !== tests.length ||
      new Set(tests.map((x) => x.loc)).size !== tests.length ||
      !tests.every((x) => row.locations.has(x.loc))) return "Unverified links";
  return row.status;
}
