# ADR-0113 — The page writes what a person answers

- **Status:** Proposed
- **Decided:** 2026-12-26 (prototype branch, awaiting the maintainer)
- **Evidence:** the maintainer's trial of the review page on one of his own repositories: 26 open
  questions in 21 requirements, 11 of them with lettered options in running text;
  [ADR-0058](0058-an-answered-question-is-closed-where-it-stands.md)

## Context

The engine never wrote into a requirement's body, and wrote `status:` only to demote. A person who
read a requirement on the page had to edit the file by hand to say yes, or to answer a question.
In the trial he asked for one click, and for the engine to do the writing.

## Decision

**`sync --open` serves the page to this computer, and writes two things a person sends from it:**
the word after `status:`, and one `*Answer (YYYY-MM-DD):*` line under a question.

- The answer line is ADR-0058's, so an older engine reads it as closed too. It ends in
  `<!-- reqmap:apply -->`, and `sync` lists such answers until the mark is gone.
- The engine does not turn an answer into a rule. That takes reading, so it stays an assistant
  step (`assistant-steps.md`), and the changed requirement goes back to the person to confirm.
- Neither is offered through MCP: an assistant must not answer for a person.

## Consequences

- ADR-0058's "`sync` never writes a body" now has one exception, made by a person's click.
- An answer can wait unapplied for as long as nobody runs an assistant. `sync` says so each time.

## Revisit when

- Answers stay on the list for weeks: then the list needs a place on the page too.
