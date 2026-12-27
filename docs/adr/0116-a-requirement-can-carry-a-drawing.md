# ADR-0116 — A requirement can carry a drawing made on the page

- **Status:** Accepted.
- **Decided:** 2026-12-27, by the maintainer's decision.
- **Evidence:** four working prototypes, tried on a real requirement; the measurements below;
  [ADR-0113](0113-the-page-writes-what-a-person-answers.md)

## Context

A requirement said how parts meet only in words. The maintainer asked for small editable drawings,
drawn freely rather than filled in as a form.

## Decision

**The page `sync --open` serves can save one drawing per requirement**, as
`requirements/diagrams/<ID>.svg`. This is the third thing the page writes, after the two of
ADR-0113.

- **It illustrates and does not bind.** It is outside the contract hash, so a confirmed requirement
  stays confirmed. The file carries the hash of the text it was saved with, and the page says when
  the text moved on.
- **Not at `level: code`.** Such a requirement is a few rules about one behaviour.
- **At most 11 boxes.** The 12th is refused.
- **An SVG with its data in `<metadata>`.** GitHub and browsers show it with no tool, and the page
  opens it again. The data has a version; a later one is shown and not edited.
- **The engine checks what it writes.** It accepts only the elements and attributes the page writes,
  builds the path from an id it knows, and refuses a save over a file or a text that changed. The
  page shows every drawing as an image, which runs no script.
- **Only through the server.** Not through MCP, and not by the page writing into a folder: that would
  need the same checks a second time, in JavaScript.
- **`_map.json` does not carry drawings,** so they never make the committed map stale.

**The board is our own code, with no new dependency.** It adds 25 KB to the viewer template
(493 KB before). The Excalidraw library, measured the same day, is 8.3 MB of minified script and
13.1 MB of fonts, in a page that has to stay one offline file.

## Consequences

- The viewer has a small drawing editor to maintain: `drawing.js` and `board.js`. Gestures are
  tested in a real browser by `scripts/smoke_board.mjs`.
- GitHub shows a drawing as its own file, not inside the requirement's `.md`.
- An SVG exported from another program can be put under the same name. It is shown and not edited.

## Revisit when

- **By 2027-03-27:** what nobody uses goes, as in
  [ADR-0109](0109-v9-removes-the-flags-nobody-used.md). If fewer than 5 requirements have a drawing that was edited after its first
  save, remove the editor and keep showing the files.
- The Excalidraw library fits in 500 KB, fonts included, in one offline file.
