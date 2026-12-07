# Bugs — authoring

| ID | Bug | Priority | Date | Where | Why it matters | Source |
|---|---|---|---|---|---|---|
| B1 | retire --delete corrupts comma-list tags: strips the wrong member, or leaves a dangling tag | P2* | 2026-12-06 | scripts/reqmap_engine/retireapply.py:111 | The scanner reads `# implements: A-1, B-2` as two members (tags.TAG_LIST_RE / _findall_tags, used by _scan_file_tags), for every role. | bug hunt 2026-12-06 |
| B2 | append_bug numbers every new bug B1 when the ID column is not the first column | P2* | 2026-12-06 | scripts/reqmap_engine/bugs.py:23 | `_REF_RE = ^\/\s*B(\d+)\*?\s*\/` only finds refs in the first cell of a row. | bug hunt 2026-12-06 |
| B3 | clarify --levels --apply sends a new requirement to ARCH-NEEDS-A-NAME-001 even when its family's ARCH-<FAMILY>-001 already exists | P2* | 2026-12-06 | scripts/reqmap_engine/pyramid.py:152 | plan_edges counts a family's size only among requirements that do NOT yet declare `satisfies:`. | bug hunt 2026-12-06 |
