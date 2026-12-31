# Assistant steps the engine does not do

Part of the `requirement-manager` skill; [SKILL.md](../SKILL.md) links here.

**Advisory doc-sync (assistant step, not the engine).** After `map`, for each
sync-only doc (bucket 2) tagged `generated-from: <ID>`, the assistant reads the doc,
its requirement(s), and the implementing code, then reports concrete mismatches
(e.g. "the HTML says quorum 6/9; the code says 7/9"). This is judgment, not a gate —
it surfaces findings and never blocks a commit. The engine's deterministic drift
flag (stale-on-change) is the hard half of doc-sync; this is the semantic half.

**Applying answers (assistant step, not the engine).** `sync` ends with an `answers` list when a
person answered questions on the page and nobody has written the answers into the requirement
yet. Whenever you run `sync` and the list is there, apply each one, without being asked:

1. Read the requirement, the question with its options, and the answer. The answer decides; do
   not argue it again. When it is unclear, or it contradicts another rule, ask the person.
2. Write what it decides into the rules and cases, and into the code and tests when the answer
   calls for it. An answer that keeps things as they are changes no rule. Do the same in every
   requirement on the question's `*Also decides:*` line: `sync` names only the one that holds it.
3. Delete the question together with its answer line, and keep one dated line under Notes in each
   requirement it settled, also when things stay as they are: `Decided (2026-09-01): a hold nobody
   collects ends after 7 days.`
4. Set a confirmed requirement whose rules or cases you changed to `status: draft`, and never confirm it
   yourself: it comes back under "To confirm again", where the person sees what you wrote.
5. Run `sync` again. The list is empty when every answer is applied.

**Preparing drafts for a person to confirm (assistant step, not the engine).** The person says
yes; this is the reading before it. For each draft:

1. Check every sentence against the code, and every case against a test tagged for it.
2. Read it a second time to refute it, with a fresh reader when you have one: a first reading lets
   through a missing exception or a switch that is off. Do not propose a draft with a false
   sentence, an untested case, an open bug or question, or a defect written as a rule.
3. When the check finds a defect, prove it in the code, look for it with `ask --bugs`, then add it
   as [bugs](bugs.md) says, with the requirement's id in `--source`. Many go in one
   `sync --bugs-from`.
4. Ask who the `owner:` is while it still says `auto`: a person's name says that person read it.
5. Keep the text and the yes apart: correct the texts and run `sync`, then set the statuses the
   person agreed to and run `sync` again. A single `sync` over both reads an edited confirmed
   contract, and sends it back to `draft`.

Group the edits: each commit costs one `sync` and one `gate`, whatever its size.

**Preparing questions for a person (assistant step, not the engine).** Sorting judges one question
at a time, so it cannot see that five of them ask the same thing. Do this before you hand a person
more than a few questions, and when they say there are too many. Read all the open questions side by
side, then:

1. Remove what is already decided: look for the answer in every requirement, its Notes included, and
   in the sources of [workflow rule 7](workflow.md). Correct the text as rule 5 says.
2. Merge the questions that one answer closes. Keep one, in the requirement it is most about, and
   name the others on its `*Also decides:*` line. When several files ask the same thing about their
   own case, ask for the general rule. When you are not sure that one answer closes both, keep them
   apart.
3. Hold back a question that matters only after another answer: ask the first, and write the second
   one down when the answer calls for it. Until then it is a line under Notes.
4. Fill in the recommendation and its `*Recommendation source:*` where a source exists. Never invent
   one: without a source, nothing is recommended.
5. Put first what holds up the most: a question on a requirement that an open bug names, by the bug's
   priority, then the one that decides the most requirements, then the ones on drafts.

Tell the person what you merged, removed and held back, with the ids. In chat, explain at most 12
questions at a time and say how many are left. Those with one recommended option and a source can go
in one table: the question, the recommended answer, its source, and "agree" or "something else". Never
head those columns "yes" and "no": a yes to the question may be a no to the recommendation. The
person answers each row; silence is not agreement. Keep out of the table money, law, safety, personal
data, anything that cannot be undone, and a requirement that an open P0 to P2 bug names.

**Sorting old questions (assistant step, not the engine).** `sync` lists the open questions that
do not say what stays in force until somebody answers: they were written before
[workflow rule 7](workflow.md) asked for it, mostly by turning `clarify` output into questions.
A newer engine finds them in every repository it is copied into. Sort them whenever the list is
there, without being asked. Read the requirement, the code, the tests, the dated decisions and
the history first, then give each question one outcome:

| The question | What you do |
|---|---|
| states a fact, a measurement or a decision already made | move it to Notes, word for word |
| asks which behaviour proves a clause, or asks for a test | write the test and its case; on a draft, or when the test needs a decision, a line under Notes |
| asks how to split a requirement, or quotes a size limit | delete it; propose the split in your table when two parts change for different reasons |
| is answered by a test, a dated decision, a commit or a doc | correct the sentence as rule 5 says, and delete the question |
| passes the bar of rule 7 | keep it, rewritten in that form: one short question, two to four options, a `*Default:*` line |

- When you are not sure, keep the question. An answer the person already gave under it is never
  dropped.
- Never confirm a requirement, and never use `--accept-drift` for these edits: what you changed
  comes back under "To confirm again".
- Leave the changes uncommitted for the person to read, and end with a table: id, the question in
  a few words, the outcome, and the evidence for it.
- Run `sync` again. The list is empty when every question is sorted.

**Advisory clarify answers (assistant step, not the engine).** `clarify` counts; it
does not read. Its own output says so — *"There are 6 clauses and 5 cases. … This check
compares counts, not coverage: one case may prove two clauses, so it cannot say which
clause, if any, is unproven."* Saying which is this step's whole job. So never pass a `clarify` item, or
one from the buckets in `gate --risk`, on to the person as a question. Read the requirement, the
code and the tests, and settle it: add the missing case, reword the clause, or report that the
item is no real gap. Most end there. Ask only when what is left passes the bar of
[workflow rule 7](workflow.md): two answers that differ in what the product does or promises, and
nothing that says which was meant. Then:

1. **One synthesized question.** Name the specific thing that is undecided, in the
   requirement's own vocabulary. `clarify` can only compare two counts; you have
   read the clauses, so say which one, if any, is unproven and what about it. Several
   engine findings that turn out to be the same ambiguity become one question, not
   three — and a finding you checked and found already answered is reported as
   answered, not repeated.
2. **2–4 concrete answer options**, presented with `AskUserQuestion`. Each option is
   a candidate resolution the user can pick and you can then write — "an expired card is
   refused", "it is charged once and flagged" — never a restatement of the question, and
   never a choice of how to edit the file: which case or clause to write is your work.
   Say what each option changes and what it gives up, in the reader's words, and put
   your recommendation first. If you genuinely cannot see two defensible resolutions, ask the plain
   question instead of padding the list to two. Without a question tool (Copilot and most
   other assistants), write the options as a lettered list, `a)` to `d)`, mark the
   recommended one `(default)`, and say that answering `default` takes it. The choice is the
   person's: never apply the default when they have not answered.
3. **Written for whoever answers it,** in the form of workflow rule 7.
   The `<!-- audience: … -->` marker picks the vocabulary: none means a non-developer, and `client` or `legal` means no technical
   terms. An option says what happens for a person, not what changes in code; code goes
   on the `*For the developer:*` line. `*(recommended)*` appears only with a
   `*Recommendation source:*` line. After shortening, every number, threshold, role and
   default from the old text is still there.

Then write the picked option into the requirement and re-run the command, so the
question disappears because it was answered rather than silenced. This never writes a
`lint_exempt` — an exemption is the thing this step exists to avoid reaching for.
It is judgment, not a gate: it reports and asks, and blocks nothing.
