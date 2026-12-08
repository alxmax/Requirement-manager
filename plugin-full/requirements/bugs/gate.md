# Bugs — gate

| ID | Bug | Priority | Date | Where | Why it matters | Source |
|---|---|---|---|---|---|---|
| B5 | gate --show ID without --code .. reports a false [unimplemented] for engine requirements | P3* | 2026-12-07 | scripts/reqmap_engine/scan.py:155 | Run from plugin-full, the narrow scan drops reqmap_engine/, so --show lists only tested-by members; CLAUDE.md says read-only questions work either way. | bug hunt 2026-12-06 |
