# Bugs — planning

| ID | Bug | Priority | Date | Where | Why it matters | Source |
|---|---|---|---|---|---|---|
| B3 | Two spellings of one version (v1.1 and v1.1.0) are accepted; --apply removes one and leaves the other as a stale milestone | P3* | 2026-12-06 | scripts/reqmap_engine/release.py:70 | `_released_work` takes the first milestone key whose semver3 equals the target (`next(...)`). | bug hunt 2026-12-06 |
| B6 | sync --release crashes with TypeError when _planning.json has "bars": null, and RM037 says nothing about it | P3* | 2026-12-06 | scripts/reqmap_engine/release.py:73 | `_released_work` and `apply_release` (line 228) iterate `raw.get("bars", [])`. | bug hunt 2026-12-06 |
| B7 | RM037 goes completely silent when `lanes` or `bars` is a truthy non-list (e.g. `"lanes": 5`, `"bars": true`) | P3* | 2026-12-06 | scripts/reqmap_engine/planschema.py:89 | `_raw_plan_problems` iterates `raw.get("lanes") or []` and `enumerate(raw.get("bars") or [])` with no type check. | bug hunt 2026-12-06 |
| B8 | plan_drift reports a cited `./path` or `../path` that exists as gone | P3* | 2026-12-06 | scripts/reqmap_engine/plandrift.py:116 | `_PATH_RE` allows a leading `.` segment, so `./scripts/reqmap.py` and `../src/app.py` are captured with the prefix. | bug hunt 2026-12-06 |
| B9 | sync --release --apply rewrites a CRLF CHANGELOG.md entirely to LF | P3* | 2026-12-06 | scripts/reqmap_engine/release.py:222 | `_read` opens with universal newlines, which turns CRLF into LF, and apply_release writes with newline='' and no conversion back. | bug hunt 2026-12-06 |
