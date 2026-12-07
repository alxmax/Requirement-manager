# Bugs — gate

| ID | Bug | Priority | Date | Where | Why it matters | Source |
|---|---|---|---|---|---|---|
| B1 | A malformed _findings_triage.json crashes sync and the bare gate with a traceback | P2* | 2026-12-06 | scripts/reqmap_engine/findings.py:141 | The code assumes `_findings_triage.json` (an LLM-written sidecar) is shaped right, but only checks that the JSON parses. | bug hunt 2026-12-06 |
| B2 | sync still reports RM018 DRIFT on a requirement it just demoted and re-baselined, so with DRIFT_SEVERITY=error it fails | P2* | 2026-12-06 | scripts/reqmap_engine/gate.py:433 | The rules run against the old lock. | bug hunt 2026-12-06 |
| B3 | RM018 under --since says 'no members tagged — add an implements: tag' for a requirement that has members | P3* | 2026-12-06 | scripts/reqmap_engine/rulesrepo.py:75 | `_drift_rule` builds its member locations from `ctx.members`. | bug hunt 2026-12-06 |
| B4 | RM013 double-counts a repeated case label and lists it twice as missing | P3* | 2026-12-06 | scripts/reqmap_engine/rules.py:215 | `_automatable_acs` does not de-duplicate labels, but `_labeled_acs` does. | bug hunt 2026-12-06 |
| B5 | gate --show ID without --code .. reports a false [unimplemented] for engine requirements | P3* | 2026-12-07 | scripts/reqmap_engine/scan.py:155 | Run from plugin-full, the narrow scan drops reqmap_engine/, so --show lists only tested-by members; CLAUDE.md says read-only questions work either way. | bug hunt 2026-12-06 |
