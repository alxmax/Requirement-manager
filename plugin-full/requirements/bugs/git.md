# Bugs — git

| ID | Bug | Priority | Date | Where | Why it matters | Source |
|---|---|---|---|---|---|---|
| B1 | History crashes (ValueError) when a requirement file path contains a space and the file was ever deleted | P2* | 2026-12-06 | scripts/reqmap_engine/revisions.py:121 | _blob_texts tells a missing object apart by `len(head) != 3`, where head is the `git cat-file --batch` reply split on whitespace. | bug hunt 2026-12-06 |
| B2 | CHANGELOG.md that is not UTF-8 crashes `sync` and `gate --risk` | P2* | 2026-12-06 | scripts/reqmap_engine/history.py:161 | read_history opens CHANGELOG.md as UTF-8 and catches only OSError. | bug hunt 2026-12-06 |
| B3 | `init --watch` silently drops every changed or untracked file with a non-ASCII name | P2* | 2026-12-06 | scripts/reqmap_engine/watch.py:139 | _paths_since reads `git diff --name-only` and `git ls-files --others` with git's default core.quotePath=true. | bug hunt 2026-12-06 |
| B4 | `gate --show ID --history` reports 'no committed revision yet' for a requirement file with a non-ASCII name | P3* | 2026-12-06 | scripts/reqmap_engine/revisions.py:57 | _commits takes the path at each commit from `git log --name-only` without core.quotePath=false. | bug hunt 2026-12-06 |
| B5 | A UTF-8 BOM on CHANGELOG.md drops the newest release, which skews the version baseline and alignment warnings | P2* | 2026-12-06 | scripts/reqmap_engine/history.py:159 | read_history opens with encoding='utf-8', which keeps U+FEFF at the start of the text. | bug hunt 2026-12-06 |
| B6 | RM020 reports a committed lock as untracked when the requirements dir is spelled in a different case | P3* | 2026-12-06 | scripts/reqmap_engine/locks.py:295 | untracked_locks passes os.path.abspath(p) to `git ls-files --error-unmatch`. | bug hunt 2026-12-06 |
