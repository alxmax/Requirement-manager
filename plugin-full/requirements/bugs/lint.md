# Bugs — lint

| ID | Bug | Priority | Date | Where | Why it matters | Source |
|---|---|---|---|---|---|---|
| B3 | Code-draft questions cite the wrong line and snippet when a Python file contains a form feed (or \x1c-\x1e, \x85, ) | P3* | 2026-12-06 | scripts/reqmap_engine/draftquestions.py:144 | draft_questions takes line numbers from ast and tokenize, which count only \n, \r\n and \r. | bug hunt 2026-12-06; ARCH-EXTRACT-008 REQ-EXTRACT-1099 |
| B4 | Atomic-form requirements: lint never checks the statement, and clarify's no-failure-case ignores the Scenario | P3* | 2026-12-06 | scripts/reqmap_engine/clarify.py:243 | _bullets treats an atomic body's `>` statement as the one Contract clause, and clarify asks vague-term on it. | bug hunt 2026-12-06; ARCH-CLARIFY-062 REQ-CLARIFY-956 REQ-CLARIFY-1102 REQ-LINT-863 ARCH-LINTCHECKS-025 REQ-ATOMICFORM-053 |
