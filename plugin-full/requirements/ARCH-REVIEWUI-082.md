---
id: ARCH-REVIEWUI-082
status: draft
level: architecture
layer: feature
owner: Alex
depends_on: [ARCH-EVIDENCE-081, ARCH-VIEWER-007]
satisfies: [SYS-VISUAL-106]
---

# The viewer opens on what needs a person

## Description
> The classic viewer opens on an outline of everything, and leaves the reader to find what
> matters. Most visits have one purpose: see what changed, decide if it is right. The review
> UI starts there. It is a prototype beside the classic viewer, not a replacement yet.
> [[REQ-IMPACT-1229]] and [[REQ-PROOF-1230]] help a reviewer follow a change to its evidence.
> [[REQ-EXPLORE-1233]] lets the reviewer explore the same links visually without leaving the review.

Every bullet below is binding.
- The first screen lists what waits for a person, in the order to handle it. [[REQ-REVIEWUI-1182]]
- One requirement shows its text, its code and its tests on one screen. [[REQ-REVIEWUI-1183]]
- A change shows the words that moved, for every version of the text. [[REQ-REVIEWUI-1184]]
- Every requirement is reachable by area, with drafts and retired ones visible at a glance. [[REQ-REVIEWUI-1185]]
- The classic viewer stays one click away. [[REQ-REVIEWUI-1186]]
- Every place a reader can go is named in a menu that stays on screen. [[REQ-REVIEWUI-1187]]
- A change says which part is a rule and which is a case, and says each thing once. [[REQ-REVIEWUI-1188]]
- The page writes the reader's confirmation into the requirement file. [[REQ-REVIEWUI-1190]]
- A draft the gate would refuse cannot be confirmed on the page. [[REQ-REVIEWUI-1204]]
- Open questions have a list of their own, each with answers to choose from. [[REQ-REVIEWUI-1197]]
- The page writes the reader's answer under the question it answers. [[REQ-REVIEWUI-1198]]
- A command the page shows can be copied and run as it stands. [[REQ-REVIEWUI-1203]]
- A draft with no rule, no case or an unwritten line cannot be confirmed on the page. [[REQ-REVIEWUI-1206]]
- A draft shows its open questions next to the confirm button. [[REQ-REVIEWUI-1207]]
- The page copies a request that an assistant can answer about one requirement. [[REQ-REVIEWUI-1221]]
- Questions with a sourced recommendation are answered together, in one table. [[REQ-REVIEWUI-1231]]
- Questions come in the order of what waits for them. [[REQ-REVIEWUI-1232]]

## Cases
CASE-1 - it opens on the inbox
  Given  a map with drafts
  When   the page opens with no address
  Then   the first screen says how many things need the reader and lists them

---
id: REQ-REVIEWUI-1182
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# The inbox holds what only a person can settle

## Description
> A count of signals is not a list of work. The inbox keeps what a person has to read or
> decide, and says why each one is there.

Every bullet below is binding.
- The groups come in this order: what stops the gate, drafts whose text changed since they
  were confirmed, drafts nobody confirmed, then open questions, then missing tests.
- Agreeing marks the item handled and opens the next one.
- When git has no history to read, the page gives the reason and says nothing about what was
  confirmed.
- A handled item stays handled on the next visit until its text changes again.

## Cases
CASE-1 - a changed draft and a new one
  Given  a draft with a confirmed revision and a later one, and a draft never confirmed
  When   the inbox is built
  Then   the first is under changed, the second under not confirmed, in that order

CASE-2 - git cannot answer
  Given  a page built in a shallow clone
  When   the inbox renders
  Then   it gives that reason and does not say whether a draft was ever confirmed

---
id: REQ-REVIEWUI-1183
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# Text, code and tests side by side

## Description
> The three things that must agree are the three things on the screen.

Every bullet below is binding.
- A requirement's screen shows its clauses with its cases under them, and beside them, wider,
  all its code excerpts, which stay in view while the text is read.
- The first case with no test opens by itself, and any case opens to show its tests.
- A case with no test is marked only when the requirement ties tests to single cases.
- A page built without `--evidence` names the command that adds the code.

## Cases
CASE-1 - with evidence
  Given  a requirement with one excerpt, one tested case and one untested case
  When   its screen renders
  Then   it shows the excerpt, says 1 of 2 cases has a test, and opens the one that has none

CASE-2 - without evidence
  Given  the same requirement in a map with no `evidence`
  When   its screen renders
  Then   it names `sync --open` and marks no case as untested

---
id: REQ-REVIEWUI-1184
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# A change shows the words that moved

## Description
> Two long sentences that differ in one number are read twice to find it.

Every bullet below is binding.
- A removed clause and an added one that share most of their words show as one edited line,
  with the old words struck and the new ones marked. Others show as added or removed.
- One button at the top right of the item names the version on show, the last change at first.
  The others are in the menu it opens, newest first, each with its commit's own words.
- The change since the confirmation is the net of every revision after it: a clause that came
  and went in between is not shown.

## Cases
CASE-1 - one number changed
  Given  "A discount above 50 percent is refused." became "A discount above 30 percent is refused."
  When   the change is shown
  Then   it is one edited line where only 50 is struck and only 30 is marked

CASE-2 - came and went
  Given  a clause added in revision 2 and removed in revision 3, with revision 1 confirmed
  When   the change since the confirmation is shown
  Then   the clause is not in it

---
id: REQ-REVIEWUI-1185
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# Areas come from the corpus's own tree

## Description
> A project with one root and a project with three should both split into parts a person
> recognises.

Every bullet below is binding.
- The tree is opened from the top until it gives at least 5 areas or cannot open further.
- Every requirement is in exactly one area.
- A corpus with no tree is grouped by the area in its ids.

## Cases
CASE-1 - one root
  Given  one root with 6 children that have children of their own
  When   the areas are built
  Then   there are 6 areas and one more that holds the root, and each requirement is in one

CASE-2 - no tree
  Given  requirements `PAY-1`, `PAY-2` and `SHIP-1` with no parents
  When   the areas are built
  Then   there are 2 areas

---
id: REQ-REVIEWUI-1186
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# The classic viewer stays one click away

## Description
> Whether the new screens are better is settled by using both on the same repository.

Every bullet below is binding.
- "Classic view" at the foot of the menu opens the classic viewer, unchanged, and "New view" comes back.
- The browser remembers the last choice.
- The roadmap, questions, problems, report and commands views open inside the review UI as
  they are.

## Cases
CASE-1 - the reused views render
  Given  a map with requirements
  When   each reused view is opened in the review UI
  Then   it renders with the review UI's own menu beside it

---
id: REQ-REVIEWUI-1187
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# The menu is always in view

## Description
> A menu that has to be opened hides what the tool can do. A reader should see every place to
> go, and where they are, without clicking.

Every bullet below is binding.
- A sidebar names every screen, in three groups: to do, project, details. It stays in place
  while the page scrolls, and marks the open screen.
- Each kind of waiting item has its own entry with the number left, set in under the total and
  named for what the reader has to do: confirm again, confirm for the first time, or answer. "Blocked" shows only when
  something stops the gate.
- "All requirements", "Roadmap", "Problems" and "Text checks" show how many items they hold. For
  "Problems" and "Text checks" it is the number on the "All" tab of the screen. "Report" and
  "Commands" show none.
- A requirement opened from a list keeps that list marked.
- On a narrow screen a tab bar at the bottom holds the inbox, the requirements, the search and
  the menu.

## Cases
CASE-1 - every screen is named
  Given  a map where nothing stops the gate
  When   the page opens
  Then   the menu names the four lists, the requirements and the five other views, and no "Blocked"

CASE-2 - one list
  Given  a changed draft and a draft never confirmed
  When   "To confirm again" is opened
  Then   only the changed draft is listed, and that entry is marked in the menu

CASE-3 - the menu and the screen give one number
  Given  a map with problems and text checks
  When   the page opens
  Then   "Problems" and "Text checks" show the number on the "All" tab of their screens, and
         "Report" and "Commands" show no number

---
id: REQ-REVIEWUI-1188
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# A rule and its case are told apart

## Description
> A rule says what the code must do; a case says how that is checked. Shown as two unnamed
> boxes, and with the same sentence in both, a reader cannot tell why there are two.

Every bullet below is binding.
- Changed rules stand under "what it must do" and changed cases under "how that is checked".
  A case is named by its number, and its Given, When and Then each start a line.
- A case that repeats a rule's change word for word is not shown again: the rule says which
  case says the same.
- In the current text, a case shows the tests that name it, or that none does. An older
  version shows no tests.

## Cases
CASE-1 - the case repeats the rule
  Given  a rule and `AC-3` with the same sentence, both edited in the same way
  When   the change is shown
  Then   it is one line that says case 3 says the same, with the test of `AC-3` under it

CASE-2 - the case adds an example
  Given  an edited rule and an edited case with Given, When and Then
  When   the change is shown
  Then   both show, the case under its own heading with its three steps apart

---
id: REQ-REVIEWUI-1190
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# The page writes the answer, for the text that was read

## Description
> Copying a status line by hand after reading is a chore that loses answers. The page can
> write it, but an answer holds only for the text the reader saw, so a file that moved on
> since is left alone.

Every bullet below is binding.
- Agreeing writes the answer into the requirement's file at once. A page opened by `sync --open`
  has the engine write it. A page opened as a file writes it itself: the browser asks for the
  requirements folder the first time and remembers it, and a folder without `_map.json` is
  refused. The page names the folder it lies in; a copy says it cannot know it.
- The page says which requirement was confirmed and offers to undo it, which makes the file say
  `draft` again.
- Only the word `draft` on the requirement's own `status:` line becomes `confirmed`. Every
  other byte stays, line endings included.
- A requirement whose text is not the one on the page, or that is no longer a draft, is not
  written and stays in the list, and the page says why.
- Cancelling the folder choice writes nothing and marks nothing.
- A page from a plain `sync` writes too. Where nothing can write, the page marks nothing, says
  why, and shows the command that opens it through the engine.

## Cases
CASE-1 - one of two in a file
  Given  a file with two drafts and Windows line endings
  When   the second is confirmed
  Then   only the second's status changes and every line ending is kept

CASE-2 - the text moved on
  Given  a draft whose file was edited after the page was built
  When   it is confirmed
  Then   the file is unchanged and the page says to run `sync` and read it again

CASE-3 - a wrong folder, then a cancelled choice
  Given  a draft the reader agrees with
  When   the reader picks a folder without `_map.json`, then cancels the next choice
  Then   nothing is written either time

CASE-4 - undo
  Given  a requirement the page just confirmed
  When   the reader undoes it
  Then   the file is what it was before, byte for byte

---
id: REQ-REVIEWUI-1197
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# A question is something to choose from

## Description
> A question in a paragraph is easy to put off. The author usually wrote the options and a
> recommendation into it already, so the page can show them as buttons.

Every bullet below is binding.
- The menu lists "Questions" apart from "Tests". Each open `## Verify intent` question of a
  requirement that is not retired is one item; an audit's findings are left out.
- The options are the lettered ones in the question's text, `a)`, `(a)` or `A)`, outside code
  spans. The ones the text recommends are marked. When it recommends more than one, more than
  one can be chosen.
- A recommendation that names no option is itself an option. A question without options offers
  yes, no and "It stays as it is".
- The sentence that asks stands first, and the text around it below.
- There is always a field for the reader's own words, alone or added to a choice. "Send" works
  once something is chosen or written.

## Cases
CASE-1 - options written into a paragraph
  Given  "Who pays? Options: (A) the buyer; (B) the shop, or (C) nobody. Recommendation: B, ..."
  When   the page reads it
  Then   it asks "Who pays?" with three options, and B is marked as recommended

CASE-2 - a list of its own
  Given  one question with options, one without, and one on a retired requirement
  When   the page lists questions
  Then   it holds the first two, and "Tests" holds none of them

---
id: REQ-REVIEWUI-1198
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# The page sends an answer into the file

## Description
> An answer that stays in the browser is lost.

Every bullet below is binding.
- "Send" writes the answer as [[REQ-OPENPAGE-1194]] says: through the engine when it serves the
  page, else by the page itself in the folder the reader chose.
- The page then shows the question as answered, and offers to undo the answer.
- A requirement that was answered can still be confirmed on the same page.
- When nothing could be written, the question stays open, the typed text stays, and the page says
  why.

## Cases
CASE-1 - an answer, a confirmation, and the answer taken back
  Given  a draft with an open question, in a file with Windows line endings
  When   it is answered, confirmed, made a draft again, and the answer is undone
  Then   each step is written, and at the end the file is what it was, byte for byte

CASE-2 - nowhere to put it
  Given  a question that was edited after the page was built, or already has an answer
  When   the reader sends an answer
  Then   the file is unchanged

---
id: REQ-REVIEWUI-1203
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# The command is whole

## Description
> `reqmap.py sync --open` names no interpreter and no folder, so nobody can run it as shown.

Every bullet below is binding.
- The page shows the command with the interpreter (`python` on Windows, else `python3`), the
  engine's path, and a button that copies it.
- When the page lies in its own `requirements/` folder, the engine and the requirements are
  given as full paths in quotes, so the command runs from any folder.
- Elsewhere the engine's path is relative to the repository, and the page says to run it there.
- `_map.html` carries that relative path as `engine_place`, and `_map.json` never does. For an
  engine outside the repository it carries none, and the page says so.

## Cases
CASE-1 - a page in its place on Windows
  Given  `C:\Work\My repo\requirements\_map.html` and the engine in `scripts/` beside it
  When   the command is shown
  Then   it is `python -X utf8 "C:\Work\My repo\scripts\reqmap.py" sync --open --reqs "C:\Work\My repo\requirements"`

CASE-2 - a copy of the page, and an engine from elsewhere
  Given  a copied page, once with the engine's place and once without
  When   the command is shown
  Then   the first is relative and says where to run it, and the second says the engine is not here

---
id: REQ-REVIEWUI-1204
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# A draft the gate would refuse cannot be confirmed

## Description
> A yes that the gate throws out later wastes the reading. The page knows the reason before the
> reader answers, so it says it then.

Every bullet below is binding.
- For each draft, `sync` works out what `gate --full` would report as an error about that
  requirement if it were confirmed: no `implements:` tag, a missing section, or a structure
  over its limit. `lint_exempt`, `gate_exempt` and the layers that need no code count as they
  do in the gate.
- The page lists those reasons on the draft and turns the confirm button off.
- Nothing is written for such a draft, whichever way the page writes.

## Cases
CASE-1 - no code
  Given  a draft with no `implements:` tag
  When   the reasons are worked out
  Then   the one reason is that no code points to it, and with a tag there is none

CASE-2 - too many cases
  Given  a draft with code and 8 cases, where the limit is 7
  When   the reasons are worked out
  Then   the one reason names both numbers, and with 7 cases there is none

CASE-3 - a yes to such a draft
  Given  a page that holds a reason for a draft
  When   the draft is confirmed
  Then   its file is unchanged and the page gives the reason

---
id: REQ-REVIEWUI-1206
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# An empty draft cannot be confirmed

## Description
> A yes to nothing is worth nothing. `init` leaves drafts with empty sections, and the gate only
> warns about one, so the page is where the empty yes is stopped.

Every bullet below is binding.
- A draft whose Description has no clause, or whose Cases hold no case, has a reason not to be
  confirmed. So has one that still holds the scaffold's unwritten lines.
- The page treats that reason as it treats the gate's: it lists it, turns the confirm button off
  and writes nothing.
- The page says it in plain words: that there is no rule yet, or no case yet.
- `lint_exempt: [empty-section]` takes the reason away. The gate itself still only warns.

## Cases
CASE-1 - nothing written
  Given  a draft with code and with both sections empty
  When   the reasons are worked out
  Then   there is one for the rules and one for the cases, and with `lint_exempt` there is none

CASE-2 - in plain words
  Given  a page that holds the engine's reason for an empty Cases section
  When   the draft is shown
  Then   it says that it has no case yet, and names no section

---
id: REQ-REVIEWUI-1207
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# An open question is shown before the yes

## Description
> The questions have a list of their own, so a reader could confirm a rule without learning that
> somebody asked about that very rule.

Every bullet below is binding.
- A draft that waits for a yes shows its open questions next to the confirm button, both in the
  inbox and on the requirement's own page. Choosing one opens it to be answered.
- An open question does not turn the button off.
- A question answered during the visit is no longer shown there.

## Cases
CASE-1 - a draft with an open question
  Given  a draft with one open question
  When   its inbox card and its own page are shown
  Then   both show the question, and the confirm button works

CASE-2 - a draft with none
  Given  a draft with no open question, or with one answered in this visit
  When   it is shown
  Then   nothing is said about questions

---
id: REQ-REVIEWUI-1221
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# Asking an assistant to check one requirement

## Description
> A reader who cannot read the code can hand the question to an assistant. The answer is worth
> having only when the request says where the code is and what to report.

Every bullet below is binding.
- The button that copies the request is shown only when the requirement has a written rule. A
  `TODO` line is not one.
- The request asks, for each rule, for yes, partly or no, the line of code, the line of the test
  or "no test", and any setting that makes the rule false.
- When a rule makes several claims, the request asks for an answer to each.
- For a requirement with others under it, the request says how many there are and that code and
  tests may be linked to them. It names them when there are at most 12.
- For a requirement that owes no code, the request asks which requirements under it cover each
  rule, and what is missing.

## Cases
CASE-1 - a requirement with code
  Given  a requirement with one written rule and nothing under it
  When   its request is built
  Then   it names the file and the id, and asks for the code line, the test line and the setting

CASE-2 - nothing to check
  Given  a draft whose only rule is a `TODO` line
  When   its screen renders
  Then   it has no button that asks an assistant

CASE-3 - a requirement with others under it
  Given  one requirement with 2 others under it, and one with 13
  When   the request of each is built
  Then   both give the count, and only the first names the requirements

CASE-4 - a need
  Given  a requirement that owes no code
  When   its request is built
  Then   it asks which requirements under it cover each rule, and asks for no line of code

---
id: REQ-REVIEWUI-1231
status: draft
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# Clear questions are answered in one table

## Description
> Opening hundreds of questions one by one is why they stay unanswered. Many already carry a
> recommendation and where it comes from, so a reader can settle them in a row each. "Yes" and
> "no" would be ambiguous: a yes to the question may be a no to the recommendation.

Every bullet below is binding.
- A question is a row of the table under "Questions" when all of these hold: its options are
  lettered, exactly one is recommended, the engine read a source for the recommendation, no open
  P0, P1 or P2 bug names its requirement, and the map has every requirement it also decides. Any
  other question is a card.
- A row shows the question, the recommended answer with its source, and the other answer, each
  answer in its own words. With more than one other answer, the row opens the card instead.
- Nothing is ticked in advance. One button sends the ticked rows, and a row left alone stays open.
- The page sends the rows in requests of at most 64 KB. It says how many answers were written, and
  why each of the others was not.
- An answered row stays in the table and offers to undo the answer.

## Cases
CASE-1 - what makes a row
  Given  questions with no source, with no recommendation, with an open P2 bug, with an open P3
         bug, with an unknown id under "Also decides", and with none of these
  When   the page sorts them
  Then   the one with the P3 bug and the last one are rows, and the others are cards

CASE-2 - a row before it is touched
  Given  one row with two options, and one with three
  When   the table is shown
  Then   both answers of the first stand in words, the second offers its other answers, no box is
         ticked, and the button cannot be pressed

CASE-3 - more answers than one request holds
  Given  90 answers, one of which the engine refuses
  When   they are sent
  Then   each request is within the limit, 89 are written, and the refused one has its reason

---
id: REQ-REVIEWUI-1232
status: draft
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# Questions come in the order of what waits

## Description
> In the order of the files, a reader sees whatever starts with A. The question to answer first is
> the one that holds up the most.

Every bullet below is binding.
- Cards come before the rows of the table. Within each, the order is: the worst priority among the
  open bugs that name the requirement, then how many other requirements the question also decides,
  then drafts, then the id.
- The card names the open bugs of its requirement, with their priorities.
- The requirements a question also decides are the `[[ID]]` links on its `*Also decides:*` line, in
  English, Romanian or German. The card names each id that the map does not have.
- A draft shows the open questions of other requirements that also decide it, beside its own.
- The list shows 12 questions, with a button that shows all of them and says how many they are.

## Cases
CASE-1 - bugs, reach and drafts
  Given  a question with a P1 bug, one with a P3 bug, one that also decides two requirements, one
         on a draft, and one with none of these
  When   the questions are listed
  Then   they come in that order, and the first card names its bug

CASE-2 - a question asked elsewhere
  Given  a draft named under "Also decides" by an open question of another requirement
  When   the draft is shown
  Then   that question stands beside its confirm button

CASE-3 - a long list
  Given  20 questions
  When   the list is shown
  Then   it holds 12 of them and offers to show all 20

---
id: REQ-IMPACT-1229
status: draft
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# Explain the impact of a change on the requirement page

## Description
> A reviewer needs a place to start even when a requirement has no declared dependents.

Every bullet below is binding.
- Shared implementation hints compare exact file and line between confirmed code requirements and group the locations by peer.
- A confirmed parent with other confirmed dependents offers context, separate from the selected requirement's impact count.
- An expanded dependent shows a shortest chain of declared dependencies back to the selection.
- The panel initially shows at most three hints, groups retired dependents separately and identifies unresolved references.

## Cases
CASE-1 — same location
  Given  two requirements that tag line seven and another that tags line eight of one file
  When   the reviewer inspects the first
  Then   the other tag at line seven is a hint and the tag at line eight is absent

CASE-2 — different relationships
  Given  a requirement with no dependents whose parent has a confirmed dependent
  When   the reviewer opens impact
  Then   the parent is a hint and the selected requirement still has zero dependents

CASE-3 — converging paths
  Given  a requirement reachable both directly and by two hops
  When   its route opens
  Then   the direct path explains it once

CASE-4 — progressive disclosure
  Given  five hints and one retired dependent
  When   impact opens
  Then   three hints appear with a way to show all five and the retired group is closed

---
id: REQ-PROOF-1230
status: draft
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# Check case evidence against a local test report

## Description
> The reviewer needs to distinguish an implementation link from a result observed for this revision.

Every bullet below is binding.
- An evidence page carries its Git commit only for a clean checkout with no repository override. The committed map omits it.
- A locally loaded gate report can attribute an outcome only to a matching revision, requirement, case and set of test locations.
- The page refuses duplicate cases and inconsistent results. Missing evidence cannot imply a pass.
- A source link opens the exact line on the evidence commit when the map identifies a GitHub repository and a relative path.

## Cases
CASE-1 — identify the checkout
  Given  a clean Git repository with no repository override
  When   sync writes a page with evidence
  Then   only the page carries the revision and a new untracked file prevents a subsequent stamp

CASE-2 — match a result
  Given  a case whose sole test passed at the recorded location on this revision
  When   the reviewer loads a current report for that revision
  Then   the case shows the reported pass and a different revision is refused

CASE-3 — contradictory evidence
  Given  a report that calls a case passed although one of its tests failed
  When   the reviewer loads the report
  Then   the report is refused

CASE-4 — inspect a location
  Given  a repository on GitHub and a code location inside it
  When   the reviewer follows the location
  Then   the link names the exact commit, path and line

---
id: REQ-EXPLORE-1233
status: draft
level: code
layer: feature
owner: Alex
satisfies: [ARCH-REVIEWUI-082]
---

# Explore a requirement in the offline review viewer

## Description
> A reviewer can inspect connections and return to the same place in the review.

Every bullet below is binding.
- The experimental Explore Map button opens Focus for the current requirement. Closing the overlay restores the review without changing the route.
- Trace groups the selected child's locations by role and file. A leaf shows its own locations.
- Impact shows up to three rings of declared dependents with a shortest path for each visible node. The full list remains available.
- Motion can be paused and respects the system preference for reduced motion.

## Cases
CASE-1 — opt in
  Given  a requirement in the review viewer
  When   the reviewer first navigates to it
  Then   the experimental action is present and the map is closed

CASE-2 — group source lines
  Given  two implementation lines and one test line in the same file
  When   Trace groups the locations
  Then   both implementation lines remain together and the test gets its own group

CASE-3 — limit the diagram
  Given  more direct dependents than fit on a ring and a chain of four dependencies
  When   the reviewer inspects Impact
  Then   each diagram node has a visible route to the centre and the complete list still contains every dependent

CASE-4 — use the selected requirement
  Given  two requirements with different numbers of implementation links
  When   the reviewer opens the map for the second
  Then   Focus shows the second requirement's implementation count and a pause control
