---
id: ARCH-OPENPAGE-083
status: draft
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

## Cases
CASE-1 - from the command to the file
  Given  a repository with one draft
  When   `sync --open` serves the page and the page sends a yes for that draft
  Then   the requirement's file says `status: confirmed`

---
id: REQ-OPENPAGE-1191
status: draft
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
  Ctrl+C. When something was confirmed since the last map, it then rebuilds the map.
- It answers one page, and two requests: move a status, and rebuild the map.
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
status: draft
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
