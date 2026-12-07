# Fixed bugs

| ID | Bug | Module | Priority | Found | Fixed | Version | Commit | Note |
|---|---|---|---|---|---|---|---|---|
| questions:B1 | ask --review sends an empty `acceptance` list for every requirement, so the AI reviewer never sees a case | questions | P2 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
| questions:B2 | clarify asks every atomic-form (Scenario:) requirement for a failure case, even when the Scenario is the failure path | questions | P3 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
| questions:B3 | ask --review `verify_intent` includes answered questions and flattens decision questions | questions | P3 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
| questions:B4 | ask --review flags `more_contract_than_acceptance` on clauses that hand their cases to a child requirement; clarify deliberately does not | questions | P3 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
| gate:B4 | RM013 double-counts a repeated case label and lists it twice as missing | gate | P3 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
| lint:B1 | Prose lint reads HTML comments inside ## Description as normative text (vague-term / redundant-modal / stacked-conditions misfire) | lint | P3 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
| lint:B2 | _sentences splits on abbreviations and on periods inside code spans, so question-too-long and statement-too-long fire on short text | lint | P3 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
| lint:B5 | stacked-conditions counts 'and'/'or' inside backticked code | lint | P3 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
| parse:B1 | Module-file separator `--------------------` leaks into Context notes, the last case's text and the `accept` block (visible in committed _map.json) | parse | P3 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
| authoring:B1 | retire --delete corrupts comma-list tags: strips the wrong member, or leaves a dangling tag | authoring | P2 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
| authoring:B2 | append_bug numbers every new bug B1 when the ID column is not the first column | authoring | P2 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
| map:B1 | Requirement-to-Code diagram paints exempt need/aggregate requirements red as a gap, and misses tested-by-only gaps | map | P3 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
| gate:B3 | RM018 under --since says 'no members tagged — add an implements: tag' for a requirement that has members | gate | P3 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
| planning:B2 | Plan drift reports a file as "gone" when it exists but is excluded by .reqmapignore (false positive on this repo's own plan) | planning | P3 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
| planning:B5 | plan_drift reports files that exist as 'gone': its path index only holds scanned code files, not the repository's files | planning | P3 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
| viewer:B1 | Gantt bar note opens the wrong ROADMAP item because buildPlanBars drops the bar's `roadmap` key | viewer | P2 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
| viewer:B4 | Toolbar 'next … due' uses the UTC date while the chart's today uses local time | viewer | P3 | 2026-12-06 | 2026-12-07 | 8.33.2 | d2f2cb9 |  |
