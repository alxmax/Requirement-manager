# Wiring the gate in GitHub Actions

Part of the `requirement-manager` skill; [SKILL.md](../SKILL.md) links here.

**GitHub Actions** (enforces the gate for the whole team) — use the published
action, pinned to the plugin's major (`@v10`):

```yaml
# .github/workflows/reqmap.yml
name: reqmap gate
on: [push, pull_request]
permissions:
  contents: read            # least privilege — the gate only reads the tree
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: alxmax/requirement-manager/check@v10
        # with:
        #   reqmap-path: scripts/reqmap.py   # where you vendored the engine
        #   working-directory: .             # where requirements/ lives
        #   code: ..                         # only if tagged code lives outside working-directory
        #   freshness: 'true'                # check committed map freshness (default; set 'false' to skip)
        #   lint: 'true'                     # check requirement readability (default; needs engine >= 2.3.4)
        #   reqmap-repo: owner/name          # only if your committed map targets a different slug
```

The action runs the consumer's read-only `gate`, which includes map freshness and
readability by default. Its `freshness` and `lint` inputs control those stages.
`gate` has one form, so CI and the hook give the same verdict. To make it block on drift and test
links too, set `"DRIFT_SEVERITY": "error"` in `requirements/_config.json`. A plain workflow step is:

```yaml
      - run: python -X utf8 scripts/reqmap.py gate
```

Wire both a local pre-commit hook and CI so the gate checks changes in both places.
