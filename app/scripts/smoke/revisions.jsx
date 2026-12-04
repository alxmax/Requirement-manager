// tested-by: REQ-REVISION-1159
/* Render smoke test, part: a requirement's contract revisions in the spec.
 * Adopts a map carrying `revisions`, checks the section, then adopts one
 * without it so the parts after this see the real export again. */
import { renderToString } from "react-dom/server";

import { adoptMapExport, REQUIREMENTS } from "../../src/lib/data.js";
import { I18nProvider } from "../../src/lib/i18n.jsx";
import { specOf, test } from "./harness.jsx";

const id = REQUIREMENTS[0].id;
const render = (locale = "en") => renderToString(
  <I18nProvider initialLocale={locale}>{specOf(id)}</I18nProvider>);

const before = render();
adoptMapExport({ revisions: { [id]: {
  available: true, reason: null, commits: 3, uncommitted: true,
  trail_end: { commit: "abc1234", file_created: true,
               gone_in_same_commit: ["OLD-X-001"] },
  revisions: [
    { rev: 1, commit: "1111111", date: "2026-01-01", subject: "first",
      status: "draft", added: ["`f` returns 1."], removed: [] },
    { rev: 2, commit: "2222222", date: "2026-02-01", subject: "second",
      status: "confirmed", added: ["`f` returns 2."],
      removed: ["`f` returns 1."] },
  ] } } });
const html = render();
const ro = render("ro");
adoptMapExport({});
const after = render();

[
  // verifies: REQ-REVISION-1159#CASE-5
  ["revisions: a map without them shows no history section",
   !before.includes("History — contract revisions")],
  // verifies: REQ-REVISION-1159#CASE-4
  ["revisions: the section names the count and the commits",
   html.includes("History — contract revisions")
   && /2<!-- --> <!-- -->revision\(s\) over<!-- --> <!-- -->3/.test(html)],
  ["revisions: newest first, the newest open",
   html.indexOf("r<!-- -->2") < html.indexOf("r<!-- -->1")
   && /<details class="rev" open="">/.test(html)],
  ["revisions: a revision shows what it removed and what it added",
   html.includes("− `f` returns 1.") && html.includes("+ `f` returns 2.")],
  ["revisions: the trail end and the files that left are named",
   html.includes("abc1234") && html.includes("OLD-X-001")],
  ["revisions: an uncommitted contract edit is said",
   html.includes("the contract differs from")],
  ["revisions: the section is translated",
   ro.includes("Istoric — revizii ale contractului")],
  ["revisions: adopting a map without them clears them",
   !after.includes("History — contract revisions")],
].forEach(([label, ok]) => test(label, ok));
