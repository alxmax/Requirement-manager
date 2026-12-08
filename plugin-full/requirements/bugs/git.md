# Bugs — git

| ID | Bug | Priority | Date | Where | Why it matters | Source |
|---|---|---|---|---|---|---|
| B4 | `gate --show ID --history` reports 'no committed revision yet' for a requirement file with a non-ASCII name | P3* | 2026-12-06 | scripts/reqmap_engine/revisions.py:57 | _commits takes the path at each commit from `git log --name-only` without core.quotePath=false. | bug hunt 2026-12-06 |
| B6 | RM020 reports a committed lock as untracked when the requirements dir is spelled in a different case | P3* | 2026-12-06 | scripts/reqmap_engine/locks.py:295 | untracked_locks passes os.path.abspath(p) to `git ls-files --error-unmatch`. | bug hunt 2026-12-06 |
