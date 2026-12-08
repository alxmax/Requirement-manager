# Bugs — init-design

| ID | Bug | Priority | Date | Where | Why it matters | Source |
|---|---|---|---|---|---|---|
| B4 | ask --design brace masker treats Rust lifetimes / C++14 digit separators as char literals, hiding functions (long-function silently passes) | P3* | 2026-12-06 | scripts/reqmap_engine/design_brace.py:68 | `_design_mask` treats every `'` as the start of a char literal and masks up to the next `'` or the end of the line. | bug hunt 2026-12-06; REQ-DESIGN-955 ARCH-DESIGN-061 |
| B5 | ask --design reports two different recursive methods as byte-for-byte duplicates | P3* | 2026-12-06 | scripts/reqmap_engine/design_brace.py:149 | `_brace_classes` builds the method body key from `masked.rfind(f['name'], start, f['end'])`, which is the LAST occurrence of the method name inside the method. | bug hunt 2026-12-06; REQ-DESIGN-955 ARCH-DESIGN-061 |
| B6 | init's C draft questions flag the #else branch of a preprocessor conditional as dead code | P3* | 2026-12-06 | scripts/reqmap_engine/csignals.py:22 | `c_signals` reports the first non-blank line after an unconditional `return;`/`break;` as 'dead' unless it matches `_NOT_DEAD_RE` (`}`, `case`, `default`, `else`, label). | bug hunt 2026-12-06; REQ-EXTRACT-1142 ARCH-EXTRACT-008 |
