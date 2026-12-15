# requirement-manager — directory edition

The plugin as submitted to the Claude plugin directory: the two skills as Markdown,
the manifest and the icon, and nothing that runs: no scripts and no hooks.

- With a repository that already vendors the engine (`scripts/reqmap.py` and
  `scripts/reqmap_engine/`), the skill runs that local copy.
- Without one, the skill applies the same conventions by hand
  (`skills/requirement-manager/references/manual-mode.md`) and says what it cannot do.

This edition is the marketplace's `requirement-manager` entry. The engine, the
pre-commit hook and the offline map viewer are in another plugin of this author,
`requirement-manager-full`.

## Keeping it in step

`assistant-steps.md`, `triage.md`, `prose-buckets.md` and `bugs.md` are copies of
`plugin-full/skills/requirement-manager/references/`; `workflow.md` is the same page with a
different opening note, `update-engine` row, ADR references and CI step, `ci.md` names no
published action, and `manual-mode.md` exists only here. When the originals change, run `python scripts/sync_directory_edition.py` (CI and the
dev pre-commit run it with `--check`). The version in `.claude-plugin/plugin.json` follows `plugin-full/`'s, and
`scripts/check_versions.py` fails the build when it does not.
Only Markdown, JSON and images may live here: anything else gets the submission refused,
and `scripts/check_directory_edition.py` fails CI first.
