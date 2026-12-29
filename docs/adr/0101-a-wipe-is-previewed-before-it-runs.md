# ADR-0101 — A wipe can be previewed, and a wipe that fails stops before drafting

- **Status:** Superseded by [ADR-0124](0124-init-has-one-form.md) (2026-12-29), which removes the
  wipe. Was: Accepted. Extends [ADR-0021](0021-corpus-grows-only-by-design.md), which names
  `init --wipe` as the engine's one path that removes requirement files.
- **Decided:** 2026-12-14, accepted by the maintainer.
- **Evidence:** `plugin-full/scripts/reqmap_engine/init.py`, `_wipe` before this change:
  `except OSError: pass` on every delete and `continue` on every source file it could not
  read or rewrite, then one count line; `cmd_init` went on to draft whatever the wipe left.
  The ROADMAP "Command surface (review 2026-12-14)" item puts this flag first, additive, in
  its own minor.

## Context

ADR-0021 records that the corpus only grows, except through `init --wipe`, which deletes
every authored requirement and strips every membership tag. It is the most destructive
command the engine has, and the only way to learn what it would touch was to run it. When a
delete failed (a locked file on Windows, a read-only checkout), the file was skipped in
silence, the count came out one short, and `init` drafted a fresh corpus beside the
survivor: old and new requirements mixed, with tags stripped from some files only.

## Decision

1. `init --wipe --dry-run` lists every requirement file the wipe would delete and every
   source file it would strip, then the counts, and returns before anything is written:
   no `requirements/`, `.reqmapignore`, plan files, lock or map. It exits 0, or 1 when a
   path could not be read. When `.reqmapignore` does not exist yet it says so, because a
   real run seeds one before wiping and may then strip fewer files.
2. `--dry-run` without `--wipe` exits 2. It previews a wipe and nothing else.
3. `init --wipe --apply` performs the wipe: the spelling that keeps deleting after v9.0.0.
   Through v8.x a bare `--wipe` still wipes and prints one stderr line naming v9.0.0 and
   `--apply`. `--apply` without `--wipe`, or with `--dry-run`, exits 2.
4. A wipe names every path it could not read, delete or rewrite, with the error, and its
   count line ends `N failed`. With any failure, `init --wipe` exits 1 before drafting.
5. Both flags are additive. `--wipe` alone keeps today's behaviour on success, and the
   summary line it prints on stdout is unchanged.

## Consequences

- A script that runs `init --wipe` now gets exit 1 where it used to get 0 over a
  half-wiped corpus. That is the fix, not a regression.
- Refusing a dirty `requirements/` unless `--force`, and making the dry run the default,
  stay with the v9.0.0 removal batch: both change what an existing `--wipe` call does.
  Accepting `--apply` now gives a script the spelling to move to before that, so on v9.0.0 a
  bare `--wipe` can exit non-zero with a preview instead of exiting 0 without deleting.

## Revisit when

- v9.0.0 is cut: a bare `--wipe` previews and exits non-zero, `--apply` performs the wipe,
  in a record that supersedes point 5.
