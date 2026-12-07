# Bugs — map

| ID | Bug | Priority | Date | Where | Why it matters | Source |
|---|---|---|---|---|---|---|
| B1 | Requirement-to-Code diagram paints exempt need/aggregate requirements red as a gap, and misses tested-by-only gaps | P3* | 2026-12-06 | scripts/reqmap_engine/mapmd.py:181 | _mermaid_req_to_code decides red vs grey from `not n["members"]` and `status in ENFORCED`. | bug hunt 2026-12-06; REQ-MAPDIAGRAMS-877 ARCH-MAPDIAGRAMS-055 |
| B2 | ROADMAP.md items under a non-exact horizon heading are silently dropped, though the comment says such headings are reported | P3* | 2026-12-06 | scripts/reqmap_engine/mapdata.py:268 | _parse_roadmap_from_text keeps a `## ` heading as a horizon only when its lowercased text equals one of now/next/later/not now. | bug hunt 2026-12-06; REQ-ROADMAP-998 ARCH-ROADMAP-038 |
| B3 | _map.md header still writes the run date, so identical graphs differ by day, contrary to the code comment and .gitattributes | P3* | 2026-12-06 | scripts/reqmap_engine/mapmd.py:306 | The comment above the line says "The header is derived from content only ... | bug hunt 2026-12-06; REQ-MAPDIAGRAMS-874 ARCH-MAPDIAGRAMS-055 REQ-MAP-871 |
| B4 | _mlabel does not neutralise Mermaid entity syntax (#name; / #123;) in titles and area labels | P3* | 2026-12-06 | scripts/reqmap_engine/mapmd.py:24 | Mermaid decodes `#<word>;` and `#<digits>;` inside node labels as entity codes. | bug hunt 2026-12-06 |
