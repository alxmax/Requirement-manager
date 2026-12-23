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
| init-design:B2 | init's source tagging silently deletes non-UTF-8 bytes (cp1252/latin-1) from the file it rewrites | init-design | P1 | 2026-12-06 | 2026-12-08 | 8.33.3 | 2d4bfac |  |
| init-design:B1 | init's source tagging puts the tag line in front of a UTF-8 BOM, so Python files no longer parse | init-design | P2 | 2026-12-06 | 2026-12-08 | 8.33.3 | 2d4bfac |  |
| git:B2 | CHANGELOG.md that is not UTF-8 crashes `sync` and `gate --risk` | git | P2 | 2026-12-06 | 2026-12-08 | 8.33.3 | 2d4bfac |  |
| git:B5 | A UTF-8 BOM on CHANGELOG.md drops the newest release, which skews the version baseline and alignment warnings | git | P2 | 2026-12-06 | 2026-12-08 | 8.33.3 | 2d4bfac |  |
| scan:B3 | _scan_untagged lists a UTF-16 source as untagged even though scan_all reads its tags | scan | P2 | 2026-12-06 | 2026-12-08 | 8.33.3 | 2d4bfac |  |
| mcp-audit:B1 | A malformed _audit.json crashes bare `gate` with a traceback instead of reporting INPUT:audit | mcp-audit | P2 | 2026-12-06 | 2026-12-08 | 8.33.4 | 2293f0d |  |
| mcp-audit:B2 | AUDIT_MIN_POSITIVES=0 (config or plan) crashes gate, gate --audit and sync with None < float | mcp-audit | P2 | 2026-12-06 | 2026-12-08 | 8.33.4 | 2293f0d |  |
| gate:B1 | A malformed _findings_triage.json crashes sync and the bare gate with a traceback | gate | P2 | 2026-12-06 | 2026-12-08 | 8.33.4 | 2293f0d |  |
| parse:B3 | _config.json dict values and fractional ints are accepted without a check: AUDIT_BANDS {"stop_after": "20"} later crashes with TypeError, LINT_AC_MIN 3.7 silently becomes 3 | parse | P2 | 2026-12-06 | 2026-12-08 | 8.33.4 | 2293f0d |  |
| planning:B1 | An impossible calendar date (e.g. 2026-04-31) passes every check and silently erases the whole release cadence | planning | P2 | 2026-12-06 | 2026-12-08 | 8.33.4 | 2293f0d |  |
| planning:B4 | RM037 misreads a wrong-typed bars/milestones container: a single bar object gets a misleading 'dropped - needs a title' message per key, and a milestones list is silent | planning | P2 | 2026-12-06 | 2026-12-08 | 8.33.4 | 2293f0d |  |
| git:B1 | History crashes (ValueError) when a requirement file path contains a space and the file was ever deleted | git | P2 | 2026-12-06 | 2026-12-08 | 8.33.5 | 9df170e |  |
| git:B3 | `init --watch` silently drops every changed or untracked file with a non-ASCII name | git | P2 | 2026-12-06 | 2026-12-08 | 8.33.5 | 9df170e |  |
| scan:B2 | The 'auto' TRACE_TAGS role depends on where the repo is cloned: absolute path passed to _is_test_path | scan | P2 | 2026-12-06 | 2026-12-08 | 8.33.5 | 9df170e |  |
| scan:B1 | bracedefs drops every operator==/!=/<=/>=/+= definition and any template with a default argument | scan | P2 | 2026-12-06 | 2026-12-08 | 8.33.5 | 9df170e |  |
| parse:B2 | RM038 misses a Python/JS definition followed by a trailing comment, at EOF, or with a numeric underscore (silent pass) | parse | P2 | 2026-12-06 | 2026-12-08 | 8.33.5 | 9df170e |  |
| authoring:B3 | clarify --levels --apply sends a new requirement to ARCH-NEEDS-A-NAME-001 even when its family's ARCH-<FAMILY>-001 already exists | authoring | P2 | 2026-12-06 | 2026-12-08 | 8.33.6 | 7ca8f01 |  |
| init-design:B3 | clarify --decompose --apply on contract groups is not idempotent: each re-run writes a duplicate set of children | init-design | P2 | 2026-12-06 | 2026-12-08 | 8.33.6 | 7ca8f01 |  |
| gate:B2 | sync still reports RM018 DRIFT on a requirement it just demoted and re-baselined, so with DRIFT_SEVERITY=error it fails | gate | P2 | 2026-12-06 | 2026-12-08 | 8.33.6 | 7ca8f01 |  |
| git:B4 | `gate --show ID --history` reports 'no committed revision yet' for a requirement file with a non-ASCII name | git | P3 | 2026-12-06 | 2026-12-08 | 8.33.5 | edd8ea2b |  |
| planning:B7 | RM037 goes completely silent when `lanes` or `bars` is a truthy non-list (e.g. `"lanes": 5`, `"bars": true`) | planning | P3 | 2026-12-06 | 2026-12-08 | 8.33.4 | 1580f856 |  |
| questions:B11 | clarify --json prints plain text for an unknown id, and the help and ARCH clause say "always exit 0" although it exits 1 | questions | P3 | 2026-12-06 | 2026-12-23 | duplicate | — | duplicate of questions:B6 |
| gate:B5 | gate --show ID without --code .. reports a false [unimplemented] for engine requirements | gate | P3 | 2026-12-07 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| git:B6 | RM020 reports a committed lock as untracked when the requirements dir is spelled in a different case | git | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| init-design:B4 | ask --design brace masker treats Rust lifetimes / C++14 digit separators as char literals, hiding functions (long-function silently passes) | init-design | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| init-design:B5 | ask --design reports two different recursive methods as byte-for-byte duplicates | init-design | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| init-design:B6 | init's C draft questions flag the #else branch of a preprocessor conditional as dead code | init-design | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| lint:B3 | Code-draft questions cite the wrong line and snippet when a Python file contains a form feed (or \x1c-\x1e, \x85, ) | lint | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| lint:B4 | Atomic-form requirements: lint never checks the statement, and clarify's no-failure-case ignores the Scenario | lint | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| map:B2 | ROADMAP.md items under a non-exact horizon heading are silently dropped, though the comment says such headings are reported | map | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| map:B3 | _map.md header still writes the run date, so identical graphs differ by day, contrary to the code comment and .gitattributes | map | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| map:B4 | _mlabel does not neutralise Mermaid entity syntax (#name; / #123;) in titles and area labels | map | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| mcp-audit:B3 | MCP resource reqmap://requirement/<id> passes the id to argv unvalidated, so it can inject flags | mcp-audit | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| mcp-audit:B4 | One deeply nested JSON line kills the MCP server (RecursionError is not caught) | mcp-audit | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| mcp-audit:B5 | MCP reqmap_dupes advertises `top` but it has no effect, because the tool always passes --json | mcp-audit | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| parse:B4 | _req_file prints a cwd-relative path for text/html requirement sources and crashes across Windows drives | parse | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| parse:B5 | A requirement file that starts with a blank line and relies on the filename id is silently dropped | parse | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| parse:B6 | Inline frontmatter list splits inside a quoted item and keeps the quote characters | parse | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| planning:B3 | Two spellings of one version (v1.1 and v1.1.0) are accepted; --apply removes one and leaves the other as a stale milestone | planning | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| planning:B6 | sync --release crashes with TypeError when _planning.json has "bars": null, and RM037 says nothing about it | planning | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| planning:B8 | plan_drift reports a cited `./path` or `../path` that exists as gone | planning | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| planning:B9 | sync --release --apply rewrites a CRLF CHANGELOG.md entirely to LF | planning | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| questions:B5 | lint option-defers-decision emits identical findings, one per deferring option, without naming the option | questions | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| questions:B6 | `clarify <unknown> --json` prints plain text, not JSON | questions | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| questions:B7 | no-failure-case is silenced by happy-path negations such as "no errors" and "no conflicts" | questions | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| questions:B8 | clarify's vague-word list differs from lint's, so a draft using easy, timely, periodically, scalable, quick or simple gets no question from any tool | questions | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| questions:B9 | A case with no Given/When/Then gets no question: clarify reports "nothing unclear" | questions | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| questions:B10 | vague-term asks for a "measurable threshold" and "a number and a unit" for words that are not quantities (etc., and/or, gracefully, best-effort) | questions | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| scan:B4 | A UTF-8 BOM Python file loses per-definition drift keys and vacuous-test detection | scan | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| scan:B5 | .reqmapignore matching is case-insensitive on Windows only, so the committed map depends on the OS | scan | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| scan:B6 | REQUIREMENT_SOURCES glob fails when the repo path contains glob metacharacters | scan | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| viewer:B2 | Version pills are drawn on top of plan bars in the cadence lane | viewer | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| viewer:B3 | A plan bar's beside-label runs past the chart's right edge (chartW ignores plan-bar labels) | viewer | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| viewer:B5 | 'No note in ROADMAP.md for this item.' has no Romanian or German translation | viewer | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
| viewer:B6 | A duplicated lane name draws every bar twice, and the gate stays silent | viewer | P3 | 2026-12-06 | 2026-12-23 | 8.40.1 | f40fd9ba |  |
