# Bugs — mcp-audit

| ID | Bug | Priority | Date | Where | Why it matters | Source |
|---|---|---|---|---|---|---|
| B3 | MCP resource reqmap://requirement/<id> passes the id to argv unvalidated, so it can inject flags | P3* | 2026-12-06 | scripts/reqmap_engine/mcp.py:299 | Tools check their id parameter with `_ID_ARGS` (`[A-Za-z0-9][A-Za-z0-9_-]*`) so a value can never be read as an option. | bug hunt 2026-12-06 |
| B4 | One deeply nested JSON line kills the MCP server (RecursionError is not caught) | P3* | 2026-12-06 | scripts/reqmap_engine/mcp.py:420 | `serve` catches only json.JSONDecodeError around json.loads. | bug hunt 2026-12-06 |
| B5 | MCP reqmap_dupes advertises `top` but it has no effect, because the tool always passes --json | P3* | 2026-12-06 | scripts/reqmap_engine/mcp.py:118 | reqmap_dupes runs `ask --dupes --json` and offers `top` ('Print only this many pairs.'). | bug hunt 2026-12-06 |
