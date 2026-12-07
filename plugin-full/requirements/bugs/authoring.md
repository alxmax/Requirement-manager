# Bugs — authoring

| ID | Bug | Priority | Date | Where | Why it matters | Source |
|---|---|---|---|---|---|---|
| B3 | clarify --levels --apply sends a new requirement to ARCH-NEEDS-A-NAME-001 even when its family's ARCH-<FAMILY>-001 already exists | P2* | 2026-12-06 | scripts/reqmap_engine/pyramid.py:152 | plan_edges counts a family's size only among requirements that do NOT yet declare `satisfies:`. | bug hunt 2026-12-06 |
