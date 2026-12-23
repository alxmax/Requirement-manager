# ADR-0108 — `clause-without-case` keeps asking at a gap of one

- **Status:** Accepted. Keeps the rule as [ADR-0075](0075-clarify-retires-number-without-unit.md)
  left it, and answers the split between corpora that
  [ADR-0079](0079-clarify-word-lists-are-per-repository.md) recorded.
- **Decided:** 2026-12-23
- **Evidence:** 20 questions with a gap of exactly one, drawn at random (seed `20261223`) from
  each of two corpora and read against the requirement's own clauses and cases. A question is
  real when at least one clause has no case that touches it, as in ADR-0075. Rates are k/n with
  a Wilson 95% interval.
  - This repository: 75 of the rule's 120 questions have a gap of one. **3 of 20 real** (5% to
    36%): REQ-LINTCHECKS-867 (promotion under `--strict`), REQ-UNREADABLE-1004 (a file that
    cannot be opened), REQ-INITTAG-1008 (the count of linked drafts). In 8 more every clause is
    touched and part of one is not asserted: REQ-VIEWER-945, REQ-CLARIFY-1164, REQ-CHECK-830,
    REQ-CMDREGISTRY-1085, REQ-VIEWER-1145, REQ-AUDITRUN-1105, REQ-CUSTOMTRACE-1138 and
    REQ-LEVELRETROFIT-986. 9 are covered: REQ-VIEWER-941, REQ-VERSIONTODOS-1097, REQ-BUGS-1127,
    REQ-DESIGN-950, REQ-AUDITRUN-1108, REQ-PLANLEVEL-1006, REQ-PIPE-893, REQ-BUGS-1116 and
    REQ-SELFGATE-916.
  - A consumer corpus of 293 requirements: 43 of 223 questions have a gap of one.
    **11 of 20 real** (34% to 74%), 2 with a clause partly asserted, 7 covered.

## Context

The rule compares the number of clauses with the number of cases. On this corpus most of its
questions come from a gap of one, which one case proving two clauses is enough to produce. The
proposal was to ask only from a gap of two, which removes 75 questions here. Neither earlier
sample was split by the size of the gap, so nothing showed what the change would hide.

The band was set before the draw: with fewer than 8 of 20 real the threshold rises, with 8 or
more it stays.

## Decision

- **The threshold stays at one.** This repository's sample is under the band, the consumer's is
  over it. The rule ships to every repository, so the sample where it hides more decides.
- No setting is added for the threshold. A repository can already leave the question unanswered:
  it is advisory, sits under Optional and fails no gate.

## Consequences

- `clarify` asks what it asked before, here and elsewhere.
- The three real gaps found here stay open questions on their requirements.

## Revisit when

- A repository asks for a per-repository threshold and brings a sample of its own.
- A form of the rule that reads which clause a case proves is proposed, as ADR-0075 asks.
