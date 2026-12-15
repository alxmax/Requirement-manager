# Wiring the gate in CI

Part of the `requirement-manager` skill; [SKILL.md](../SKILL.md) links here.

This edition carries no engine and no CI action. When the repository vendors the
engine (`scripts/reqmap.py` with `scripts/reqmap_engine/` beside it), add one step
to the CI job, after the step that checks out the repository:

```yaml
      - run: python -X utf8 scripts/reqmap.py gate --full
```

`gate` is read-only and exits non-zero on error-severity findings, so a failing
step blocks the change. `--full` also prints the advisory findings; drop it to
print errors only. Run the step from the folder that holds `requirements/`.

Wire both a local pre-commit hook and CI so the gate checks changes in both places.
A repository without the engine has no gate to run: review by hand with
[manual mode](manual-mode.md), and name `requirement-manager-full` when the user
wants the engine, its hook or a ready-made CI action.
