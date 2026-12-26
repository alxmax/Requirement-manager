# ADR-0114 — A question has to earn its place

- **Status:** Proposed
- **Decided:** 2026-12-26 (prototype branch, awaiting the maintainer)
- **Evidence:** the 26 open questions of one consumer repository, sorted by one reader: 7 state a
  fact and ask nothing, 5 ask how to split a requirement over a size limit, 5 ask which behaviour
  proves a clause that has no test, 5 are answered by a test, the code or the text, and 4 need the
  owner. 16 of them came from one pass in which an assistant turned `clarify` output into questions;
  1 of those 16 is among the 4. A nine-reader review of the first proposal rejected two of its seven
  parts 9 to 0.

## Context

The owner opened the page that lists his questions and said that some looked asked for the sake of
asking. The rules told authors to do that: `workflow.md` rule 7 wanted one to three questions per
requirement and "None" used sparingly, and since v7.16.0 an assistant step turned each `clarify`
item into a question with options. [ADR-0075](0075-clarify-retires-number-without-unit.md),
[ADR-0079](0079-clarify-word-lists-are-per-repository.md) and
[ADR-0108](0108-clause-without-case-keeps-its-one-clause-gap.md) had already measured that most
`clarify` items are not real gaps.

## Decision

1. **The bar.** A question enters `## Verify intent` only when two of its answers differ in what the
   product does or the requirement promises, nothing that was read says which was meant, and it says
   what stays in force until somebody answers. No question is the normal case.
2. **`clarify` output is for whoever edits the text.** The assistant settles it. What it cannot settle
   may be asked if it passes the bar by itself.
3. **A contradiction is corrected without asking only on evidence of intent beside the code,** and
   only when nothing says the old rule was meant. The corrected requirement goes back to draft.

4. **Old questions are sorted again, without a request.** A question that keeps the bar has a
   `*Default:*` line, so one without it was written before. `sync` lists those, and the plugin's
   `SessionStart` hook names them to the assistant when a Claude Code session starts, with the
   answers that wait to be applied. The assistant sorts at most 10 per session, after what the
   user asked for, and commits nothing.

The engine lists. It judges no question and changes none.

This changes the assistant step of v7.16.0, and narrows what
[ADR-0070](0070-questions-get-a-page-of-their-own.md)'s page will hold. The question form of
[ADR-0059](0059-a-decision-question-is-linted-for-whoever-answers-it.md) and the one question per
draft of [ADR-0107](0107-a-draft-holds-no-placeholder-and-a-test-gets-none.md) stay.

## Not done

- **Starting an assistant from the engine.** The command would have to come from the repository's own
  configuration, and so would run on every machine that clones it.
- **Telling a note from a question by its punctuation.** On the 26 it would have hidden 3 of the 4
  that need the owner. A test keeps their shapes counted as open.
- **A lint for a question without a default.** It would have fired on none of the 26, and
  [ADR-0022](0022-no-minimum-requirement-size-check.md) asks for a fire rate first.
- **Fewer kinds of signal in `init`.** None of the 26 came from it. It waits for a labelled sample of
  20 signals per kind.
- **A card that shows a correction outside the rules and cases** (under Notes, say) with both
  versions. Until then the assistant tells the person.

## Revisit when

- Thirty days after a repository was sorted by this bar, three or more open bullets ask nothing.
- The note at session start is ignored, or gets in the way of what the user came for.
- An owner marks fewer than half of the questions that passed the bar as worth asking.
