// tested-by: REQ-IMPACT-1229
// tested-by: REQ-PROOF-1230
import { renderToStaticMarkup } from "react-dom/server";
import { test, json } from "./harness.jsx";
import { adoptMapExport } from "../../src/lib/data.js";
import { adaptNode } from "../../src/lib/loadData.js";
// tested-by: REQ-EXPLORE-1233
import { ExploreMap } from "../../src/next/ExploreMap.jsx";
import { Maps } from "../../maps/Maps.jsx";
import { Trace } from "../../maps/Trace.jsx";
import { Ripple } from "../../maps/Ripple.jsx";
import { buildGraph } from "../../src/lib/impact.js";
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
// verifies: REQ-EXPLORE-1233#CASE-1
const trigger = renderToStaticMarkup(<ExploreMap id="B" />);
test("explore: opt in from a spec", trigger.includes("Explore Map") && trigger.includes("Experimental")
  && trigger.includes('aria-haspopup="dialog"') && !trigger.includes("maps-preview"));
// verifies: REQ-EXPLORE-1233#CASE-4
const map = (locale) => renderToStaticMarkup(<I18nProvider initialLocale={locale}>
  <Maps rows={[nodes[2], nodes[1]]} initialId="B" dismiss={() => {}} /></I18nProvider>);
test("explore: Focus uses the selected export row", map("en").includes("Implementation links (1)")
  && map("en").includes("Pause") && map("en").includes("Details for B"));
test("explore: labels follow the viewer locale", map("ro").includes("Explorează harta")
  && map("de").includes("Karte erkunden"));
const graph = buildGraph(nodes);
const trace = renderToStaticMarkup(<Trace r={nodes[2]} graph={graph} />);
const ripple = renderToStaticMarkup(<Ripple r={nodes[2]} graph={graph} />);
test("explore: Trace follows children, Impact follows declared dependents",
  trace.includes("code.js") && !trace.includes("Retired") && ripple.includes("Retired")
  && ripple.includes("Declared dependents · 2") && !ripple.includes("code.js"));
adoptMapExport({ ...json, nodes: json.nodes.map(adaptNode) });
