// implements: ARCH-VIEWER-007
// implements: REQ-VIEWER-943
/* English -> German, UI chrome only, in the same order as the Romanian
 * table in i18n.jsx. Kept in its own file so each language is one place to
 * read and review. A key missing here falls back to English; a smoke check
 * fails when this table and the Romanian one name different strings. */
export const DE = {
  "local repo": "lokales Repository",
  "Search id, title, contract…": "ID, Titel, Vertrag suchen…",
  "no strong match": "keine eindeutige Übereinstimmung",
  "{n} more, of low priority, are on the page":
    "{n} weitere mit niedriger Priorität stehen auf der Seite",
  "In their own tabs: {d} design suggestions, {b} bugs.":
    "In eigenen Tabs: {d} Designvorschläge, {b} Bugs.",
  "toggle theme": "Design wechseln",
  "switch language": "Sprache wechseln",
  "No requirement map to show": "Keine Anforderungskarte zum Anzeigen",
  "This viewer opened without a map. Run this in your repository, then open requirements/_map.html:":
    "Dieser Viewer wurde ohne Karte geöffnet. Führe dies in deinem Repository aus und öffne "
    + "dann requirements/_map.html:",
  "Workspace": "Arbeitsbereich",
  "Registry": "Register",
  "Signals": "Kennzahlen",
  "Health": "Zustand",
  "Bugs": "Bugs",
  "critical": "kritisch",
  "high": "hoch",
  "medium": "mittel",
  "low": "niedrig",
  "minor": "geringfügig",
  "Priorities": "Prioritäten",
  "estimated, not yet confirmed by a user": "geschätzt, noch nicht von einem Benutzer bestätigt",
  "What is broken": "Was ist kaputt",
  "Module": "Modul",
  "Priority": "Priorität",
  "Date": "Datum",
  "Where (file:line)": "Wo (Datei:Zeile)",
  "Why it matters": "Warum es wichtig ist",
  "Save bug": "Bug speichern",
  "Cancel": "Abbrechen",
  "added, run sync": "hinzugefügt, sync ausführen",
  "Where": "Wo",
  "Source": "Quelle",
  "File": "Datei",
  "Search bugs": "Bugs durchsuchen",
  "Add bug": "Bug hinzufügen",
  "Export PDF": "Als PDF exportieren",
  "Expand all": "Alle aufklappen",
  "No module": "Ohne Modul",
  "Collapse all": "Alle zuklappen",
  "Open": "Offen",
  "Fixed": "Behoben",
  "Found": "Gefunden",
  "Version": "Version",
  "Commit": "Commit",
  "Week": "Woche",
  "Still open": "Noch offen",
  "Median days to fix": "Median der Tage bis zur Behebung",
  "By priority": "Nach Priorität",
  "Pick a week to see its bugs.": "Wähle eine Woche, um ihre Bugs zu sehen.",
  // the fixed / still-open chart
  "Fixed and still open": "Behoben und noch offen",
  "{fixed} fixed, {open} still open. Open peaked at {peak} on {date}.":
    "{fixed} behoben, {open} noch offen. Höchststand {peak} am {date}.",
  "{fixed} fixed, {open} still open. Open peaked at {peak} on {date} and has come down since.":
    "{fixed} behoben, {open} noch offen. Höchststand {peak} am {date}, seitdem gesunken.",
  "Show total": "Gesamt anzeigen",
  "Total found": "Insgesamt gefunden",
  "{n} fixed": "{n} behoben",
  "{n} still open": "{n} noch offen",
  "{n} total": "{n} gesamt",
  "Up to {date}": "Bis {date}",
  "Up to {date}: {fixed} fixed, {open} still open": "Bis {date}: {fixed} behoben, {open} noch offen",
  "Bugs fixed and still open, week by week": "Behobene und noch offene Bugs, Woche für Woche",
  // the Report's charts and their filters
  "Open questions by priority": "Offene Fragen nach Priorität",
  "On confirmed requirements": "Bei bestätigten Anforderungen",
  "On drafts": "Bei Entwürfen",
  "Open questions by priority, on confirmed requirements and on drafts":
    "Offene Fragen nach Priorität, bei bestätigten Anforderungen und bei Entwürfen",
  "{n} ({c} on confirmed)": "{n} ({c} bei bestätigten)",
  "Bug priorities": "Bug-Prioritäten",
  "Question priorities": "Fragen-Prioritäten",
  "Previous page": "Vorherige Seite",
  "Next page": "Nächste Seite",
  "Page {n} of {m}": "Seite {n} von {m}",
  "Fixed in the last 30 days": "In den letzten 30 Tagen behoben",
  "No bug has been closed yet.": "Noch kein Bug wurde geschlossen.",
  "Known bugs": "Bekannte Bugs",
  "{n} bugs": "{n} Bugs",
  "No bugs found.": "Keine Bugs gefunden.",
  "No known bugs yet.": "Noch keine bekannten Bugs.",
  "This browser cannot write to the repository. Run this command, then `sync`:":
    "Dieser Browser kann nicht ins Repository schreiben. Führe diesen Befehl aus, dann `sync`:",
  "Choose the requirements folder, the one holding _map.json.":
    "Wähle den Anforderungsordner, der _map.json enthält.",
  "Design OOP": "Design OOP",
  "due {date}": "fällig {date}",
  "Roadmap": "Roadmap",
  "milestones": "Meilensteine",
  "rows": "Zeilen",
  "next {ms} · due {date}": "nächster {ms} · fällig {date}",
  "{n} planned": "{n} geplant",
  "View": "Ansicht",
  "Plan": "Plan",
  "Versions": "Versionen",
  "Horizons": "Horizonte",
  "Shipped": "Ausgeliefert",
  "releases": "Releases",
  "release": "Release",
  "first commit": "erster Commit",
  "last commit": "letzter Commit",
  "No note in ROADMAP.md for this item.": "Keine Notiz in ROADMAP.md zu diesem Eintrag.",
  "Nothing planned on this version yet.": "Für diese Version ist noch nichts geplant.",
  "Open in TODO.md": "Offen in TODO.md",
  "Now": "Jetzt",
  "Next": "Als Nächstes",
  "Later": "Später",
  "being worked on": "in Arbeit",
  "queued, not started": "eingereiht, nicht begonnen",
  "parked behind a condition": "hinter einer Bedingung geparkt",
  "open": "offen",
  "nothing here": "nichts hier",
  "unpark:": "reaktivieren:",
  "Add milestones with due dates or bars in _planning.json.":
    "Füge Meilensteine mit Fälligkeitsdatum oder Balken in _planning.json hinzu.",
  "bars": "Balken",
  "lanes": "Bahnen",
  "today": "heute",
  "Add `bars` with start/end dates to _planning.json for the timeline view.":
    "Füge `bars` mit Start- und Enddatum in _planning.json für die Zeitleiste hinzu.",
  "{a}/{b} green": "{a}/{b} grün",
  "{n} exempt": "{n} ausgenommen",
  "Exempt": "Ausgenommen",
  "not confirmed": "nicht bestätigt",
  "not implemented": "nicht implementiert",
  "not tested": "nicht getestet",
  "open question": "offene Frage",
  "drift": "Drift",
  "Requirements not green on every axis — confirmed, implemented, tested, no open question, no drift.":
    "Anforderungen, die nicht auf jeder Achse grün sind — bestätigt, implementiert, getestet, "
    + "keine offene Frage, kein Drift.",
  "{a}/{b} files clean": "{a}/{b} Dateien sauber",
  "Requirements green on every axis — confirmed, implemented, tested, no open question, no drift":
    "Anforderungen, die auf jeder Achse grün sind — bestätigt, implementiert, getestet, keine offene Frage, kein Drift",
  "Source files with no OOP or house-standard candidate — advisory, never part of the gate":
    "Quelldateien ohne OOP- oder Hausstandard-Kandidat — beratend, nie Teil des Gates",
  "Map": "Karte",
  "Problems": "Probleme",
  "Spec": "Spezifikation",
  "Commands": "Befehle",
  "Author": "Verfassen",
  "Build": "Umsetzen",
  "Read": "Lesen",
  "writing and evolving a requirement": "eine Anforderung schreiben und weiterentwickeln",
  "turning it into code, and proving it": "sie in Code umsetzen und nachweisen",
  "asking the corpus questions": "dem Korpus Fragen stellen",
  "Every verb the engine exposes, generated from its own command registry.":
    "Jedes Verb, das die Engine anbietet, erzeugt aus ihrem eigenen Befehlsregister.",
  "No command list in this map.": "Diese Karte enthält keine Befehlsliste.",
  "Regenerate it with a current engine — `reqmap.py sync` writes the command reference into _map.json.":
    "Erzeuge sie mit einer aktuellen Engine neu — `reqmap.py sync` schreibt die Befehlsreferenz in _map.json.",
  "Explorer": "Explorer",
  "Findings": "Befunde",
  "{n} members bound": "{n} Mitglieder gebunden",
  "Level": "Ebene",
  "Status": "Status",
  "has open question": "hat offene Frage",
  "expand all": "alle aufklappen",
  "collapse all": "alle zuklappen",
  "{shown} of {total} shown": "{shown} von {total} angezeigt",
  "· no hierarchy in this map — flat list": "· keine Hierarchie in dieser Karte — flache Liste",
  "No requirement matches these filters.": "Keine Anforderung passt zu diesen Filtern.",
  "No requirement selected.": "Keine Anforderung ausgewählt.",
  "Links — traceability": "Verknüpfungen — Rückverfolgbarkeit",
  "Needed by": "Benötigt von",
  "Needs": "Benötigt",
  "satisfies (up)": "erfüllt (nach oben)",
  "satisfied by (down)": "erfüllt durch (nach unten)",
  "depends on (out)": "hängt ab von (ausgehend)",
  "used by (in)": "verwendet von (eingehend)",
  "— top of the trace": "— Spitze der Rückverfolgung",
  "— nothing decomposes this": "— nichts zerlegt dies",
  "— no outgoing dependency": "— keine ausgehende Abhängigkeit",
  "— nothing depends on this": "— nichts hängt hiervon ab",
  "Open questions — verify intent": "Offene Fragen — Absicht prüfen",
  "system + architecture · {n} code-level hidden":
    "System + Architektur · {n} auf Code-Ebene ausgeblendet",
  "open verify-intent questions": "offene Fragen zur Absichtsprüfung",
  "No open questions.": "Keine offenen Fragen.",
  ["Every requirement's Verify-intent section is either empty or still carries the authored "
    + "placeholder, which the engine does not count as a finding either."]:
    "Der Abschnitt Verify-intent jeder Anforderung ist entweder leer oder enthält noch den "
    + "Platzhalter der Vorlage, den auch die Engine nicht als Befund zählt.",
  "{n} open question(s) across {m} requirement(s)": "{n} offene Frage(n) in {m} Anforderung(en)",
  ["Answer it: fold the answer into the Description and delete the bullet, or keep it under the "
    + "question as `*Answer (YYYY-MM-DD):* …`."]:
    "Beantworte sie: Übernimm die Antwort in die Description und lösche den Punkt, oder "
    + "behalte sie unter der Frage als `*Answer (YYYY-MM-DD):* …`.",
  "System Map": "Systemkarte",
  "Req→Code": "Anf.→Code",
  "Dependencies": "Abhängigkeiten",
  "Risk": "Risiko",
  "Why — Intent": "Warum — Absicht",
  "Description": "Beschreibung",
  "Cases": "Fälle",
  "Where — Members in code": "Wo — Mitglieder im Code",
  "Depends on": "Hängt ab von",
  "depends on": "hängt ab von",
  "level": "Ebene",
  "milestone": "Meilenstein",
  "Used by": "Verwendet von",
  "Risk — recommended action": "Risiko — empfohlene Maßnahme",
  "Open bugs": "Offene Bugs",
  "History — contract revisions": "Verlauf — Vertragsrevisionen",
  "unavailable": "nicht verfügbar",
  "revision(s) over": "Revision(en) in",
  "commit(s)": "Commit(s)",
  "working tree: the contract differs from": "Arbeitsverzeichnis: der Vertrag weicht ab von",
  "trail ends at": "der Verlauf endet bei",
  "the file was created here": "die Datei wurde hier angelegt",
  "this id is not in the file before it": "die ID steht davor nicht in der Datei",
  "deleted in the same commit": "im selben Commit gelöscht",
  "Open full spec": "Vollständige Spezifikation öffnen",
  "center & highlight in the map": "in der Karte zentrieren und hervorheben",
  "close": "schließen",
  "created": "erstellt",
  "updated": "aktualisiert",
  "normative": "normativ",
  "= tests": "= Tests",
  "(satisfied-by other requirements — no direct code)":
    "(durch andere Anforderungen erfüllt — kein direkter Code)",
  "(no members found — orphan)": "(keine Mitglieder gefunden — verwaist)",
  "(not linked to code yet — not enforced at this status)":
    "(noch nicht mit Code verknüpft — bei diesem Status nicht erzwungen)",
  "All": "Alle",
  "Errors": "Fehler",
  "Warnings": "Warnungen",
  "Questions": "Fragen",
  "ASKED": "GEFRAGT",
  "No open questions here.": "Hier keine offenen Fragen.",
  "Open requirement": "Anforderung öffnen",
  "Close": "Schließen",
  "High": "Hoch",
  "Medium": "Mittel",
  "Low": "Niedrig",
  "no high priority question": "keine Frage mit hoher Priorität",
  "{n} high priority open": "{n} mit hoher Priorität offen",
  "Report": "Bericht",
  "Summary": "Zusammenfassung",
  "How it was checked": "Wie geprüft wurde",
  "Results in numbers": "Ergebnisse in Zahlen",
  "Problem types": "Problemarten",
  "Top 10 questions": "Top-10-Fragen",
  "Recommendations": "Empfehlungen",
  "not measured": "nicht gemessen",
  "open bugs": "offene Bugs",
  "fixed bugs": "behobene Bugs",
  "High questions": "Fragen mit hoher Priorität",
  "Medium questions": "Fragen mit mittlerer Priorität",
  "Low questions": "Fragen mit niedriger Priorität",
  "requirements with no code": "Anforderungen ohne Code",
  "requirements with no test": "Anforderungen ohne Test",
  "unproven cases": "unbewiesene Fälle",
  "confirmed, no implements": "bestätigt, ohne implements",
  "draft, no implements": "Entwurf, ohne implements",
  "code, no tested-by": "mit Code, ohne tested-by",
  "cases with no verifies": "Fälle ohne verifies",
  "dangling tags": "verwaiste Tags",
  "Dangling tags (RM001)": "Verwaiste Tags (RM001)",
  "Confirmed, no implements": "Bestätigt, ohne implements",
  "Draft, no implements": "Entwurf, ohne implements",
  "Drift": "Drift",
  "Requirements with a High question": "Anforderungen mit einer Frage hoher Priorität",
  "Code, no tested-by": "Mit Code, ohne tested-by",
  "Cases with no verifies": "Fälle ohne verifies",
  "Tests that cannot fail": "Tests, die nicht fehlschlagen können",
  "Health {s}/100: {a} of {b} requirements green.":
    "Zustand {s}/100: {a} von {b} Anforderungen sind grün.",
  "{a} of {b} live requirements are confirmed.":
    "{a} von {b} aktiven Anforderungen sind bestätigt.",
  "Open: bugs {bugs}, High questions {high}, missing trace tags {tags}.":
    "Offen: Bugs {bugs}, Fragen mit hoher Priorität {high}, fehlende Trace-Tags {tags}.",
  "The largest open item: {x}.": "Der größte offene Punkt: {x}.",
  "Nothing is open.": "Nichts ist offen.",
  "Map written {at} on branch {b}, engine {e}.":
    "Karte geschrieben {at} auf Branch {b}, Engine {e}.",
  "{r} requirements and {f} tagged files read.":
    "{r} Anforderungen und {f} getaggte Dateien gelesen.",
  "Gate link sync: every tag names a requirement (RM001).":
    "Gate-Link-Sync: jedes Tag nennt eine Anforderung (RM001).",
  "Drift lock: a confirmed contract changed since the lock.":
    "Drift-Lock: ein bestätigter Vertrag hat sich seit dem Lock geändert.",
  "Test links: `implements:`, `tested-by:` and `# verifies:` tags.":
    "Testverknüpfungen: die Tags `implements:`, `tested-by:` und `# verifies:`.",
  "`clarify`: questions read from each requirement's own text.":
    "`clarify`: Fragen, gelesen aus dem eigenen Text jeder Anforderung.",
  "Bug files: the open and fixed bugs the repository keeps.":
    "Bug-Dateien: die offenen und behobenen Bugs, die das Repository führt.",
  "Nothing is open: no recommendation.": "Nichts ist offen: keine Empfehlung.",
  "tags name no requirement (RM001): fix the id or remove the tag; `gate` lists each line":
    "Tags nennen keine Anforderung (RM001): korrigiere die ID oder entferne das Tag; `gate` listet jede Zeile",
  "confirmed requirements have no code: tag it with `# implements: ID`, or set them back to draft":
    "bestätigte Anforderungen haben keinen Code: tagge ihn mit `# implements: ID` oder setze sie zurück auf Entwurf",
  "requirements changed since the lock: re-check their code, then `sync --accept-drift \"reason\"`":
    "Anforderungen haben sich seit dem Lock geändert: prüfe ihren Code erneut, dann `sync --accept-drift \"Grund\"`",
  "High questions are open: answer each in its requirement's Description or Cases":
    "Fragen mit hoher Priorität sind offen: beantworte jede in der Description oder den Cases ihrer Anforderung",
  "requirements have code but no test: tag the test with `# tested-by: ID`":
    "Anforderungen haben Code, aber keinen Test: tagge den Test mit `# tested-by: ID`",
  "cases are not proven by a test: add `# verifies: ID#CASE-N` on the test that proves each":
    "Fälle sind durch keinen Test bewiesen: setze `# verifies: ID#CASE-N` auf den Test, der jeden beweist",
  "P0/P1 bugs are open: fix them, then `sync --fix ID`":
    "P0/P1-Bugs sind offen: behebe sie, dann `sync --fix ID`",
  "Medium questions are open: read them once the High ones are answered":
    "Fragen mit mittlerer Priorität sind offen: lies sie, sobald die hohen beantwortet sind",
  "A word on a list matched. Often not a real gap; read it when you have time.":
    "Ein Wort aus einer Liste hat gepasst. Oft keine echte Lücke; lies es, wenn du Zeit hast.",
  "Review": "Zu prüfen",
  "{n} only await confirmation — see Review.": "{n} warten nur auf Bestätigung — siehe Zu prüfen.",
  "gate passes": "Gate bestanden",
  "gate blocks the build — {n} error": "Gate blockiert den Build — {n} Fehler",
  "Nothing to fix.": "Nichts zu beheben.",
  "Nothing in this tab.": "Nichts in diesem Tab.",
  "The gate reports no errors, warnings or review items for this registry.":
    "Das Gate meldet für dieses Register keine Fehler, Warnungen oder Prüfpunkte.",
  "Other tabs may still have open items.": "Andere Tabs können noch offene Punkte haben.",
  "done": "erledigt",
  "progress": "in Arbeit",
  "draft": "Entwurf",
  "planned": "geplant",
  // report, audit depth  (REQ-VIEWER-1145)
  "{n} requirements": "{n} Anforderungen",
  "Export Markdown": "Als Markdown exportieren",
  "Deliverables": "Ergebnisse",
  "Engine": "Engine",
  "Branch": "Branch",
  "Audit": "Audit",
  "Main conclusions:": "Wichtigste Schlussfolgerungen:",
  "of planned requirements read by the audit ({a} of {b})":
    "der geplanten Anforderungen vom Audit gelesen ({a} von {b})",
  "questions for requirement owners": "Fragen an die Verantwortlichen der Anforderungen",
  "requirements with code, no tested-by": "Anforderungen mit Code, ohne tested-by",
  "{a} of {b} planned requirements read ({p}%)":
    "{a} von {b} geplanten Anforderungen gelesen ({p} %)",
  "band {band}.": "Band {band}.",
  "{n} open bugs.": "{n} offene Bugs.",
  "{n} questions for requirement owners": "{n} Fragen an die Verantwortlichen der Anforderungen",
  "on {m} requirements: {h} High, {md} Medium, {l} Low.":
    "zu {m} Anforderungen: {h} hoch, {md} mittel, {l} niedrig.",
  "{n} audit findings: {k}": "{n} Audit-Befunde: {k}",
  "on {m} requirements.": "zu {m} Anforderungen.",
  "{n} requirements have code but no tested-by":
    "{n} Anforderungen haben Code, aber kein tested-by",
  "mostly tagging gaps when tier A dominates.": "meist fehlende Tags, wenn Stufe A überwiegt.",
  "{n} confirmed requirements have no code": "{n} bestätigte Anforderungen haben keinen Code",
  "all requirements": "alle Anforderungen",
  "all": "alle",
  "requirements": "Anforderungen",
  "Read by the audit": "Vom Audit gelesen",
  "Agreement between runs": "Übereinstimmung zwischen Läufen",
  "Audit precision": "Präzision des Audits",
  "Audit findings": "Audit-Befunde",
  "Fixed bugs": "Behobene Bugs",
  "{n} on {m} requirements ({h} High, {md} Medium, {l} Low)":
    "{n} zu {m} Anforderungen ({h} hoch, {md} mittel, {l} niedrig)",
  "Dangling tags": "Verwaiste Tags",
  "Code files with a tag": "Codedateien mit Tag",
  "Production files watched for drift": "Produktionsdateien unter Drift-Überwachung",
  "Health score": "Zustandswert",
  "{s} ({a} of {b} requirements green)": "{s} ({a} von {b} Anforderungen grün)",
  "Contents": "Inhalt",
  "Paths are relative to the requirements folder; keep them in the repository, not in a temporary folder.":
    "Pfade sind relativ zum Anforderungsordner; behalte sie im Repository, nicht in einem temporären Ordner.",
  "this page as Markdown (Export Markdown)": "diese Seite als Markdown (Als Markdown exportieren)",
  "this page as PDF (Export PDF)": "diese Seite als PDF (Als PDF exportieren)",
  "the graph the map and this page read": "der Graph, den die Karte und diese Seite lesen",
  "the map as text": "die Karte als Text",
  "the open findings, per requirement": "die offenen Befunde, je Anforderung",
  "the audit session: plan, reads, rates": "die Audit-Sitzung: Plan, Lesungen, Raten",
  "the bug files, one per module": "die Bug-Dateien, eine je Modul",
  "Map written {at}.": "Karte geschrieben {at}.",
  "Engine {e}.": "Engine {e}.",
  "Branch {b}.": "Branch {b}.",
  "An audit read {a} of the {b} planned requirements.":
    "Ein Audit hat {a} der {b} geplanten Anforderungen gelesen.",
  "Audit session: {a} of {b} planned requirements read (ranked by risk, plus a random sample), band {band}.":
    "Audit-Sitzung: {a} von {b} geplanten Anforderungen gelesen (nach Risiko geordnet, plus "
    + "eine Zufallsstichprobe), Band {band}.",
  "audit findings": "Audit-Befunde",
  "code files with a tag": "Codedateien mit Tag",
  "Audit finding": "Audit-Befund",
  "tested-by suggestion, tier A (a test already names it)":
    "tested-by-Vorschlag, Stufe A (ein Test nennt sie bereits)",
  "tested-by suggestion, tier B (a test is paired by name)":
    "tested-by-Vorschlag, Stufe B (ein Test passt dem Namen nach)",
  "tested-by suggestion, tier C (no test found)":
    "tested-by-Vorschlag, Stufe C (kein Test gefunden)",
  "Same text under two ids": "Gleicher Text unter zwei IDs",
  "Confirmed with a title and no clause": "Bestätigt, mit Titel und ohne Klausel",
  "Design rule": "Designregel",
  ["audit findings say the code does not do what a clause says: confirm each with a "
    + "reproduction, then fix it or file a bug"]:
    "Audit-Befunde sagen, dass der Code nicht tut, was eine Klausel sagt: bestätige jeden mit "
    + "einer Reproduktion, dann behebe ihn oder lege einen Bug an",
  "requirements have a test that already names them: add the `# tested-by: ID` tag the suggestion gives":
    "Anforderungen haben einen Test, der sie bereits nennt: füge das `# tested-by: ID`-Tag aus dem Vorschlag hinzu",
  "requirements have code but no test: tag the test with `# tested-by: ID`, or write one":
    "Anforderungen haben Code, aber keinen Test: tagge den Test mit `# tested-by: ID` oder schreibe einen",
  "audit findings say a test cannot fail when the code is wrong: strengthen those tests first":
    "Audit-Befunde sagen, dass ein Test nicht fehlschlagen kann, wenn der Code falsch ist: "
    + "verstärke zuerst diese Tests",
  ["tagged tests cannot fail: they assert nothing, a constant, or a value against itself; "
    + "assert the behaviour, or drop the `# verifies:` tag"]:
    "getaggte Tests können nicht fehlschlagen: sie prüfen nichts, eine Konstante oder einen "
    + "Wert gegen sich selbst; prüfe das Verhalten oder entferne den `# verifies:`-Tag",
  "requirements repeat another's text word for word: merge or retire one of each pair":
    "Anforderungen wiederholen wörtlich den Text einer anderen: führe jedes Paar zusammen oder lege eine davon still",
  "confirmed requirements have a title and no clause: write the clause or set them back to draft":
    "bestätigte Anforderungen haben einen Titel und keine Klausel: schreibe die Klausel oder "
    + "setze sie zurück auf Entwurf",
  "places break the repository's own design rules: see each rule's list under Problem types":
    "Stellen verletzen die eigenen Designregeln des Repositorys: siehe die Liste jeder Regel unter Problemarten",
  // exports (REQ-VIEWER-1151, REQ-VIEWER-1152)
  "Export XLSX": "Als XLSX exportieren",
  "Requirement": "Anforderung",
  "Question": "Frage",
  "Answer options": "Antwortmöglichkeiten",
  "Open questions": "Offene Fragen",
  "{n} questions": "{n} Fragen",
  "Design": "Design",
  "{n} findings": "{n} Befunde",
  // audit page, a missing id, a chart with no peak
  "No audit session in this map.":
    "Keine Audit-Sitzung in dieser Karte.",
  "Band":
    "Einstufung",
  "reviewed {a} of {b}":
    "{a} von {b} gelesen",
  "{n} entries in _audit.json are not counted":
    "{n} Einträge in _audit.json werden nicht gezählt",
  "Set":
    "Auswahl",
  "State":
    "Stand",
  "Runs":
    "Läufe",
  "Audit session":
    "Audit-Sitzung",
  "plan {d} · seed {s} · {r} ranked + {n} random":
    "Plan {d} · Seed {s} · {r} nach Risiko + {n} zufällige",
  "Copilot precision":
    "Copilot-Präzision",
  "Miss rate":
    "Übersehensquote",
  "Agreement":
    "Übereinstimmung",
  "not in this map":
    "nicht in dieser Karte",
  "{fixed} fixed, {open} still open.":
    "{fixed} behoben, {open} noch offen.",
};

/* The CLI's description of itself, as in COMMAND_RO. Flags stay literal. */
export const COMMAND_DE = {  // implements: REQ-VIEWER-964
  "init":
    "Erster Lauf: legt requirements/ und .reqmapignore an, falls sie fehlen, zieht "
    + "Entwurfsanforderungen aus vorhandenem Code, baut Lock und Karte und gibt die nächsten "
    + "Schritte aus. Idempotent.",
  "new":
    "Veraltet, entfällt in v8.0.0: schreibe die Anforderungsdatei direkt oder bitte den "
    + "Assistenten darum. Bis dahin legt es aus der Vorlage ein Gerüst für eine neue Anforderung "
    + "an; mit --from-todo und --id füllt es sie aus einem Eintrag in TODO.md vor.",
  "clarify":
    "Fragt, was die Anforderung offen lässt: Begriffe ohne messbare Schwelle, Zahlen ohne "
    + "Einheit, unbegrenzte Mengen, Klauseln ohne Fall, fehlender Fehlerpfad. Liest nur, endet "
    + "immer mit 0.",
  "gate":
    "Das vollständige Urteil: Tag-Verknüpfungen, Drift, Testverknüpfung, dann Lesbarkeit der "
    + "Anforderungen und Aktualität der committeten Karte. Meldet nur.",
  "sync":
    "Baut alles Abgeleitete neu: Lock, Karte, Befund-Digest, Regionen der Präsentationsseite. "
    + "--accept-drift, wenn sich ein bestätigter Vertrag wirklich geändert hat.",
};
