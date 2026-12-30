# Filling the drafts `init` leaves

Part of the `requirement-manager` skill; [SKILL.md](../SKILL.md) links here.

`init` names the code and leaves the Description and the Cases empty: the engine cannot read
meaning. After it, the assistant fills each draft from what the repository already says, and a
person confirms or corrects it. Work through at most 5 drafts, then show them before going on.
[The first `init`](first-run.md) differs in two ways: it fills every draft, and it confirms those
a test proves, with no possible bug and no question.

## For each draft

1. Read the file named under Context, the tests that import it, and the code that calls it. One
   function read alone gives true clauses and misses most of what the capability promises.
2. Write one clause per behaviour a caller can observe, in the form of the
   [shared workflow](workflow.md). Leave out how the code does it.
3. Write one `CASE-N` per clause. Where a test already proves it, use the test's own values, and
   tag that test: `tested-by: <ID>` and `verifies: <ID>#CASE-N`, with a comma between
   cases when it proves several. For a costly rule, see the linked
   test fail once ([shared workflow](workflow.md)).
4. Put the source of every clause under `## Context (non-binding)`, one line each:

   ```text
   Sources
   - clause 1: observed, src/refund.py:9, test_refund.py::test_refuses_more_than_the_charge
   - clause 2: guess, src/refund.py:11, no test
   ```

   `observed` means the code does it and a test or a docstring says it is meant. `guess` means
   only the code says so: it may be an accident.
5. Where the docstring, the test and the code disagree, write no clause. Where a test,
   a dated decision or a commit says which was meant, follow it and name it under Sources.
   Otherwise put the question under `## Verify intent`, in the form of workflow rule 7, naming
   both places. A draft with nothing to decide has no question.
6. Rename the title and the id to what the code does for its caller, in the file, its name, the
   tags and the parent's list.

Then run `sync`, and `clarify <ID>` for each draft. Tell the person, per draft: the clauses, which
are guesses, and the questions.

## Rules

- The status stays `draft`, except in [the first `init`](first-run.md). After it, only a person
  sets `status: confirmed`.
- A clause that repeats the code line by line says nothing: write what must stay true if the code
  is rewritten, or leave the clause out.
- Never change the code to fit a draft.
