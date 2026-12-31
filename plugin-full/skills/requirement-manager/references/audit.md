# Auditing a traced requirement

Part of the `requirement-manager` skill; [SKILL.md](../SKILL.md) links here.

An audit asks of a requirement that already has code and tests: does the code do what each
clause says, and would the test notice if it did not? The engine cannot answer that; a reader
can.

## The steps

1. **Pick.** `gate --risk` lists requirements by risk. Take the ones the person names, or the
   first few of that list.
2. **Review.** One requirement per conversation: read the dossier (`gate --show ID`,
   `reqmap_show(id)` or `reqmap_review(id)`), open the files it names, and answer the prompt
   below.
3. **Break the code, on a copy.** Reading a test does not show that it would notice. Do this for
   every clause you are about to call `ok`:
   - Copy the repository to a temporary folder and work only there. Run the tests once before you
     change anything: they must pass, on a fresh build, with no data left from an earlier run.
   - Change one line so that the clause no longer holds, build again and run the tests. Then put
     the line back. Check that the change was built: a test that reads an old build passes too.
     Count a run as passed only when its output says the tests ran and passed.
   - Break each part of the clause on its own, with the mistakes a programmer makes: a line or a
     check left out, a limit off by one, a comparison or an operator changed, the wrong index,
     field or variable. Do not write in the constant the test expects, or a special case for it:
     every test of examples passes that, so it says nothing.
   - Start by leaving out each part the clause asks for: the line that does it, or the whole check.
     When no test notices that, the clause is `false-coverage`.
   - When every part left out is noticed, but a smaller mistake is not (a limit, an operator, an
     index), the clause is `partial`.
   - When every change was noticed, it is `ok`.
4. **Decide.** A person says which findings are real. Add each real bug with
   `sync --bug TITLE --module M --source ID`.
5. **Offer the missing tests.** When a clause is `false-coverage`, `partial`, or `unverified`
   because no test exists, offer to write its test. Do it only after the person agrees:
   [writing the missing tests](missing-tests.md).

## Before a merge

The gate passes when the links hold; it does not read the code. `sync` names changed code once and
records it, so a later `gate`, even with `--strict`, says nothing about it. Before a merge:

1. Run `gate --since <the branch it merges into>`. It lists the confirmed requirements whose code
   changed on this branch, however many times `sync` ran.
2. Review the first 5 with the prompt below, and run the code on the edge of each changed clause:
   an input it names, and one it covers without naming. Say how many were left unread.
3. Read each place under `REVIEW` against every requirement it names: that code changed and
   several requirements tag it, so the gate cannot say which one it affects.
4. Report the findings and leave the decision and the merge to the person. A test run is still
   needed; this is a reading.

A quick look before a merge may skip breaking the code. Every clause that holds is then
`unverified`, not `ok`.

## The prompt

> For each clause of this requirement: show the line of code that does it and the test
> that proves it. Say where the code does something other than the clause, where there is
> no code for it, and where the test does not actually check the case. Give every clause
> exactly one label:
>
> - bug: the code does something else. Give the input, the result the clause asks for and the
>   result you got.
> - not-implemented: no code does it.
> - false-coverage: the code does it, but a part of the clause can be left out and no test
>   notices. Give the line you left out while the tests still passed, or say that no test runs it.
> - partial: a test notices when any part is left out, but not a smaller mistake. Give that
>   mistake, and what the tests do prove.
> - ok: the code does it, and a test failed at every change you made that breaks the clause. It
>   means that the tests notice these mistakes, not that they notice every one. Give each line you
>   changed and the test that failed.
> - unverified: you could not settle it. Say what is missing.
>
> List the clauses in this order: bug, not-implemented, false-coverage, partial, unverified, ok.
> End with the number of clauses under each label.

## Rules for the assistant

- Never edit a requirement or its `status:`.
- Use only the six labels. When you are unsure, the label is `unverified`, never `ok`.
- Do not write "proven" or "verified" about a clause that is not `ok`. When the tests cannot run
  here, no clause is `ok`.
- A defect you reproduced is a `bug` even when no clause mentions it: report it apart from the
  clauses, and say so.
- Add a bug only after the person agreed that it is one.
