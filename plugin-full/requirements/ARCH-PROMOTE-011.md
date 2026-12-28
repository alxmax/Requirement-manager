---
id: ARCH-PROMOTE-011
status: confirmed
level: architecture
layer: feature
owner: Alex
milestone: v1.08
depends_on: [ARCH-PARSE-001, ARCH-DRIFT-003]
satisfies: [SYS-AUTHOR-101]
---

# Confirmation is a human's answer, and an edit takes it back

## Description
> A requirement is `confirmed` when a human has read it and said so. That was a command
> for a long time, and a command is the wrong shape for it: `confirm <ID>` let anything
> that could type — a script, an agent, a habit — record a human's judgement. Worse, the
> judgement then outlived the thing it was about. A contract could be rewritten line by
> line and keep the `confirmed` its old text earned, because nothing connected editing to
> re-validating. Confirmation is now asked for and written by hand, and an edit takes it
> back automatically.

Every bullet below is binding.
- There is **no `confirm` command.** A status is set by editing the frontmatter, which is
  what a human sign-off is: someone read it and wrote it down. The engine still owns the
  edit mechanics, so nothing else has to get them right. [[REQ-PROMOTE-894]] details the
  behaviour.
- **An edited confirmed contract goes back to `draft`.** When `sync` finds that a
  `confirmed` or `implemented` requirement's binding content no longer matches the lock,
  it writes `draft` into that requirement and advances the baseline.
  [[REQ-PROMOTE-974]] details the behaviour.
- **A newer engine is not an edit.** When only the way the text is hashed changed, the
  confirmation stays. [[REQ-PROMOTE-1205]] details the behaviour.
- **`--accept-drift` is the escape hatch, and it is a human saying so:** it keeps the
  status and advances the baseline. It exists because "I edited it and it is still valid"
  is a real answer — it just has to be given, not assumed.
- **The invariant that a confirmed requirement points at code is enforced by the gate,
  not by a command.** `RM006` is an error, so a status written by hand with no
  `implements:` member fails at the next run.

## Cases
CASE-1
  Given  a `confirmed` requirement whose contract has just been edited
  When   `sync` runs without `--accept-drift`
  Then   its frontmatter reads `status: draft`, the run says so by name, and the lock
         advances

CASE-2
  Given  the same requirement
  When   `sync --accept-drift` runs instead
  Then   the status stays `confirmed` and the lock advances

CASE-3
  Given  a requirement whose status was set to `confirmed` by hand with no `implements:`
         member
  When   `gate` runs
  Then   it reports `RM006` as an error

## Context
**Notes**
- **What this costs, said plainly:** a demoted requirement stops being enforced. The gate
  no longer requires an `implements:` member for it and no longer drift-checks it, until a
  human confirms it again. That is why the demotion is printed loudly, by name, with the
  sentence "These no longer gate" — the danger is not the demotion, it is a demotion
  nobody noticed.
- `confirm` was removed on 2026-09-05 at the user's request, together with its two guard
  requirements (REQ-PROMOTE-895, REQ-PROMOTE-896), which described refusals a command can
  no longer make. The gate covers the first; the second was advisory.
- The demotion writes through the same surgical status edit the command used, so a
  CRLF-committed file stays CRLF and a `status:` line's inline comment survives.

## WHERE
- `plugin-full/scripts/reqmap.py` — `_write_frontmatter_status`, and the demotion branch in
  `cmd_check`'s lock update.


--------------------


---
id: REQ-PROMOTE-894
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-PROMOTE-011]
---

# A surgical edit to the status line

## Description
> Rewriting `status: confirmed` to `status: draft` risks touching the wrong line, losing a
> trailing comment, or nudging the file's formatting — and on Windows, silently flipping a
> CRLF file to LF. The engine finds and rewrites only the frontmatter's first `status:`
> line, so the rest of the file is guaranteed untouched.

Every bullet below is binding.
- `_write_frontmatter_status` edits only the value of the first `status:` line in the
  leading frontmatter.
- The rewrite preserves that line's indentation and any trailing inline comment.
- The rewrite leaves the body untouched, byte for byte.
- The rewrite preserves the file's own line endings, per line, so a file with mixed
  endings keeps every line it did not touch exactly as it was.
- In a module file holding several requirements, it edits the block of the requirement it
  was given, not the first block in the file.
- A status write ends a line on `\n` alone: every other byte of the file is kept, U+2028, U+0085, `\x0b` and `\x0c` included.
- When the leading frontmatter has no closing `---`, nothing is written.

## Cases
CASE-1 — only the frontmatter's first status line changes
  Given  a requirement whose body also contains the word "status:" in prose
  When   the status is rewritten
  Then   only the frontmatter's first `status:` line changes; the prose text is untouched

CASE-2 — the status line's formatting survives
  Given  a frontmatter line `status: confirmed  # reviewed by A`
  When   the status is rewritten to `draft`
  Then   the line becomes `status: draft  # reviewed by A`, comment and spacing intact

CASE-3 — the body is never touched
  Given  a requirement with a body
  When   the status is rewritten
  Then   every byte after the frontmatter stays identical

CASE-4 — the right block in a module file
  Given  a file holding several requirements, one of the later ones targeted
  When   the status is rewritten
  Then   that block's status changes and the others are untouched

CASE-5 — no character is read away as a line break
  Given  a requirement holding U+2028, U+0085, `\x0b` and `\x0c`
  When   its status is changed by a drift demotion
  Then   all four are still in the file

CASE-6 — a frontmatter that never closes
  Given  a file that opens with `---` and has no second one
  When   its status is changed
  Then   the file is unchanged and the call says that nothing was written


--------------------


---
id: REQ-PROMOTE-974
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v5.6
satisfies: [ARCH-PROMOTE-011]
---

# An edited contract loses its confirmation

## Description
> A `confirmed` status is a claim that a human read THIS text. Once the text changes, the
> claim is about something that no longer exists. Before this, `sync` refused to advance
> the baseline and told the caller to pass `--accept-drift`, which made accepting the edit
> the easy path and re-reading it the hard one. Now the safe outcome is the default.

Every bullet below is binding.
- A `sync` or `init` that updates the lock writes `status: draft` into every `confirmed`
  or `implemented` requirement whose binding hash differs from the committed one. Neither
  takes a waiver the caller did not ask for; only `sync --accept-drift` does.
- **A brand-new requirement is not drift.** A requirement absent from the lock has no
  previous text to have changed, so it is never demoted.
- **The first text of an empty draft is not drift.** When the lock still holds the text of a
  draft `init` wrote with no clause and no case, the status stays and the baseline advances.
- The run **names every demoted requirement**, with its previous status, and states that
  they no longer gate.
- After demoting, the lock and the member lock advance in the same run. The next run is
  clean, so the demotion happens once, not on every sync.
- `--accept-drift` skips the demotion entirely: the status stays and the baseline
  advances, and the run reports no RM018 for a contract it has just accepted. The same holds
  for a contract the run demoted: it was re-baselined in that run, so it is not reported as
  drift either.
- The other exception is a hash that moved with no edit, in [[REQ-PROMOTE-1205]].
- The in-memory status is updated too, so the same run's own summary counts the
  requirement as a draft rather than reporting a status it has just changed.
- A `sync` that demoted anything ends with one line giving the count and every demoted id,
  and how to re-confirm or accept the edit.

## Cases
CASE-1 — an edited confirmed contract is demoted, and the lock advances
  Given  a `confirmed` requirement, synced once, whose contract is then edited
  When   `sync` runs without `--accept-drift`
  Then   the file reads `status: draft`, the output names it, the same run reports no
         RM018 for it, and a second `sync` reports no drift

CASE-2 — a new requirement is not demoted
  Given  a `confirmed` requirement that has never been in the lock
  When   `sync` runs
  Then   its status is unchanged and nothing is reported as demoted

CASE-3 — accept-drift keeps the status
  Given  a `confirmed` requirement whose contract was edited
  When   `sync --accept-drift` runs
  Then   the status stays `confirmed`, the lock advances, and no RM018 line names it

CASE-4 — init demotes an edited contract and records no waiver
  Given  a `confirmed` requirement, synced once, whose contract is then edited
  When   `init --minimal` runs over it
  Then   it is demoted to `draft` and no `_driftlog.json` is written

CASE-5 — sync ends with what it demoted
  Given  a `confirmed` requirement, synced once, whose contract is then edited
  When   `sync` runs, then runs again
  Then   the first run's last line reads `Demoted 1 confirmed -> draft (contract changed):`
         with its id and `--accept-drift`, and the second run prints no such line

CASE-6 — a first confirmation holds
  Given  a draft `init` wrote, synced while empty, then given a clause, a case and
         `status: confirmed` in one edit
  When   `sync` runs, and runs again after another edit of the clause
  Then   the first run keeps `confirmed` and names no demotion; the second sets it to `draft`


--------------------


---
id: REQ-PROMOTE-1205
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v5.6
satisfies: [ARCH-PROMOTE-011]
---

# A newer engine does not cost a confirmation

## Description
> A newer engine can compute another hash for the same text. Demoting for that would strip
> every confirmation a repository holds on its first `sync` after an upgrade, with nothing
> edited.

Every bullet below is binding.
- **An unchanged file is not an edit.** A drifted requirement whose file is identical to its
  copy in the commit that last wrote the lock keeps its status when that commit names another
  engine than the one running: its hash moved because a newer engine hashes differently. The
  run says so, and records the waiver in the drift log with that commit.
- The engine a commit names is the one in its `_memberlock.json`, or, in a commit from before
  that file named one, in its `_map.json`.
- Without git, with a lock never committed, a file git does not track, or a commit that names
  no engine or this same one, the requirement is demoted as [[REQ-PROMOTE-974]] says.

## Cases
CASE-1 — a new hash on unchanged text keeps the confirmation
  Given  a committed lock holding another hash for a `confirmed` requirement whose file is
         unchanged since that commit
  When   `sync` runs
  Then   the status stays `confirmed`, the output says it was re-baselined, and the drift log
         names the lock commit; had the file been edited after that commit, it is demoted

CASE-2 — a lock written by this same engine is not an upgrade
  Given  the same committed lock, once with a map and once with a member lock naming the
         running engine, and once with neither naming one
  When   `sync` runs
  Then   the requirement is demoted and nothing is re-baselined

CASE-3 — an upgrade is recognised with no map in git
  Given  the lock of CASE-1, committed with no map, beside a `_memberlock.json` naming an
         older engine
  When   `sync` runs
  Then   the status stays `confirmed` and the output says it was re-baselined
