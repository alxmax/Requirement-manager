# ADR-0125 — `gate` has one form

- **Status:** Accepted, for v10.0.0. Supersedes
  [ADR-0049](0049-a-bare-gate-says-only-what-is-broken.md): its split between breakage and advice
  stays, its second command does not.
- **Decided:** 2026-12-29, by the maintainer's decision.
- **Evidence:** on this repository (451 requirements) two runs each of `gate` and `gate --full`
  took 7.4 and 6.3 s against 7.3 and 5.9 s, so leaving rules out saved no measurable time.

## Context

ADR-0049 took advice off the commit screen, because a consumer got 18 warnings a commit and read
none. The price was a second command: a reader had to know that `--full` exists, and a hook running
one form and CI the other printed different reports. Blocking was a third choice, `--strict`,
repeated on every command line, while `DRIFT_SEVERITY` in the config covered drift only.

## Decision

1. **`gate` runs every rule.** It prints what ADR-0049 calls broken. The rest is advice: the last
   line counts it, and `--json` gives the count as `advice`.
2. **`gate --risk` lists the advice**, grouped by check, in a last bucket. `--all` prints all of it.
3. **`--full` is accepted, with no effect.**
4. **`DRIFT_SEVERITY: "error"` gives `gate` the verdict `--strict` gives.** `--strict` stays for one
   call. In `sync` the setting still promotes drift alone.
5. **This repository's CI and hook run the plain `gate`.**

## Rejected

- **Printing the advice.** That is what ADR-0049 fixed.
- **A new name for the setting.** Repositories already set `DRIFT_SEVERITY`.
- **Removing `--strict` now.** A CI that blocks today would stop blocking.

## Consequences

- A repository that already sets `DRIFT_SEVERITY: "error"` is also held to test links, plan input,
  its config and its lock. That can fail a build that passed, so it needs a major version.
- Someone reading `gate --full` for its warnings finds them under `gate --risk --all` or
  `gate --audit`.
- `gate --risk` runs the gate's rules once more, so it is slower on a large corpus.

## Revisit when

- A consumer reports breakage that was only counted: move that rule into `DEFAULT_RULES`.
- No recorded caller passes `--strict`: remove it in the next major.
