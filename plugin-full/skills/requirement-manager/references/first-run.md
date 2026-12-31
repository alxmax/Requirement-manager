# The first `init` in a repository

Part of the `requirement-manager` skill; [SKILL.md](../SKILL.md) links here.

A person asks for `init` once. It confirms the rules a test proves, and leaves as `draft` what no
test proves, what holds a possible bug, and what holds an open question. Asking for `init` is the
person's yes to that; no menu comes first.

**This is a first run only when `requirements/` holds no requirement before you start.** Otherwise
follow the `draft` action: nothing already there is touched, and new files stay `draft`.

## Steps

1. **Start clean.** With uncommitted changes, stop and say so. Work on a new branch.
2. **Copy the engine and run it**, as the entry point shows. It writes one empty draft per file
   and tags the code.
3. **Fill every draft**, one folder at a time, as [filling drafts](filling-drafts.md) says, first
   where a mistake costs most: money, permissions, data. Do not stop after five. Check each
   behaviour against its docstring, its tests, the README and its callers, and at its limits:
   zero, empty, the exact threshold. A file with two behaviours that can fail apart gets two
   requirements, each tagged on its own function.
4. **Sort each requirement:**

   | What you found | What you write | Status |
   |---|---|---|
   | nothing disagrees, and a test proves every clause | the clauses and their cases | `confirmed` |
   | nothing disagrees, and no test proves a clause | that clause, in a requirement of its own | `draft` |
   | the code contradicts a test, a docstring or a doc, or fails on an input it accepts | a row in the bug register ([bugs](bugs.md)) that names the id, and one question naming both sides | `draft` |
   | you cannot tell what was meant, and two answers would change what the product does | one question, in the form of [workflow](workflow.md) rule 7 | `draft` |

   A test proves a clause when it would fail if the clause were false. Name that test on the
   clause's line under Sources. A test that only runs the code, or that starts from the value it
   expects, proves nothing. When you doubt it, break the line on a copy and run the test.

   Move the unproven clauses of one requirement together into one other requirement, tagged on the
   same function. A clause the code meets but no test proves is where an unnoticed bug hides:
   confirmed, it would defend the bug.

   Before you call something a bug, run it, and follow the value to where a person sees it: a test,
   a dated decision or a later step often settles it.

   The whole requirement stays `draft`, even when only one of its behaviours is in doubt. A number
   with no name is a question only when its meaning is unclear.
5. **Leave `owner: auto`** on every requirement you confirm. It says no person has read it yet;
   whoever reads it puts their name there.
6. **Settle what the engine invented.** A folder's grouping that adds no behaviour takes
   `layer: aggregate`, with its children in `depends_on`, and is confirmed. The system placeholder
   stays `draft` with one question, what the product is for, and the line `*Default:* none of the
   options: no need is written, and the rules below it still hold.` A file with no behaviour, such as an
   empty `__init__.py`, gets no requirement: delete its draft and its tag, and list the file in
   `.reqmapignore`. Do the same for a file that `init` printed with `source not tagged` and
   that cannot hold a comment.
7. **Check.** Run the project's tests, then `sync --accept-drift "first init"`, then `gate`.
   Without the flag this one `sync` sends a grouping back to `draft`, because `init` had already
   written text in it. Fix every error; never confirm an empty Description to reach a number.
   `RM011` on each confirmed rule is expected: it lists the ones no person has read.
8. **Report** in this shape, bugs first, and leave the changes uncommitted:

   ```text
   180 rules: 125 confirmed (each proven by a test, none read by a person yet), 40 with no test, 9 with a question, 6 with a possible bug.
   ```

   With no tests in the repository nothing is confirmed, so the gate protects no rule yet: say so.

   Then offer the hook and the CI step ([ci](ci.md)). The hook runs the bare `gate`.

## Rules

- Never change the code, not even to fix a bug you found.
- Stopping early is fine on a large repository: what is not filled stays an empty `draft`, and the
  report says how many. The next session goes on from there under the same rules, on this branch.
- This is the only time an assistant sets `status: confirmed`. After it, a person does.
