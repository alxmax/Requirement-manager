# Bugs — scan

| ID | Bug | Priority | Date | Where | Why it matters | Source |
|---|---|---|---|---|---|---|
| B4 | A UTF-8 BOM Python file loses per-definition drift keys and vacuous-test detection | P3* | 2026-12-06 | scripts/reqmap_engine/memberspans.py:23 | _py_def_spans opens with encoding='utf-8', not 'utf-8-sig', and passes the str to ast.parse, which rejects a leading U+FEFF ('invalid non-printable character U+FEFF'). | bug hunt 2026-12-06; REQ-MEMBERDRIFT-982 REQ-MEMBERDRIFT-1134 REQ-TESTGAPS-1146 ARCH-UNREADABLE-070 REQ-UNREADABLE-1004 |
| B5 | .reqmapignore matching is case-insensitive on Windows only, so the committed map depends on the OS | P3* | 2026-12-06 | scripts/reqmap_engine/scan.py:167 | _walk_files, _prune_dirs and orphans.tagged_unscanned_files match ignore patterns with fnmatch.fnmatch, which applies os.path.normcase. | bug hunt 2026-12-06; REQ-SCAN-909 ARCH-SCAN-002 REQ-UNSCANNEDTAG-939 |
| B6 | REQUIREMENT_SOURCES glob fails when the repo path contains glob metacharacters | P3* | 2026-12-06 | scripts/reqmap_engine/customtrace.py:227 | _matching passes os.path.join(base, pattern) to glob.glob without escaping base. | bug hunt 2026-12-06; REQ-CUSTOMTRACE-1113 ARCH-CUSTOMTRACE-077 |
