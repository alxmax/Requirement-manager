# ADR-0127 — The first `init` confirms only what a test proves

- **Status:** Accepted. Replaces point 2 of [ADR-0123](0123-the-first-init-confirms-what-is-clear.md);
  its other points stand.
- **Decided:** 2026-12-30, by the maintainer's decision.
- **Evidence:** two first runs on an open C program (2,401 lines, 6 test programs) whose own 35
  requirements were taken out first, on 2026-12-30. The second had five defects added on purpose.

## Context

ADR-0123 let the first run confirm every rule with no possible bug and no open question. Its
revisit condition was a first run that confirms a rule the project calls wrong.

One of the two runs did. It confirmed "nothing after the first empty entry is checked". The
project's requirement says the opposite: a table with a bad entry is refused. That gap lets a later
command write past the end of a packet. The assistant had written "no test puts a bad entry after
the empty one" beside the rule, and the procedure still told it to confirm.

## Decision

1. **The first run confirms a requirement only when a test proves every clause**: a test that would
   fail if the clause were false, named under Sources.
2. **An unproven clause moves to a requirement of its own**, which stays `draft`. The proven clauses
   beside it are confirmed.
3. **The rest of ADR-0123 stands**: one `init`, `owner: auto`, bugs and questions stay `draft`, and
   later runs confirm nothing.

## Rejected

- **Confirming nothing.** The gate would protect no rule until a person had read them all, which is
  where ADR-0123 found that an adoption stalls.
- **A gate rule for it.** Whether a test proves a clause is a judgement about meaning, which the
  engine cannot make.

## Consequences

- More drafts to read. By a rough text search, about 15 of 29 confirmed requirements in one run had
  a test for every clause, and none of 23 in the other. Point 2 keeps the proven part of those.
- A repository with no tests gets no confirmed rule from its first run.
- A wrong rule that a wrong test agrees with is still confirmed.
- It is an instruction to the assistant. Nothing in the engine enforces it.

## Revisit when

- A first run confirms a wrong rule again, or leaves so many drafts that nobody reads them.
