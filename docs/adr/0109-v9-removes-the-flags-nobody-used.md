# ADR-0109 — v9.0.0 removes the flags nobody used

- **Status:** Accepted.
- **Decided:** 2026-12-23, by the maintainer's decision.
- **Supersedes:** [ADR-0076](0076-an-audit-is-a-recorded-session.md) and
  [ADR-0100](0100-requirement-linked-mutation-testing-is-a-report-on-ask.md) whole; point 5 of
  [ADR-0101](0101-a-wipe-is-previewed-before-it-runs.md); point 2 of
  [ADR-0047](0047-design-review-site-and-i18n-detector-leave-the-engine.md).
- **Evidence:** the command registry at v8.40.1 holds 69 flags on five verbs. In 1,523 local
  assistant sessions, nearly all from November and December 2026, the tool was called in other
  repositories 383 times as `gate`, 318 as `sync`, 4 as `clarify`, 2 as `init` and once as
  `ask`. Every flag below was called there zero times. None is in those repositories' files,
  hooks or CI, except one `sync --retire` mention.

## Context

The maintainer finds the surface too large, and is the only known user. `docs/stability.md`
allows a removal only in a major version. The removal batch queued until now was three flags
and one changed default, which would have spent a major version on almost nothing.

## Decision

1. **Eighteen flags leave, with the code only they reached.**
   - Taking a requirement out of service: `sync --retire`, `--delete`. Set
     `status: deprecated` by hand.
   - The audit session: `sync --audit-plan`, `--ranked`, `--random`, `--seed`, the
     `_audit.json` file, its section in `gate --audit`, its keys in `ask --review` and the
     viewer's Audit page. The review prompt stays, in the skill.
   - Mutation testing: `ask --mutation`, `--max`.
   - Draft suggestions: `init --watch`, `--propose`, `--propose-files`.
   - `ask --i18n`, `sync --strict` (use `gate --strict`), `sync --findings`, `sync --attach`,
     `gate --badge` (use `gate --risk --json`), `init --out` (redirect the output) and
     `init --md-glob`.
2. **A bare `init --wipe` previews.** It writes nothing, names `--apply` and exits 1.
   `--wipe --dry-run` still exits 0, and `--wipe --apply` deletes.
3. **The six verbs stay, `mcp` included.** `ask --threshold` stays because the MCP server uses
   it, and `sync --force` because `sync --bug` does.
4. **A removed flag is an unknown flag:** exit 2, nothing runs. An `AUDIT_*` key in a
   `_config.json` is ignored in silence, like every retired setting.
5. **`TOTAL_LINE_CEILING` moves from 23,500 to 21,800,** the cut ADR-0106 asked for.

## Consequences

- 51 flags on five verbs, and about 1,900 fewer engine lines.
- `check@v8` stays on the last 8.x release. A repository moves to `check@v9` by hand.
- `_findings.md` is refreshed where it exists and no flag creates it; an empty file opts in.
- The engine deletes a requirement through one path again, `init --wipe --apply`; ADR-0027 had
  two.
- The presentation page keeps its audit-mode video and diagram, marked as version 8.
- An `_audit.json` already in a repository is no longer read. Nothing deletes it.

## Revisit when

- Someone asks for a removed flag with a use it had. It comes back as a minor version, from
  git history.
