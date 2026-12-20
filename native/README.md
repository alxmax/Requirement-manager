# Optional Rust core

The regular installation, copied engine and existing CLI work with the Python
standard library. To add acceleration to CPython 3.9+ from the repository root,
install a stable Rust toolchain, a platform linker and run:

```sh
python -m pip install ./native
python -c "import _reqmap_native as n; print(n.API_VERSION)"
```

This builds a separate local wheel using Maturin and Cargo.lock. Building it
can download build dependencies. Running the engine never installs anything.
Use the same interpreter for pip and reqmap. Remove the extension with
`python -m pip uninstall reqmap-native`.

| REQMAP_BACKEND | Selection at process startup |
| --- | --- |
| auto (default) | Use API 1 if importable, otherwise run Python |
| python | Do not import the extension |
| rust | Require API 1. Fail immediately if missing or incompatible |

Restart long-lived MCP servers after changing the environment or wheel.
The engine does not suppress errors from an active backend.

## Boundaries

* Python owns traversal, ignore patterns, decoding, custom rules, tag regexes,
  coverage, git, locks and all verdicts. The file scan shares one masked stream
  between tag and coverage extraction. Python and JS/TS masking can run in Rust.
  Python handles surrogate-escaped inputs used to preserve original file bytes.
* Rust filters Markdown fences, folds acceptance blocks and masks comments and
  literals for brace analysis, including C/C++ member spans. Python handles
  Unicode label boundaries, atomic stories and language-specific policies.
  Two in-memory caches hold up to 512 bodies each, excluding bodies over
  16,384 characters. They are keyed by content and never written to disk.
* Python builds TF-IDF weights. Rust indexes their nonzero terms and selects
  cosine candidates in batches. Duplicate checks use Rayon for larger corpora.
  Python checks exact scores, applies exclusions and orders the results.
  Dense inputs can still require quadratic work. Set RAYON_NUM_THREADS to
  limit worker count.

## Verification

Run the following from the repository root with the wheel installed. On
PowerShell set `$env:REQMAP_BACKEND` before invoking each Python command.

```sh
cargo test --manifest-path native/Cargo.toml --locked
REQMAP_BACKEND=rust python -X utf8 scripts/test_native.py
(cd plugin-full/scripts && REQMAP_BACKEND=python python -X utf8 -m unittest test_reqmap)
(cd plugin-full/scripts && REQMAP_BACKEND=rust python -X utf8 -m unittest test_reqmap)
python scripts/benchmark_native.py --runs 5
```

The benchmark uses a full-history checkout and compares stdout and exit codes
before reporting medians. These timings include interpreter startup and file
I/O. The standard CI matrix continues to exercise installs without a wheel.
