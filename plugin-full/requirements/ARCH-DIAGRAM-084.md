---
id: ARCH-DIAGRAM-084
status: confirmed
level: architecture
layer: feature
owner: Alex
depends_on: [ARCH-OPENPAGE-083, ARCH-REVIEWUI-082, ARCH-EVIDENCE-081]
satisfies: [SYS-VISUAL-106]
---

# A requirement can carry a small drawing

## Description
> How parts meet is quicker to see than to read. A picture is also easy to take for a promise,
> so the text stays the only thing that was agreed.

Every bullet below is binding.
- A drawing is one SVG file beside the requirements, and never changes what was agreed. [[REQ-DIAGRAM-1209]]
- The engine saves only a safe drawing, over the file and the text the page showed. [[REQ-DIAGRAM-1210]]
- The page shows the drawing as an illustration and says when the text moved on. [[REQ-DIAGRAM-1211]]
- The file opens again as it was drawn, with at most 11 boxes. [[REQ-DIAGRAM-1212]]
- It is drawn freely, on a board over the page. [[REQ-DIAGRAM-1213]]

## Cases
CASE-1 - from the board to the page
  Given  a page `sync --open` serves
  When   a drawing is saved and the page is loaded again
  Then   the file holds the drawing and the page carries it

---
id: REQ-DIAGRAM-1209
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-DIAGRAM-084]
---

# One file per requirement, beside the text

## Description
> An SVG shows on GitHub and in any browser, without this tool. A code requirement is a few
> rules about one behaviour, so a drawing there would only repeat them.

Every bullet below is binding.
- The drawing of a requirement is `diagrams/<ID>.svg` in the requirements folder. No other path
  is ever written.
- A requirement with `level: code` has none. Every other one can, also without a `level:`.
- Saving a drawing changes neither the requirement's file, nor its status, nor its contract hash.
- Saving an empty drawing removes the file.

## Cases
CASE-1 - only the drawing changes
  Given  a requirement with no drawing
  When   the same drawing is saved twice
  Then   there is one file, byte for byte the same, and the requirement's file and hash are as before

CASE-2 - by level
  Given  a requirement at each of the three levels
  When   a drawing is saved for it
  Then   it is refused for `code` and written for the other two

CASE-3 - emptied
  Given  a saved drawing
  When   an empty one is saved over it
  Then   the file is gone

---
id: REQ-DIAGRAM-1210
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-DIAGRAM-084]
---

# What the engine refuses to save

## Description
> An SVG can hold a script or load something from elsewhere, and this one is committed and opened
> by others. Two people can also draw at the same time.

Every bullet below is binding.
- Only the elements and attributes the page itself writes are accepted. A script, an event
  handler, a link, an embedded page, a declaration, or a style that loads something is refused.
- Nothing is written when the drawing's file is not the one the page read, or when the
  requirement's text is not the one it showed. The answer says which.
- An unknown id, or one that is no plain file name, is refused.
- The request needs the token of the served page. It is not offered through MCP, nor when the
  page itself writes into a folder.

## Cases
CASE-1 - what could run or load
  Given  a drawing with a script, a handler, a link, an entity or a loading style
  When   each is saved
  Then   each is refused with its reason and no file is written

CASE-2 - someone was quicker
  Given  a file saved by another page, then a requirement whose text changed
  When   the first page saves its drawing
  Then   the file stays as it is and the reason names what changed

CASE-3 - not a file name
  Given  the ids `../X` and `a/b`
  When   a drawing is saved for each
  Then   nothing is written

CASE-4 - no token
  Given  the running server
  When   a drawing is sent without the token, then with it
  Then   the first gets 403 and writes nothing, the second is saved

---
id: REQ-DIAGRAM-1211
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-DIAGRAM-084]
---

# Shown as an illustration

## Description
> A drawing that no longer fits the text misleads more than none. Nobody can check that but a
> reader, so the page tells them.

Every bullet below is binding.
- The requirement's page shows the drawing above "What was agreed", as an image, and says that it is
  only an illustration.
- When the text changed after the drawing was saved, the page says so until it is saved again.
- An SVG this page did not make, or one from a later format, is shown and cannot be edited.
- Only `_map.html` carries the drawings. `_map.json` and the verdict of `gate` do not know them.
- `sync` names a drawing whose requirement does not exist or is at `level: code`, and one larger
  than 512 KB. The exit code stays the same.

## Cases
CASE-1 - the verdict stays
  Given  a synced repository
  When   a drawing and one without a requirement are added and `sync` runs
  Then   `_map.html` holds the first, `sync` names the second, and `_map.json` and `gate` are as before

CASE-2 - the text moved on
  Given  a saved drawing
  When   a rule of its requirement changes
  Then   the drawing is marked as older than the text, until it is saved again

CASE-3 - made elsewhere
  Given  an SVG from another program under the requirement's id
  When   the page shows it
  Then   it is shown with no way to edit it

---
id: REQ-DIAGRAM-1212
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-DIAGRAM-084]
---

# The file opens again as it was drawn

## Description
> A drawing nobody can change is redrawn or left to age. Past eleven boxes it no longer explains
> one requirement.

Every bullet below is binding.
- The file holds the shapes, and the drawing as data in its `<metadata>` with a format version.
- A drawing opened and saved without a change gives the same file.
- It holds at most 11 boxes. Notes, lines and frames are not counted.

## Cases
CASE-1 - there and back
  Given  a drawing with every kind of shape, and text with quotes and angle brackets
  When   its file is read and written again
  Then   the two files are the same

CASE-2 - one too many
  Given  a drawing with 11 boxes and one with 12
  When   each is checked
  Then   the first is a drawing and the second is not

CASE-3 - data this page cannot hold
  Given  a file with no data, one with a later version, and one with a link to a missing box
  When   each is read
  Then   none can be edited

---
id: REQ-DIAGRAM-1213
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-DIAGRAM-084]
---

# Drawn freely, over the page

## Description
> A form with fields was tried first and was not what people reach for: they want to draw. A
> click on a picture is mostly a click to look at it.

Every bullet below is binding.
- The page `sync --open` serves offers "Add a diagram" or "Edit the diagram", except at
  `level: code`. A page opened as a file only shows drawings.
- One click on the drawing does nothing. A double click opens the board, as the button does.
- The board has boxes, links between boxes that follow them, notes, a pen, a line, an arrow, a
  frame, an ellipse and an eraser, with undo and redo.
- A 12th box is refused, and the board says why.
- When a save is refused, the board stays open with the drawing, says why, and offers it as a file.
- Cancel on a changed drawing asks once more before it leaves.

## Cases
CASE-1 - no engine behind the page
  Given  the page opened as a file
  When   a requirement without a drawing is shown, then one with a drawing
  Then   the first offers nothing and the second is only shown

CASE-2 - by level
  Given  the served page
  When   it shows a `system`, an `architecture`, a `code` requirement and one with no level
  Then   all but the `code` one offer a drawing

CASE-3 - drawn with the mouse
  Given  an empty board in a browser
  When   two boxes, a link, a pen stroke, an arrow and a note are drawn and saved
  Then   the file holds them and the page shows the picture

CASE-4 - one click and two
  Given  a requirement with a drawing
  When   the drawing is clicked once, then twice, and saved unchanged
  Then   only the second opens the board, and the file is the same

CASE-5 - the save is refused
  Given  a drawing whose file changed after the page read it
  When   a change is saved
  Then   the board keeps the drawing and shows the reason, and the file is unchanged

CASE-6 - the 12th box
  Given  a board with 11 boxes
  When   another is asked for, then everything is erased and saved
  Then   the 12th is refused, and the file is removed
