# ADR-0130 — `sync` keeps the baseline of changed code

- **Status:** Accepted. Extends to code what [ADR-0085](0085-drift-holds-on-an-existing-corpus.md)
  decided for a contract `sync` cannot demote. [ADR-0002](0002-error-versus-warning.md) stands:
  member drift still warns by default.
- **Decided:** 2026-12-31, by the maintainer's decision.
- **Evidence:** a confirmed requirement says "reject a transfer above 1000", and its function
  changes from `a <= 1000` to `a <= 5000`. After one `sync`, `gate --strict` passed. Over 151
  merges to `main` of this repository, 102 changed the code of a confirmed requirement and not
  its contract: a median of 2.5 requirements a merge, 6 at the 90th percentile, 55 at most.

## Context

`sync` is run after every edit, to refresh the map. It also took the changed code as the new
baseline and said so in one line, once. The next `gate`, in CI too, had nothing left to compare,
so the run that was meant to refresh the map was also the one that dismissed the warning.
`gate --since` lists the requirement (ADR-0118, ADR-0119), but only when someone asks for it.

Making drift an error by default would not help. With changed code in two merges of three, people
would run `sync` to get past it, and that was the step that lost the signal.

## Decision

1. **`sync` keeps the recorded hash of changed code** of a confirmed requirement whose contract
   did not change. It prints the id and the key, and does not fail because of them.
2. **`sync --accept-drift REASON` accepts it**, and writes the key, the new hash and the reason to
   `_driftlog.json`, under `code` in the requirement's entry. The schema number does not move: an
   older engine copies the entry as it is.
3. **`--only ID[,ID]` limits an acceptance** to the requirements it names, contracts and code.
4. **The default severity does not change.** `--strict` and `DRIFT_SEVERITY: "error"` now block
   until the change is accepted, where one more `sync` used to be enough.

## Rejected

- **Drift as an error by default.** See the figures above, and ADR-0002.
- **Failing `sync` on changed code.** It would leave the site page and the advisories unbuilt after
  an ordinary edit. The verdict belongs to `gate`.
- **A review list of its own beside the member lock.** The old hash already is that record, and
  code put back to what it was stops being reported without another step.

## Consequences

- A repository that gates with `--strict` or `DRIFT_SEVERITY: "error"` can fail where it passed, so
  this needs a major version.
- Warnings add up until someone accepts them. That is the point, and also the risk: a repository
  where nobody does will read a growing list.
- A bare `--accept-drift` now also accepts changed code. Its output names each member it took.
- A renamed definition is a new key with no baseline, so its change is not reported by `gate`, only
  by `gate --since`. Code several requirements share still has no hash.
- A reformat is reported like any other edit of the bytes.
- `CORE_LOGICAL_BUDGET` rises from 7,400 to 7,412. `codedrift.py` loads only when there is changed
  code to settle, or with `--only`.

## Revisit when

- A consumer accepts most changes with no reason, or exempts RM019 in many requirements: then the
  signal is noise and the hash should ignore layout.
- An engine upgrade moves member hashes without a schema change, and reports code nobody touched.
