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
3. **Decide.** A person says which findings are real. Add each real bug with
   `sync --bug TITLE --module M --source ID`.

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

## The prompt

> For each clause of this requirement: show the line of code that does it and the test
> that proves it. Say where the code does something other than the clause, where there is
> no code for it, and where the test does not actually check the case. Give every finding
> exactly one label: bug, not-implemented, false-coverage, or ok when the clause holds.

## Rules for the assistant

- Never edit a requirement or its `status:`.
- Use only the four labels. A verdict you are unsure of is `ok` with a note, not a guess.
- Add a bug only after the person agreed that it is one.
