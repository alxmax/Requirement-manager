# ADR-0122 — One plugin, `requirement-manager`

- **Status:** Accepted.
- **Decided:** 2026-12-28, by the maintainer's decision.
- **Evidence:** the update was run from GitHub with Claude Code 2.1.358 in isolated configurations,
  one run for each kind of install. A user-scope `-full` moved by itself. A project-scope one needed an
  install, and a machine with both needed `claude plugin update`. Nobody counts installs, so how many people have either edition is unknown.

## Context

Since v8.24.7 the marketplace had two plugins. The Claude plugin directory accepts scripts, hooks and
local MCP servers only from Verified organizations, so `requirement-manager` was the skills as
Markdown, and `requirement-manager-full` carried the engine. A reader had to choose between two names
before knowing what either did, and the skills were kept twice.

## Decision

- **The marketplace lists one plugin, `requirement-manager`,** served from `plugin-full/`.
- **`renames` moves installed copies** from `requirement-manager-full`. The entry stays for good, and
  the old name is never used for something else.
- **The Markdown-only edition ends.** `plugin/`, its two scripts, their tests and its CI steps are
  removed, and REQ-SELFGATE-1130 is retired. v9.11.0 is its last version.
- **What the update adds is said** in the plugin's description, the README, the integrations guide and
  the changelog: a Markdown-only install gets an engine and a session-start hook under the same name,
  so Claude Code shows no rename notice for it.
- **The version stays 9.x.** The Action did not change, and a new major would leave `check@v9` behind.
- **The folder stays `plugin-full/`.** Its path is in the engine's tests, the CI and `apm install`
  lines; renaming it changes nothing for a user.

## Consequences

- The skill's command is now `/requirement-manager:requirement-manager`.
- A submission to the plugin directory from `main` is refused until the organization is Verified. The
  one under review reads the tag `v8.35.2`, which must not move.
- A mistake here is fixed by a new version. Reverting would not restore the settings that Claude Code
  has already rewritten on users' machines.

## Revisit when

- The directory asks for a listing without an engine, or verifies the organization.
- Someone needs the skills with nothing that runs, and v9.11.0 no longer serves them.
