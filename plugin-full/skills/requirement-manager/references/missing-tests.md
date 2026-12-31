# Writing the tests an audit found missing

Part of the `requirement-manager` skill; [the audit](audit.md) links here.

An audit says which clauses no test would notice breaking. This step writes those tests and
shows that they notice. It is work for the assistant; no command does it.

**When.** After an audit, when the person asks for the tests or accepts your offer. Take the
clauses labelled `false-coverage` or `partial`, and those `unverified` because no test exists.
Leave a `bug` or a `not-implemented` clause to the person.

## The steps

1. **Hand over.** Prefer a fresh reader: a new conversation or a separate agent. Give it the
   requirement, the code, the existing tests and the clauses to cover. Do not give it the lines the
   audit broke: it would write a test for those lines only. The reader does steps 2 to 4 and runs
   the tests; you do the rest. Without a fresh reader, do it all yourself and say so.
2. **Write from the requirement.** The expected result comes from the text of the clause, never
   from what the code returns. Use the repository's own test framework, folders and style.
3. **Choose the level** by what the clause talks about, and tag the test with it:

   | The clause is about | The test |
   |---|---|
   | one function or one limit | `@unit`: calls that function, or the entry point that leads to it |
   | a flow across modules | `@integration`: the real modules together, input at the entrance, result checked at the exit |
   | the whole product | `@system`: the product running. When it cannot run here, say so and leave the clause not proved |

   Tag it with `verifies: ID#CASE-N` and `tested-by: ID` with its level, as
   [the workflow](workflow.md) defines them. When no case states the point, or a case states only
   part of it, propose one to the person in Given/When/Then. Until they add it, the test carries
   `tested-by:` alone.
4. **Look where tests usually miss:**
   - a value the code returns or writes that no test checks;
   - a list where only the first item is checked;
   - a limit tried on one side only: test the last value allowed and the first one refused;
   - a state that already holds the expected value before the code runs;
   - a stub that supplies the very result the test then checks.
5. **Prove it, on a copy,** by the rules of [step 3 of the audit](audit.md#the-steps). The new
   test passes on the unchanged code. It fails, on its own assertion, when the clause is broken
   as the audit broke it, and again at one mistake or more that the audit did not try. Put the
   line back after each one. A test that still passes on the broken code is not finished:
   go back to step 2.
6. **When it fails on the unchanged code,** check the test first: its input, its setup, its
   reading of the clause. When the test is right, change neither what it expects nor the code.
   Report a possible defect: the input, the expected result and the result obtained. Keep that
   test out of the suite and show it in the report, apart from the passing ones. When the clause can
   fairly be read in two ways, report a question instead. When another test had to avoid the defect
   to pass, say so. A person decides, then [adding a bug](bugs.md) applies.
7. **Leave everything uncommitted** for the person to read, and end with a table: the clause, the
   new test and its level, the mistake it now notices, and what is still not proved and why.

## What it does not show

- These tests show that a mistake like the ones tried would be noticed. They do not show that the
  program has no defects.
- Never write that they cover the whole V-model or make a project compliant.
- The [rules for the assistant](audit.md#rules-for-the-assistant) hold here too: never edit a
  requirement or its `status:`.
