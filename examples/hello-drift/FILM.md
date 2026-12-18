# Film — the corrected storyboard for the hello-drift recording

The published mp4 (`v8.33.1`) predates the demo's new story and needs a re-record. This file
is the shot list. Three rules the recording must keep: **every tool output on screen is from
a real run** (the slides' honesty marker applies to the film too), **drag-pan follows the
hand** (content moves with the cursor — `useDragPan`'s real behaviour), and the spacing clause
is visible **from the first time the requirement appears** — it is never "added" on screen
together with the drift it later explains.

Total target: 3–4 minutes, five chapters, one "in plain words" strip per chapter.

## Chapter 1 · The problem the viewer knows (cold open, ~25 s)

- No intro slide. Straight on a terminal:
  `python -c "from hello import greet; print(greet(' Ada '))"` → `Hello, Ada!`
- Cut to the form that produced the name: an input field holding `" Ada "` with stray spaces.
- In plain words: *"Names arrive with spaces. The requirement says they never reach the
  greeting."* (The spacing rule is on screen from the first second.)

## Chapter 2 · Spec (~40 s)

- `requirements/HELLO-GREET-001.md` scrolls into view: status `confirmed`, the clause
  *“with spaces around `name` removed first”*, CASE-1 with `Given the name " Ada "`.
- `hello.py` beside it — `name.strip()` visible. Both agree.
- `reqmap.py gate` → `gate: PASS`. Everything green, and it stays unremarkable for a beat.
- In plain words: *"The contract and the code agree. The gate proves it on every commit."*

## Chapter 3 · Drift (~50 s)

- The product decision arrives (a caption, not a slide): *"A form can also submit an empty
  name."*
- One edit, on screen: the contract gains *“An empty `name` greets `Hello, there!`”* and
  CASE-2. `hello.py` is not touched.
- `reqmap.py gate`:
  `WARN RM018 HELLO-GREET-001: DRIFT — contract changed since lock; re-check 1 member(s): hello.py:1`
- In plain words: *"The agreed text changed after it was saved. The gate names the file to
  re-check. Nothing else would have told you."*

## Chapter 4 · Fix (~35 s)

- `hello.py` gains the fallback (`if not name.strip(): name = "there"` — the exact shape is
  the author's call), CASE-2's behaviour demonstrated once.
- `reqmap.py sync --accept-drift "empty-name fallback implemented"` → `lock updated.`
- `reqmap.py gate` → `gate: PASS`.
- In plain words: *"One clause, one file, one command to accept. The baseline moved because
  someone decided, not because nobody noticed."*

## Chapter 5 · Review — what just happened (~30 s)

- The three-frame recap, as text on screen, no narration gimmicks:
  1. green, because a person had confirmed the contract and the code matched it;
  2. drift, because the contract moved and the code did not — the gate named the file;
  3. green again, because the code caught up and the acceptance was recorded.
- Close on the live map (`map.html` of this repository): *"This map is the tool describing
  its own repository."*
- In plain words: *"You write down what was agreed. The gate keeps the code honest to it."*

## Practical notes

- Chapters land as YouTube chapter markers or WebVTT; captions burned in or attached —
  the audience watches muted on phones.
- Keep the terminal font ≥ 20 px equivalent at 1080p; the demo directory and the command
  line must be legible in a 480 px-wide embed.
- Export target ≤ 8 MB for the quickstart cut (60–90 s: chapters 3–5 only) and the full cut
  for the Videos section.
- Every frame with tool output must be reproducible: record from a fresh
  `git checkout .` of `examples/hello-drift`, run exactly the commands shown.
