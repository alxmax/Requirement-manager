# ADR-0104 — The engine gets no native backend, and a test holds it to the standard library

- **Status:** Rejected (a native backend). The test that enforces
  [ADR-0001](0001-single-file-stdlib-engine.md) is accepted.
- **Decided:** 2026-12-21, by the maintainer's decision.
- **Evidence:** pull request #504 (closed unmerged) and its benchmark; medians of 5 alternating
  runs in clean worktrees on Windows, recorded in #506.

## Context

Pull request #504 proposed an optional Rust core. It was built with PyO3 and Maturin as a
separate wheel, and selected by `REQMAP_BACKEND=auto|python|rust`. Without the wheel, the
engine fell back to Python. It routed five hot paths through Rust: Python and JS/TS masking,
the body walk, criterion folding, brace-language masking, and a sparse cosine index for
`dupes` and `search`. It passed CI, including a parity job on Linux and Windows.

It also changed the Python side, and that is where most of the gain was:

| Command | `main` | Python half of #504 | Rust (Linux, #504's own table) |
|---|---:|---:|---:|
| `gate --full --code ..` | 7.06 s | 4.61 s | 7% below its Python column |
| `ask --dupes` | 2.45 s | 1.45 s | 49% below its Python column |

The Python half alone, landed as #506 with the same output, measured 4.68 s and 1.48 s.

## Decision

- **No native backend.** The engine stays the stdlib-only, vendored package that ADR-0001
  describes. A compiled module is not added, not even as an optional import behind a
  fallback.
  - **Nobody who vendors the engine would run it.** #504 published no wheel, so every seeded
    copy would run the Python fallback.
  - **It would add a second implementation of the masking rules.** Those rules decide what
    counts as a tag. Two copies must agree on every input for the verdict to stay the same,
    and parity tests only cover the inputs they name. #504 already sent text with
    undecodable bytes back to Python.
  - **The remaining gain is small where it matters.** On the gate, the hook and CI path,
    Rust added 7% over the Python half.
- **A test enforces the rule.** `EngineIsStdlibOnly` in `test_reqmap_report.py` parses
  `reqmap.py` and every module of `reqmap_engine/` with `ast`. It fails on any absolute
  import whose top-level name is outside `sys.stdlib_module_names` and outside the engine
  itself. Before it, only `registry.py` was checked, and #504's `import _reqmap_native`
  passed every suite.

## Consequences

- A speed-up is found in Python: one pass where there were two, a memo, a better
  algorithm. #506 is the model.
- The test runs on Python 3.10 and later, where `sys.stdlib_module_names` exists. The 3.9 leg
  of the matrix skips it, and the other legs run it on every pull request.
- The test reads import statements. A name built at runtime and passed to
  `importlib.import_module` or `__import__` is not checked.

## Revisit when

- A consumer repository's `gate --full` takes over 10 s after the Python-side work, measured
  on that repository. Even then, a native backend needs a new record that answers how
  vendored copies would get it.
