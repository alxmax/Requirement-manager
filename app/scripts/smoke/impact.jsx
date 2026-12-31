// tested-by: REQ-IMPACT-1229
// tested-by: REQ-PROOF-1230
import { renderToStaticMarkup } from "react-dom/server";
import { test, json } from "./harness.jsx";
import { adoptMapExport } from "../../src/lib/data.js";
import { adaptNode } from "../../src/lib/loadData.js";
import { Impact } from "../../src/next/Impact.jsx";
import { I18nProvider } from "../../src/lib/i18n.jsx";

const row = (id, fields) => adaptNode({
  id, status: "confirmed", level: "code", ...fields,
});
const members = [{ role: "implements", loc: "code.js:7" }];
const nodes = [
  row("A", { members, satisfies: ["P"] }), row("B", { members }),
  row("P", { level: "architecture" }), row("D", { depends_on: ["P"] }),
  row("E", { depends_on: ["D"], status: "deprecated" }),
  row("F", { members }), row("G", { members }), row("H", { members }),
];
adoptMapExport({ nodes });
const page = (id, locale = "en") => renderToStaticMarkup(
  <I18nProvider initialLocale={locale}><Impact id={id} /></I18nProvider>);
const a = page("A"), p = page("P");
// verifies: REQ-IMPACT-1229#CASE-4
test("impact: hints are capped, the parent and shared tags never inflate direct impact",
  a.includes("Declared dependents · 0") && a.includes("Review hints · 5")
  && a.includes("Show all 5") && a.split("Also tagged here").length === 4);
test("impact: retired requirements have their own closed group", p.includes("Declared dependents · 2")
  && p.includes("<details><summary>Retired · 1") && !p.includes("Distance 2"));
test("impact: a missing ID is explicit", page("gone").includes("Unknown requirement"));
test("impact: Romanian and German chrome", page("A", "ro").includes("Sugestii pentru verificare")
  && page("A", "de").includes("Prüfhinweise"));
test("impact: unstamped exports offer no report input", !a.includes('type="file"'));
adoptMapExport({ nodes, evidence_commit: "a".repeat(40) });
test("impact: the report picker is local to a revision", page("A").includes('type="file"'));
adoptMapExport({ ...json, nodes: json.nodes.map(adaptNode) });
