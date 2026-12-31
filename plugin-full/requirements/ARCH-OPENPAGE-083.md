---
id: ARCH-OPENPAGE-083
status: confirmed
level: architecture
layer: feature
owner: Alex
depends_on: [ARCH-EVIDENCE-081, ARCH-PROMOTE-011]
satisfies: [SYS-VISUAL-106]
---

# One command opens the review, and a yes is written by the engine

## Description
> A person who has read a requirement and agrees has nothing left to decide. Editing a status
> line by hand after that is work a script should do. The answer stays the person's: the
> engine writes it only for the text they were shown.

Every bullet below is binding.
- `sync --open` rebuilds the map, opens the page and answers it from this computer only. [[REQ-OPENPAGE-1191]]
- A yes on the page moves that requirement's status in its own file, and nothing else. [[REQ-OPENPAGE-1192]]
- It finds the repository by itself. [[REQ-OPENPAGE-1193]]
- An answer sent from the page goes under its question, in the file. [[REQ-OPENPAGE-1194]]
- `sync` names the answers that are not in the requirement yet. [[REQ-ANSWERS-1196]]
- `sync` names the questions written before the current rule for questions. [[REQ-ANSWERS-1199]]
- A Claude Code session starts with what waits for the assistant. [[REQ-ANSWERS-1200]]

## Cases
CASE-1 - from the command to the file
  Given  a repository with one draft
  When   `sync --open` serves the page and the page sends a yes for that draft
  Then   the requirement's file says `status: confirmed`

---
id: REQ-OPENPAGE-1191
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-OPENPAGE-083]
---

# The page is served to this computer, and only its own requests count

## Description
> Anything that can write files on request has to be sure who is asking. Other pages open in
> the same browser are not.

Every bullet below is binding.
- The server listens on `127.0.0.1` alone, on the first free port from 8791, and stops at
  Ctrl+C. When something was confirmed, answered or drawn since the last map, it then
  rebuilds the map.
- It answers one page, and four requests: move a status, write or take back an answer, save a
  requirement's diagram, and rebuild the map.
- A request is refused when its `Host` is not this address, or when it lacks the token that
  only the served page carries. The token is new on every run and never in `_map.html`.

## Cases
CASE-1 - the page and its token
  Given  the server is running
  When   the page is asked for
  Then   it carries the token, and `_map.html` on disk does not

CASE-2 - someone else asks
  Given  a request to confirm a draft with no token, and one with the token but another `Host`
  When   each reaches the server
  Then   both get 403 and the file is unchanged

---
id: REQ-OPENPAGE-1192
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-OPENPAGE-083]
---

# A yes is written for the text that was read

## Description
> Between opening the page and answering, someone may edit the file. A yes to the old text is
> not a yes to the new one.

Every bullet below is binding.
- The status moves only from `draft` to `confirmed`, or back.
- Nothing is written when the text is not the one the page was built from, or when the status
  is no longer the one the page showed. The answer says which.
- Only the value on the `status:` line of that requirement changes; line endings stay.

## Cases
CASE-1 - there and back
  Given  a draft with Windows line endings
  When   it is confirmed and the confirmation is undone
  Then   the file says `status: confirmed` in between and is byte for byte the same after

CASE-2 - the text moved on
  Given  a draft whose rule changed after the page was built
  When   the page confirms it
  Then   nothing is written and the reason names the changed text

CASE-3 - a status that is not the page's to write
  Given  a request to move a draft to `deprecated`
  When   it is handled
  Then   nothing is written

---
id: REQ-OPENPAGE-1193
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-OPENPAGE-083]
---

# The repository is found, not asked for

## Description
> Someone standing in a repository has already said which one they mean.

Every bullet below is binding.
- Without `--root`, `--reqs` or `--code`, `sync --open` takes the nearest `requirements/` folder
  that holds a `_reqlock.json` or a requirement, from the current folder up to the top of the repository. When
  there is none it takes the only one git tracks below the top, else the one the engine is
  vendored in. One that the `.reqmapignore` at the top leaves out, such as an example, does not
  count below the top.
- The code is read from the folder under which the paths in `_memberlock.json` exist.
- With `--reqs` alone the lookup starts at that folder, so a command with a full path runs from
  anywhere.
- It prints both folders. With several candidates, or none, it exits 2, says so and writes
  nothing.

## Cases
CASE-1 - from a folder deep inside
  Given  a repository with `requirements/` at the top
  When   the lookup starts in `src/deep`
  Then   it returns that folder and the top of the repository

CASE-2 - requirements in a sub-folder, code around it
  Given  `tool/requirements/` whose `_memberlock.json` names `tool/a.py`
  When   the lookup starts at the top, or in `tool`
  Then   both times the code is read from the top

CASE-3 - more than one
  Given  `a/requirements/` and `b/requirements/`, both tracked
  When   the lookup starts at the top
  Then   it chooses neither and names both

CASE-4 - one of the two is an example
  Given  the same repository, whose `.reqmapignore` holds `b/**`
  When   the lookup starts at the top, then in `b`
  Then   it returns `a/requirements/` at the top, and `b/requirements/` in `b`

---
id: REQ-OPENPAGE-1194
status: draft
level: code
layer: feature
owner: Alex
satisfies: [ARCH-OPENPAGE-083]
---

# An answer is one line under its question

## Description
> A dated `*Answer (YYYY-MM-DD):*` line already closes a question everywhere (ADR-0058). The
> page writes that line for the person who chose the answer, and touches nothing else.

Every bullet below is binding.
- The answer is written as one indented line right under the question:
  `*Answer (YYYY-MM-DD):* <answer> <!-- reqmap:apply -->`, with today's date. Line breaks in it
  become spaces, and it holds at most 2,000 characters.
- Nothing is written when the question's lines are not in that requirement exactly once, when the
  question already has an answer, or when the answer is empty. The page is told which.
- Taking an answer back removes that line and no other, and only while it is still as written.
- One request may carry many answers. One that is not written stops none of the others.

## Cases
CASE-1 - written and taken back
  Given  the second of two requirements in a file, with an open question and Windows line endings
  When   it is answered and the answer is taken back
  Then   the question is closed in between, and the file is byte for byte the same after

CASE-2 - the question changed
  Given  a question that was edited after the page was built
  When   an answer to it is sent
  Then   the file is unchanged and the reason names the question

CASE-3 - many at once
  Given  four answers, one to a question the first already answered and one that no file can hold
  When   they are sent in one request
  Then   the first and the last are written, and the other two have a reason

---
id: REQ-ANSWERS-1196
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-OPENPAGE-083]
---

# An answer waits until it is written into the rules

## Description
> Closing a question is not the same as doing what the answer says. Turning "B" into a rule
> takes somebody who reads the requirement, so the engine keeps the list and leaves the writing
> to them.

Every bullet below is binding.
- A passing `sync`, and `sync --open` when it stops, print each answer that carries
  `<!-- reqmap:apply -->`: the id, the file, the question and the answer.
- An answer without that mark is a record somebody chose to keep, and is not listed.
- The list never changes the exit code.

## Cases
CASE-1 - one of two is waiting
  Given  a requirement with one answer the page wrote and one a person wrote without the mark
  When   the waiting answers are read
  Then   only the first is listed, with its question

---
id: REQ-ANSWERS-1199
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-OPENPAGE-083]
---

# An update finds the questions to sort again

## Description
> A better rule for questions helps only the next question, unless the old ones are looked at
> again. A question that keeps the rule says what stays in force meanwhile, so one that does not
> say it was written before.

Every bullet below is binding.
- A passing `sync` lists each open question that has no `*Default:*` line, with its id and file.
  `LINT_QUESTION_DEFAULT_LABELS` names the label, and an empty list turns this off.
- What `init` observed in the code, a "None" line, an answered question and a retired requirement
  are not listed.
- The list changes no file and no exit code. A question leaves it when it gets the line or leaves
  the section.

## Cases
CASE-1 - one of each
  Given  a question with a `*Default:*` line, one without, an `Observed` line, and one on a
         retired requirement
  When   the questions to sort are read
  Then   only the second is listed

---
id: REQ-ANSWERS-1200
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-OPENPAGE-083]
---

# The assistant is told when a session starts

## Description
> Nobody should have to remember to ask for this. The engine cannot read, but the assistant
> can, so the plugin tells it at the start of every session.

Every bullet below is binding.
- When a Claude Code session starts, the plugin's hook names the answers to apply and the
  questions to sort, and asks the assistant to do it after what the user asked for: at most 10
  questions in a session, nothing committed, and a table at the end.
- The hook reads with the plugin's engine, so a plugin update counts at the next session, before
  the repository's own copy is refreshed.
- It prints nothing when nothing waits or when there is no requirement folder, it writes no
  file, and a failure of its own never reaches the session.

## Cases
CASE-1 - something waits
  Given  a repository with one old question and one answer that is not applied
  When   the hook runs from a folder inside it
  Then   it names both requirements and exits 0

CASE-2 - nothing waits
  Given  a folder with no requirements, then a repository whose only question has its default
  When   the hook runs in each
  Then   it prints nothing and exits 0
