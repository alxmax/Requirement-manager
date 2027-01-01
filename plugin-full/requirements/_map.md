---
engine: 2026-12-31.7
nodes: 465
edges: 139
---

# Requirement Map

## System Map

_Capabilities grouped by area; thick border = bus; arrows = `depends_on`. Edges into the bus/hubs are hidden (the Dependency Map shows area-level coupling)._

```mermaid
graph LR
  subgraph sg_ARCH["ARCH"]
    ARCH_ACVERIFY_019["Per-criterion test coverage<br><small>ARCH-ACVERIFY-019</small>"]
    ARCH_ADOPT_075["Adoption before the whole tree is tagged<br><small>ARCH-ADOPT-075</small>"]
    ARCH_ATOMICITY_049["Statement atomicity<br><small>ARCH-ATOMICITY-049</small>"]
    ARCH_AUDIT_065["One report of everything the engine can discover<br><small>ARCH-AUDIT-065</small>"]
    ARCH_AUDITRUN_076["An audit is a recorded session<br><small>ARCH-AUDITRUN-076</small>"]
    ARCH_BUGS_078["Known bugs are listed by module<br><small>ARCH-BUGS-078</small>"]
    ARCH_CANDIDATES_009["What 'init' reads before it drafts<br><small>ARCH-CANDIDATES-009</small>"]
    ARCH_CHECK_006["The gate<br><small>ARCH-CHECK-006</small>"]
    ARCH_CLARIFY_062["Questions a requirement has not answered<br><small>ARCH-CLARIFY-062</small>"]
    ARCH_CMDREGISTRY_033["CLI command registry + generated integration artifacts<br><small>ARCH-CMDREGISTRY-033</small>"]
    ARCH_CONFIG_060["Per-repo configuration file<br><small>ARCH-CONFIG-060</small>"]
    ARCH_CONTEXT_048["Consolidated Context section<br><small>ARCH-CONTEXT-048</small>"]
    ARCH_COVERAGE_029["Untagged-code coverage signal<br><small>ARCH-COVERAGE-029</small>"]
    ARCH_CUSTOMTRACE_077["A repository describes its own trace convention<br><small>ARCH-CUSTOMTRACE-077</small>"]
    ARCH_DECOMPOSE_050["Clause decomposition scaffold<br><small>ARCH-DECOMPOSE-050</small>"]
    ARCH_DESIGN_061["Advisory design review<br><small>ARCH-DESIGN-061</small>"]
    ARCH_DIAGRAM_084["A requirement can carry a small drawing<br><small>ARCH-DIAGRAM-084</small>"]
    ARCH_DOCBUNDLE_026["Untagged doc-bundle warning<br><small>ARCH-DOCBUNDLE-026</small>"]
    ARCH_DOCCLAIMS_071["Corpus counts a document states about itself<br><small>ARCH-DOCCLAIMS-071</small>"]
    ARCH_DRIFT_003["Contract hashing & lock<br><small>ARCH-DRIFT-003</small>"]
    ARCH_DRIFTIMPACT_035["Drift blast-radius: name dependents<br><small>ARCH-DRIFTIMPACT-035</small>"]
    ARCH_EVIDENCE_081["The page can carry the code and the tests behind each requirement<br><small>ARCH-EVIDENCE-081</small>"]
    ARCH_EXTRACT_008["Legacy extraction<br><small>ARCH-EXTRACT-008</small>"]
    ARCH_FANOUT_052["Hierarchy breadth<br><small>ARCH-FANOUT-052</small>"]
    ARCH_FINDINGS_010["Open-findings report<br><small>ARCH-FINDINGS-010</small>"]
    ARCH_GITRUN_067["Talking to git<br><small>ARCH-GITRUN-067</small>"]
    ARCH_HEALTH_017["Corpus health snapshot<br><small>ARCH-HEALTH-017</small>"]
    ARCH_IMPLEMENT_063["The brief for implementing a requirement<br><small>ARCH-IMPLEMENT-063</small>"]
    ARCH_INIT_012["First-use bootstrap<br><small>ARCH-INIT-012</small>"]
    ARCH_LEVEL_051["Specification level<br><small>ARCH-LEVEL-051</small>"]
    ARCH_LEVELRETROFIT_066["Giving an existing corpus the three rungs<br><small>ARCH-LEVELRETROFIT-066</small>"]
    ARCH_LINT_014["Requirement readability linter<br><small>ARCH-LINT-014</small>"]
    ARCH_LINTCHECKS_025["Readability & scope checks<br><small>ARCH-LINTCHECKS-025</small>"]
    ARCH_MAP_007["Requirement graph (_map.json)<br><small>ARCH-MAP-007</small>"]
    ARCH_MAPDIAGRAMS_055["Mermaid diagrams (_map.md)<br><small>ARCH-MAPDIAGRAMS-055</small>"]
    ARCH_MAPSTAMP_079["A map says which build it is and how it opens<br><small>ARCH-MAPSTAMP-079</small>"]
    ARCH_MCP_073["Serving the engine over MCP<br><small>ARCH-MCP-073</small>"]
    ARCH_MEMBERDRIFT_027["Reverse-direction member drift<br><small>ARCH-MEMBERDRIFT-027</small>"]
    ARCH_MUTATION_080["Requirement-linked mutation testing<br><small>ARCH-MUTATION-080</small>"]
    ARCH_NEW_004["Scaffold a requirement<br><small>ARCH-NEW-004</small>"]
    ARCH_NEXT_013["What-should-I-do-next report<br><small>ARCH-NEXT-013</small>"]
    ARCH_OPENPAGE_083["One command opens the review, and a yes is written by the engine<br><small>ARCH-OPENPAGE-083</small>"]
    ARCH_ORPHANCODE_034["Orphan-code warning<br><small>ARCH-ORPHANCODE-034</small>"]
    ARCH_PARSE_001["Requirement reading<br><small>ARCH-PARSE-001</small>"]
    ARCH_PIPE_046["A closed output pipe ends a command quietly<br><small>ARCH-PIPE-046</small>"]
    ARCH_PLANDRIFT_069["Plan items whose code has moved on without them<br><small>ARCH-PLANDRIFT-069</small>"]
    ARCH_PROMOTE_011["Confirmation is a human's answer, and an edit takes it back<br><small>ARCH-PROMOTE-011</small>"]
    ARCH_PROMOTE_TODO_001["Promote a TODO item into a requirement draft<br><small>ARCH-PROMOTE-TODO-001</small>"]
    ARCH_PROSE_024["Prose capability classification & drafting<br><small>ARCH-PROSE-024</small>"]
    ARCH_PYFLOOR_040["Declared Python support floor<br><small>ARCH-PYFLOOR-040</small>"]
    ARCH_REGISTRYLAG_035["Registry-lag signal — commits since the requirements dir was last touched<br><small>ARCH-REGISTRYLAG-035</small>"]
    ARCH_RELEASE_072["Releasing from the plan<br><small>ARCH-RELEASE-072</small>"]
    ARCH_REPRO_041["Committed build artifacts stay re-derivable<br><small>ARCH-REPRO-041</small>"]
    ARCH_RETIRE_064["Taking a requirement out of service<br><small>ARCH-RETIRE-064</small>"]
    ARCH_REVIEW_022["AI requirement-quality review (deterministic plan + advisory pass)<br><small>ARCH-REVIEW-022</small>"]
    ARCH_REVIEWUI_082["The viewer opens on what needs a person<br><small>ARCH-REVIEWUI-082</small>"]
    ARCH_ROADMAP_038["Roadmap coherence signals<br><small>ARCH-ROADMAP-038</small>"]
    ARCH_RULES_059["The gate rule registry<br><small>ARCH-RULES-059</small>"]
    ARCH_SCAN_002["Member discovery<br><small>ARCH-SCAN-002</small>"]
    ARCH_SCANCACHE_023["Opt-in scan cache<br><small>ARCH-SCANCACHE-023</small>"]
    ARCH_SEARCH_036["Free-text requirement search<br><small>ARCH-SEARCH-036</small>"]
    ARCH_SECTIONS_068["Reading a requirement's sections<br><small>ARCH-SECTIONS-068</small>"]
    ARCH_SELFGATE_039["This repo's own gate wiring<br><small>ARCH-SELFGATE-039</small>"]
    ARCH_SHOW_015["Single-requirement dossier<br><small>ARCH-SHOW-015</small>"]
    ARCH_SIMILAR_016["Duplicate-capability detector<br><small>ARCH-SIMILAR-016</small>"]
    ARCH_SITE_026["Generate & maintain a project presentation page<br><small>ARCH-SITE-026</small>"]
    ARCH_STALEENGINE_043["Stale vendored engine, reported in CI<br><small>ARCH-STALEENGINE-043</small>"]
    ARCH_SUGGESTVERIFIES_047["Suggest per-criterion 'verifies:' tags<br><small>ARCH-SUGGESTVERIFIES-047</small>"]
    ARCH_TESTLINK_018["Test-link integrity check<br><small>ARCH-TESTLINK-018</small>"]
    ARCH_TESTRESULT_085["The last test run is read case by case<br><small>ARCH-TESTRESULT-085</small>"]
    ARCH_TRACE_020["Upstream traceability<br><small>ARCH-TRACE-020</small>"]
    ARCH_TRACKED_042["Untracked members reported<br><small>ARCH-TRACKED-042</small>"]
    ARCH_TRANSLATE_044["Reading a cached requirement translation into the map<br><small>ARCH-TRANSLATE-044</small>"]
    ARCH_UNREADABLE_070["Source files the scan cannot decode<br><small>ARCH-UNREADABLE-070</small>"]
    ARCH_UNSCANNEDTAG_045["Tags in unscanned file types reported<br><small>ARCH-UNSCANNEDTAG-045</small>"]
    ARCH_VIEWER_007["Self-contained HTML map viewer<br><small>ARCH-VIEWER-007</small>"]
    ARCH_VIEWERFILE_074["The viewer ships as one self-contained HTML file<br><small>ARCH-VIEWERFILE-074</small>"]
    ARCH_VLEVEL_037["Verification levels<br><small>ARCH-VLEVEL-037</small>"]
  end
  subgraph sg_REQ["REQ"]
    REQ_ACVERIFY_821["Mapping verifies tags to labelled criteria<br><small>REQ-ACVERIFY-821</small>"]
    REQ_ACVERIFY_822["When per-criterion coverage stays silent<br><small>REQ-ACVERIFY-822</small>"]
    REQ_ACVERIFY_823["Emitting clauses, covered and gap on the map<br><small>REQ-ACVERIFY-823</small>"]
    REQ_DANGLINGVERIFY_1009["A verifies tag that points at nothing<br><small>REQ-DANGLINGVERIFY-1009</small>"]
    REQ_WATCH_1092["Watch the files a change already touched<br><small>REQ-WATCH-1092</small>"]
    REQ_PROPOSE_1093["The agent proposes a draft and a person confirms it<br><small>REQ-PROPOSE-1093</small>"]
    REQ_EXTREPO_1094["The gate runs on a repository that is not this one<br><small>REQ-EXTREPO-1094</small>"]
    REQ_SURFACE_1095["The six verbs stay, and pip installs the same engine<br><small>REQ-SURFACE-1095</small>"]
    REQ_ATOMICITY_824["One obligation per clause, with an advisory length backstop<br><small>REQ-ATOMICITY-824</small>"]
    REQ_ATOMICITY_825["statement-size measures length, not atomicity<br><small>REQ-ATOMICITY-825</small>"]
    REQ_AUDIT_970["Every discovery pass, one report, one exit code<br><small>REQ-AUDIT-970</small>"]
    REQ_AUDIT_971["An exemption nobody justified is itself a finding<br><small>REQ-AUDIT-971</small>"]
    REQ_AUDIT_972["Whether the corpus has a shape at all<br><small>REQ-AUDIT-972</small>"]
    REQ_AUDIT_973["Sync says what it found<br><small>REQ-AUDIT-973</small>"]
    REQ_RELEVEL_997["The tail names a move that was only half made<br><small>REQ-RELEVEL-997</small>"]
    REQ_RELEVEL_1215["A group nobody described is named in plain words<br><small>REQ-RELEVEL-1215</small>"]
    REQ_AUDITRUN_1105["The plan is fixed before the first review<br><small>REQ-AUDITRUN-1105</small>"]
    REQ_AUDITRUN_1106["Findings and decisions are recorded in one file<br><small>REQ-AUDITRUN-1106</small>"]
    REQ_AUDITRUN_1107["The report gives every rate as k/n with its interval<br><small>REQ-AUDITRUN-1107</small>"]
    REQ_AUDITRUN_1108["The map shows the audit, and the server stays read-only<br><small>REQ-AUDITRUN-1108</small>"]
    REQ_AUDITRUN_1109["The review dossier carries the method<br><small>REQ-AUDITRUN-1109</small>"]
    REQ_BUGS_1116["A bug file is a heading and tables<br><small>REQ-BUGS-1116</small>"]
    REQ_BUGS_1148["A file's heading names its module, and a named section is skipped<br><small>REQ-BUGS-1148</small>"]
    REQ_BUGS_1117["The map carries each repository's own bugs<br><small>REQ-BUGS-1117</small>"]
    REQ_BUGS_1118["The gate reads the list and does not judge it<br><small>REQ-BUGS-1118</small>"]
    REQ_BUGS_1119["'sync --bug' adds one row<br><small>REQ-BUGS-1119</small>"]
    REQ_BUGS_1149["'sync --bug' refuses what it cannot write safely<br><small>REQ-BUGS-1149</small>"]
    REQ_BUGS_1120["'ask --bugs' lists them by module<br><small>REQ-BUGS-1120</small>"]
    REQ_BUGS_1121["The Bugs tab groups by module<br><small>REQ-BUGS-1121</small>"]
    REQ_BUGS_1122["The tab adds a bug to the repository<br><small>REQ-BUGS-1122</small>"]
    REQ_BUGS_1123["The tab exports what it shows<br><small>REQ-BUGS-1123</small>"]
    REQ_BUGS_1126["'sync --bug' writes in the file's own shape<br><small>REQ-BUGS-1126</small>"]
    REQ_BUGS_1127["'sync --fix' closes one bug<br><small>REQ-BUGS-1127</small>"]
    REQ_BUGS_1150["'sync --fix' refuses what it cannot close exactly<br><small>REQ-BUGS-1150</small>"]
    REQ_BUGS_1128["A commit closes the bug it names<br><small>REQ-BUGS-1128</small>"]
    REQ_BUGS_1129["The map shows what was fixed<br><small>REQ-BUGS-1129</small>"]
    REQ_BUGS_1131["A requirement shows the open bugs that name it<br><small>REQ-BUGS-1131</small>"]
    REQ_BUGS_1154["Fixed draws the trend<br><small>REQ-BUGS-1154</small>"]
    REQ_BUGS_1156["A fix never listed, and a duplicate<br><small>REQ-BUGS-1156</small>"]
    REQ_BUGS_1208["One run adds and closes many bugs<br><small>REQ-BUGS-1208</small>"]
    REQ_CANDIDATES_826["What is read out of a source file<br><small>REQ-CANDIDATES-826</small>"]
    REQ_CANDIDATES_827["A test file is known by its path or its name<br><small>REQ-CANDIDATES-827</small>"]
    REQ_PLANTAGGED_1005["One definition of 'this file is already accounted for'<br><small>REQ-PLANTAGGED-1005</small>"]
    REQ_PLANLEVEL_1006["The plan carries the pyramid it would write<br><small>REQ-PLANLEVEL-1006</small>"]
    REQ_PLANDRAFTID_1010["The plan states the id the writer will mint<br><small>REQ-PLANDRAFTID-1010</small>"]
    REQ_CANDIDATES_1141["A C or C++ test is known by its name or its framework<br><small>REQ-CANDIDATES-1141</small>"]
    REQ_CANDIDATES_1222["A C file with no function gets no draft<br><small>REQ-CANDIDATES-1222</small>"]
    REQ_CHECK_828["Gate errors that block a commit<br><small>REQ-CHECK-828</small>"]
    REQ_CHECK_829["Contract drift and missing-coverage warnings<br><small>REQ-CHECK-829</small>"]
    REQ_CHECK_1040["A confirmed requirement missing its Description or Cases<br><small>REQ-CHECK-1040</small>"]
    REQ_CHECK_830["Milestone shape and lock-file warnings<br><small>REQ-CHECK-830</small>"]
    REQ_CHECK_831["Corpus-health warnings: legacy schema and cycles<br><small>REQ-CHECK-831</small>"]
    REQ_CHECK_832["What the gate prints beyond pass or fail<br><small>REQ-CHECK-832</small>"]
    REQ_CHECK_833["Advancing the lock file<br><small>REQ-CHECK-833</small>"]
    REQ_CHECK_1035["A Description link to a requirement that does not exist<br><small>REQ-CHECK-1035</small>"]
    REQ_CHECK_1036["A bare gate says only what is broken<br><small>REQ-CHECK-1036</small>"]
    REQ_CHECK_1133["The map is written when the gate fails<br><small>REQ-CHECK-1133</small>"]
    REQ_CHECK_1135["A drift the engine cannot demote is kept<br><small>REQ-CHECK-1135</small>"]
    REQ_CLARIFY_956["Detecting what a requirement leaves open<br><small>REQ-CLARIFY-956</small>"]
    REQ_CLARIFY_957["Reporting the open questions<br><small>REQ-CLARIFY-957</small>"]
    REQ_CLARIFY_975["An answer can raise a question the old text never had<br><small>REQ-CLARIFY-975</small>"]
    REQ_CLARIFY_1100["The map carries what clarify asks<br><small>REQ-CLARIFY-1100</small>"]
    REQ_CLARIFY_1102["What clarify does not mistake for a question<br><small>REQ-CLARIFY-1102</small>"]
    REQ_CLARIFY_1115["A corpus in another language sets its own words<br><small>REQ-CLARIFY-1115</small>"]
    REQ_CLARIFY_1164["Ask for the exact threshold between two examples<br><small>REQ-CLARIFY-1164</small>"]
    REQ_CMDREGISTRY_834["One COMMANDS dict drives argparse, schema and docs<br><small>REQ-CMDREGISTRY-834</small>"]
    REQ_CMDREGISTRY_963["The command registry as data on the map<br><small>REQ-CMDREGISTRY-963</small>"]
    REQ_CMDREGISTRY_1031["'ask' holds the questions, 'gate' the verdict<br><small>REQ-CMDREGISTRY-1031</small>"]
    REQ_NEWGONE_1034["'new' is gone; six verbs remain, and the template stays<br><small>REQ-NEWGONE-1034</small>"]
    REQ_CMDREGISTRY_1085["Help is rendered from the registry, one verb at a time<br><small>REQ-CMDREGISTRY-1085</small>"]
    REQ_CMDREGISTRY_1162["A flag v9.0.0 removes says so on 8.x<br><small>REQ-CMDREGISTRY-1162</small>"]
    REQ_CMDREGISTRY_1169["A refused call and an empty check say what happened<br><small>REQ-CMDREGISTRY-1169</small>"]
    REQ_CMDREGISTRY_1174["The verdict line says how much it holds the code to<br><small>REQ-CMDREGISTRY-1174</small>"]
    REQ_CONFIG_949["Reading and applying '_config.json'<br><small>REQ-CONFIG-949</small>"]
    REQ_CONTEXT_835["One Context section replaces three near-synonymous headings<br><small>REQ-CONTEXT-835</small>"]
    REQ_COVERAGE_836["Counting untagged code as a read-only signal<br><small>REQ-COVERAGE-836</small>"]
    REQ_UNTAGGEDSET_1007["Two untagged reports, one list<br><small>REQ-UNTAGGEDSET-1007</small>"]
    REQ_COVERAGE_1173["A new function in a tagged file is not hidden by the file's tag<br><small>REQ-COVERAGE-1173</small>"]
    REQ_CUSTOMTRACE_1110["Extra tag forms<br><small>REQ-CUSTOMTRACE-1110</small>"]
    REQ_CUSTOMTRACE_1112["Test files by the repository's own naming<br><small>REQ-CUSTOMTRACE-1112</small>"]
    REQ_CUSTOMTRACE_1113["Requirements kept as text, HTML or Markdown, in any folders<br><small>REQ-CUSTOMTRACE-1113</small>"]
    REQ_CUSTOMTRACE_1137["A source reads from the code folder or from the repository<br><small>REQ-CUSTOMTRACE-1137</small>"]
    REQ_CUSTOMTRACE_1138["Requirements kept as rows<br><small>REQ-CUSTOMTRACE-1138</small>"]
    REQ_DECOMPOSE_837["--decompose is opt-in; the default lint run never writes<br><small>REQ-DECOMPOSE-837</small>"]
    REQ_DECOMPOSE_838["A created draft's shape: status, parent link, seeded clause, id<br><small>REQ-DECOMPOSE-838</small>"]
    REQ_DECOMPOSE_839["The parent never changes, and the command knows its own limits<br><small>REQ-DECOMPOSE-839</small>"]
    REQ_DECOMPOSE_994["Splitting a requirement along its own contract groups<br><small>REQ-DECOMPOSE-994</small>"]
    REQ_DESIGN_950["Encapsulation and abstraction candidates<br><small>REQ-DESIGN-950</small>"]
    REQ_DESIGN_951["Inheritance and polymorphism candidates<br><small>REQ-DESIGN-951</small>"]
    REQ_DESIGN_952["The 'design' report<br><small>REQ-DESIGN-952</small>"]
    REQ_DESIGN_1225["The files the design review reads<br><small>REQ-DESIGN-1225</small>"]
    REQ_DESIGN_953["Code-writing standards<br><small>REQ-DESIGN-953</small>"]
    REQ_DESIGN_954["Design health in the map<br><small>REQ-DESIGN-954</small>"]
    REQ_DESIGN_955["Brace-language heuristics<br><small>REQ-DESIGN-955</small>"]
    REQ_DESIGN_976["Design candidates in the map<br><small>REQ-DESIGN-976</small>"]
    REQ_DESIGN_978["Class metrics, the C&K half that applies<br><small>REQ-DESIGN-978</small>"]
    REQ_DESIGN_979["What the review could not measure<br><small>REQ-DESIGN-979</small>"]
    REQ_DESIGN_980["The metrics that did not survive calibration<br><small>REQ-DESIGN-980</small>"]
    REQ_DESIGN_991["Advisory data cannot inherit a verdict<br><small>REQ-DESIGN-991</small>"]
    REQ_DIAGRAM_1209["One file per requirement, beside the text<br><small>REQ-DIAGRAM-1209</small>"]
    REQ_DIAGRAM_1210["What the engine refuses to save<br><small>REQ-DIAGRAM-1210</small>"]
    REQ_DIAGRAM_1211["Shown as an illustration<br><small>REQ-DIAGRAM-1211</small>"]
    REQ_DIAGRAM_1212["The file opens again as it was drawn<br><small>REQ-DIAGRAM-1212</small>"]
    REQ_DIAGRAM_1213["Drawn freely, over the page<br><small>REQ-DIAGRAM-1213</small>"]
    REQ_DOCBUNDLE_840["Flagging a large, unlinked docs/ HTML bundle<br><small>REQ-DOCBUNDLE-840</small>"]
    REQ_DOCCLAIMS_1012["Re-measuring a marked claim<br><small>REQ-DOCCLAIMS-1012</small>"]
    REQ_DRIFT_841["Hashing only the normative sections<br><small>REQ-DRIFT-841</small>"]
    REQ_DRIFT_842["Reading and writing the drift baseline<br><small>REQ-DRIFT-842</small>"]
    REQ_DRIFT_988["The waiver leaves a trace<br><small>REQ-DRIFT-988</small>"]
    REQ_DRIFT_1227["A waiver names its requirements<br><small>REQ-DRIFT-1227</small>"]
    REQ_DRIFT_1103["A baseline that exists and cannot be used is named<br><small>REQ-DRIFT-1103</small>"]
    REQ_DRIFT_1104["A waiver is not recorded over a log this engine cannot keep<br><small>REQ-DRIFT-1104</small>"]
    REQ_DRIFTIMPACT_843["Name a drifted requirement's direct dependents<br><small>REQ-DRIFTIMPACT-843</small>"]
    REQ_EVIDENCE_1178["Source reaches the page only when asked<br><small>REQ-EVIDENCE-1178</small>"]
    REQ_EVIDENCE_1179["An excerpt is the code the requirement is about<br><small>REQ-EVIDENCE-1179</small>"]
    REQ_EVIDENCE_1180["A case names its tests<br><small>REQ-EVIDENCE-1180</small>"]
    REQ_EVIDENCE_1181["The history knows what was last confirmed<br><small>REQ-EVIDENCE-1181</small>"]
    REQ_EVIDENCE_1189["The page knows which text it was built from<br><small>REQ-EVIDENCE-1189</small>"]
    REQ_EVIDENCE_1195["A question knows where it stands in its file<br><small>REQ-EVIDENCE-1195</small>"]
    REQ_EXTRACT_849["Which files draft walks<br><small>REQ-EXTRACT-849</small>"]
    REQ_EXTRACT_850["Writing one draft proposal per file<br><small>REQ-EXTRACT-850</small>"]
    REQ_EXTRACT_851["Scoring risk and capturing an authoring hint<br><small>REQ-EXTRACT-851</small>"]
    REQ_EXTRACT_981["The three rungs extraction drafts<br><small>REQ-EXTRACT-981</small>"]
    REQ_INITTAG_1008["The draft and its source are linked in the same run<br><small>REQ-INITTAG-1008</small>"]
    REQ_EXTRACT_1099["A code draft asks about a line the scan found<br><small>REQ-EXTRACT-1099</small>"]
    REQ_EXTRACT_1142["A C or C++ draft asks about the lines that look like accidents<br><small>REQ-EXTRACT-1142</small>"]
    REQ_EXTRACT_1165["Ask which value a repeated Python dictionary key should have<br><small>REQ-EXTRACT-1165</small>"]
    REQ_EXTRACT_1216["A new draft is listed in the parent 'init' wrote<br><small>REQ-EXTRACT-1216</small>"]
    REQ_FANOUT_852["Counting children and reporting an out-of-band parent<br><small>REQ-FANOUT-852</small>"]
    REQ_FANOUT_1214["Naming an oversized parent while it is still a draft<br><small>REQ-FANOUT-1214</small>"]
    REQ_FINDINGS_853["Collecting open verify-intent bullets<br><small>REQ-FINDINGS-853</small>"]
    REQ_FINDINGS_854["The raw findings report<br><small>REQ-FINDINGS-854</small>"]
    REQ_FINDINGS_855["The triaged findings report<br><small>REQ-FINDINGS-855</small>"]
    REQ_FINDINGS_856["Findings integration with map and gate<br><small>REQ-FINDINGS-856</small>"]
    REQ_GITRUN_993["One runner for every git question<br><small>REQ-GITRUN-993</small>"]
    REQ_HEALTH_857["health is a read-only snapshot of the whole corpus<br><small>REQ-HEALTH-857</small>"]
    REQ_HEALTH_858["The headline score: green means every axis passes at once<br><small>REQ-HEALTH-858</small>"]
    REQ_HEALTH_859["Component counts, --json parity, and an always-zero exit<br><small>REQ-HEALTH-859</small>"]
    REQ_HEALTH_968["The health record travels with the map<br><small>REQ-HEALTH-968</small>"]
    REQ_REVIEWEDSCORE_109["Reviewed-only health score<br><small>REQ-REVIEWEDSCORE-109</small>"]
    REQ_HEALTHROWS_1083["The rows behind the health score<br><small>REQ-HEALTHROWS-1083</small>"]
    REQ_IMPLEMENT_958["What the implementation brief states<br><small>REQ-IMPLEMENT-958</small>"]
    REQ_IMPLEMENT_959["Pointing at where this kind of code lives<br><small>REQ-IMPLEMENT-959</small>"]
    REQ_INIT_860["Scaffolding the requirements folder and a starter .reqmapignore<br><small>REQ-INIT-860</small>"]
    REQ_INIT_861["Running draft, lock, and map in a fixed order<br><small>REQ-INIT-861</small>"]
    REQ_INIT_1132["An assistant without the skill still learns the gate<br><small>REQ-INIT-1132</small>"]
    REQ_INIT_1161["A wipe can be previewed, and a failed one stops<br><small>REQ-INIT-1161</small>"]
    REQ_LEVEL_862["The level field, validated independently of layer<br><small>REQ-LEVEL-862</small>"]
    REQ_LEVELRETROFIT_985["Which rung, and on what evidence<br><small>REQ-LEVELRETROFIT-985</small>"]
    REQ_LEVELRETROFIT_986["Writing a rung into a file somebody else wrote<br><small>REQ-LEVELRETROFIT-986</small>"]
    REQ_LEVELRETROFIT_987["Read-only by default, and honest about what it will not do<br><small>REQ-LEVELRETROFIT-987</small>"]
    REQ_LINT_863["What lint checks and skips<br><small>REQ-LINT-863</small>"]
    REQ_LINT_864["Where the prose checks read from, and what fails a strict run<br><small>REQ-LINT-864</small>"]
    REQ_LINT_1171["A confirmed requirement still holding a placeholder is named<br><small>REQ-LINT-1171</small>"]
    REQ_LINTCHECKS_865["Readability checks: length, stacking, anonymous subjects<br><small>REQ-LINTCHECKS-865</small>"]
    REQ_LINTCHECKS_866["Scope checks: acceptance count, over-scoping, file spread<br><small>REQ-LINTCHECKS-866</small>"]
    REQ_LINTCHECKS_867["Atomic-form parity and layer-mismatch checks<br><small>REQ-LINTCHECKS-867</small>"]
    REQ_LINTCHECKS_868["The vague-term check<br><small>REQ-LINTCHECKS-868</small>"]
    REQ_LINTCHECKS_869["The redundant-modal check<br><small>REQ-LINTCHECKS-869</small>"]
    REQ_LINTCHECKS_1089["Decision questions the person answering can read<br><small>REQ-LINTCHECKS-1089</small>"]
    REQ_MAP_870["Generating _map.json's node graph<br><small>REQ-MAP-870</small>"]
    REQ_MAP_871["Repo, engine version, todos, and freshness checking<br><small>REQ-MAP-871</small>"]
    REQ_MAP_872["Reading contract clauses across wrapped lines<br><small>REQ-MAP-872</small>"]
    REQ_MAP_873["Deduping intent against the contract<br><small>REQ-MAP-873</small>"]
    REQ_PLANCADENCE_1000["A release cadence, computed once and only drawn by the chart<br><small>REQ-PLANCADENCE-1000</small>"]
    REQ_HISTORY_1003["What already shipped, read from the CHANGELOG and grouped by month<br><small>REQ-HISTORY-1003</small>"]
    REQ_TODODETAIL_1096["A TODO.md item carries its own description, and keeps a pipe in its title<br><small>REQ-TODODETAIL-1096</small>"]
    REQ_MAP_1144["The map carries how far the trace reaches<br><small>REQ-MAP-1144</small>"]
    REQ_MAPUNTRACKED_1175["The map may stay out of git<br><small>REQ-MAPUNTRACKED-1175</small>"]
    REQ_MAPDIAGRAMS_874["_map.md: four legended, always-regenerated Mermaid blocks<br><small>REQ-MAPDIAGRAMS-874</small>"]
    REQ_MAPDIAGRAMS_875["Specification Hierarchy: satisfies edges only, code counted not drawn<br><small>REQ-MAPDIAGRAMS-875</small>"]
    REQ_MAPDIAGRAMS_876["System Map: per-area subgraphs, bus edges hidden<br><small>REQ-MAPDIAGRAMS-876</small>"]
    REQ_MAPDIAGRAMS_877["Dependency Map is area-level; Req→Code colors and collapses lines<br><small>REQ-MAPDIAGRAMS-877</small>"]
    REQ_MAPDIAGRAMS_878["Risk diagram: only flagged requirements, each with advice<br><small>REQ-MAPDIAGRAMS-878</small>"]
    REQ_MAPSTAMP_1124["The page shows which build it is<br><small>REQ-MAPSTAMP-1124</small>"]
    REQ_MAPSTAMP_1125["'MAP_LANGUAGE' sets the language the page opens in<br><small>REQ-MAPSTAMP-1125</small>"]
    REQ_MCPPROTOCOL_1027["The protocol, over stdio<br><small>REQ-MCPPROTOCOL-1027</small>"]
    REQ_MCPTOOLS_1028["Tools named for questions, run as the CLI<br><small>REQ-MCPTOOLS-1028</small>"]
    REQ_MCPSEED_1029["init writes the client configs that start the server<br><small>REQ-MCPSEED-1029</small>"]
    REQ_MCPRESOURCES_1030["The map and each requirement, as resources<br><small>REQ-MCPRESOURCES-1030</small>"]
    REQ_MEMBERDRIFT_879["The member-hash sidecar<br><small>REQ-MEMBERDRIFT-879</small>"]
    REQ_MEMBERDRIFT_880["Warning when code moves ahead of its spec<br><small>REQ-MEMBERDRIFT-880</small>"]
    REQ_MEMBERDRIFT_982["The member hash keys on the tagged definition<br><small>REQ-MEMBERDRIFT-982</small>"]
    REQ_MEMBERDRIFT_1134["A tag above a definition owns it<br><small>REQ-MEMBERDRIFT-1134</small>"]
    REQ_MEMBERDRIFT_1140["C and C++ definitions key member drift<br><small>REQ-MEMBERDRIFT-1140</small>"]
    REQ_MEMBERDRIFT_1172["The code a branch changed is listed until it merges<br><small>REQ-MEMBERDRIFT-1172</small>"]
    REQ_MUTATION_1160["'ask --mutation' scores one requirement's traced tests against small changes to its code<br><small>REQ-MUTATION-1160</small>"]
    REQ_NEW_881["Stamping a fresh requirement file from a template<br><small>REQ-NEW-881</small>"]
    REQ_NEW_882["Refusing to clobber, and a scaffold that lints clean<br><small>REQ-NEW-882</small>"]
    REQ_NEW_1032["'new' says it is going away<br><small>REQ-NEW-1032</small>"]
    REQ_NEXT_883["next reads the same risk signals the Risk tab reads<br><small>REQ-NEXT-883</small>"]
    REQ_NEXT_884["Four action buckets and two advisory ones<br><small>REQ-NEXT-884</small>"]
    REQ_NEXTUNTAGGED_1050["Untagged files, ranked lowest<br><small>REQ-NEXTUNTAGGED-1050</small>"]
    REQ_NEXT_885["Priority, then risk score, then id decide bucket order<br><small>REQ-NEXT-885</small>"]
    REQ_NEXT_886["Each bucket truncates to a top few, --all shows everything<br><small>REQ-NEXT-886</small>"]
    REQ_NEXT_887["An empty registry and a clean one get different messages<br><small>REQ-NEXT-887</small>"]
    REQ_PLANGAPS_1033["The plan's own gaps are a bucket in the worklist<br><small>REQ-PLANGAPS-1033</small>"]
    REQ_TESTGAPS_1088["The worklist names the tests the gate cannot see missing<br><small>REQ-TESTGAPS-1088</small>"]
    REQ_TESTGAPS_1146["The worklist names the tagged tests that cannot fail<br><small>REQ-TESTGAPS-1146</small>"]
    REQ_TESTGAPS_1147["C and C++ tests that cannot fail are named too<br><small>REQ-TESTGAPS-1147</small>"]
    REQ_NEXT_1163["The next commands to run, with why<br><small>REQ-NEXT-1163</small>"]
    REQ_TESTGAPS_1202["The worklist names an exemption that a test contradicts<br><small>REQ-TESTGAPS-1202</small>"]
    REQ_NEXT_1220["The worklist lists the advice the gate only counts<br><small>REQ-NEXT-1220</small>"]
    REQ_OPENPAGE_1191["The page is served to this computer, and only its own requests count<br><small>REQ-OPENPAGE-1191</small>"]
    REQ_OPENPAGE_1192["A yes is written for the text that was read<br><small>REQ-OPENPAGE-1192</small>"]
    REQ_OPENPAGE_1193["The repository is found, not asked for<br><small>REQ-OPENPAGE-1193</small>"]
    REQ_OPENPAGE_1194["An answer is one line under its question<br><small>REQ-OPENPAGE-1194</small>"]
    REQ_ANSWERS_1196["An answer waits until it is written into the rules<br><small>REQ-ANSWERS-1196</small>"]
    REQ_ANSWERS_1199["An update finds the questions to sort again<br><small>REQ-ANSWERS-1199</small>"]
    REQ_ANSWERS_1200["The assistant is told when a session starts<br><small>REQ-ANSWERS-1200</small>"]
    REQ_ORPHANCODE_888["Warning on a sizeable file with no requirement link<br><small>REQ-ORPHANCODE-888</small>"]
    REQ_PARSE_890["load_requirements returns one meta/body/path record per file<br><small>REQ-PARSE-890</small>"]
    REQ_PARSE_891["The hand-rolled frontmatter grammar: scalars and lists only<br><small>REQ-PARSE-891</small>"]
    REQ_PARSE_892["Missing frontmatter, underscore files, and a BOM never crash the reader<br><small>REQ-PARSE-892</small>"]
    REQ_ATOMICFORM_053["The atomic requirement form<br><small>REQ-ATOMICFORM-053</small>"]
    REQ_MODULEFILE_056["Several requirements in one file<br><small>REQ-MODULEFILE-056</small>"]
    REQ_PIPE_893["A closed reader ends the command with exit 0<br><small>REQ-PIPE-893</small>"]
    REQ_PLANDRIFT_1002["Reading an item's citations, and the six ways that goes wrong<br><small>REQ-PLANDRIFT-1002</small>"]
    REQ_PROMOTE_894["A surgical edit to the status line<br><small>REQ-PROMOTE-894</small>"]
    REQ_PROMOTE_974["An edited contract loses its confirmation<br><small>REQ-PROMOTE-974</small>"]
    REQ_PROMOTE_1205["A newer engine does not cost a confirmation<br><small>REQ-PROMOTE-1205</small>"]
    REQ_PROMOTE_TODO_897["Scaffolding a draft from a matched TODO item<br><small>REQ-PROMOTE-TODO-897</small>"]
    REQ_PROMOTE_TODO_898["Refusing an unresolvable promotion<br><small>REQ-PROMOTE-TODO-898</small>"]
    REQ_PROMOTE_TODO_899["TODO.md stays untouched unless --mark-done asks otherwise<br><small>REQ-PROMOTE-TODO-899</small>"]
    REQ_PROSE_900["Sorting prose files into three drafting buckets<br><small>REQ-PROSE-900</small>"]
    REQ_PROSE_901["Scaffolding a draft from a prose file's own headings<br><small>REQ-PROSE-901</small>"]
    REQ_PYFLOOR_902["Refusing an interpreter below the declared floor<br><small>REQ-PYFLOOR-902</small>"]
    REQ_REGISTRYLAG_903["Counting commits since the registry last moved<br><small>REQ-REGISTRYLAG-903</small>"]
    REQ_REGISTRYLAG_904["Reporting lag without ever gating on it<br><small>REQ-REGISTRYLAG-904</small>"]
    REQ_VERSIONFILES_1014["The version a repository declares is read where it lives<br><small>REQ-VERSIONFILES-1014</small>"]
    REQ_CHANGELOGFORMS_1015["A CHANGELOG is read in the form its ecosystem writes<br><small>REQ-CHANGELOGFORMS-1015</small>"]
    REQ_VERSIONALIGN_1016["Where the version sources disagree is reported<br><small>REQ-VERSIONALIGN-1016</small>"]
    REQ_NEXTVERSION_1017["The next release's number comes from the plan<br><small>REQ-NEXTVERSION-1017</small>"]
    REQ_RELEASECMD_1018["'sync --release' cuts the next planned version<br><small>REQ-RELEASECMD-1018</small>"]
    REQ_RELEASEWORKFLOW_1019["A GitHub repository gets the workflow that tags a release once<br><small>REQ-RELEASEWORKFLOW-1019</small>"]
    REQ_PLANADVANCE_1020["Releasing a version advances the plan<br><small>REQ-PLANADVANCE-1020</small>"]
    REQ_PLANDATES_1022["'sync' suggests a bar's date when the work moved<br><small>REQ-PLANDATES-1022</small>"]
    REQ_RELEASEROADMAP_1023["A release names the ROADMAP items it carries out<br><small>REQ-RELEASEROADMAP-1023</small>"]
    REQ_RELEASEREADY_1176["A milestone that is not ready is not the next release<br><small>REQ-RELEASEREADY-1176</small>"]
    REQ_REPRO_905["Rebuilding and diffing each committed artifact in CI<br><small>REQ-REPRO-905</small>"]
    REQ_RETIRE_960["The blast radius of a retirement<br><small>REQ-RETIRE-960</small>"]
    REQ_RETIRE_961["Deprecating, refusing, and never writing by accident<br><small>REQ-RETIRE-961</small>"]
    REQ_RETIRE_962["Deleting a requirement without deleting meaning<br><small>REQ-RETIRE-962</small>"]
    REQ_RETIRE_963["Retiring a class in one operation<br><small>REQ-RETIRE-963</small>"]
    REQ_RETIRE_1130["A retirement that fails says so and stops<br><small>REQ-RETIRE-1130</small>"]
    REQ_REVIEW_906["A deterministic plan for an out-of-band AI review<br><small>REQ-REVIEW-906</small>"]
    REQ_REVIEWUI_1182["The inbox holds what only a person can settle<br><small>REQ-REVIEWUI-1182</small>"]
    REQ_REVIEWUI_1183["Text, code and tests side by side<br><small>REQ-REVIEWUI-1183</small>"]
    REQ_REVIEWUI_1184["A change shows the words that moved<br><small>REQ-REVIEWUI-1184</small>"]
    REQ_REVIEWUI_1185["Areas come from the corpus's own tree<br><small>REQ-REVIEWUI-1185</small>"]
    REQ_REVIEWUI_1186["The classic viewer stays one click away<br><small>REQ-REVIEWUI-1186</small>"]
    REQ_REVIEWUI_1187["The menu is always in view<br><small>REQ-REVIEWUI-1187</small>"]
    REQ_REVIEWUI_1188["A rule and its case are told apart<br><small>REQ-REVIEWUI-1188</small>"]
    REQ_REVIEWUI_1190["The page writes the answer, for the text that was read<br><small>REQ-REVIEWUI-1190</small>"]
    REQ_REVIEWUI_1197["A question is something to choose from<br><small>REQ-REVIEWUI-1197</small>"]
    REQ_REVIEWUI_1198["The page sends an answer into the file<br><small>REQ-REVIEWUI-1198</small>"]
    REQ_REVIEWUI_1203["The command is whole<br><small>REQ-REVIEWUI-1203</small>"]
    REQ_REVIEWUI_1204["A draft the gate would refuse cannot be confirmed<br><small>REQ-REVIEWUI-1204</small>"]
    REQ_REVIEWUI_1206["An empty draft cannot be confirmed<br><small>REQ-REVIEWUI-1206</small>"]
    REQ_REVIEWUI_1207["An open question is shown before the yes<br><small>REQ-REVIEWUI-1207</small>"]
    REQ_REVIEWUI_1221["Asking an assistant to check one requirement<br><small>REQ-REVIEWUI-1221</small>"]
    REQ_REVIEWUI_1231["Clear questions are answered in one table<br><small>REQ-REVIEWUI-1231</small>"]
    REQ_REVIEWUI_1232["Questions come in the order of what waits<br><small>REQ-REVIEWUI-1232</small>"]
    REQ_IMPACT_1229["Explain the impact of a change on the requirement page<br><small>REQ-IMPACT-1229</small>"]
    REQ_PROOF_1230["Check case evidence against a local test report<br><small>REQ-PROOF-1230</small>"]
    REQ_EXPLORE_1233["Explore a requirement in the offline review viewer<br><small>REQ-EXPLORE-1233</small>"]
    REQ_ROADMAP_907["A behind roadmap and an unversioned heading, both read-only<br><small>REQ-ROADMAP-907</small>"]
    REQ_ROADMAP_983["The roadmap can also be ahead of the requirements<br><small>REQ-ROADMAP-983</small>"]
    REQ_ROADMAP_998["ROADMAP.md: the horizon plan, and the two claims in it that can be checked<br><small>REQ-ROADMAP-998</small>"]
    REQ_PLANHORIZON_1010["A plan with no dates still gets a calendar<br><small>REQ-PLANHORIZON-1010</small>"]
    REQ_PLANBRANCH_1011["The shipped band is named by the branch it shipped on<br><small>REQ-PLANBRANCH-1011</small>"]
    REQ_PLANSTALE_1013["A plan that schedules a version already declared is reported<br><small>REQ-PLANSTALE-1013</small>"]
    REQ_PLANINPUT_1086["The gate names plan input it drops or misreads<br><small>REQ-PLANINPUT-1086</small>"]
    REQ_UNPLANNED_1024["A Now or Next item with no bar is counted<br><small>REQ-UNPLANNED-1024</small>"]
    REQ_PLANVERSIONBAR_1091["A bar that is a version, not work, is counted<br><small>REQ-PLANVERSIONBAR-1091</small>"]
    REQ_PLANOVERDUE_1177["A planned version past its due date is reported<br><small>REQ-PLANOVERDUE-1177</small>"]
    REQ_RULES_947["One registry of gate rules<br><small>REQ-RULES-947</small>"]
    REQ_RULES_948["Codes on every finding, and per-requirement exemption<br><small>REQ-RULES-948</small>"]
    REQ_RULES_1228["A requirement that loses its proof is a finding<br><small>REQ-RULES-1228</small>"]
    REQ_RULES_989["Drift severity is a repo's own call<br><small>REQ-RULES-989</small>"]
    REQ_RULES_1143["A value a requirement gives a constant is checked against its code<br><small>REQ-RULES-1143</small>"]
    REQ_SCAN_908["scan_members walks the tree and collects role: ID tags<br><small>REQ-SCAN-908</small>"]
    REQ_SCAN_909["One tag can bind several requirements, and directories are pruned<br><small>REQ-SCAN-909</small>"]
    REQ_SCAN_992["Which lines a tag may live on<br><small>REQ-SCAN-992</small>"]
    REQ_SCAN_1136["A copied engine is not scanned<br><small>REQ-SCAN-1136</small>"]
    REQ_SCANCACHE_911["Caching scan results without changing them<br><small>REQ-SCANCACHE-911</small>"]
    REQ_SEARCH_912["Ranking a query against the corpus<br><small>REQ-SEARCH-912</small>"]
    REQ_SEARCH_913["Printing ranked matches with their score<br><small>REQ-SEARCH-913</small>"]
    REQ_SEARCH_914["The relevance floor and the empty-query message<br><small>REQ-SEARCH-914</small>"]
    REQ_SEARCH_915["Search always exits zero on a well-formed query<br><small>REQ-SEARCH-915</small>"]
    REQ_SEARCH_965["Finding a requirement by its id, and by its literal text<br><small>REQ-SEARCH-965</small>"]
    REQ_SECTIONS_994["One section reader for every consumer<br><small>REQ-SECTIONS-994</small>"]
    REQ_DESCRIPTION_057["One Description section, and Cases instead of Acceptance<br><small>REQ-DESCRIPTION-057</small>"]
    REQ_SELFGATE_916["The CI workflow runs the one verdict and moves the Action's alias<br><small>REQ-SELFGATE-916</small>"]
    REQ_SELFGATE_1070["The dev git hooks run CI's checks before a commit and guard 'main'<br><small>REQ-SELFGATE-1070</small>"]
    REQ_SELFGATE_1071["The published Action runs the consumer's engine through the same gate<br><small>REQ-SELFGATE-1071</small>"]
    REQ_SELFGATE_1072["The cache-sync script refreshes an engine, never seeds one<br><small>REQ-SELFGATE-1072</small>"]
    REQ_SELFGATE_990["The repo's own documentation is checked, not trusted<br><small>REQ-SELFGATE-990</small>"]
    REQ_SELFGATE_1011["A live instruction never names a CLI name the engine dropped<br><small>REQ-SELFGATE-1011</small>"]
    REQ_SELFGATE_1130["The directory edition holds only files the plugin directory accepts<br><small>REQ-SELFGATE-1130</small>"]
    REQ_SHOW_917["A one-screen header, intent and contract<br><small>REQ-SHOW-917</small>"]
    REQ_SHOW_918["Dependencies both ways, and the code members<br><small>REQ-SHOW-918</small>"]
    REQ_SHOW_919["Open questions, risk signals, and a caller-visible exit code<br><small>REQ-SHOW-919</small>"]
    REQ_REVISION_1157["A revision is a contract change, read from git<br><small>REQ-REVISION-1157</small>"]
    REQ_REVISION_1158["The history says where git cannot answer<br><small>REQ-REVISION-1158</small>"]
    REQ_REVISION_1159["The map shows the history when asked<br><small>REQ-REVISION-1159</small>"]
    REQ_SHOW_1201["The dossier says how much of a requirement is tested<br><small>REQ-SHOW-1201</small>"]
    REQ_SIMILAR_920["Reporting overlapping requirement pairs<br><small>REQ-SIMILAR-920</small>"]
    REQ_SIMILAR_921["Building the comparison bag of words<br><small>REQ-SIMILAR-921</small>"]
    REQ_SIMILAR_922["Weighting terms and scoring a pair<br><small>REQ-SIMILAR-922</small>"]
    REQ_SIMILAR_923["The relevance threshold and report format<br><small>REQ-SIMILAR-923</small>"]
    REQ_SIMILARIDS_1025["An id is not a word two requirements share<br><small>REQ-SIMILARIDS-1025</small>"]
    REQ_SIMILARDISTINCT_1026["A pair a reviewer read and found distinct stops being reported<br><small>REQ-SIMILARDISTINCT-1026</small>"]
    REQ_REDUNDANCY_058["Requirements that say the same thing<br><small>REQ-REDUNDANCY-058</small>"]
    REQ_SITE_924["Inject engine-owned regions into a presentation page<br><small>REQ-SITE-924</small>"]
    REQ_STALEENGINE_925["The gate action reports a stale vendored engine<br><small>REQ-STALEENGINE-925</small>"]
    REQ_STALEENGINE_926["The staleness probe fails open, never the gate itself<br><small>REQ-STALEENGINE-926</small>"]
    REQ_SUGGESTVERIFIES_927["Proposing a tag from a matching test name<br><small>REQ-SUGGESTVERIFIES-927</small>"]
    REQ_SUGGESTVERIFIES_928["Refusing a match that could be wrong<br><small>REQ-SUGGESTVERIFIES-928</small>"]
    REQ_SUGGESTVERIFIES_929["A dry run by default, --apply to write<br><small>REQ-SUGGESTVERIFIES-929</small>"]
    REQ_TESTLINK_930["Checking every tested-by link, at every status<br><small>REQ-TESTLINK-930</small>"]
    REQ_TESTLINK_931["Recognizing a test function by shape, not by parsing<br><small>REQ-TESTLINK-931</small>"]
    REQ_TESTLINK_932["Recognizing Rust, shell, and stdlib-style test entry points<br><small>REQ-TESTLINK-932</small>"]
    REQ_TESTLINK_933["Reporting a broken link as a warning, never an error<br><small>REQ-TESTLINK-933</small>"]
    REQ_TESTLINK_1166["Recognizing Kotlin, Java, C#, Swift and Scala tests<br><small>REQ-TESTLINK-1166</small>"]
    REQ_TESTLINK_1224["Recognizing a test named by a sentence<br><small>REQ-TESTLINK-1224</small>"]
    REQ_TESTLINK_1223["Recognizing a C test by the macro that registers it<br><small>REQ-TESTLINK-1223</small>"]
    REQ_TESTRESULT_1217["A report is read or refused<br><small>REQ-TESTRESULT-1217</small>"]
    REQ_TESTRESULT_1218["A case gets the result of its own tests<br><small>REQ-TESTRESULT-1218</small>"]
    REQ_TESTRESULT_1219["Old results are called old<br><small>REQ-TESTRESULT-1219</small>"]
    REQ_TRACE_934["Declaring and checking a satisfies: link<br><small>REQ-TRACE-934</small>"]
    REQ_TRACE_935["How need and aggregate layers are exempt from code checks<br><small>REQ-TRACE-935</small>"]
    REQ_TRACKED_936["Warning when a member is not tracked by git<br><small>REQ-TRACKED-936</small>"]
    REQ_TRANSLATE_937["The cache key, and the promise that nothing shells out<br><small>REQ-TRANSLATE-937</small>"]
    REQ_TRANSLATE_938["Reading the cache: fresh only, and failing open<br><small>REQ-TRANSLATE-938</small>"]
    REQ_TRANSLATE_967["A translation may not carry a field the requirement does not<br><small>REQ-TRANSLATE-967</small>"]
    REQ_TRANSLATE_996["Declaring the requirements language<br><small>REQ-TRANSLATE-996</small>"]
    REQ_TRANSLATE_1080["Showing a cached translation, always marked<br><small>REQ-TRANSLATE-1080</small>"]
    REQ_UNREADABLE_1004["Decoding a source file, or refusing it out loud<br><small>REQ-UNREADABLE-1004</small>"]
    REQ_UNSCANNEDTAG_939["Warning about a tag the scan never reads<br><small>REQ-UNSCANNEDTAG-939</small>"]
    REQ_VIEWER_942["Ranking nodes and rendering acceptance criteria as authored<br><small>REQ-VIEWER-942</small>"]
    REQ_VIEWER_943["UI chrome language, requirement content untranslated<br><small>REQ-VIEWER-943</small>"]
    REQ_VIEWER_944["Cross-references and header fields in a rendered spec<br><small>REQ-VIEWER-944</small>"]
    REQ_VIEWER_945["Scoping the outline from the registry tally<br><small>REQ-VIEWER-945</small>"]
    REQ_VIEWER_964["The command reference, in the reader's language<br><small>REQ-VIEWER-964</small>"]
    REQ_VIEWER_966["One inbox, with the origin of a signal as a tab<br><small>REQ-VIEWER-966</small>"]
    REQ_VIEWER_969["Two engine-emitted readings in the rail<br><small>REQ-VIEWER-969</small>"]
    REQ_VIEWER_977["The advisory design tab<br><small>REQ-VIEWER-977</small>"]
    REQ_VIEWER_984["Reading a roadmap wider than the screen<br><small>REQ-VIEWER-984</small>"]
    REQ_VIEWER_999["A plan bar opens the note its author wrote in ROADMAP.md<br><small>REQ-VIEWER-999</small>"]
    REQ_PLANSTACK_1012["Bars are stacked by what is drawn, not by what is scheduled<br><small>REQ-PLANSTACK-1012</small>"]
    REQ_PLANDAYS_1021["Each day on the Plan is labelled<br><small>REQ-PLANDAYS-1021</small>"]
    REQ_HISTORY_1081["Each shipped release, drawn on the plan<br><small>REQ-HISTORY-1081</small>"]
    REQ_VIEWER_1082["A registry tally row asks for its slice<br><small>REQ-VIEWER-1082</small>"]
    REQ_VIEWER_1084["A rail reading's rows<br><small>REQ-VIEWER-1084</small>"]
    REQ_VIEWER_1090["A rail reading opens Problems on its own tab<br><small>REQ-VIEWER-1090</small>"]
    REQ_VIEWER_1087["Milestones due close together all stay visible<br><small>REQ-VIEWER-1087</small>"]
    REQ_VERSIONTODOS_1097["An opened plan version lists the TODO.md items filed under it<br><small>REQ-VERSIONTODOS-1097</small>"]
    REQ_HISTORYWEEK_1098["A series of patch releases is drawn one block per week, on the days it shipped<br><small>REQ-HISTORYWEEK-1098</small>"]
    REQ_VIEWER_1101["Questions have a page of their own<br><small>REQ-VIEWER-1101</small>"]
    REQ_VIEWER_1114["Choosing a question shows it beside the list<br><small>REQ-VIEWER-1114</small>"]
    REQ_VIEWER_1139["One page reports what is open<br><small>REQ-VIEWER-1139</small>"]
    REQ_VIEWER_1145["The Report reads an audit<br><small>REQ-VIEWER-1145</small>"]
    REQ_VIEWER_1153["What each Report section holds<br><small>REQ-VIEWER-1153</small>"]
    REQ_VIEWER_1151["A PDF of a page looks like the page<br><small>REQ-VIEWER-1151</small>"]
    REQ_VIEWER_1152["Bugs and questions export as a spreadsheet<br><small>REQ-VIEWER-1152</small>"]
    REQ_VIEWER_1155["The Report draws bugs and questions<br><small>REQ-VIEWER-1155</small>"]
    REQ_VIEWER_1167["Problems and questions are grouped by module<br><small>REQ-VIEWER-1167</small>"]
    REQ_VIEWER_1168["Every page fits a phone's width<br><small>REQ-VIEWER-1168</small>"]
    REQ_VIEWER_1170["Every page is reachable without a mouse and on a phone<br><small>REQ-VIEWER-1170</small>"]
    REQ_MAPSPREVIEW_1226["Explore one requirement in a local Maps preview<br><small>REQ-MAPSPREVIEW-1226</small>"]
    REQ_VIEWER_940["Writing _map.html from the vendored template<br><small>REQ-VIEWER-940</small>"]
    REQ_VIEWER_941["Escaping the inlined graph for embedded ‹script›<br><small>REQ-VIEWER-941</small>"]
    REQ_VLEVEL_944["A tested-by tag may carry a level suffix<br><small>REQ-VLEVEL-944</small>"]
    REQ_VLEVEL_945["scan_test_levels collects real levels, not documented examples<br><small>REQ-VLEVEL-945</small>"]
    REQ_VLEVEL_946["The gate reads levels: unvalidated needs, system-only bus code<br><small>REQ-VLEVEL-946</small>"]
    REQ_VRUNGS_054["Level-to-verification correspondence<br><small>REQ-VRUNGS-054</small>"]
  end
  subgraph sg_SYS["SYS"]
    SYS_AUTHOR_101["Authoring and evolving a requirement<br><small>SYS-AUTHOR-101</small>"]
    SYS_DRIFT_109["Noticing what moved without the specification<br><small>SYS-DRIFT-109</small>"]
    SYS_GATE_102["Keeping code and specification linked<br><small>SYS-GATE-102</small>"]
    SYS_QUALITY_104["Keeping requirements readable<br><small>SYS-QUALITY-104</small>"]
    SYS_READ_103["Reading a repository<br><small>SYS-READ-103</small>"]
    SYS_REPORT_105["Answering what is here and what to do next<br><small>SYS-REPORT-105</small>"]
    SYS_SHIP_108["Adopting and shipping the engine<br><small>SYS-SHIP-108</small>"]
    SYS_SSOT_001["Stakeholder need — specs and code stay in sync<br><small>SYS-SSOT-001</small>"]
    SYS_VISUAL_106["Seeing the system at a glance<br><small>SYS-VISUAL-106</small>"]
    SYS_VMODEL_107["Placing a requirement in the V<br><small>SYS-VMODEL-107</small>"]
  end
  ARCH_ATOMICITY_049 --> ARCH_LINT_014
  ARCH_AUDIT_065 --> ARCH_NEXT_013
  ARCH_AUDIT_065 --> ARCH_SIMILAR_016
  ARCH_AUDIT_065 --> ARCH_COVERAGE_029
  ARCH_AUDITRUN_076 --> ARCH_AUDIT_065
  ARCH_AUDITRUN_076 --> ARCH_MCP_073
  ARCH_AUDITRUN_076 --> ARCH_VIEWER_007
  ARCH_BUGS_078 --> ARCH_VIEWER_007
  ARCH_COVERAGE_029 --> ARCH_NEXT_013
  ARCH_DECOMPOSE_050 --> ARCH_ATOMICITY_049
  ARCH_DECOMPOSE_050 --> ARCH_LINT_014
  ARCH_DIAGRAM_084 --> ARCH_OPENPAGE_083
  ARCH_DIAGRAM_084 --> ARCH_REVIEWUI_082
  ARCH_DIAGRAM_084 --> ARCH_EVIDENCE_081
  ARCH_EVIDENCE_081 --> ARCH_VIEWERFILE_074
  ARCH_EVIDENCE_081 --> ARCH_SHOW_015
  ARCH_FANOUT_052 --> ARCH_LINT_014
  ARCH_FANOUT_052 --> ARCH_LEVEL_051
  ARCH_IMPLEMENT_063 --> ARCH_SIMILAR_016
  ARCH_IMPLEMENT_063 --> ARCH_CLARIFY_062
  ARCH_INIT_012 --> ARCH_EXTRACT_008
  ARCH_LEVELRETROFIT_066 --> ARCH_LEVEL_051
  ARCH_LINTCHECKS_025 --> ARCH_LINT_014
  ARCH_MAPSTAMP_079 --> ARCH_VIEWER_007
  ARCH_MCP_073 --> ARCH_CMDREGISTRY_033
  ARCH_MUTATION_080 --> ARCH_ACVERIFY_019
  ARCH_MUTATION_080 --> ARCH_MEMBERDRIFT_027
  ARCH_OPENPAGE_083 --> ARCH_EVIDENCE_081
  ARCH_OPENPAGE_083 --> ARCH_PROMOTE_011
  ARCH_PIPE_046 --> ARCH_CMDREGISTRY_033
  ARCH_PLANDRIFT_069 --> ARCH_ROADMAP_038
  ARCH_PROMOTE_TODO_001 --> ARCH_NEW_004
  ARCH_PROSE_024 --> ARCH_EXTRACT_008
  ARCH_REGISTRYLAG_035 --> ARCH_HEALTH_017
  ARCH_RELEASE_072 --> ARCH_ROADMAP_038
  ARCH_REPRO_041 --> ARCH_SELFGATE_039
  ARCH_REVIEWUI_082 --> ARCH_EVIDENCE_081
  ARCH_REVIEWUI_082 --> ARCH_VIEWER_007
  ARCH_ROADMAP_038 --> ARCH_HEALTH_017
  ARCH_SEARCH_036 --> ARCH_SIMILAR_016
  REQ_REDUNDANCY_058 --> ARCH_NEXT_013
  ARCH_SITE_026 --> ARCH_VIEWER_007
  ARCH_STALEENGINE_043 --> ARCH_SELFGATE_039
  ARCH_SUGGESTVERIFIES_047 --> ARCH_ACVERIFY_019
  ARCH_TESTRESULT_085 --> ARCH_ACVERIFY_019
  ARCH_TRANSLATE_044 --> ARCH_VIEWER_007
  REQ_VRUNGS_054 --> ARCH_LEVEL_051
  style ARCH_CONFIG_060 stroke-width:3px
  style REQ_CONFIG_949 stroke-width:3px
  style ARCH_DRIFT_003 stroke-width:3px
  style REQ_DRIFT_841 stroke-width:3px
  style REQ_DRIFT_842 stroke-width:3px
  style ARCH_GITRUN_067 stroke-width:3px
  style REQ_GITRUN_993 stroke-width:3px
  style ARCH_PARSE_001 stroke-width:3px
  style REQ_PARSE_890 stroke-width:3px
  style REQ_PARSE_891 stroke-width:3px
  style REQ_PARSE_892 stroke-width:3px
  style REQ_MODULEFILE_056 stroke-width:3px
  style ARCH_RULES_059 stroke-width:3px
  style REQ_RULES_947 stroke-width:3px
  style REQ_RULES_948 stroke-width:3px
  style ARCH_SCAN_002 stroke-width:3px
  style REQ_SCAN_908 stroke-width:3px
  style REQ_SCAN_909 stroke-width:3px
  style REQ_SCAN_992 stroke-width:3px
  style ARCH_SECTIONS_068 stroke-width:3px
  style REQ_SECTIONS_994 stroke-width:3px
  style REQ_DESCRIPTION_057 stroke-width:3px
```

## Requirement-to-Code

_Each system/architecture requirement → its code; arrow label = role (`implements` / `tested-by`). Red = confirmed but no code linked (a gap); grey = baseline/draft, not linked yet (expected). Code-level requirements are omitted here (see the viewer)._

```mermaid
graph LR
  ARCH_ACVERIFY_019["Per-criterion test coverage<br><small>ARCH-ACVERIFY-019</small>"]
  f_plugin_full_scripts_test_reqmap_gate_py_795_911["plugin-full/scripts/test_reqmap_gate.py:795-911"]
  ARCH_ACVERIFY_019 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_795_911
  f_plugin_full_scripts_test_reqmap_scan_py_623_1026["plugin-full/scripts/test_reqmap_scan.py:623-1026"]
  ARCH_ACVERIFY_019 -->|tested-by| f_plugin_full_scripts_test_reqmap_scan_py_623_1026
  f_plugin_full_scripts_reqmap_engine_acceptance_py_24_126["plugin-full/scripts/reqmap_engine/acceptance.py:24-126"]
  ARCH_ACVERIFY_019 -->|implements| f_plugin_full_scripts_reqmap_engine_acceptance_py_24_126
  f_plugin_full_scripts_reqmap_engine_mapdata_py_20["plugin-full/scripts/reqmap_engine/mapdata.py:20"]
  ARCH_ACVERIFY_019 -->|implements| f_plugin_full_scripts_reqmap_engine_mapdata_py_20
  f_plugin_full_scripts_reqmap_engine_rules_py_209_228["plugin-full/scripts/reqmap_engine/rules.py:209-228"]
  ARCH_ACVERIFY_019 -->|implements| f_plugin_full_scripts_reqmap_engine_rules_py_209_228
  f_plugin_full_scripts_reqmap_engine_scan_py_259_383["plugin-full/scripts/reqmap_engine/scan.py:259-383"]
  ARCH_ACVERIFY_019 -->|implements| f_plugin_full_scripts_reqmap_engine_scan_py_259_383
  ARCH_ADOPT_075["Adoption before the whole tree is tagged<br><small>ARCH-ADOPT-075</small>"]
  f_plugin_full_scripts_test_reqmap_adopt_py_55["plugin-full/scripts/test_reqmap_adopt.py:55"]
  ARCH_ADOPT_075 -->|tested-by| f_plugin_full_scripts_test_reqmap_adopt_py_55
  f_plugin_full_scripts_reqmap_engine_commands_py_21["plugin-full/scripts/reqmap_engine/commands.py:21"]
  ARCH_ADOPT_075 -->|implements| f_plugin_full_scripts_reqmap_engine_commands_py_21
  ARCH_ATOMICITY_049["Statement atomicity<br><small>ARCH-ATOMICITY-049</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_1897_2626["plugin-full/scripts/test_reqmap_author.py:1897-2626"]
  ARCH_ATOMICITY_049 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_1897_2626
  f_plugin_full_scripts_reqmap_engine_lintprose_py_124_135["plugin-full/scripts/reqmap_engine/lintprose.py:124-135"]
  ARCH_ATOMICITY_049 -->|implements| f_plugin_full_scripts_reqmap_engine_lintprose_py_124_135
  ARCH_AUDIT_065["One report of everything the engine can discover<br><small>ARCH-AUDIT-065</small>"]
  f_plugin_full_scripts_test_reqmap_report_py_3932_6300["plugin-full/scripts/test_reqmap_report.py:3932-6300"]
  ARCH_AUDIT_065 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_3932_6300
  f_plugin_full_scripts_reqmap_engine_audit_py_22_263["plugin-full/scripts/reqmap_engine/audit.py:22-263"]
  ARCH_AUDIT_065 -->|implements| f_plugin_full_scripts_reqmap_engine_audit_py_22_263
  f_plugin_full_scripts_reqmap_engine_audittail_py_21_224["plugin-full/scripts/reqmap_engine/audittail.py:21-224"]
  ARCH_AUDIT_065 -->|implements| f_plugin_full_scripts_reqmap_engine_audittail_py_21_224
  f_plugin_full_scripts_reqmap_engine_relevel_py_14_208["plugin-full/scripts/reqmap_engine/relevel.py:14-208"]
  ARCH_AUDIT_065 -->|implements| f_plugin_full_scripts_reqmap_engine_relevel_py_14_208
  f_plugin_full_scripts_reqmap_engine_rulesrepo_py_35["plugin-full/scripts/reqmap_engine/rulesrepo.py:35"]
  ARCH_AUDIT_065 -->|implements| f_plugin_full_scripts_reqmap_engine_rulesrepo_py_35
  f_plugin_full_scripts_reqmap_engine_similar_py_41_87["plugin-full/scripts/reqmap_engine/similar.py:41-87"]
  ARCH_AUDIT_065 -->|implements| f_plugin_full_scripts_reqmap_engine_similar_py_41_87
  ARCH_AUDITRUN_076["An audit is a recorded session<br><small>ARCH-AUDITRUN-076</small>"]
  style ARCH_AUDITRUN_076 fill:#eee,stroke:#bbb,color:#888
  ARCH_BUGS_078["Known bugs are listed by module<br><small>ARCH-BUGS-078</small>"]
  f_app_src_lib_bugFile_js_1["app/src/lib/bugFile.js:1"]
  ARCH_BUGS_078 -->|implements| f_app_src_lib_bugFile_js_1
  f_app_src_views_problems_BugsPanel_jsx_1["app/src/views/problems/BugsPanel.jsx:1"]
  ARCH_BUGS_078 -->|implements| f_app_src_views_problems_BugsPanel_jsx_1
  f_plugin_full_scripts_test_reqmap_bugreqs_py_25["plugin-full/scripts/test_reqmap_bugreqs.py:25"]
  ARCH_BUGS_078 -->|tested-by| f_plugin_full_scripts_test_reqmap_bugreqs_py_25
  f_plugin_full_scripts_reqmap_engine_bugclose_py_278_345["plugin-full/scripts/reqmap_engine/bugclose.py:278-345"]
  ARCH_BUGS_078 -->|implements| f_plugin_full_scripts_reqmap_engine_bugclose_py_278_345
  f_plugin_full_scripts_reqmap_engine_bugreqs_py_15["plugin-full/scripts/reqmap_engine/bugreqs.py:15"]
  ARCH_BUGS_078 -->|implements| f_plugin_full_scripts_reqmap_engine_bugreqs_py_15
  f_plugin_full_scripts_reqmap_engine_bugs_py_244_546["plugin-full/scripts/reqmap_engine/bugs.py:244-546"]
  ARCH_BUGS_078 -->|implements| f_plugin_full_scripts_reqmap_engine_bugs_py_244_546
  ARCH_CANDIDATES_009["What 'init' reads before it drafts<br><small>ARCH-CANDIDATES-009</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_128_171["plugin-full/scripts/test_reqmap_author.py:128-171"]
  ARCH_CANDIDATES_009 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_128_171
  f_plugin_full_scripts_test_reqmap_scan_py_530_571["plugin-full/scripts/test_reqmap_scan.py:530-571"]
  ARCH_CANDIDATES_009 -->|tested-by| f_plugin_full_scripts_test_reqmap_scan_py_530_571
  f_plugin_full_scripts_reqmap_engine_candidates_py_20_94["plugin-full/scripts/reqmap_engine/candidates.py:20-94"]
  ARCH_CANDIDATES_009 -->|implements| f_plugin_full_scripts_reqmap_engine_candidates_py_20_94
  f_plugin_full_scripts_reqmap_engine_tags_py_394_413["plugin-full/scripts/reqmap_engine/tags.py:394-413"]
  ARCH_CANDIDATES_009 -->|implements| f_plugin_full_scripts_reqmap_engine_tags_py_394_413
  ARCH_CHECK_006["The gate<br><small>ARCH-CHECK-006</small>"]
  f_plugin_full_hooks_pre_commit_2["plugin-full/hooks/pre-commit:2"]
  ARCH_CHECK_006 -->|implements| f_plugin_full_hooks_pre_commit_2
  f_plugin_full_scripts_test_reqmap_gate_py_46_3852["plugin-full/scripts/test_reqmap_gate.py:46-3852"]
  ARCH_CHECK_006 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_46_3852
  f_plugin_full_scripts_test_reqmap_report_py_936["plugin-full/scripts/test_reqmap_report.py:936"]
  ARCH_CHECK_006 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_936
  f_plugin_full_scripts_reqmap_engine_gate_py_29_435["plugin-full/scripts/reqmap_engine/gate.py:29-435"]
  ARCH_CHECK_006 -->|implements| f_plugin_full_scripts_reqmap_engine_gate_py_29_435
  f_plugin_full_scripts_reqmap_engine_locks_py_304_480["plugin-full/scripts/reqmap_engine/locks.py:304-480"]
  ARCH_CHECK_006 -->|implements| f_plugin_full_scripts_reqmap_engine_locks_py_304_480
  f_plugin_full_scripts_reqmap_engine_mapjson_py_10["plugin-full/scripts/reqmap_engine/mapjson.py:10"]
  ARCH_CHECK_006 -->|implements| f_plugin_full_scripts_reqmap_engine_mapjson_py_10
  f_plugin_full_scripts_reqmap_engine_model_py_254["plugin-full/scripts/reqmap_engine/model.py:254"]
  ARCH_CHECK_006 -->|implements| f_plugin_full_scripts_reqmap_engine_model_py_254
  f_plugin_full_scripts_reqmap_engine_rulesrepo_py_186["plugin-full/scripts/reqmap_engine/rulesrepo.py:186"]
  ARCH_CHECK_006 -->|implements| f_plugin_full_scripts_reqmap_engine_rulesrepo_py_186
  f_plugin_full_scripts_reqmap_engine_sections_py_173_318["plugin-full/scripts/reqmap_engine/sections.py:173-318"]
  ARCH_CHECK_006 -->|implements| f_plugin_full_scripts_reqmap_engine_sections_py_173_318
  f_scripts_test_hooks_release_py_9["scripts/test_hooks_release.py:9"]
  ARCH_CHECK_006 -->|tested-by| f_scripts_test_hooks_release_py_9
  ARCH_CLARIFY_062["Questions a requirement has not answered<br><small>ARCH-CLARIFY-062</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_3027_3975["plugin-full/scripts/test_reqmap_author.py:3027-3975"]
  ARCH_CLARIFY_062 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_3027_3975
  f_plugin_full_scripts_reqmap_engine_clarify_py_57_391["plugin-full/scripts/reqmap_engine/clarify.py:57-391"]
  ARCH_CLARIFY_062 -->|implements| f_plugin_full_scripts_reqmap_engine_clarify_py_57_391
  ARCH_CMDREGISTRY_033["CLI command registry + generated integration artifacts<br><small>ARCH-CMDREGISTRY-033</small>"]
  f_plugin_full_scripts_reqmap_py_91["plugin-full/scripts/reqmap.py:91"]
  ARCH_CMDREGISTRY_033 -->|implements| f_plugin_full_scripts_reqmap_py_91
  f_plugin_full_scripts_test_reqmap_report_py_2189_6992["plugin-full/scripts/test_reqmap_report.py:2189-6992"]
  ARCH_CMDREGISTRY_033 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_2189_6992
  f_plugin_full_scripts_reqmap_engine_cliflags_py_18_44["plugin-full/scripts/reqmap_engine/cliflags.py:18-44"]
  ARCH_CMDREGISTRY_033 -->|implements| f_plugin_full_scripts_reqmap_engine_cliflags_py_18_44
  f_plugin_full_scripts_reqmap_engine_commands_py_20["plugin-full/scripts/reqmap_engine/commands.py:20"]
  ARCH_CMDREGISTRY_033 -->|implements| f_plugin_full_scripts_reqmap_engine_commands_py_20
  f_plugin_full_scripts_reqmap_engine_registry_py_15_50["plugin-full/scripts/reqmap_engine/registry.py:15-50"]
  ARCH_CMDREGISTRY_033 -->|implements| f_plugin_full_scripts_reqmap_engine_registry_py_15_50
  ARCH_CONFIG_060["Per-repo configuration file<br><small>ARCH-CONFIG-060</small>"]
  f_plugin_full_scripts_reqmap_py_424["plugin-full/scripts/reqmap.py:424"]
  ARCH_CONFIG_060 -->|implements| f_plugin_full_scripts_reqmap_py_424
  f_plugin_full_scripts_test_reqmap_report_py_3654_6800["plugin-full/scripts/test_reqmap_report.py:3654-6800"]
  ARCH_CONFIG_060 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_3654_6800
  f_plugin_full_scripts_reqmap_engine_config_py_274_382["plugin-full/scripts/reqmap_engine/config.py:274-382"]
  ARCH_CONFIG_060 -->|implements| f_plugin_full_scripts_reqmap_engine_config_py_274_382
  ARCH_CONTEXT_048["Consolidated Context section<br><small>ARCH-CONTEXT-048</small>"]
  f_plugin_full_scripts_test_reqmap_report_py_720_4706["plugin-full/scripts/test_reqmap_report.py:720-4706"]
  ARCH_CONTEXT_048 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_720_4706
  f_plugin_full_scripts_reqmap_engine_text_py_256["plugin-full/scripts/reqmap_engine/text.py:256"]
  ARCH_CONTEXT_048 -->|implements| f_plugin_full_scripts_reqmap_engine_text_py_256
  ARCH_COVERAGE_029["Untagged-code coverage signal<br><small>ARCH-COVERAGE-029</small>"]
  f_plugin_full_scripts_test_reqmap_report_py_1877["plugin-full/scripts/test_reqmap_report.py:1877"]
  ARCH_COVERAGE_029 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_1877
  f_plugin_full_scripts_reqmap_engine_health_py_316["plugin-full/scripts/reqmap_engine/health.py:316"]
  ARCH_COVERAGE_029 -->|implements| f_plugin_full_scripts_reqmap_engine_health_py_316
  f_plugin_full_scripts_reqmap_engine_orphans_py_163_212["plugin-full/scripts/reqmap_engine/orphans.py:163-212"]
  ARCH_COVERAGE_029 -->|implements| f_plugin_full_scripts_reqmap_engine_orphans_py_163_212
  ARCH_CUSTOMTRACE_077["A repository describes its own trace convention<br><small>ARCH-CUSTOMTRACE-077</small>"]
  f_plugin_full_scripts_test_reqmap_customtrace_py_415["plugin-full/scripts/test_reqmap_customtrace.py:415"]
  ARCH_CUSTOMTRACE_077 -->|tested-by| f_plugin_full_scripts_test_reqmap_customtrace_py_415
  f_plugin_full_scripts_reqmap_engine_config_py_150_371["plugin-full/scripts/reqmap_engine/config.py:150-371"]
  ARCH_CUSTOMTRACE_077 -->|implements| f_plugin_full_scripts_reqmap_engine_config_py_150_371
  f_plugin_full_scripts_reqmap_engine_customtrace_py_9["plugin-full/scripts/reqmap_engine/customtrace.py:9"]
  ARCH_CUSTOMTRACE_077 -->|implements| f_plugin_full_scripts_reqmap_engine_customtrace_py_9
  f_plugin_full_scripts_reqmap_engine_sourcerows_py_4["plugin-full/scripts/reqmap_engine/sourcerows.py:4"]
  ARCH_CUSTOMTRACE_077 -->|implements| f_plugin_full_scripts_reqmap_engine_sourcerows_py_4
  ARCH_DECOMPOSE_050["Clause decomposition scaffold<br><small>ARCH-DECOMPOSE-050</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_1975_4013["plugin-full/scripts/test_reqmap_author.py:1975-4013"]
  ARCH_DECOMPOSE_050 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_1975_4013
  f_plugin_full_scripts_test_reqmap_report_py_6207["plugin-full/scripts/test_reqmap_report.py:6207"]
  ARCH_DECOMPOSE_050 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_6207
  f_plugin_full_scripts_reqmap_engine_decompose_py_47_107["plugin-full/scripts/reqmap_engine/decompose.py:47-107"]
  ARCH_DECOMPOSE_050 -->|implements| f_plugin_full_scripts_reqmap_engine_decompose_py_47_107
  f_plugin_full_scripts_reqmap_engine_groups_py_92_368["plugin-full/scripts/reqmap_engine/groups.py:92-368"]
  ARCH_DECOMPOSE_050 -->|implements| f_plugin_full_scripts_reqmap_engine_groups_py_92_368
  f_plugin_full_scripts_reqmap_engine_lint_py_79_150["plugin-full/scripts/reqmap_engine/lint.py:79-150"]
  ARCH_DECOMPOSE_050 -->|implements| f_plugin_full_scripts_reqmap_engine_lint_py_79_150
  f_plugin_full_scripts_reqmap_engine_lintrules_py_18["plugin-full/scripts/reqmap_engine/lintrules.py:18"]
  ARCH_DECOMPOSE_050 -->|implements| f_plugin_full_scripts_reqmap_engine_lintrules_py_18
  ARCH_DESIGN_061["Advisory design review<br><small>ARCH-DESIGN-061</small>"]
  f_plugin_full_scripts_test_reqmap_design_py_34["plugin-full/scripts/test_reqmap_design.py:34"]
  ARCH_DESIGN_061 -->|tested-by| f_plugin_full_scripts_test_reqmap_design_py_34
  f_plugin_full_scripts_test_reqmap_report_py_6832["plugin-full/scripts/test_reqmap_report.py:6832"]
  ARCH_DESIGN_061 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_6832
  f_plugin_full_skills_design_review_scripts_design_review_py_20_60["plugin-full/skills/design-review/scripts/design_review.py:20-60"]
  ARCH_DESIGN_061 -->|implements| f_plugin_full_skills_design_review_scripts_design_review_py_20_60
  f_plugin_full_skills_design_review_scripts_shapes_py_58["plugin-full/skills/design-review/scripts/shapes.py:58"]
  ARCH_DESIGN_061 -->|implements| f_plugin_full_skills_design_review_scripts_shapes_py_58
  ARCH_DIAGRAM_084["A requirement can carry a small drawing<br><small>ARCH-DIAGRAM-084</small>"]
  f_app_scripts_smoke_diagram_jsx_1["app/scripts/smoke/diagram.jsx:1"]
  ARCH_DIAGRAM_084 -->|tested-by| f_app_scripts_smoke_diagram_jsx_1
  f_app_src_next_Diagram_jsx_1["app/src/next/Diagram.jsx:1"]
  ARCH_DIAGRAM_084 -->|implements| f_app_src_next_Diagram_jsx_1
  f_app_src_next_board_js_1["app/src/next/board.js:1"]
  ARCH_DIAGRAM_084 -->|implements| f_app_src_next_board_js_1
  f_app_src_next_drawing_js_1["app/src/next/drawing.js:1"]
  ARCH_DIAGRAM_084 -->|implements| f_app_src_next_drawing_js_1
  f_plugin_full_scripts_test_reqmap_diagrams_py_1["plugin-full/scripts/test_reqmap_diagrams.py:1"]
  ARCH_DIAGRAM_084 -->|tested-by| f_plugin_full_scripts_test_reqmap_diagrams_py_1
  ARCH_DOCBUNDLE_026["Untagged doc-bundle warning<br><small>ARCH-DOCBUNDLE-026</small>"]
  f_plugin_full_scripts_test_reqmap_gate_py_274["plugin-full/scripts/test_reqmap_gate.py:274"]
  ARCH_DOCBUNDLE_026 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_274
  f_plugin_full_scripts_reqmap_engine_orphans_py_124["plugin-full/scripts/reqmap_engine/orphans.py:124"]
  ARCH_DOCBUNDLE_026 -->|implements| f_plugin_full_scripts_reqmap_engine_orphans_py_124
  f_plugin_full_scripts_reqmap_engine_rulesrepo_py_110["plugin-full/scripts/reqmap_engine/rulesrepo.py:110"]
  ARCH_DOCBUNDLE_026 -->|implements| f_plugin_full_scripts_reqmap_engine_rulesrepo_py_110
  ARCH_DOCCLAIMS_071["Corpus counts a document states about itself<br><small>ARCH-DOCCLAIMS-071</small>"]
  f_plugin_full_scripts_test_reqmap_gate_py_3757["plugin-full/scripts/test_reqmap_gate.py:3757"]
  ARCH_DOCCLAIMS_071 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_3757
  f_plugin_full_scripts_reqmap_engine_docclaims_py_78["plugin-full/scripts/reqmap_engine/docclaims.py:78"]
  ARCH_DOCCLAIMS_071 -->|implements| f_plugin_full_scripts_reqmap_engine_docclaims_py_78
  ARCH_DRIFT_003["Contract hashing & lock<br><small>ARCH-DRIFT-003</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_3584["plugin-full/scripts/test_reqmap_author.py:3584"]
  ARCH_DRIFT_003 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_3584
  f_plugin_full_scripts_test_reqmap_gate_py_56_3452["plugin-full/scripts/test_reqmap_gate.py:56-3452"]
  ARCH_DRIFT_003 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_56_3452
  f_plugin_full_scripts_test_reqmap_scan_py_1593["plugin-full/scripts/test_reqmap_scan.py:1593"]
  ARCH_DRIFT_003 -->|tested-by| f_plugin_full_scripts_test_reqmap_scan_py_1593
  f_plugin_full_scripts_reqmap_engine_locks_py_14_255["plugin-full/scripts/reqmap_engine/locks.py:14-255"]
  ARCH_DRIFT_003 -->|implements| f_plugin_full_scripts_reqmap_engine_locks_py_14_255
  f_plugin_full_scripts_reqmap_engine_rulesrepo_py_21_69["plugin-full/scripts/reqmap_engine/rulesrepo.py:21-69"]
  ARCH_DRIFT_003 -->|implements| f_plugin_full_scripts_reqmap_engine_rulesrepo_py_21_69
  f_plugin_full_scripts_reqmap_engine_sections_py_261["plugin-full/scripts/reqmap_engine/sections.py:261"]
  ARCH_DRIFT_003 -->|implements| f_plugin_full_scripts_reqmap_engine_sections_py_261
  ARCH_DRIFTIMPACT_035["Drift blast-radius: name dependents<br><small>ARCH-DRIFTIMPACT-035</small>"]
  f_plugin_full_scripts_test_reqmap_gate_py_531["plugin-full/scripts/test_reqmap_gate.py:531"]
  ARCH_DRIFTIMPACT_035 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_531
  f_plugin_full_scripts_test_reqmap_report_py_5317["plugin-full/scripts/test_reqmap_report.py:5317"]
  ARCH_DRIFTIMPACT_035 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_5317
  f_plugin_full_scripts_reqmap_engine_rulesrepo_py_69["plugin-full/scripts/reqmap_engine/rulesrepo.py:69"]
  ARCH_DRIFTIMPACT_035 -->|implements| f_plugin_full_scripts_reqmap_engine_rulesrepo_py_69
  ARCH_EVIDENCE_081["The page can carry the code and the tests behind each requirement<br><small>ARCH-EVIDENCE-081</small>"]
  f_plugin_full_scripts_test_reqmap_evidence_py_1["plugin-full/scripts/test_reqmap_evidence.py:1"]
  ARCH_EVIDENCE_081 -->|tested-by| f_plugin_full_scripts_test_reqmap_evidence_py_1
  f_plugin_full_scripts_reqmap_engine_evidence_py_206["plugin-full/scripts/reqmap_engine/evidence.py:206"]
  ARCH_EVIDENCE_081 -->|implements| f_plugin_full_scripts_reqmap_engine_evidence_py_206
  f_plugin_full_scripts_reqmap_engine_mapcmd_py_50["plugin-full/scripts/reqmap_engine/mapcmd.py:50"]
  ARCH_EVIDENCE_081 -->|implements| f_plugin_full_scripts_reqmap_engine_mapcmd_py_50
  ARCH_EXTRACT_008["Legacy extraction<br><small>ARCH-EXTRACT-008</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_33_2773["plugin-full/scripts/test_reqmap_author.py:33-2773"]
  ARCH_EXTRACT_008 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_33_2773
  f_plugin_full_scripts_test_reqmap_scan_py_515["plugin-full/scripts/test_reqmap_scan.py:515"]
  ARCH_EXTRACT_008 -->|tested-by| f_plugin_full_scripts_test_reqmap_scan_py_515
  f_plugin_full_scripts_reqmap_engine_candidates_py_139_225["plugin-full/scripts/reqmap_engine/candidates.py:139-225"]
  ARCH_EXTRACT_008 -->|implements| f_plugin_full_scripts_reqmap_engine_candidates_py_139_225
  f_plugin_full_scripts_reqmap_engine_csignals_py_8["plugin-full/scripts/reqmap_engine/csignals.py:8"]
  ARCH_EXTRACT_008 -->|implements| f_plugin_full_scripts_reqmap_engine_csignals_py_8
  f_plugin_full_scripts_reqmap_engine_draft_py_63_395["plugin-full/scripts/reqmap_engine/draft.py:63-395"]
  ARCH_EXTRACT_008 -->|implements| f_plugin_full_scripts_reqmap_engine_draft_py_63_395
  f_plugin_full_scripts_reqmap_engine_draftquestions_py_46_193["plugin-full/scripts/reqmap_engine/draftquestions.py:46-193"]
  ARCH_EXTRACT_008 -->|implements| f_plugin_full_scripts_reqmap_engine_draftquestions_py_46_193
  f_plugin_full_scripts_reqmap_engine_levelshape_py_44["plugin-full/scripts/reqmap_engine/levelshape.py:44"]
  ARCH_EXTRACT_008 -->|implements| f_plugin_full_scripts_reqmap_engine_levelshape_py_44
  f_plugin_full_scripts_reqmap_engine_tags_py_453_468["plugin-full/scripts/reqmap_engine/tags.py:453-468"]
  ARCH_EXTRACT_008 -->|implements| f_plugin_full_scripts_reqmap_engine_tags_py_453_468
  ARCH_FANOUT_052["Hierarchy breadth<br><small>ARCH-FANOUT-052</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_2188_2677["plugin-full/scripts/test_reqmap_author.py:2188-2677"]
  ARCH_FANOUT_052 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_2188_2677
  f_plugin_full_scripts_reqmap_engine_levelshape_py_60["plugin-full/scripts/reqmap_engine/levelshape.py:60"]
  ARCH_FANOUT_052 -->|implements| f_plugin_full_scripts_reqmap_engine_levelshape_py_60
  f_plugin_full_scripts_reqmap_engine_lint_py_19_65["plugin-full/scripts/reqmap_engine/lint.py:19-65"]
  ARCH_FANOUT_052 -->|implements| f_plugin_full_scripts_reqmap_engine_lint_py_19_65
  ARCH_FINDINGS_010["Open-findings report<br><small>ARCH-FINDINGS-010</small>"]
  f_plugin_full_scripts_test_reqmap_report_py_188_4783["plugin-full/scripts/test_reqmap_report.py:188-4783"]
  ARCH_FINDINGS_010 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_188_4783
  f_plugin_full_scripts_reqmap_engine_findings_py_15_172["plugin-full/scripts/reqmap_engine/findings.py:15-172"]
  ARCH_FINDINGS_010 -->|implements| f_plugin_full_scripts_reqmap_engine_findings_py_15_172
  f_plugin_full_scripts_reqmap_engine_mapcmd_py_77_289["plugin-full/scripts/reqmap_engine/mapcmd.py:77-289"]
  ARCH_FINDINGS_010 -->|implements| f_plugin_full_scripts_reqmap_engine_mapcmd_py_77_289
  f_plugin_full_scripts_reqmap_engine_text_py_220_227["plugin-full/scripts/reqmap_engine/text.py:220-227"]
  ARCH_FINDINGS_010 -->|implements| f_plugin_full_scripts_reqmap_engine_text_py_220_227
  ARCH_GITRUN_067["Talking to git<br><small>ARCH-GITRUN-067</small>"]
  f_plugin_full_scripts_test_reqmap_scan_py_1685["plugin-full/scripts/test_reqmap_scan.py:1685"]
  ARCH_GITRUN_067 -->|tested-by| f_plugin_full_scripts_test_reqmap_scan_py_1685
  f_plugin_full_scripts_reqmap_engine_git_py_7_155["plugin-full/scripts/reqmap_engine/git.py:7-155"]
  ARCH_GITRUN_067 -->|implements| f_plugin_full_scripts_reqmap_engine_git_py_7_155
  ARCH_HEALTH_017["Corpus health snapshot<br><small>ARCH-HEALTH-017</small>"]
  f_plugin_full_scripts_test_reqmap_report_py_1719_6207["plugin-full/scripts/test_reqmap_report.py:1719-6207"]
  ARCH_HEALTH_017 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_1719_6207
  f_plugin_full_scripts_reqmap_engine_health_py_30_419["plugin-full/scripts/reqmap_engine/health.py:30-419"]
  ARCH_HEALTH_017 -->|implements| f_plugin_full_scripts_reqmap_engine_health_py_30_419
  f_plugin_full_scripts_reqmap_engine_healthrows_py_11_20["plugin-full/scripts/reqmap_engine/healthrows.py:11-20"]
  ARCH_HEALTH_017 -->|implements| f_plugin_full_scripts_reqmap_engine_healthrows_py_11_20
  ARCH_IMPLEMENT_063["The brief for implementing a requirement<br><small>ARCH-IMPLEMENT-063</small>"]
  style ARCH_IMPLEMENT_063 fill:#eee,stroke:#bbb,color:#888
  ARCH_INIT_012["First-use bootstrap<br><small>ARCH-INIT-012</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_268["plugin-full/scripts/test_reqmap_author.py:268"]
  ARCH_INIT_012 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_268
  f_plugin_full_scripts_test_reqmap_report_py_2417_6207["plugin-full/scripts/test_reqmap_report.py:2417-6207"]
  ARCH_INIT_012 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_2417_6207
  f_plugin_full_scripts_reqmap_engine_init_py_15_140["plugin-full/scripts/reqmap_engine/init.py:15-140"]
  ARCH_INIT_012 -->|implements| f_plugin_full_scripts_reqmap_engine_init_py_15_140
  ARCH_LEVEL_051["Specification level<br><small>ARCH-LEVEL-051</small>"]
  f_plugin_full_scripts_test_reqmap_gate_py_2975_3357["plugin-full/scripts/test_reqmap_gate.py:2975-3357"]
  ARCH_LEVEL_051 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_2975_3357
  f_plugin_full_scripts_reqmap_engine_mapdata_py_53["plugin-full/scripts/reqmap_engine/mapdata.py:53"]
  ARCH_LEVEL_051 -->|implements| f_plugin_full_scripts_reqmap_engine_mapdata_py_53
  f_plugin_full_scripts_reqmap_engine_model_py_26["plugin-full/scripts/reqmap_engine/model.py:26"]
  ARCH_LEVEL_051 -->|implements| f_plugin_full_scripts_reqmap_engine_model_py_26
  f_plugin_full_scripts_reqmap_engine_rules_py_28["plugin-full/scripts/reqmap_engine/rules.py:28"]
  ARCH_LEVEL_051 -->|implements| f_plugin_full_scripts_reqmap_engine_rules_py_28
  ARCH_LEVELRETROFIT_066["Giving an existing corpus the three rungs<br><small>ARCH-LEVELRETROFIT-066</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_1080["plugin-full/scripts/test_reqmap_author.py:1080"]
  ARCH_LEVELRETROFIT_066 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_1080
  f_plugin_full_scripts_reqmap_engine_levels_py_11_119["plugin-full/scripts/reqmap_engine/levels.py:11-119"]
  ARCH_LEVELRETROFIT_066 -->|implements| f_plugin_full_scripts_reqmap_engine_levels_py_11_119
  f_plugin_full_scripts_reqmap_engine_levelshape_py_45["plugin-full/scripts/reqmap_engine/levelshape.py:45"]
  ARCH_LEVELRETROFIT_066 -->|implements| f_plugin_full_scripts_reqmap_engine_levelshape_py_45
  f_plugin_full_scripts_reqmap_engine_pyramid_py_56_86["plugin-full/scripts/reqmap_engine/pyramid.py:56-86"]
  ARCH_LEVELRETROFIT_066 -->|implements| f_plugin_full_scripts_reqmap_engine_pyramid_py_56_86
  ARCH_LINT_014["Requirement readability linter<br><small>ARCH-LINT-014</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_583["plugin-full/scripts/test_reqmap_author.py:583"]
  ARCH_LINT_014 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_583
  f_plugin_full_scripts_test_reqmap_gate_py_3886["plugin-full/scripts/test_reqmap_gate.py:3886"]
  ARCH_LINT_014 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_3886
  f_plugin_full_scripts_reqmap_engine_lint_py_18_150["plugin-full/scripts/reqmap_engine/lint.py:18-150"]
  ARCH_LINT_014 -->|implements| f_plugin_full_scripts_reqmap_engine_lint_py_18_150
  f_plugin_full_scripts_reqmap_engine_lintprose_py_58_118["plugin-full/scripts/reqmap_engine/lintprose.py:58-118"]
  ARCH_LINT_014 -->|implements| f_plugin_full_scripts_reqmap_engine_lintprose_py_58_118
  ARCH_LINTCHECKS_025["Readability & scope checks<br><small>ARCH-LINTCHECKS-025</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_583_1513["plugin-full/scripts/test_reqmap_author.py:583-1513"]
  ARCH_LINTCHECKS_025 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_583_1513
  f_plugin_full_scripts_test_reqmap_scan_py_607["plugin-full/scripts/test_reqmap_scan.py:607"]
  ARCH_LINTCHECKS_025 -->|tested-by| f_plugin_full_scripts_test_reqmap_scan_py_607
  f_plugin_full_scripts_reqmap_engine_lint_py_18_64["plugin-full/scripts/reqmap_engine/lint.py:18-64"]
  ARCH_LINTCHECKS_025 -->|implements| f_plugin_full_scripts_reqmap_engine_lint_py_18_64
  f_plugin_full_scripts_reqmap_engine_lintprose_py_75_252["plugin-full/scripts/reqmap_engine/lintprose.py:75-252"]
  ARCH_LINTCHECKS_025 -->|implements| f_plugin_full_scripts_reqmap_engine_lintprose_py_75_252
  f_plugin_full_scripts_reqmap_engine_lintquestions_py_17_81["plugin-full/scripts/reqmap_engine/lintquestions.py:17-81"]
  ARCH_LINTCHECKS_025 -->|implements| f_plugin_full_scripts_reqmap_engine_lintquestions_py_17_81
  f_plugin_full_scripts_reqmap_engine_lintrules_py_84_278["plugin-full/scripts/reqmap_engine/lintrules.py:84-278"]
  ARCH_LINTCHECKS_025 -->|implements| f_plugin_full_scripts_reqmap_engine_lintrules_py_84_278
  ARCH_MAP_007["Requirement graph (_map.json)<br><small>ARCH-MAP-007</small>"]
  f_plugin_full_scripts_test_reqmap_gate_py_1278_4414["plugin-full/scripts/test_reqmap_gate.py:1278-4414"]
  ARCH_MAP_007 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_1278_4414
  f_plugin_full_scripts_test_reqmap_report_py_450_6207["plugin-full/scripts/test_reqmap_report.py:450-6207"]
  ARCH_MAP_007 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_450_6207
  f_plugin_full_scripts_test_reqmap_scan_py_623["plugin-full/scripts/test_reqmap_scan.py:623"]
  ARCH_MAP_007 -->|tested-by| f_plugin_full_scripts_test_reqmap_scan_py_623
  f_plugin_full_scripts_reqmap_engine_acceptance_py_97["plugin-full/scripts/reqmap_engine/acceptance.py:97"]
  ARCH_MAP_007 -->|implements| f_plugin_full_scripts_reqmap_engine_acceptance_py_97
  f_plugin_full_scripts_reqmap_engine_git_py_75["plugin-full/scripts/reqmap_engine/git.py:75"]
  ARCH_MAP_007 -->|implements| f_plugin_full_scripts_reqmap_engine_git_py_75
  f_plugin_full_scripts_reqmap_engine_mapcmd_py_30_311["plugin-full/scripts/reqmap_engine/mapcmd.py:30-311"]
  ARCH_MAP_007 -->|implements| f_plugin_full_scripts_reqmap_engine_mapcmd_py_30_311
  f_plugin_full_scripts_reqmap_engine_mapdata_py_43_118["plugin-full/scripts/reqmap_engine/mapdata.py:43-118"]
  ARCH_MAP_007 -->|implements| f_plugin_full_scripts_reqmap_engine_mapdata_py_43_118
  f_plugin_full_scripts_reqmap_engine_mapjson_py_84_159["plugin-full/scripts/reqmap_engine/mapjson.py:84-159"]
  ARCH_MAP_007 -->|implements| f_plugin_full_scripts_reqmap_engine_mapjson_py_84_159
  f_plugin_full_scripts_reqmap_engine_mapmd_py_45["plugin-full/scripts/reqmap_engine/mapmd.py:45"]
  ARCH_MAP_007 -->|implements| f_plugin_full_scripts_reqmap_engine_mapmd_py_45
  f_plugin_full_scripts_reqmap_engine_model_py_301["plugin-full/scripts/reqmap_engine/model.py:301"]
  ARCH_MAP_007 -->|implements| f_plugin_full_scripts_reqmap_engine_model_py_301
  f_plugin_full_scripts_reqmap_engine_rulesrepo_py_207["plugin-full/scripts/reqmap_engine/rulesrepo.py:207"]
  ARCH_MAP_007 -->|implements| f_plugin_full_scripts_reqmap_engine_rulesrepo_py_207
  f_plugin_full_scripts_reqmap_engine_targets_py_1["plugin-full/scripts/reqmap_engine/targets.py:1"]
  ARCH_MAP_007 -->|implements| f_plugin_full_scripts_reqmap_engine_targets_py_1
  f_plugin_full_scripts_reqmap_engine_text_py_31_138["plugin-full/scripts/reqmap_engine/text.py:31-138"]
  ARCH_MAP_007 -->|implements| f_plugin_full_scripts_reqmap_engine_text_py_31_138
  f_plugin_full_scripts_reqmap_engine_tracecover_py_8["plugin-full/scripts/reqmap_engine/tracecover.py:8"]
  ARCH_MAP_007 -->|implements| f_plugin_full_scripts_reqmap_engine_tracecover_py_8
  ARCH_MAPDIAGRAMS_055["Mermaid diagrams (_map.md)<br><small>ARCH-MAPDIAGRAMS-055</small>"]
  f_plugin_full_scripts_test_reqmap_report_py_31_5341["plugin-full/scripts/test_reqmap_report.py:31-5341"]
  ARCH_MAPDIAGRAMS_055 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_31_5341
  f_plugin_full_scripts_reqmap_engine_mapmd_py_53_349["plugin-full/scripts/reqmap_engine/mapmd.py:53-349"]
  ARCH_MAPDIAGRAMS_055 -->|implements| f_plugin_full_scripts_reqmap_engine_mapmd_py_53_349
  ARCH_MAPSTAMP_079["A map says which build it is and how it opens<br><small>ARCH-MAPSTAMP-079</small>"]
  f_app_src_components_Rail_jsx_4["app/src/components/Rail.jsx:4"]
  ARCH_MAPSTAMP_079 -->|implements| f_app_src_components_Rail_jsx_4
  f_plugin_full_scripts_test_reqmap_bugs_py_477_515["plugin-full/scripts/test_reqmap_bugs.py:477-515"]
  ARCH_MAPSTAMP_079 -->|tested-by| f_plugin_full_scripts_test_reqmap_bugs_py_477_515
  f_plugin_full_scripts_reqmap_engine_mapjson_py_139["plugin-full/scripts/reqmap_engine/mapjson.py:139"]
  ARCH_MAPSTAMP_079 -->|implements| f_plugin_full_scripts_reqmap_engine_mapjson_py_139
  ARCH_MCP_073["Serving the engine over MCP<br><small>ARCH-MCP-073</small>"]
  f_plugin_full_scripts_test_reqmap_gate_py_4520["plugin-full/scripts/test_reqmap_gate.py:4520"]
  ARCH_MCP_073 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_4520
  f_plugin_full_scripts_test_reqmap_report_py_5806_5842["plugin-full/scripts/test_reqmap_report.py:5806-5842"]
  ARCH_MCP_073 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_5806_5842
  f_plugin_full_scripts_reqmap_engine_mcp_py_10_414["plugin-full/scripts/reqmap_engine/mcp.py:10-414"]
  ARCH_MCP_073 -->|implements| f_plugin_full_scripts_reqmap_engine_mcp_py_10_414
  ARCH_MEMBERDRIFT_027["Reverse-direction member drift<br><small>ARCH-MEMBERDRIFT-027</small>"]
  f_plugin_full_scripts_test_reqmap_gate_py_333["plugin-full/scripts/test_reqmap_gate.py:333"]
  ARCH_MEMBERDRIFT_027 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_333
  f_plugin_full_scripts_reqmap_engine_bracedefs_py_16["plugin-full/scripts/reqmap_engine/bracedefs.py:16"]
  ARCH_MEMBERDRIFT_027 -->|implements| f_plugin_full_scripts_reqmap_engine_bracedefs_py_16
  f_plugin_full_scripts_reqmap_engine_locks_py_133_416["plugin-full/scripts/reqmap_engine/locks.py:133-416"]
  ARCH_MEMBERDRIFT_027 -->|implements| f_plugin_full_scripts_reqmap_engine_locks_py_133_416
  f_plugin_full_scripts_reqmap_engine_memberspans_py_5_70["plugin-full/scripts/reqmap_engine/memberspans.py:5-70"]
  ARCH_MEMBERDRIFT_027 -->|implements| f_plugin_full_scripts_reqmap_engine_memberspans_py_5_70
  f_plugin_full_scripts_reqmap_engine_rulesrepo_py_89["plugin-full/scripts/reqmap_engine/rulesrepo.py:89"]
  ARCH_MEMBERDRIFT_027 -->|implements| f_plugin_full_scripts_reqmap_engine_rulesrepo_py_89
  ARCH_MUTATION_080["Requirement-linked mutation testing<br><small>ARCH-MUTATION-080</small>"]
  style ARCH_MUTATION_080 fill:#eee,stroke:#bbb,color:#888
  ARCH_NEW_004["Scaffold a requirement<br><small>ARCH-NEW-004</small>"]
  style ARCH_NEW_004 fill:#eee,stroke:#bbb,color:#888
  ARCH_NEXT_013["What-should-I-do-next report<br><small>ARCH-NEXT-013</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_2074["plugin-full/scripts/test_reqmap_author.py:2074"]
  ARCH_NEXT_013 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_2074
  f_plugin_full_scripts_test_reqmap_report_py_1228_6456["plugin-full/scripts/test_reqmap_report.py:1228-6456"]
  ARCH_NEXT_013 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_1228_6456
  f_plugin_full_scripts_reqmap_engine_lintrules_py_18["plugin-full/scripts/reqmap_engine/lintrules.py:18"]
  ARCH_NEXT_013 -->|implements| f_plugin_full_scripts_reqmap_engine_lintrules_py_18
  f_plugin_full_scripts_reqmap_engine_orphans_py_212["plugin-full/scripts/reqmap_engine/orphans.py:212"]
  ARCH_NEXT_013 -->|implements| f_plugin_full_scripts_reqmap_engine_orphans_py_212
  f_plugin_full_scripts_reqmap_engine_risk_py_14_287["plugin-full/scripts/reqmap_engine/risk.py:14-287"]
  ARCH_NEXT_013 -->|implements| f_plugin_full_scripts_reqmap_engine_risk_py_14_287
  ARCH_OPENPAGE_083["One command opens the review, and a yes is written by the engine<br><small>ARCH-OPENPAGE-083</small>"]
  f_plugin_full_hooks_session_start_py_5["plugin-full/hooks/session_start.py:5"]
  ARCH_OPENPAGE_083 -->|implements| f_plugin_full_hooks_session_start_py_5
  f_plugin_full_scripts_reqmap_py_351["plugin-full/scripts/reqmap.py:351"]
  ARCH_OPENPAGE_083 -->|implements| f_plugin_full_scripts_reqmap_py_351
  f_plugin_full_scripts_test_reqmap_openpage_py_1["plugin-full/scripts/test_reqmap_openpage.py:1"]
  ARCH_OPENPAGE_083 -->|tested-by| f_plugin_full_scripts_test_reqmap_openpage_py_1
  f_plugin_full_scripts_reqmap_engine_openpage_py_248["plugin-full/scripts/reqmap_engine/openpage.py:248"]
  ARCH_OPENPAGE_083 -->|implements| f_plugin_full_scripts_reqmap_engine_openpage_py_248
  ARCH_ORPHANCODE_034["Orphan-code warning<br><small>ARCH-ORPHANCODE-034</small>"]
  f_plugin_full_scripts_test_reqmap_gate_py_443_3405["plugin-full/scripts/test_reqmap_gate.py:443-3405"]
  ARCH_ORPHANCODE_034 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_443_3405
  f_plugin_full_scripts_reqmap_engine_orphans_py_241["plugin-full/scripts/reqmap_engine/orphans.py:241"]
  ARCH_ORPHANCODE_034 -->|implements| f_plugin_full_scripts_reqmap_engine_orphans_py_241
  f_plugin_full_scripts_reqmap_engine_rulesrepo_py_160["plugin-full/scripts/reqmap_engine/rulesrepo.py:160"]
  ARCH_ORPHANCODE_034 -->|implements| f_plugin_full_scripts_reqmap_engine_rulesrepo_py_160
  ARCH_PARSE_001["Requirement reading<br><small>ARCH-PARSE-001</small>"]
  f_plugin_full_scripts_test_reqmap_gate_py_1278["plugin-full/scripts/test_reqmap_gate.py:1278"]
  ARCH_PARSE_001 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_1278
  f_plugin_full_scripts_test_reqmap_report_py_6207["plugin-full/scripts/test_reqmap_report.py:6207"]
  ARCH_PARSE_001 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_6207
  f_plugin_full_scripts_test_reqmap_scan_py_33_995["plugin-full/scripts/test_reqmap_scan.py:33-995"]
  ARCH_PARSE_001 -->|tested-by| f_plugin_full_scripts_test_reqmap_scan_py_33_995
  f_plugin_full_scripts_reqmap_engine_model_py_84_211["plugin-full/scripts/reqmap_engine/model.py:84-211"]
  ARCH_PARSE_001 -->|implements| f_plugin_full_scripts_reqmap_engine_model_py_84_211
  f_plugin_full_scripts_reqmap_engine_parse_py_9_138["plugin-full/scripts/reqmap_engine/parse.py:9-138"]
  ARCH_PARSE_001 -->|implements| f_plugin_full_scripts_reqmap_engine_parse_py_9_138
  ARCH_PIPE_046["A closed output pipe ends a command quietly<br><small>ARCH-PIPE-046</small>"]
  f_plugin_full_scripts_reqmap_py_464_485["plugin-full/scripts/reqmap.py:464-485"]
  ARCH_PIPE_046 -->|implements| f_plugin_full_scripts_reqmap_py_464_485
  f_plugin_full_scripts_test_reqmap_gate_py_2937["plugin-full/scripts/test_reqmap_gate.py:2937"]
  ARCH_PIPE_046 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_2937
  ARCH_PLANDRIFT_069["Plan items whose code has moved on without them<br><small>ARCH-PLANDRIFT-069</small>"]
  f_plugin_full_scripts_test_reqmap_report_py_3313["plugin-full/scripts/test_reqmap_report.py:3313"]
  ARCH_PLANDRIFT_069 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_3313
  f_plugin_full_scripts_reqmap_engine_plandrift_py_241_289["plugin-full/scripts/reqmap_engine/plandrift.py:241-289"]
  ARCH_PLANDRIFT_069 -->|implements| f_plugin_full_scripts_reqmap_engine_plandrift_py_241_289
  ARCH_PROMOTE_011["Confirmation is a human's answer, and an edit takes it back<br><small>ARCH-PROMOTE-011</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_203_3332["plugin-full/scripts/test_reqmap_author.py:203-3332"]
  ARCH_PROMOTE_011 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_203_3332
  f_plugin_full_scripts_test_reqmap_gate_py_949["plugin-full/scripts/test_reqmap_gate.py:949"]
  ARCH_PROMOTE_011 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_949
  f_plugin_full_scripts_test_reqmap_report_py_2091_2380["plugin-full/scripts/test_reqmap_report.py:2091-2380"]
  ARCH_PROMOTE_011 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_2091_2380
  f_plugin_full_scripts_reqmap_engine_author_py_126_165["plugin-full/scripts/reqmap_engine/author.py:126-165"]
  ARCH_PROMOTE_011 -->|implements| f_plugin_full_scripts_reqmap_engine_author_py_126_165
  ARCH_PROMOTE_TODO_001["Promote a TODO item into a requirement draft<br><small>ARCH-PROMOTE-TODO-001</small>"]
  style ARCH_PROMOTE_TODO_001 fill:#eee,stroke:#bbb,color:#888
  ARCH_PROSE_024["Prose capability classification & drafting<br><small>ARCH-PROSE-024</small>"]
  f_plugin_full_scripts_test_reqmap_scan_py_408_1453["plugin-full/scripts/test_reqmap_scan.py:408-1453"]
  ARCH_PROSE_024 -->|tested-by| f_plugin_full_scripts_test_reqmap_scan_py_408_1453
  f_plugin_full_scripts_reqmap_engine_draft_py_19_309["plugin-full/scripts/reqmap_engine/draft.py:19-309"]
  ARCH_PROSE_024 -->|implements| f_plugin_full_scripts_reqmap_engine_draft_py_19_309
  f_plugin_full_scripts_reqmap_engine_tags_py_336["plugin-full/scripts/reqmap_engine/tags.py:336"]
  ARCH_PROSE_024 -->|implements| f_plugin_full_scripts_reqmap_engine_tags_py_336
  ARCH_PYFLOOR_040["Declared Python support floor<br><small>ARCH-PYFLOOR-040</small>"]
  f__github_workflows_ci_yml_3[".github/workflows/ci.yml:3"]
  ARCH_PYFLOOR_040 -->|implements| f__github_workflows_ci_yml_3
  f_plugin_full_scripts_reqmap_py_61["plugin-full/scripts/reqmap.py:61"]
  ARCH_PYFLOOR_040 -->|implements| f_plugin_full_scripts_reqmap_py_61
  f_plugin_full_scripts_test_reqmap_gate_py_2367_3371["plugin-full/scripts/test_reqmap_gate.py:2367-3371"]
  ARCH_PYFLOOR_040 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_2367_3371
  ARCH_REGISTRYLAG_035["Registry-lag signal — commits since the requirements dir was last touched<br><small>ARCH-REGISTRYLAG-035</small>"]
  f_plugin_full_scripts_test_reqmap_report_py_1901["plugin-full/scripts/test_reqmap_report.py:1901"]
  ARCH_REGISTRYLAG_035 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_1901
  f_plugin_full_scripts_reqmap_engine_health_py_129_324["plugin-full/scripts/reqmap_engine/health.py:129-324"]
  ARCH_REGISTRYLAG_035 -->|implements| f_plugin_full_scripts_reqmap_engine_health_py_129_324
  ARCH_RELEASE_072["Releasing from the plan<br><small>ARCH-RELEASE-072</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_4991["plugin-full/scripts/test_reqmap_author.py:4991"]
  ARCH_RELEASE_072 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_4991
  f_plugin_full_scripts_reqmap_engine_plandrift_py_384_450["plugin-full/scripts/reqmap_engine/plandrift.py:384-450"]
  ARCH_RELEASE_072 -->|implements| f_plugin_full_scripts_reqmap_engine_plandrift_py_384_450
  f_plugin_full_scripts_reqmap_engine_release_py_1_306["plugin-full/scripts/reqmap_engine/release.py:1-306"]
  ARCH_RELEASE_072 -->|implements| f_plugin_full_scripts_reqmap_engine_release_py_1_306
  f_plugin_full_scripts_reqmap_engine_versions_py_1_263["plugin-full/scripts/reqmap_engine/versions.py:1-263"]
  ARCH_RELEASE_072 -->|implements| f_plugin_full_scripts_reqmap_engine_versions_py_1_263
  ARCH_REPRO_041["Committed build artifacts stay re-derivable<br><small>ARCH-REPRO-041</small>"]
  f__github_workflows_ci_yml_4[".github/workflows/ci.yml:4"]
  ARCH_REPRO_041 -->|implements| f__github_workflows_ci_yml_4
  f_scripts_test_pipeline_wiring_py_315["scripts/test_pipeline_wiring.py:315"]
  ARCH_REPRO_041 -->|tested-by| f_scripts_test_pipeline_wiring_py_315
  ARCH_RETIRE_064["Taking a requirement out of service<br><small>ARCH-RETIRE-064</small>"]
  style ARCH_RETIRE_064 fill:#eee,stroke:#bbb,color:#888
  ARCH_REVIEW_022["AI requirement-quality review (deterministic plan + advisory pass)<br><small>ARCH-REVIEW-022</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_1610["plugin-full/scripts/test_reqmap_author.py:1610"]
  ARCH_REVIEW_022 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_1610
  f_plugin_full_scripts_reqmap_engine_review_py_13["plugin-full/scripts/reqmap_engine/review.py:13"]
  ARCH_REVIEW_022 -->|implements| f_plugin_full_scripts_reqmap_engine_review_py_13
  f_plugin_full_skills_requirement_quality_review_SKILL_md_13["plugin-full/skills/requirement-quality-review/SKILL.md:13"]
  ARCH_REVIEW_022 -->|implements| f_plugin_full_skills_requirement_quality_review_SKILL_md_13
  f_plugin_full_skills_requirement_quality_review_SKILL_universal_md_16["plugin-full/skills/requirement-quality-review/SKILL.universal.md:16"]
  ARCH_REVIEW_022 -->|implements| f_plugin_full_skills_requirement_quality_review_SKILL_universal_md_16
  ARCH_REVIEWUI_082["The viewer opens on what needs a person<br><small>ARCH-REVIEWUI-082</small>"]
  f_app_scripts_smoke_review_jsx_1["app/scripts/smoke/review.jsx:1"]
  ARCH_REVIEWUI_082 -->|tested-by| f_app_scripts_smoke_review_jsx_1
  f_app_src_lib_data_js_79["app/src/lib/data.js:79"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_lib_data_js_79
  f_app_src_next_AllView_jsx_1["app/src/next/AllView.jsx:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_AllView_jsx_1
  f_app_src_next_AskCard_jsx_1["app/src/next/AskCard.jsx:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_AskCard_jsx_1
  f_app_src_next_AskTable_jsx_1["app/src/next/AskTable.jsx:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_AskTable_jsx_1
  f_app_src_next_Changes_jsx_1["app/src/next/Changes.jsx:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_Changes_jsx_1
  f_app_src_next_Command_jsx_1["app/src/next/Command.jsx:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_Command_jsx_1
  f_app_src_next_Inbox_jsx_1["app/src/next/Inbox.jsx:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_Inbox_jsx_1
  f_app_src_next_Menu_jsx_1["app/src/next/Menu.jsx:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_Menu_jsx_1
  f_app_src_next_NextApp_jsx_1["app/src/next/NextApp.jsx:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_NextApp_jsx_1
  f_app_src_next_ReqPage_jsx_1["app/src/next/ReqPage.jsx:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_ReqPage_jsx_1
  f_app_src_next_Shell_jsx_1["app/src/next/Shell.jsx:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_Shell_jsx_1
  f_app_src_next_askStrings_js_1["app/src/next/askStrings.js:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_askStrings_js_1
  f_app_src_next_assistant_js_1["app/src/next/assistant.js:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_assistant_js_1
  f_app_src_next_confirmFile_js_1["app/src/next/confirmFile.js:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_confirmFile_js_1
  f_app_src_next_diff_js_1["app/src/next/diff.js:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_diff_js_1
  f_app_src_next_model_js_1["app/src/next/model.js:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_model_js_1
  f_app_src_next_next_css_1["app/src/next/next.css:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_next_css_1
  f_app_src_next_questions_js_1["app/src/next/questions.js:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_questions_js_1
  f_app_src_next_strings_js_1["app/src/next/strings.js:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_strings_js_1
  f_app_src_next_text_jsx_1["app/src/next/text.jsx:1"]
  ARCH_REVIEWUI_082 -->|implements| f_app_src_next_text_jsx_1
  ARCH_ROADMAP_038["Roadmap coherence signals<br><small>ARCH-ROADMAP-038</small>"]
  f_plugin_full_scripts_test_reqmap_report_py_2452_5288["plugin-full/scripts/test_reqmap_report.py:2452-5288"]
  ARCH_ROADMAP_038 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_2452_5288
  f_plugin_full_scripts_reqmap_engine_health_py_332["plugin-full/scripts/reqmap_engine/health.py:332"]
  ARCH_ROADMAP_038 -->|implements| f_plugin_full_scripts_reqmap_engine_health_py_332
  f_plugin_full_scripts_reqmap_engine_mapdata_py_155_387["plugin-full/scripts/reqmap_engine/mapdata.py:155-387"]
  ARCH_ROADMAP_038 -->|implements| f_plugin_full_scripts_reqmap_engine_mapdata_py_155_387
  f_plugin_full_scripts_reqmap_engine_plandrift_py_470["plugin-full/scripts/reqmap_engine/plandrift.py:470"]
  ARCH_ROADMAP_038 -->|implements| f_plugin_full_scripts_reqmap_engine_plandrift_py_470
  f_plugin_full_scripts_reqmap_engine_targets_py_180["plugin-full/scripts/reqmap_engine/targets.py:180"]
  ARCH_ROADMAP_038 -->|implements| f_plugin_full_scripts_reqmap_engine_targets_py_180
  f_plugin_full_scripts_reqmap_engine_versions_py_184_234["plugin-full/scripts/reqmap_engine/versions.py:184-234"]
  ARCH_ROADMAP_038 -->|implements| f_plugin_full_scripts_reqmap_engine_versions_py_184_234
  ARCH_RULES_059["The gate rule registry<br><small>ARCH-RULES-059</small>"]
  f_plugin_full_scripts_test_reqmap_gate_py_3096_4310["plugin-full/scripts/test_reqmap_gate.py:3096-4310"]
  ARCH_RULES_059 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_3096_4310
  f_plugin_full_scripts_reqmap_engine_gate_py_60_435["plugin-full/scripts/reqmap_engine/gate.py:60-435"]
  ARCH_RULES_059 -->|implements| f_plugin_full_scripts_reqmap_engine_gate_py_60_435
  f_plugin_full_scripts_reqmap_engine_model_py_138_188["plugin-full/scripts/reqmap_engine/model.py:138-188"]
  ARCH_RULES_059 -->|implements| f_plugin_full_scripts_reqmap_engine_model_py_138_188
  f_plugin_full_scripts_reqmap_engine_specvalues_py_13["plugin-full/scripts/reqmap_engine/specvalues.py:13"]
  ARCH_RULES_059 -->|implements| f_plugin_full_scripts_reqmap_engine_specvalues_py_13
  f_plugin_full_scripts_reqmap_engine_workspace_py_145_214["plugin-full/scripts/reqmap_engine/workspace.py:145-214"]
  ARCH_RULES_059 -->|implements| f_plugin_full_scripts_reqmap_engine_workspace_py_145_214
  ARCH_SCAN_002["Member discovery<br><small>ARCH-SCAN-002</small>"]
  f_plugin_full_scripts_test_reqmap_scan_py_115_2072["plugin-full/scripts/test_reqmap_scan.py:115-2072"]
  ARCH_SCAN_002 -->|tested-by| f_plugin_full_scripts_test_reqmap_scan_py_115_2072
  f_plugin_full_scripts_reqmap_engine_scan_py_26_364["plugin-full/scripts/reqmap_engine/scan.py:26-364"]
  ARCH_SCAN_002 -->|implements| f_plugin_full_scripts_reqmap_engine_scan_py_26_364
  f_plugin_full_scripts_reqmap_engine_sections_py_66["plugin-full/scripts/reqmap_engine/sections.py:66"]
  ARCH_SCAN_002 -->|implements| f_plugin_full_scripts_reqmap_engine_sections_py_66
  f_plugin_full_scripts_reqmap_engine_tags_py_99_292["plugin-full/scripts/reqmap_engine/tags.py:99-292"]
  ARCH_SCAN_002 -->|implements| f_plugin_full_scripts_reqmap_engine_tags_py_99_292
  ARCH_SCANCACHE_023["Opt-in scan cache<br><small>ARCH-SCANCACHE-023</small>"]
  f_plugin_full_scripts_test_reqmap_scan_py_684["plugin-full/scripts/test_reqmap_scan.py:684"]
  ARCH_SCANCACHE_023 -->|tested-by| f_plugin_full_scripts_test_reqmap_scan_py_684
  f_plugin_full_scripts_reqmap_engine_scan_py_106_284["plugin-full/scripts/reqmap_engine/scan.py:106-284"]
  ARCH_SCANCACHE_023 -->|implements| f_plugin_full_scripts_reqmap_engine_scan_py_106_284
  ARCH_SEARCH_036["Free-text requirement search<br><small>ARCH-SEARCH-036</small>"]
  f_app_scripts_smoke_views_jsx_8["app/scripts/smoke/views.jsx:8"]
  ARCH_SEARCH_036 -->|tested-by| f_app_scripts_smoke_views_jsx_8
  f_app_src_lib_search_js_1["app/src/lib/search.js:1"]
  ARCH_SEARCH_036 -->|implements| f_app_src_lib_search_js_1
  f_plugin_full_scripts_test_reqmap_report_py_1610_6098["plugin-full/scripts/test_reqmap_report.py:1610-6098"]
  ARCH_SEARCH_036 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_1610_6098
  f_plugin_full_scripts_reqmap_engine_search_py_33_157["plugin-full/scripts/reqmap_engine/search.py:33-157"]
  ARCH_SEARCH_036 -->|implements| f_plugin_full_scripts_reqmap_engine_search_py_33_157
  ARCH_SECTIONS_068["Reading a requirement's sections<br><small>ARCH-SECTIONS-068</small>"]
  f_plugin_full_scripts_test_reqmap_scan_py_1776["plugin-full/scripts/test_reqmap_scan.py:1776"]
  ARCH_SECTIONS_068 -->|tested-by| f_plugin_full_scripts_test_reqmap_scan_py_1776
  f_plugin_full_scripts_reqmap_engine_sections_py_97_143["plugin-full/scripts/reqmap_engine/sections.py:97-143"]
  ARCH_SECTIONS_068 -->|implements| f_plugin_full_scripts_reqmap_engine_sections_py_97_143
  ARCH_SELFGATE_039["This repo's own gate wiring<br><small>ARCH-SELFGATE-039</small>"]
  f_plugin_full_scripts_test_reqmap_report_py_5909_5931["plugin-full/scripts/test_reqmap_report.py:5909-5931"]
  ARCH_SELFGATE_039 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_5909_5931
  f_scripts_bundle_skill_engine_py_2["scripts/bundle_skill_engine.py:2"]
  ARCH_SELFGATE_039 -->|implements| f_scripts_bundle_skill_engine_py_2
  f_scripts_changelog_notes_py_2["scripts/changelog_notes.py:2"]
  ARCH_SELFGATE_039 -->|implements| f_scripts_changelog_notes_py_2
  f_scripts_check_engine_budget_py_2["scripts/check_engine_budget.py:2"]
  ARCH_SELFGATE_039 -->|implements| f_scripts_check_engine_budget_py_2
  f_scripts_check_engine_bump_py_2["scripts/check_engine_bump.py:2"]
  ARCH_SELFGATE_039 -->|implements| f_scripts_check_engine_bump_py_2
  f_scripts_check_engine_perf_py_2["scripts/check_engine_perf.py:2"]
  ARCH_SELFGATE_039 -->|implements| f_scripts_check_engine_perf_py_2
  f_scripts_check_retired_verbs_py_2_228["scripts/check_retired_verbs.py:2-228"]
  ARCH_SELFGATE_039 -->|implements| f_scripts_check_retired_verbs_py_2_228
  f_scripts_check_versions_py_2["scripts/check_versions.py:2"]
  ARCH_SELFGATE_039 -->|implements| f_scripts_check_versions_py_2
  f_scripts_gen_tokens_py_2["scripts/gen_tokens.py:2"]
  ARCH_SELFGATE_039 -->|implements| f_scripts_gen_tokens_py_2
  f_scripts_test_bundle_skill_engine_py_30["scripts/test_bundle_skill_engine.py:30"]
  ARCH_SELFGATE_039 -->|tested-by| f_scripts_test_bundle_skill_engine_py_30
  f_scripts_test_changelog_notes_py_2["scripts/test_changelog_notes.py:2"]
  ARCH_SELFGATE_039 -->|tested-by| f_scripts_test_changelog_notes_py_2
  f_scripts_test_check_engine_budget_py_38["scripts/test_check_engine_budget.py:38"]
  ARCH_SELFGATE_039 -->|tested-by| f_scripts_test_check_engine_budget_py_38
  f_scripts_test_check_engine_bump_py_56["scripts/test_check_engine_bump.py:56"]
  ARCH_SELFGATE_039 -->|tested-by| f_scripts_test_check_engine_bump_py_56
  f_scripts_test_check_engine_perf_py_52["scripts/test_check_engine_perf.py:52"]
  ARCH_SELFGATE_039 -->|tested-by| f_scripts_test_check_engine_perf_py_52
  f_scripts_test_check_retired_verbs_py_12["scripts/test_check_retired_verbs.py:12"]
  ARCH_SELFGATE_039 -->|tested-by| f_scripts_test_check_retired_verbs_py_12
  f_scripts_test_check_versions_py_116_123["scripts/test_check_versions.py:116-123"]
  ARCH_SELFGATE_039 -->|tested-by| f_scripts_test_check_versions_py_116_123
  f_scripts_test_hooks_release_py_9["scripts/test_hooks_release.py:9"]
  ARCH_SELFGATE_039 -->|tested-by| f_scripts_test_hooks_release_py_9
  f_scripts_test_pipeline_wiring_py_66["scripts/test_pipeline_wiring.py:66"]
  ARCH_SELFGATE_039 -->|tested-by| f_scripts_test_pipeline_wiring_py_66
  ARCH_SHOW_015["Single-requirement dossier<br><small>ARCH-SHOW-015</small>"]
  f_plugin_full_scripts_test_reqmap_report_py_1395_4625["plugin-full/scripts/test_reqmap_report.py:1395-4625"]
  ARCH_SHOW_015 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_1395_4625
  f_plugin_full_scripts_test_reqmap_revisions_py_68["plugin-full/scripts/test_reqmap_revisions.py:68"]
  ARCH_SHOW_015 -->|tested-by| f_plugin_full_scripts_test_reqmap_revisions_py_68
  f_plugin_full_scripts_reqmap_engine_revisions_py_164["plugin-full/scripts/reqmap_engine/revisions.py:164"]
  ARCH_SHOW_015 -->|implements| f_plugin_full_scripts_reqmap_engine_revisions_py_164
  f_plugin_full_scripts_reqmap_engine_show_py_28_147["plugin-full/scripts/reqmap_engine/show.py:28-147"]
  ARCH_SHOW_015 -->|implements| f_plugin_full_scripts_reqmap_engine_show_py_28_147
  ARCH_SIMILAR_016["Duplicate-capability detector<br><small>ARCH-SIMILAR-016</small>"]
  f_plugin_full_scripts_test_reqmap_report_py_1529_5118["plugin-full/scripts/test_reqmap_report.py:1529-5118"]
  ARCH_SIMILAR_016 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_1529_5118
  f_plugin_full_scripts_reqmap_engine_similar_py_19_363["plugin-full/scripts/reqmap_engine/similar.py:19-363"]
  ARCH_SIMILAR_016 -->|implements| f_plugin_full_scripts_reqmap_engine_similar_py_19_363
  f_plugin_full_scripts_reqmap_engine_text_py_93["plugin-full/scripts/reqmap_engine/text.py:93"]
  ARCH_SIMILAR_016 -->|implements| f_plugin_full_scripts_reqmap_engine_text_py_93
  ARCH_SITE_026["Generate & maintain a project presentation page<br><small>ARCH-SITE-026</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_5220["plugin-full/scripts/test_reqmap_author.py:5220"]
  ARCH_SITE_026 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_5220
  f_plugin_full_scripts_reqmap_engine_git_py_101_120["plugin-full/scripts/reqmap_engine/git.py:101-120"]
  ARCH_SITE_026 -->|implements| f_plugin_full_scripts_reqmap_engine_git_py_101_120
  f_plugin_full_scripts_reqmap_engine_mapcmd_py_304["plugin-full/scripts/reqmap_engine/mapcmd.py:304"]
  ARCH_SITE_026 -->|implements| f_plugin_full_scripts_reqmap_engine_mapcmd_py_304
  f_plugin_full_scripts_reqmap_engine_site_py_13_159["plugin-full/scripts/reqmap_engine/site.py:13-159"]
  ARCH_SITE_026 -->|implements| f_plugin_full_scripts_reqmap_engine_site_py_13_159
  f_plugin_full_scripts_reqmap_engine_synctail_py_22["plugin-full/scripts/reqmap_engine/synctail.py:22"]
  ARCH_SITE_026 -->|implements| f_plugin_full_scripts_reqmap_engine_synctail_py_22
  ARCH_STALEENGINE_043["Stale vendored engine, reported in CI<br><small>ARCH-STALEENGINE-043</small>"]
  f_check_action_yml_3["check/action.yml:3"]
  ARCH_STALEENGINE_043 -->|implements| f_check_action_yml_3
  f_check_engine_staleness_py_2["check/engine_staleness.py:2"]
  ARCH_STALEENGINE_043 -->|implements| f_check_engine_staleness_py_2
  f_scripts_test_engine_staleness_py_49_184["scripts/test_engine_staleness.py:49-184"]
  ARCH_STALEENGINE_043 -->|tested-by| f_scripts_test_engine_staleness_py_49_184
  ARCH_SUGGESTVERIFIES_047["Suggest per-criterion 'verifies:' tags<br><small>ARCH-SUGGESTVERIFIES-047</small>"]
  style ARCH_SUGGESTVERIFIES_047 fill:#eee,stroke:#bbb,color:#888
  ARCH_TESTLINK_018["Test-link integrity check<br><small>ARCH-TESTLINK-018</small>"]
  f_plugin_full_scripts_test_reqmap_gate_py_721_3321["plugin-full/scripts/test_reqmap_gate.py:721-3321"]
  ARCH_TESTLINK_018 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_721_3321
  f_plugin_full_scripts_reqmap_engine_rules_py_190["plugin-full/scripts/reqmap_engine/rules.py:190"]
  ARCH_TESTLINK_018 -->|implements| f_plugin_full_scripts_reqmap_engine_rules_py_190
  f_plugin_full_scripts_reqmap_engine_workspace_py_100_124["plugin-full/scripts/reqmap_engine/workspace.py:100-124"]
  ARCH_TESTLINK_018 -->|implements| f_plugin_full_scripts_reqmap_engine_workspace_py_100_124
  ARCH_TESTRESULT_085["The last test run is read case by case<br><small>ARCH-TESTRESULT-085</small>"]
  f_plugin_full_scripts_test_reqmap_results_py_49["plugin-full/scripts/test_reqmap_results.py:49"]
  ARCH_TESTRESULT_085 -->|tested-by| f_plugin_full_scripts_test_reqmap_results_py_49
  f_plugin_full_scripts_reqmap_engine_results_py_6_238["plugin-full/scripts/reqmap_engine/results.py:6-238"]
  ARCH_TESTRESULT_085 -->|implements| f_plugin_full_scripts_reqmap_engine_results_py_6_238
  ARCH_TRACE_020["Upstream traceability<br><small>ARCH-TRACE-020</small>"]
  f_plugin_full_scripts_test_reqmap_gate_py_949_1540["plugin-full/scripts/test_reqmap_gate.py:949-1540"]
  ARCH_TRACE_020 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_949_1540
  f_plugin_full_scripts_reqmap_engine_axis_py_16_64["plugin-full/scripts/reqmap_engine/axis.py:16-64"]
  ARCH_TRACE_020 -->|implements| f_plugin_full_scripts_reqmap_engine_axis_py_16_64
  f_plugin_full_scripts_reqmap_engine_levelshape_py_17["plugin-full/scripts/reqmap_engine/levelshape.py:17"]
  ARCH_TRACE_020 -->|implements| f_plugin_full_scripts_reqmap_engine_levelshape_py_17
  f_plugin_full_scripts_reqmap_engine_mapdata_py_133_147["plugin-full/scripts/reqmap_engine/mapdata.py:133-147"]
  ARCH_TRACE_020 -->|implements| f_plugin_full_scripts_reqmap_engine_mapdata_py_133_147
  f_plugin_full_scripts_reqmap_engine_model_py_221_241["plugin-full/scripts/reqmap_engine/model.py:221-241"]
  ARCH_TRACE_020 -->|implements| f_plugin_full_scripts_reqmap_engine_model_py_221_241
  f_plugin_full_scripts_reqmap_engine_rules_py_54_286["plugin-full/scripts/reqmap_engine/rules.py:54-286"]
  ARCH_TRACE_020 -->|implements| f_plugin_full_scripts_reqmap_engine_rules_py_54_286
  f_plugin_full_scripts_reqmap_engine_show_py_65["plugin-full/scripts/reqmap_engine/show.py:65"]
  ARCH_TRACE_020 -->|implements| f_plugin_full_scripts_reqmap_engine_show_py_65
  ARCH_TRACKED_042["Untracked members reported<br><small>ARCH-TRACKED-042</small>"]
  f_plugin_full_scripts_test_reqmap_scan_py_902["plugin-full/scripts/test_reqmap_scan.py:902"]
  ARCH_TRACKED_042 -->|tested-by| f_plugin_full_scripts_test_reqmap_scan_py_902
  f_plugin_full_scripts_reqmap_engine_orphans_py_15["plugin-full/scripts/reqmap_engine/orphans.py:15"]
  ARCH_TRACKED_042 -->|implements| f_plugin_full_scripts_reqmap_engine_orphans_py_15
  f_plugin_full_scripts_reqmap_engine_rulesrepo_py_122["plugin-full/scripts/reqmap_engine/rulesrepo.py:122"]
  ARCH_TRACKED_042 -->|implements| f_plugin_full_scripts_reqmap_engine_rulesrepo_py_122
  ARCH_TRANSLATE_044["Reading a cached requirement translation into the map<br><small>ARCH-TRANSLATE-044</small>"]
  f_plugin_full_scripts_test_reqmap_author_py_962["plugin-full/scripts/test_reqmap_author.py:962"]
  ARCH_TRANSLATE_044 -->|tested-by| f_plugin_full_scripts_test_reqmap_author_py_962
  f_plugin_full_scripts_reqmap_engine_i18n_py_14_97["plugin-full/scripts/reqmap_engine/i18n.py:14-97"]
  ARCH_TRANSLATE_044 -->|implements| f_plugin_full_scripts_reqmap_engine_i18n_py_14_97
  ARCH_UNREADABLE_070["Source files the scan cannot decode<br><small>ARCH-UNREADABLE-070</small>"]
  f_plugin_full_scripts_test_reqmap_scan_py_1913_2013["plugin-full/scripts/test_reqmap_scan.py:1913-2013"]
  ARCH_UNREADABLE_070 -->|tested-by| f_plugin_full_scripts_test_reqmap_scan_py_1913_2013
  f_plugin_full_scripts_reqmap_engine_orphans_py_267["plugin-full/scripts/reqmap_engine/orphans.py:267"]
  ARCH_UNREADABLE_070 -->|implements| f_plugin_full_scripts_reqmap_engine_orphans_py_267
  f_plugin_full_scripts_reqmap_engine_rulesrepo_py_149["plugin-full/scripts/reqmap_engine/rulesrepo.py:149"]
  ARCH_UNREADABLE_070 -->|implements| f_plugin_full_scripts_reqmap_engine_rulesrepo_py_149
  f_plugin_full_scripts_reqmap_engine_scan_py_197_238["plugin-full/scripts/reqmap_engine/scan.py:197-238"]
  ARCH_UNREADABLE_070 -->|implements| f_plugin_full_scripts_reqmap_engine_scan_py_197_238
  ARCH_UNSCANNEDTAG_045["Tags in unscanned file types reported<br><small>ARCH-UNSCANNEDTAG-045</small>"]
  f_plugin_full_scripts_test_reqmap_scan_py_1081["plugin-full/scripts/test_reqmap_scan.py:1081"]
  ARCH_UNSCANNEDTAG_045 -->|tested-by| f_plugin_full_scripts_test_reqmap_scan_py_1081
  f_plugin_full_scripts_reqmap_engine_orphans_py_61["plugin-full/scripts/reqmap_engine/orphans.py:61"]
  ARCH_UNSCANNEDTAG_045 -->|implements| f_plugin_full_scripts_reqmap_engine_orphans_py_61
  f_plugin_full_scripts_reqmap_engine_rulesrepo_py_135["plugin-full/scripts/reqmap_engine/rulesrepo.py:135"]
  ARCH_UNSCANNEDTAG_045 -->|implements| f_plugin_full_scripts_reqmap_engine_rulesrepo_py_135
  ARCH_VIEWER_007["Self-contained HTML map viewer<br><small>ARCH-VIEWER-007</small>"]
  f_app_scripts_run_ssr_smoke_mjs_1["app/scripts/run-ssr-smoke.mjs:1"]
  ARCH_VIEWER_007 -->|implements| f_app_scripts_run_ssr_smoke_mjs_1
  f_app_scripts_ssr_smoke_jsx_1["app/scripts/ssr-smoke.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_scripts_ssr_smoke_jsx_1
  f_app_scripts_sync_data_mjs_1["app/scripts/sync-data.mjs:1"]
  ARCH_VIEWER_007 -->|implements| f_app_scripts_sync_data_mjs_1
  f_app_scripts_smoke_edges_jsx_1["app/scripts/smoke/edges.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_scripts_smoke_edges_jsx_1
  f_app_scripts_smoke_explorer_jsx_1["app/scripts/smoke/explorer.jsx:1"]
  ARCH_VIEWER_007 -->|tested-by| f_app_scripts_smoke_explorer_jsx_1
  f_app_scripts_smoke_fixes_jsx_1["app/scripts/smoke/fixes.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_scripts_smoke_fixes_jsx_1
  f_app_scripts_smoke_harness_jsx_1["app/scripts/smoke/harness.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_scripts_smoke_harness_jsx_1
  f_app_scripts_smoke_history_jsx_1["app/scripts/smoke/history.jsx:1"]
  ARCH_VIEWER_007 -->|tested-by| f_app_scripts_smoke_history_jsx_1
  f_app_scripts_smoke_modules_jsx_1["app/scripts/smoke/modules.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_scripts_smoke_modules_jsx_1
  f_app_scripts_smoke_rail_jsx_1["app/scripts/smoke/rail.jsx:1"]
  ARCH_VIEWER_007 -->|tested-by| f_app_scripts_smoke_rail_jsx_1
  f_app_scripts_smoke_report_jsx_1["app/scripts/smoke/report.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_scripts_smoke_report_jsx_1
  f_app_scripts_smoke_views_jsx_4["app/scripts/smoke/views.jsx:4"]
  ARCH_VIEWER_007 -->|tested-by| f_app_scripts_smoke_views_jsx_4
  f_app_src_App_jsx_1["app/src/App.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_App_jsx_1
  f_app_src_main_jsx_1["app/src/main.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_main_jsx_1
  f_app_src_components_NoMap_jsx_1["app/src/components/NoMap.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_components_NoMap_jsx_1
  f_app_src_components_Rail_jsx_1["app/src/components/Rail.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_components_Rail_jsx_1
  f_app_src_components_TopBar_jsx_1["app/src/components/TopBar.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_components_TopBar_jsx_1
  f_app_src_lib_canvasZoom_jsx_1["app/src/lib/canvasZoom.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_lib_canvasZoom_jsx_1
  f_app_src_lib_data_js_1["app/src/lib/data.js:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_lib_data_js_1
  f_app_src_lib_i18n_de_js_1["app/src/lib/i18n.de.js:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_lib_i18n_de_js_1
  f_app_src_lib_i18n_jsx_1["app/src/lib/i18n.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_lib_i18n_jsx_1
  f_app_src_lib_i18n_ro_js_1["app/src/lib/i18n.ro.js:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_lib_i18n_ro_js_1
  f_app_src_lib_icons_jsx_1["app/src/lib/icons.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_lib_icons_jsx_1
  f_app_src_lib_layout_js_1["app/src/lib/layout.js:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_lib_layout_js_1
  f_app_src_lib_loadData_js_1["app/src/lib/loadData.js:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_lib_loadData_js_1
  f_app_src_lib_modules_js_1["app/src/lib/modules.js:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_lib_modules_js_1
  f_app_src_lib_planBars_js_1["app/src/lib/planBars.js:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_lib_planBars_js_1
  f_app_src_lib_report_js_1["app/src/lib/report.js:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_lib_report_js_1
  f_app_src_lib_reportMarkdown_js_1["app/src/lib/reportMarkdown.js:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_lib_reportMarkdown_js_1
  f_app_src_lib_timeline_js_1["app/src/lib/timeline.js:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_lib_timeline_js_1
  f_app_src_lib_tree_js_1["app/src/lib/tree.js:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_lib_tree_js_1
  f_app_src_lib_ui_jsx_1["app/src/lib/ui.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_lib_ui_jsx_1
  f_app_src_lib_useDragPan_js_1["app/src/lib/useDragPan.js:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_lib_useDragPan_js_1
  f_app_src_styles_app_css_1["app/src/styles/app.css:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_styles_app_css_1
  f_app_src_styles_colors_and_type_css_1["app/src/styles/colors_and_type.css:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_styles_colors_and_type_css_1
  f_app_src_views_CommandsView_jsx_1["app/src/views/CommandsView.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_CommandsView_jsx_1
  f_app_src_views_ExplorerView_jsx_1["app/src/views/ExplorerView.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_ExplorerView_jsx_1
  f_app_src_views_ProblemsView_jsx_1["app/src/views/ProblemsView.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_ProblemsView_jsx_1
  f_app_src_views_QuestionsView_jsx_1["app/src/views/QuestionsView.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_QuestionsView_jsx_1
  f_app_src_views_ReportView_jsx_1["app/src/views/ReportView.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_ReportView_jsx_1
  f_app_src_views_RoadmapView_jsx_1["app/src/views/RoadmapView.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_RoadmapView_jsx_1
  f_app_src_views_SpecDoc_jsx_1["app/src/views/SpecDoc.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_SpecDoc_jsx_1
  f_app_src_views_commands_CommandGroup_jsx_1["app/src/views/commands/CommandGroup.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_commands_CommandGroup_jsx_1
  f_app_src_views_explorer_ExplorerFilters_jsx_1["app/src/views/explorer/ExplorerFilters.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_explorer_ExplorerFilters_jsx_1
  f_app_src_views_explorer_Neighborhood_jsx_1["app/src/views/explorer/Neighborhood.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_explorer_Neighborhood_jsx_1
  f_app_src_views_problems_ModuleGroups_jsx_1["app/src/views/problems/ModuleGroups.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_problems_ModuleGroups_jsx_1
  f_app_src_views_problems_ProblemsPanels_jsx_1["app/src/views/problems/ProblemsPanels.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_problems_ProblemsPanels_jsx_1
  f_app_src_views_report_ReportSections_jsx_1["app/src/views/report/ReportSections.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_report_ReportSections_jsx_1
  f_app_src_views_roadmap_EntryBody_jsx_1["app/src/views/roadmap/EntryBody.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_roadmap_EntryBody_jsx_1
  f_app_src_views_roadmap_GanttLanes_jsx_1["app/src/views/roadmap/GanttLanes.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_roadmap_GanttLanes_jsx_1
  f_app_src_views_roadmap_GanttRuler_jsx_1["app/src/views/roadmap/GanttRuler.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_roadmap_GanttRuler_jsx_1
  f_app_src_views_roadmap_PlanGantt_jsx_1["app/src/views/roadmap/PlanGantt.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_roadmap_PlanGantt_jsx_1
  f_app_src_views_roadmap_PlanNotes_jsx_1["app/src/views/roadmap/PlanNotes.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_roadmap_PlanNotes_jsx_1
  f_app_src_views_roadmap_ganttLayout_js_1["app/src/views/roadmap/ganttLayout.js:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_roadmap_ganttLayout_js_1
  f_app_src_views_spec_SpecParts_jsx_1["app/src/views/spec/SpecParts.jsx:1"]
  ARCH_VIEWER_007 -->|implements| f_app_src_views_spec_SpecParts_jsx_1
  ARCH_VIEWERFILE_074["The viewer ships as one self-contained HTML file<br><small>ARCH-VIEWERFILE-074</small>"]
  f_app_vite_viewer_config_js_1["app/vite.viewer.config.js:1"]
  ARCH_VIEWERFILE_074 -->|implements| f_app_vite_viewer_config_js_1
  f_plugin_full_scripts_test_reqmap_report_py_640_5037["plugin-full/scripts/test_reqmap_report.py:640-5037"]
  ARCH_VIEWERFILE_074 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_640_5037
  f_plugin_full_scripts_reqmap_engine_viewer_py_18_52["plugin-full/scripts/reqmap_engine/viewer.py:18-52"]
  ARCH_VIEWERFILE_074 -->|implements| f_plugin_full_scripts_reqmap_engine_viewer_py_18_52
  ARCH_VLEVEL_037["Verification levels<br><small>ARCH-VLEVEL-037</small>"]
  f_plugin_full_scripts_test_reqmap_gate_py_179_235["plugin-full/scripts/test_reqmap_gate.py:179-235"]
  ARCH_VLEVEL_037 -->|tested-by| f_plugin_full_scripts_test_reqmap_gate_py_179_235
  f_plugin_full_scripts_test_reqmap_report_py_1486_1495["plugin-full/scripts/test_reqmap_report.py:1486-1495"]
  ARCH_VLEVEL_037 -->|tested-by| f_plugin_full_scripts_test_reqmap_report_py_1486_1495
  f_plugin_full_scripts_test_reqmap_scan_py_264_334["plugin-full/scripts/test_reqmap_scan.py:264-334"]
  ARCH_VLEVEL_037 -->|tested-by| f_plugin_full_scripts_test_reqmap_scan_py_264_334
  f_plugin_full_scripts_reqmap_engine_rules_py_135_152["plugin-full/scripts/reqmap_engine/rules.py:135-152"]
  ARCH_VLEVEL_037 -->|implements| f_plugin_full_scripts_reqmap_engine_rules_py_135_152
  f_plugin_full_scripts_reqmap_engine_scan_py_396["plugin-full/scripts/reqmap_engine/scan.py:396"]
  ARCH_VLEVEL_037 -->|implements| f_plugin_full_scripts_reqmap_engine_scan_py_396
  f_plugin_full_scripts_reqmap_engine_show_py_28["plugin-full/scripts/reqmap_engine/show.py:28"]
  ARCH_VLEVEL_037 -->|implements| f_plugin_full_scripts_reqmap_engine_show_py_28
  f_scripts_test_cross_tool_py_84["scripts/test_cross_tool.py:84"]
  ARCH_VLEVEL_037 -->|tested-by| f_scripts_test_cross_tool_py_84
  SYS_AUTHOR_101["Authoring and evolving a requirement<br><small>SYS-AUTHOR-101</small>"]
  style SYS_AUTHOR_101 fill:#eee,stroke:#bbb,color:#888
  SYS_DRIFT_109["Noticing what moved without the specification<br><small>SYS-DRIFT-109</small>"]
  style SYS_DRIFT_109 fill:#eee,stroke:#bbb,color:#888
  SYS_GATE_102["Keeping code and specification linked<br><small>SYS-GATE-102</small>"]
  style SYS_GATE_102 fill:#eee,stroke:#bbb,color:#888
  SYS_QUALITY_104["Keeping requirements readable<br><small>SYS-QUALITY-104</small>"]
  style SYS_QUALITY_104 fill:#eee,stroke:#bbb,color:#888
  SYS_READ_103["Reading a repository<br><small>SYS-READ-103</small>"]
  style SYS_READ_103 fill:#eee,stroke:#bbb,color:#888
  SYS_REPORT_105["Answering what is here and what to do next<br><small>SYS-REPORT-105</small>"]
  style SYS_REPORT_105 fill:#eee,stroke:#bbb,color:#888
  SYS_SHIP_108["Adopting and shipping the engine<br><small>SYS-SHIP-108</small>"]
  style SYS_SHIP_108 fill:#eee,stroke:#bbb,color:#888
  SYS_SSOT_001["Stakeholder need — specs and code stay in sync<br><small>SYS-SSOT-001</small>"]
  style SYS_SSOT_001 fill:#eee,stroke:#bbb,color:#888
  SYS_VISUAL_106["Seeing the system at a glance<br><small>SYS-VISUAL-106</small>"]
  style SYS_VISUAL_106 fill:#eee,stroke:#bbb,color:#888
  SYS_VMODEL_107["Placing a requirement in the V<br><small>SYS-VMODEL-107</small>"]
  style SYS_VMODEL_107 fill:#eee,stroke:#bbb,color:#888
```

## Dependency Map

_Area-level coupling: one box per area (N caps), arrow A->B = some capability in A depends on one in B. The System Map has the per-capability detail._

```mermaid
graph LR
  a_ARCH["ARCH<br><small>78 caps</small>"]
  a_REQ["REQ<br><small>377 caps</small>"]
  a_SYS["SYS<br><small>10 caps</small>"]
  a_ARCH --> a_REQ
  a_REQ --> a_ARCH
  style a_ARCH stroke-width:3px
  style a_REQ stroke-width:3px
```

## Risk & Unknowns

_Requirements needing attention: red = unimplemented (confirmed, no code); orange = unreviewed (promote after review); yellow = untested (implemented but no tested-by — set `test_exempt` to silence), or unverified-intent (open verify-intent question)._

```mermaid
graph LR
  subgraph sg_ARCH["ARCH"]
    ARCH_DRIFT_003["Contract hashing & lock<br><small>ARCH-DRIFT-003</small><br>unreviewed"]
    ARCH_NEXT_013["What-should-I-do-next report<br><small>ARCH-NEXT-013</small><br>unreviewed"]
    ARCH_REVIEWUI_082["The viewer opens on what needs a person<br><small>ARCH-REVIEWUI-082</small><br>unreviewed"]
    ARCH_RULES_059["The gate rule registry<br><small>ARCH-RULES-059</small><br>unreviewed"]
  end
  subgraph sg_REQ["REQ"]
    REQ_CHECK_830["Milestone shape and lock-file warnings<br><small>REQ-CHECK-830</small><br>unreviewed"]
    REQ_CHECK_1036["A bare gate says only what is broken<br><small>REQ-CHECK-1036</small><br>unreviewed"]
    REQ_DRIFT_988["The waiver leaves a trace<br><small>REQ-DRIFT-988</small><br>unreviewed"]
    REQ_DRIFT_1227["A waiver names its requirements<br><small>REQ-DRIFT-1227</small><br>unreviewed"]
    REQ_EVIDENCE_1195["A question knows where it stands in its file<br><small>REQ-EVIDENCE-1195</small><br>unreviewed"]
    REQ_MEMBERDRIFT_880["Warning when code moves ahead of its spec<br><small>REQ-MEMBERDRIFT-880</small><br>unreviewed"]
    REQ_MEMBERDRIFT_1172["The code a branch changed is listed until it merges<br><small>REQ-MEMBERDRIFT-1172</small><br>unreviewed"]
    REQ_TESTGAPS_1146["The worklist names the tagged tests that cannot fail<br><small>REQ-TESTGAPS-1146</small><br>unreviewed"]
    REQ_TESTGAPS_1147["C and C++ tests that cannot fail are named too<br><small>REQ-TESTGAPS-1147</small><br>unreviewed"]
    REQ_NEXT_1163["The next commands to run, with why<br><small>REQ-NEXT-1163</small><br>unreviewed"]
    REQ_OPENPAGE_1194["An answer is one line under its question<br><small>REQ-OPENPAGE-1194</small><br>unreviewed"]
    REQ_REVIEWUI_1231["Clear questions are answered in one table<br><small>REQ-REVIEWUI-1231</small><br>unreviewed"]
    REQ_REVIEWUI_1232["Questions come in the order of what waits<br><small>REQ-REVIEWUI-1232</small><br>unreviewed"]
    REQ_IMPACT_1229["Explain the impact of a change on the requirement page<br><small>REQ-IMPACT-1229</small><br>unreviewed"]
    REQ_PROOF_1230["Check case evidence against a local test report<br><small>REQ-PROOF-1230</small><br>unreviewed"]
    REQ_EXPLORE_1233["Explore a requirement in the offline review viewer<br><small>REQ-EXPLORE-1233</small><br>unreviewed"]
    REQ_RULES_1228["A requirement that loses its proof is a finding<br><small>REQ-RULES-1228</small><br>unreviewed"]
    REQ_MAPSPREVIEW_1226["Explore one requirement in a local Maps preview<br><small>REQ-MAPSPREVIEW-1226</small><br>unreviewed"]
  end
  style REQ_CHECK_830 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_CHECK_1036 fill:#fff3cd,stroke:#a66,color:#630
  style ARCH_DRIFT_003 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_DRIFT_988 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_DRIFT_1227 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_EVIDENCE_1195 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_MEMBERDRIFT_880 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_MEMBERDRIFT_1172 fill:#fff3cd,stroke:#a66,color:#630
  style ARCH_NEXT_013 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_TESTGAPS_1146 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_TESTGAPS_1147 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_NEXT_1163 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_OPENPAGE_1194 fill:#fff3cd,stroke:#a66,color:#630
  style ARCH_REVIEWUI_082 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_REVIEWUI_1231 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_REVIEWUI_1232 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_IMPACT_1229 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_PROOF_1230 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_EXPLORE_1233 fill:#fff3cd,stroke:#a66,color:#630
  style ARCH_RULES_059 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_RULES_1228 fill:#fff3cd,stroke:#a66,color:#630
  style REQ_MAPSPREVIEW_1226 fill:#fff3cd,stroke:#a66,color:#630
```

### Risk Table

| ID | status | members | dependents | risks | recommendation |
| --- | --- | --- | --- | --- | --- |
| REQ-CHECK-830 | draft | 4 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-CHECK-1036 | draft | 6 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| ARCH-DRIFT-003 | draft | 16 | 8 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-DRIFT-988 | draft | 9 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-DRIFT-1227 | draft | 4 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-EVIDENCE-1195 | draft | 2 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-MEMBERDRIFT-880 | draft | 7 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-MEMBERDRIFT-1172 | draft | 9 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| ARCH-NEXT-013 | draft | 24 | 3 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-TESTGAPS-1146 | draft | 15 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-TESTGAPS-1147 | draft | 4 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-NEXT-1163 | draft | 7 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-OPENPAGE-1194 | draft | 4 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| ARCH-REVIEWUI-082 | draft | 21 | 1 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-REVIEWUI-1231 | draft | 5 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-REVIEWUI-1232 | draft | 3 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-IMPACT-1229 | draft | 5 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-PROOF-1230 | draft | 8 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-EXPLORE-1233 | draft | 9 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| ARCH-RULES-059 | draft | 16 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-RULES-1228 | draft | 6 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
| REQ-MAPSPREVIEW-1226 | draft | 7 | 0 | unreviewed | Draft/baseline, not yet validated: review the contract against the code and the tests already linked, then promote to `confirmed`. Until then it is tracked, not enforced. |
