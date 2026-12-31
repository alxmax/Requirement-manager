# Three tools, 29 planted mistakes

What this tool, [Checkwright](https://github.com/checkwright/checkwright) 0.115.0 and
[spec-kit-trace](https://github.com/Quratulain-bilal/spec-kit-trace) 1.0.0 report on the same small
project: 8 requirements, 5 source files, 8 tests, and the documents Spec Kit writes. Run on
2026-12-31.

| | Code changed, requirement not | Requirement changed, code not | Requirement, code and test no longer linked | Test no longer proves anything | Documents contradict the project | Harmless edits (a report is a false alarm) |
|---|---:|---:|---:|---:|---:|---:|
| this checkout, `--strict` | 6/6 | 5/5 | 7/7 | 5/5 | 0/6 | 2/8 |
| this checkout, after `sync` | 6/6 | 0/5 | 7/7 | 5/5 | 0/6 | 2/8 |
| v12.0.0, `--strict` | 6/6 | 5/5 | 5/7 | 2/5 | 0/6 | 2/8 |
| v12.0.0, after `sync` | 6/6 | 0/5 | 5/7 | 2/5 | 0/6 | 2/8 |
| v11.2.2, after `sync` | 0/6 | 0/5 | 5/7 | 1/5 | 0/6 | 0/8 |
| Checkwright, Spec Kit recipe | 0/6 | 0/5 | 0/7 | 0/5 | 6/6 | 0/8 |
| Checkwright, full with id rule | 0/6 | 0/5 | 7/7 | 0/5 | 6/6 | 0/8 |
| spec-kit-trace | 0/6 | 0/5 | 6/7 | 0/5 | 0/6 | 0/8 |
| the tests alone | 2/6 | 0/5 | 0/7 | 0/5 | 0/6 | 0/8 |

"After `sync`" is `gate --strict` once `sync` has run and everything is committed, which is what
people do after an edit. Each cell is mistakes reported out of mistakes planted.

## What the figures say

- Only this tool notices that code and requirement moved apart. It says "read it again", not "this
  is wrong", so it also reports a renamed variable and a rewrapped line: the 2 false alarms.
- `sync` sends a changed requirement back to draft and says so. The gate holds no draft to its
  code, hence 0 of 5 in that column.
- Checkwright finds what is wrong in the documents: dead links, a task ticked for a file that is
  not there, a section or a script that does not exist. This tool reads none of that. The two do
  not overlap much, and both can run in one repository.
- Checkwright's rule that ties ids in code to ids in a spec is off by default. With its Spec Kit
  recipe alone it finds the document mistakes only.

## Read this before quoting them

- **Do not add up a row.** The mistakes were chosen by the people who made this tool. The document
  ones are the defects Checkwright's own page lists. Another choice gives another total.
- **The first two rows saw the answers.** The list was fixed before any tool ran, and v12.0.0 and
  the other tools were measured on it as they were. The warning `RM039` was then written for the
  mistakes v12.0.0 let through, so 7/7 and 5/5 show that it does what it was written for, not how
  it does on a project it has not seen.
- **spec-kit-trace is a set of instructions for an AI agent.** Its written rule, a literal `REQ-`
  token in the spec and in the tests, is applied here by a script. An agent may notice more.
- One small Python project. Nothing here measures C or C++, a large repository, or the time spent
  keeping tags and locks up to date.

## Run it again

```bash
python examples/tool-comparison/run.py            # about 4 minutes; needs git, Node, pytest and network
python examples/tool-comparison/run.py --table    # the table from results.json
```

[`fixture.py`](fixture.py) writes the project, [`mutations.py`](mutations.py) holds the 29 mistakes and
the 8 harmless edits, and [`results.json`](results.json) has what each tool said about each one. It
needs the tags `v12.0.0` and `v11.2.2`: `git fetch --tags`.
