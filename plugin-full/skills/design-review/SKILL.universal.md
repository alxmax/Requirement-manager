---
name: design-review
description: >
  Use on-demand to look at the SHAPE of a codebase: long functions, long
  parameter lists, deep nesting, global state, duplicated methods, type-switch
  chains, oversized files and lines. Reads Python, JavaScript, TypeScript, C,
  C++, Java, C#, Go, Rust, Kotlin, Swift, Scala, Dart and PHP. Advisory only:
  it changes nothing and blocks nothing. Needs Python 3.9+, nothing to install.
  Trigger words: "review the design", "what should I refactor", "is this code
  well structured", "long functions", "code smells".
---

<!-- Universal variant: works with any AI assistant that can run a shell command. -->

# Design review (advisory)

A script lists the places worth a look, and you, the assistant, judge which of them matter. A candidate is an
invitation to read the code, never a defect. Change code only when the person asks for it.

## Procedure

1. **Run the script** on the project's folder. It only reads.
   ```bash
   python <this skill's folder>/scripts/design_review.py <folder>
   ```
   Add `--json` to get the same list as data.
2. **Read each place it names** before saying anything about it. Python is parsed; the other
   languages are matched by braces, so a finding there can be wrong.
3. **Report the few that matter**, at most five, each with its `file:line`, what makes the code hard
   to change, and the smallest fix. Say how many you left out and why.

## What it looks for

| Group | Candidates |
|---|---|
| Encapsulation | module state written from functions, long parameter lists, parameters that travel together |
| Abstraction | long functions, deep nesting, many functions sharing a name prefix |
| Inheritance | unrelated classes with the same method names or bodies |
| Polymorphism | chains of type tests, chains of comparisons on one value |
| Standards | files over 750 lines (over 1000: split), lines over 120 columns |

It leaves out test code, what `.gitignore` or `.reqmapignore` names, and `node_modules`.

## Changing a limit

Put the name in `requirements/_config.json` in that folder, for example
`{"DESIGN_FUNC_MAX_LINES": 120}`. Every name and its default is in `scripts/thresholds.py`.
