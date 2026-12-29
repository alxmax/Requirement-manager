# ADR-0123 — The first `init` confirms what is clear

- **Status:** Proposed. Would replace, for the first run only, the rule that an assistant never
  sets `status: confirmed`.
- **Decided:** not yet. Drafted 2026-12-29 from the maintainer's request.
- **Evidence:** one throwaway repository of 9 source files, on 2026-12-29.

## Context

After `init`, every requirement is an empty draft and the gate enforces none of them. A repository
of 199 files got 175 drafts (ADR-0121's trial). Reading them all before the first one protects
anything is where an adoption stalls.

## Decision

1. **There is one `init`, with no variant to choose.** Asking an assistant for it is the person's
   yes to recording today's behaviour.
2. **On a repository with no requirement, the assistant fills every draft and confirms it**, unless
   it holds a possible bug or an open question. Those stay `draft`; a bug also gets a register row.
3. **`owner: auto` marks a confirmed rule no person has read.** No new field or status.
4. **Later runs confirm nothing.** New code is drafted, and a person confirms it.
5. **The command alone confirms nothing**: it cannot read meaning, so it leaves empty drafts.

## Rejected

- **Confirming everything, bugs included.** The fix of a known bug would then be reported as drift.
- **A choice at the start** between confirming and drafting. The maintainer wants one path.
- **A drift check for `baseline`.** It would add engine code for what `confirmed` already does.

## Consequences

- A bug nobody noticed becomes a confirmed rule. Its fix raises a drift warning, and the rule is
  corrected then.
- A count of confirmed requirements no longer says how many a person read; `owner:` does.
  `gate --full` names each unread one (RM011). The bare gate's summary shows no difference.
- The first run costs an assistant's time for every file.

## Follow-up, not done here

The command's flags are the subject of [ADR-0124](0124-init-has-one-form.md).

## Revisit when

- A first run on a real repository confirms a rule its owner calls wrong.
