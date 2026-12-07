# Bugs — parse

| ID | Bug | Priority | Date | Where | Why it matters | Source |
|---|---|---|---|---|---|---|
| B2 | RM038 misses a Python/JS definition followed by a trailing comment, at EOF, or with a numeric underscore (silent pass) | P2* | 2026-12-06 | scripts/reqmap_engine/specvalues.py:57 | The `NAME = value` definition pattern must be followed by one of `[;,)\n}]`. | bug hunt 2026-12-06 |
| B3 | _config.json dict values and fractional ints are accepted without a check: AUDIT_BANDS {"stop_after": "20"} later crashes with TypeError, LINT_AC_MIN 3.7 silently becomes 3 | P2* | 2026-12-06 | scripts/reqmap_engine/config.py:443 | In the dict branch of `_coerce`, only LINT_FANOUT_BANDS values are validated. | bug hunt 2026-12-06 |
| B4 | _req_file prints a cwd-relative path for text/html requirement sources and crashes across Windows drives | P3* | 2026-12-06 | scripts/reqmap_engine/text.py:30 | For REQUIREMENT_SOURCES requirements (meta.source text/html), `_req_file` returns `os.path.relpath(p)` measured from the process cwd, not from the code root. | bug hunt 2026-12-06 |
| B5 | A requirement file that starts with a blank line and relies on the filename id is silently dropped | P3* | 2026-12-06 | scripts/reqmap_engine/parse.py:160 | split_requirement_blocks strips a whitespace-only preamble only when it finds a `---`+`id:` block. | bug hunt 2026-12-06 |
| B6 | Inline frontmatter list splits inside a quoted item and keeps the quote characters | P3* | 2026-12-06 | scripts/reqmap_engine/parse.py:44 | `_parse_meta_lines` splits the inline list on every comma before `_scalar_value` removes the quotes. | bug hunt 2026-12-06 |
