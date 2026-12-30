---
id: ARCH-DESIGN-061
status: confirmed
level: architecture
layer: feature
owner: Alex
priority: could-have
milestone: v3.4
satisfies: [SYS-READ-103]
---

# Advisory design review

## Description
> Code written in a long AI session drifts toward procedural sprawl: state in module
> globals, eight-parameter functions, `isinstance` chains that dispatch by hand, files that
> never stop growing, lines too wide to read in a diff. The `design-review` skill reads the repo's
> code (Python through `ast`, the brace languages through masked-text heuristics) and
> names the shapes the four OOP pillars would fix, plus two writing rules — a file of at
> most 750 lines, split past 1000, a line of at most 120 columns — so the reader who came to understand a
> file also sees where its design pulls against it. It advises; it never gates.

Every bullet below is binding.
- `design` reports encapsulation and abstraction candidates: module state written from functions, long parameter lists, data clumps, long or deeply nested functions, prefix families. [[REQ-DESIGN-950]]
- `design` reports inheritance and polymorphism candidates: unrelated classes sharing method names or bodies, `isinstance` chains, equality switches on one value. [[REQ-DESIGN-951]]
- `design` prints the candidates grouped by pillar with one advice line each, emits JSON on request, exits 0 whatever it finds, never enters the gate. [[REQ-DESIGN-952]]
- `design` reads the program files of one folder, without tests, ignored paths, dependencies or a copied engine, and needs no engine to run. [[REQ-DESIGN-1225]]
- `design` reports two writing standards per file: more than 750 lines (more than 1000 says split it), and lines wider than 120 columns. [[REQ-DESIGN-953]]
- JS/TS, C/C++, Java, C#, Go, Rust, Kotlin, Swift, Scala, Dart and PHP are read through brace-matching heuristics that feed the same shape checks. [[REQ-DESIGN-955]]
- The engine writes no design data, and a design block an older map carries never makes that map stale. [[REQ-DESIGN-991]]

## Cases
CASE-1
  Given  a repo with one Python module writing a global from a function, and a test file doing the same
  When   `design` runs
  Then   the module's candidate is printed under Encapsulation, the test file is not mentioned, and the exit code is 0

CASE-2
  Given  a `requirements/_config.json` setting `DESIGN_PARAMS_MAX` to 2
  When   `design` runs over a three-parameter function
  Then   it reports a long parameter list

CASE-3
  Given  the gate rule registry and a repo with one module writing a global
  When   the skill's `design_review.py` runs and the registry is inspected
  Then   it exits 0 naming `global-state`, and no gate rule invokes the review

CASE-4
  Given  a JavaScript file with an eight-parameter function and a four-case switch
  When   `design` runs
  Then   it reports a long parameter list and a type switch, the same kinds a Python file would

## Context
**Notes**
- Python is the only language read through a real parser (`ast`); the brace languages go through heuristics, so a candidate there is a stronger invitation to look than a fact.
- A candidate is a shape worth a look, never a defect.
- The review is a skill of its own since ADR-0126: a script with no import from the engine, so a
  repository that never runs it carries none of it. `design` below names that script.
- Retired with ADR-0047 and not restored by ADR-0051: the `metrics` pillar (RFC), the docstring and definitions-per-file standards, and the `reqmap_design` MCP tool. Their requirements stay `deprecated`.

--------------------


---
id: REQ-DESIGN-950
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v4.2
satisfies: [ARCH-DESIGN-061]
---

# Encapsulation and abstraction candidates

## Description
> Encapsulation asks who owns a piece of state; abstraction asks whether a name says
> what a block does. `_design_file` answers both from the syntax tree alone, with
> thresholds a repo can tune, so the signals stay cheap and deterministic.

Every bullet below is binding.
- A function containing a `global` statement is a `global-state` candidate naming the globals it writes.
- A function with more than `DESIGN_PARAMS_MAX` parameters (`self`/`cls` excluded) is a `long-parameter-list` candidate.
- A set of at least `DESIGN_CLUMP_MIN` parameter names shared by at least `DESIGN_CLUMP_FUNCS` functions is one `data-clump` candidate, reported once at the first carrier.
- A function spanning more than `DESIGN_FUNC_MAX_LINES` lines is a `long-function` candidate; one nesting `if`/`for`/`while`/`with`/`try` deeper than `DESIGN_NESTING_MAX` is a `deep-nesting` candidate.
- At least `DESIGN_PREFIX_GROUP` top-level functions whose names share the token before the first underscore form one `prefix-family` candidate named by that token.
- Every candidate carries `pillar`, `kind`, `file`, `line`, `name`, `detail` and an `advice` sentence from `_DESIGN_ADVICE`.

## Cases
CASE-1 — global state and a long parameter list
  Given  a module with a function writing a global, an eight-parameter function and a
         method taking `self` plus seven parameters
  When   `_design_file` reads it
  Then   it reports `global-state` naming `COUNT` and one `long-parameter-list`, for the
         function; the method is silent

CASE-2 — a data clump needs three carriers
  Given  two functions sharing `host, port, user`, then a third
  When   `_design_file` reads each version
  Then   nothing is reported for two, one `data-clump` under encapsulation for three,
         at `f`, the first carrier

CASE-3 — long and deeply nested functions
  Given  a 90-line function, a five-level nested function and a flat one
  When   `_design_file` reads them
  Then   `long-function` and `deep-nesting` are reported and the flat one is silent

CASE-4 — a prefix family
  Given  six top-level functions named `_scan_0` to `_scan_5`
  When   `_design_file` reads them
  Then   one `prefix-family` candidate named `scan` is reported under abstraction

CASE-5 — every candidate is a full record
  Given  the module of CASE-1
  When   `_design_file` reads it
  Then   each candidate carries exactly `pillar`, `kind`, `file`, `line`, `name`,
         `detail` and `advice`, the advice being `_DESIGN_ADVICE` for its kind

--------------------


---
id: REQ-DESIGN-951
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v4.2
satisfies: [ARCH-DESIGN-061]
---

# Inheritance and polymorphism candidates

## Description
> Two classes with the same three method names describe one interface nobody wrote
> down; a chain of `isinstance` tests is dispatch done by hand. Both are visible in the
> tree without running anything, and both are exactly the shapes a reader new to the
> file has to reconstruct in their head.

Every bullet below is binding.
- Two classes in one file with no common base, neither deriving from the other, sharing at least `DESIGN_SHARED_METHODS` non-dunder method names are one `shared-methods` candidate.
- A method whose body is identical (by `ast.dump`) in two such classes is a `duplicate-method` candidate reported at the second class.
- Classes related through a base, in either direction, are never reported.
- An `if`/`elif` chain holding at least `DESIGN_ISINSTANCE_CHAIN` `isinstance` tests on one name is an `isinstance-chain` candidate.
- An `if`/`elif` chain holding at least `DESIGN_BRANCH_CHAIN` equality tests of one name against constants is a `type-switch` candidate.
- A chain below either threshold is silent, and an `elif` is never reported as its own chain.

## Cases
CASE-1 — shared and duplicated methods
  Given  classes `A` and `B` with no base sharing `__init__`, `load`, `save`, `close`,
         three bodies identical
  When   `_design_file` reads them
  Then   one `shared-methods` naming three methods and two `duplicate-method` candidates
         (`B.close`, `B.save`) at `B`'s line are reported; `__init__` is counted by neither

CASE-2 — related classes are silent
  Given  `A(Base)` and `B(Base)` sharing three methods, then `A` and `B(A)` sharing them
  When   `_design_file` reads each version
  Then   no `shared-methods` candidate is reported

CASE-3 — isinstance chain and type switch
  Given  a three-branch `isinstance` chain on `x` and a four-branch equality chain on `kind`
  When   `_design_file` reads them
  Then   exactly one `isinstance-chain` (`x`) and one `type-switch` (`kind`) are reported, both under polymorphism,
         and a four-branch `isinstance` chain is still one candidate, its `elif` never a chain of its own

CASE-4 — short chains are silent
  Given  a two-branch `isinstance` chain and a three-branch equality chain
  When   `_design_file` reads them
  Then   nothing is reported

--------------------


---
id: REQ-DESIGN-952
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v4.2
satisfies: [ARCH-DESIGN-061]
---

# The `design` report

## Description
> The report is read by a person deciding what to refactor next, and by a tool that
> wants the same list as data. What it finds never
> changes an exit code.

Every bullet below is binding.
- `design` prints one block per group in the order `DESIGN_PILLARS` declares — encapsulation, abstraction, inheritance, polymorphism, standards — each line as `file:line  kind  detail`, followed by the distinct advice sentences of that block.
- `design --json` emits `{"files": N, "unparsed": [...], "findings": [...]}` with every candidate record and nothing on stdout besides the JSON.
- With no candidate, `design` prints one line saying so and the file count.
- A Python file that does not parse yields no candidate, standards included, and no error.
- Such a file is not clean either. It is left out of `files`, `design` names it on one line, and `--json` lists it under `unparsed`.
- `design` exits 0 on any folder it can open, and 2 with one line on a folder that does not exist. No gate rule reads it.
- The twelve limits (`NAMES` in `thresholds.py`) have defaults, and `requirements/_config.json` in the folder overrides them.
  A value that is not a whole number above 0 is named on stderr and skipped; a missing or broken file changes nothing.

## Cases
CASE-1 — grouped report, tests skipped, exit 0
  Given  a module and a test file both writing a global
  When   `design` runs
  Then   it returns 0, prints `Encapsulation (1)` with the module's line and the `global-state` advice,
         omits the test file and ends with the advisory note; with `--json` the findings are that one record

CASE-2 — JSON and the clean case
  Given  a repo with one clean module
  When   `design` runs with and without `--json`
  Then   the JSON reads `files 1, findings []` and the text run says no candidates were found
         in 1 source file

CASE-3 — a syntax error is neither a finding nor clean
  Given  a repo with one clean module and one Python file that does not parse
  When   `design` runs with and without `--json`
  Then   the JSON reads `files 1, unparsed [bad.py], findings []`, the text names
         `bad.py` as not parsed, and without that file nothing is listed as unparsed

CASE-4 — thresholds come from the config
  Given  `DESIGN_PARAMS_MAX` set to 2 through `thresholds.apply`
  When   `_design_file` reads a three-parameter function
  Then   it reports `long-parameter-list`, and `NAMES` holds the twelve limits

CASE-5 — a limit is read from the config file
  Given  a three-parameter function and a `requirements/_config.json` setting `DESIGN_PARAMS_MAX`
         to 2, then to the text "2", then holding broken JSON
  When   `design` runs with `--json` each time
  Then   it exits 0 with one finding, then none and the key named on stderr, then none

CASE-6 — a missing folder is refused
  Given  a path that does not exist
  When   `design` runs on it
  Then   it exits 2 and says there is no such folder

--------------------


---
id: REQ-DESIGN-1225
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-DESIGN-061]
---

# The files the design review reads

## Description
> A finding in a dependency, a generated file or a test is one the reader cannot act on: a long
> test is not a design smell. The script carries its own walk, so a repository can run it with
> no engine beside it.

Every bullet below is binding.
- `design` reads the program-logic files of one folder (`EXTS`), the current one by default. In a
  git work tree it reads what git lists, so an ignored file is left out; elsewhere it walks the folder.
- It leaves out test code (`is_test`), the paths `.reqmapignore` names, `node_modules`, and a copied
  requirement engine.
- `design` imports nothing from the engine and runs from any folder it is copied to.

## Cases
CASE-1 — ignored and non-logic files are not read
  Given  a clean module, a module writing a global listed in `.reqmapignore`, and a
         stylesheet and a Markdown file each with a 200-column line
  When   `design` runs with `--json`
  Then   it reads `files 1, findings []`

CASE-2 — a copied engine and dependencies are not read
  Given  a module, a `tools/reqmap.py` with its `reqmap_engine/`, and a file under `node_modules`
  When   `design` runs with `--json`
  Then   it reads `files 1`

CASE-3 — the skill runs without the engine
  Given  the skill's scripts copied to a folder with no engine near it
  When   `design` runs on a module writing a global
  Then   it exits 0 and names `global-state`

--------------------


---
id: REQ-DESIGN-953
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v4.2
satisfies: [ARCH-DESIGN-061]
---

# Code-writing standards

## Description
> Two rules a reviewer checks by eye on every file, made mechanical and tunable: a
> file stays at most 750 lines, a line at most 120 columns. One finding per file per
> rule, so a 2,000-line file is one line in the report, not two thousand. Past 1000 lines
> the warning becomes a call to split, still as advice.

Every bullet below is binding.
- A file with more than `DESIGN_FILE_MAX_LINES` lines (default 750) and at most `DESIGN_FILE_SPLIT_LINES` (default 1000) is one `file-too-long` candidate at line 1.
- A file with more than `DESIGN_FILE_SPLIT_LINES` lines is one `file-must-split` candidate at line 1 instead, naming that limit.
- A file with lines wider than `DESIGN_LINE_MAX` columns (default 120) is one `line-too-long` candidate reporting the count and the first such line.
- Both rules apply to every program-logic file the review reads, whatever its language.
- Standards candidates carry the pillar `standards` and print as the last block of the report.

## Cases
CASE-1 — each standard fires once per file
  Given  a 751-line Python file whose last line is 126 columns wide
  When   `_design_file` reads it
  Then   one `file-too-long` and one `line-too-long` at line 751 naming 120 columns are reported, both under standards

CASE-2 — the defaults are 750 and 1000 lines and 120 columns
  Given  the shipped configuration and a 750-line file of 120-column lines, each ending in a newline
  When   `_design_file` reads it
  Then   the thresholds read 750, 1000 and 120, and nothing is reported

CASE-3 — the writing rules are configurable
  Given  a file with one 136-column line, then `DESIGN_LINE_MAX` set to 160 through `apply_config`
  When   `_design_file` reads it before and after
  Then   `line-too-long` is reported before and nothing after

CASE-4 — standards print last
  Given  a module with a global write on a line wider than 120 columns
  When   `cmd_design` prints its report
  Then   the Encapsulation block precedes the Standards block

CASE-5 — past the split limit the file is told to split
  Given  a 1001-line Python file and a 1000-line one
  When   `_design_file` reads each
  Then   the first is one `file-must-split` naming 1000, with no `file-too-long`, and the
         second is one `file-too-long` naming 750

--------------------


---
id: REQ-DESIGN-954
status: deprecated
level: code
layer: feature
owner: Alex
milestone: v4.2
satisfies: [ARCH-DESIGN-061]
distinct_from: [REQ-HEALTH-968]
---

# Design health in the map

## Description
> A list of candidates is something you read once; a number is something you watch.
> The same walk `design` runs is folded into one record — how many source files carry
> no candidate at all — and that record rides in the committed map next to the
> requirement graph, in the map's header, and in `health`, so design drift shows up
> where requirement drift already does.

Every bullet below is binding.
- `_design_summary(code_root)` returns `{files, clean_files, score, candidates}` over the non-test program-logic files, `score` being the percentage of files with no candidate, `candidates` the count per pillar (encapsulation, abstraction, inheritance, polymorphism, standards); it returns `None` when there is no such file.
- `_assemble_map_data` attaches that record as `design` in `_map.json`, and omits the key when the record is `None`, so a repo without program logic gains no empty key.
- `_map.md`'s header carries a `design pass-rate: S% (C/F source files without a design candidate)` line when the record exists.
- `health` prints a design line and `health --json` carries `design_score` and `design_files` when the record exists; both are absent otherwise.
- `gate --audit` prints a design pass-rate line and row, and its JSON carries the record as `design`, when the record exists.
- The record is deterministic, but it is advisory: a changed design score never makes `map --check` report the map stale (REQ-DESIGN-991).

## Cases
CASE-1 — the score counts clean files
  Given  a clean module, a module writing a global, and a test file writing a global
  When   `_design_summary` runs
  Then   it reports 2 files, 1 clean, score 50, one encapsulation candidate and no standards candidate

CASE-2 — the map header and health carry the score
  Given  a corpus and one clean module
  When   the map data is assembled and `health --json` runs
  Then   `_map.json` carries `design.score` 100, the `_map.md` header (as `design pass-rate:`) names it, and the JSON carries `design_score` 100

CASE-3 — no program logic, no key
  Given  a repo whose only code is a stylesheet
  When   the map data is assembled and `health --json` runs
  Then   neither `design` nor `design_score` is present

CASE-4 — health text and the audit carry the record
  Given  a corpus, one clean module and one writing a global
  When   `health` and `gate --audit` run, as text and as JSON
  Then   `health` prints the 50% design line, the audit prints a `Design pass-rate` row
         reading 50% (1/2), and the audit JSON carries the record as `design`

## Context
**Notes**
- `distinct_from: REQ-HEALTH-968` - `REQ-HEALTH-968` carries the requirement health record in the map; this carries the code design record.

--------------------


---
id: REQ-DESIGN-955
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v4.2
satisfies: [ARCH-DESIGN-061]
---

# Brace-language heuristics

## Description
> The engine ships no parser for JavaScript, C++ or Java and never will (stdlib only),
> but a reviewer's eye does not need one: a function head, a matched pair of braces, a
> `switch` with many cases, two classes listing the same methods. `_design_brace` reads
> those shapes from the source with comments and strings masked out, and feeds the same
> shape checks the Python analyzer feeds, so every language reports the same kinds at the
> same thresholds.

Every bullet below is binding.
- `_design_mask` replaces comments (`//`, `/* */`) plus string, char and template literals with spaces of the same length. Every newline is kept, so brace matching never sees text.
- A function is a head matching `_BRACE_FUNC_RE` (`name(params) {`, with optional modifiers, return type or arrow form) whose name is not a control keyword; its length, nesting depth (brace depth inside the body) and parameter names feed `_design_shape_findings` exactly as Python's do.
- A class, struct or interface body is matched by braces. Its methods are the functions inside it, its bases the identifiers after `extends`/`implements`/`:`. Shared and duplicated methods come from the shared checks.
- An `if`/`else if` chain collects `instanceof`, `typeof`, `dynamic_cast` and `x is T` tests as type tests, and `x == literal` tests as equality tests; a `switch (x)` counts one equality test per `case`; both feed `_design_chain_findings`.
- A program-logic file in a language with neither analyzer (Ruby, Elixir) gets the standards checks only.

## Cases
CASE-1 — JavaScript shapes
  Given  a JS file with an eight-parameter function, two unrelated classes sharing three methods, a four-case switch and a three-branch instanceof chain
  When   `_design_file` reads it
  Then   it reports long-parameter-list, shared-methods, duplicate-method, a type-switch on `kind` and an isinstance-chain on `v`

CASE-2 — C++ shapes
  Given  a C++ file with a 90-line function and a three-branch dynamic_cast chain
  When   `_design_file` reads it
  Then   it reports long-function for `compute` and an isinstance-chain

CASE-3 — masking
  Given  a JS function whose string literal and comment contain braces
  When   `_design_mask` runs and the file is analysed
  Then   the literal is gone from the masked text, the newline count is unchanged, and no length or nesting candidate is reported;
         a `//` comment, a `/* */` comment, a char literal and a two-line template literal holding braces
         are blanked too, and the masked text keeps the source's length

CASE-4 — standards only elsewhere
  Given  a Ruby file with one 120-column line
  When   `_design_file` reads it
  Then   only line-too-long is reported, and a clean Ruby file reports nothing

CASE-5 — nesting, bases and control keywords
  Given  a JS function nesting five blocks, an `if (...) {` block, and `class B extends A`
         sharing three methods with `A`
  When   `_design_file` reads it
  Then   deep-nesting is reported for the function, no function is named `if`, and no
         shared-methods candidate is reported

CASE-6 — every type and equality test form
  Given  three-branch chains of `typeof`, of `x is T` and of `instanceof`, and a
         four-branch `if` chain of `n == 1` to `n == 4`
  When   `_design_file` reads them
  Then   each type chain is an isinstance-chain and the equality chain a type-switch on `n`

---
id: REQ-DESIGN-976
status: deprecated
level: code
layer: feature
owner: Alex
milestone: v5.6
satisfies: [ARCH-DESIGN-061]
distinct_from: [REQ-VIEWER-977]
---

# Design candidates in the map

## Description
> The score told a reader that design was at 23/100 and stopped there. To learn *which*
> shapes cost the other 77 they had to leave the map and run `ask --design` in a
> terminal, which is the moment most readers stop looking. The candidates now travel in
> the committed map beside the score they explain, so the viewer can list them in a tab
> of their own.

Every bullet below is binding.
- `_design_summary` takes `with_findings`, off by default; when it is on the returned record also carries `findings`, one entry per candidate with its `pillar`, `kind`, `file`, `line`, `name` and `detail`.
- The advice text is emitted once per `kind` in a sibling `advice` object, never repeated on each entry, because the advice belongs to the rule rather than to the occurrence.
- `_assemble_map_data` is the only caller that asks for the candidates, so `_map.json` carries them and `health --json` keeps the small score-only record a CI badge reads.
- The candidates are ordered by the walk that produced them, so a repo that did not change produces a byte-identical `design` block.

## Cases
CASE-1 — off by default
  Given  a repo with one Python file carrying a design candidate
  When   `_design_summary` runs without `with_findings`
  Then   the record carries `files`, `clean_files`, `score` and `candidates`, and neither `findings` nor `advice`

CASE-2 — the map carries them
  Given  the same repo
  When   `map` runs
  Then   `_map.json`'s `design` object carries a `findings` list whose length equals the summed `candidates` counts, and an `advice` entry for every `kind` present

CASE-3 — the badge payload is unchanged
  Given  the same repo
  When   `health --json` runs
  Then   its output carries no `findings` key

CASE-4 — deterministic
  Given  a repo whose code did not change
  When   `map` runs twice
  Then   both runs write the same `design` block

## Context
**Notes**
- `distinct_from: REQ-VIEWER-977` - `REQ-VIEWER-977` is the viewer tab that renders the design candidates; this emits them into `_map.json`.

---
id: REQ-DESIGN-978
status: deprecated
level: code
layer: feature
owner: Alex
milestone: v5.6
satisfies: [ARCH-DESIGN-061]
---

# Class metrics, the C&K half that applies

## Description
> Every other check in this review measures a function or a file, so the one shape it
> could never name is the class that quietly became several: `Scene` carries 62 methods
> over 14 fields and each individual method looks reasonable. Chidamber & Kemerer measure
> the class itself, and three of their six say something about code shaped like this one.
> The pillar reports those three and deliberately omits the rest.

Every bullet below is binding.
- `_design_metrics` reports `high-response` when a class's own methods plus the distinct method names they call exceed `DESIGN_RFC_MAX` (C&K RFC).
- A class's instance fields are the names assigned through `self.<name>`, those `__slots__` declares, and those a class-body annotation declares — the form `@dataclass`, attrs and Pydantic use, whose assignment happens in a synthesised `__init__` the tree never contains.
- A class with no field at all is skipped for cohesion. A `dict` subclass keys its state elsewhere, so it has no field two methods could share.
- The output names what the pillar did not measure whenever it renders, and when the review renders empty. An absent finding therefore never reads as a measured pass on DIT, NOC or CBO.
- The pillar reads Python only, through `ast`, since counting methods and field access needs a parser rather than the brace-language heuristics.
- DIT, NOC and CBO are not reported. Their absence is a decision, not a gap: the first two measure an inheritance tree a composing codebase does not have. The third needs type inference this engine does not do.
- `DESIGN_RFC_MAX` is a `CONFIG_KEYS` entry, so a repo can retune it like every other number in the review; the pillar stays advisory and never enters the gate — including through the committed artifacts the review is written into, which is where it leaked. [[REQ-DESIGN-991]]
- The pillar names its own known weakness where it prints: RFC counts every distinct method name a class calls, including library calls, so it over-reports routers, GUI callback classes and builder DSLs.

## Cases

CASE-1 — a class that reaches too far is named
  Given  a Python class whose own methods plus the distinct method names they call exceed `DESIGN_RFC_MAX`
  When   `design` runs
  Then   a `high-response` candidate is reported under Metrics, naming both counts

CASE-2 — the threshold is per repo
  Given  a `requirements/_config.json` setting `DESIGN_RFC_MAX` to 2
  When   `design` runs over a small class
  Then   that class is reported as `high-response`




CASE-3 — a small class is silent
  Given  a class with two methods calling almost nothing
  When   `design` runs
  Then   it reports no metrics candidate for that class

CASE-4 — the pillar says what it did not measure
  Given  any repo
  When   `design` renders the metrics pillar, or reports no candidate at all
  Then   the output names the metrics it does not compute, and its own over-reporting shapes

## Context
**Notes**
- LCOM1 has a known blind spot this engine does not correct: a constructor that assigns every field pairs with every other method, so a class with two otherwise disjoint halves scores zero as soon as its `__init__` touches both. The metric still finds the shape it was added for — `Scene`, whose 62 methods spread over 14 fields score 1409 — but a low LCOM is weaker evidence than a high one.
- WMC is unweighted here. C&K define it as the sum of a per-method complexity weight; counting each method as 1 is the conventional simplification, and it is the reading `god-class` reports.
- These numbers are advisory like every other candidate. `Scene` is reported and nothing gates on it; splitting it would change the public builder API, which is a semver decision rather than a lint fix.
- The thresholds 20/50/20 are the conventional textbook numbers and are UNTUNED: C&K (1994) proposed the metrics and no thresholds, so there is no primary source to cite. They have not been calibrated against any corpus and are `CONFIG_KEYS` entries a consumer is expected to retune.
- Fire rate on this repo, published rather than asserted: 1 of 9 non-test classes carries a candidate (11.1%); the same run is 3 of 121 design findings (2.5%) and 1 of 31 files (3.2%). ADR-0016's 5-40% band has no defined denominator for a code-level check — every prior application measured the requirement corpus `lint` visits — so the band is cited here as context, not as a passed bar. The confirmation sample is 1 of 1 and was made by this pillar's own author, which ADR-0022 does not accept as independent; that obligation is open and tracked in TODO.md.
- Reviewed on 2026-09-05, with changes requested. Discharged in the same change: declarative fields now counted, the kinds renamed from verdicts to measurements, the thresholds marked untuned, and the unmeasured metrics named in the output. Left open on the record: an independent confirmation sample, and a request to delete WMC and LCOM1 as redundant with RFC.

---
id: REQ-DESIGN-979
status: deprecated
level: code
layer: feature
owner: Alex
milestone: v5.6
satisfies: [ARCH-DESIGN-061]
---

# What the review could not measure

## Description
> A zero in a report means one of two very different things: measured and clean, or
> never measured. The metrics pillar reads Python classes only, reports three of C&K's
> six, and cannot see the state of a class that keeps it somewhere `ast` cannot follow.
> Every one of those produces the same silence, and silence in a report is read as
> good news. The review therefore counts what it could not measure and says so.

Every bullet below is binding.
- `_design_cohesion_skipped` counts the classes in a parsed tree that declare two or more methods and no field the engine can see, which are exactly the classes whose cohesion was not measured.
- `design` prints that count under the metrics pillar and again when it reports no candidate at all, in both cases naming it as unmeasured rather than clean.
- `design --json` carries `metrics_scope` and `cohesion_skipped` beside `findings`, so a machine reading the output receives the same caveats as a human reading the text.
- A file that does not parse contributes zero to the count rather than raising, because a design review is advisory and never fails on a file the rest of the engine tolerates.

## Cases
CASE-1 — the count finds the unmeasurable
  Given  a module with a `dict` subclass carrying three methods and no `self.<name>` assignment
  When   `_design_cohesion_skipped` runs over it
  Then   it returns 1

CASE-2 — a measurable class is not counted
  Given  a module whose only class assigns a field in `__init__` and has two methods
  When   `_design_cohesion_skipped` runs over it
  Then   it returns 0

CASE-3 — the machine surface carries the caveats
  Given  any repo with at least one Python file
  When   `design --json` runs
  Then   its object carries `metrics_scope` naming DIT, NOC and CBO, and a `cohesion_skipped` count

CASE-4 — an unparseable file is tolerated
  Given  a file that is not valid Python
  When   the count runs over its source
  Then   it returns 0 and nothing is raised

## Context
**Notes**
- The count is deliberately not a finding. It is a property of the run, like the file count, and promoting it to a candidate would report a class for the crime of being unreadable to this engine.

---
id: REQ-DESIGN-980
status: deprecated
level: code
layer: feature
owner: Alex
milestone: v5.6
satisfies: [ARCH-DESIGN-061]
---

# The metrics that did not survive calibration

## Description
> The pillar shipped with three C&K metrics on the strength of one repo and no review.
> A review refused that, so all three were measured over seven Python corpora and
> every flag was judged by a reviewer who had not written them. Two metrics failed:
> across 65 unique classes neither WMC nor LCOM1 ever fired without RFC, and the
> independent reviewer confirmed none of their flags. They are gone. This requirement
> records the measurement, because a number nobody can find is a number nobody can
> challenge.

Every bullet below is binding.
- `_design_lcom` counts only the methods that touch at least one instance field. A method touching none has no state to share, and counting it as disjoint from every sibling adds one pair per sibling while measuring nothing.
- Cohesion is not computed for a class with fewer than two fields, because a single field admits no grouping for methods to be split across.
- `wide-class` and `low-field-sharing` are not reported, and their thresholds are gone from `CONFIG_KEYS`. RFC's own detail line still names the class's method count, so nothing a reader saw is lost.
- `_design_lcom` and `_design_py_fields` remain, tested, because the cohesion-coverage count reads the fields and a future cohesion variant starts from this reading rather than from nothing.

## Cases
CASE-1 — a field-less helper does not create incohesion
  Given  a class with one field, one method using it and six helpers touching no field
  When   `_design_lcom` runs over it
  Then   it returns 0, where counting the helpers as disjoint returned 26

CASE-2 — one field is not a grouping
  Given  a class with a single field and several methods
  When   `design` runs
  Then   no cohesion candidate is reported for it

CASE-3 — the dropped kinds are gone
  Given  any repo
  When   `design --json` runs
  Then   no finding carries kind `wide-class` or `low-field-sharing`

## Context
**Notes**
- The measurement, reproducible from `plugin-full/scripts/reqmap.py` over any set of Python trees: 65 unique classes across 7 corpora after collapsing 8 byte-identical copies and excluding `archive/`, `old/` and `backup/` directories, which hold successive saved versions of the same file rather than independent classes. 14 classes flagged, a fire rate of 21.5%.
- The independent review: 10 of 14 flags confirmed, 4 refused — 71%, below the 8-in-10 an independent confirmation is expected to clear. Per metric before the repair: `wide-class` 0 confirmed of 2, `high-response` 10 of 14, `low-field-sharing` 2 of 5. After excluding field-less methods `low-field-sharing` stopped firing on both classes it was right about and kept firing on the two it was wrong about.
- RFC's own precision is 10 of 14 and it is kept anyway, with its weakness printed rather than hidden: all four refusals are classes whose call count is library calls — a request router delegating to free functions, a GUI callback class, and a builder DSL over one shared accumulator. A reader who meets one of those three shapes can dismiss the flag in seconds, which is the most an advisory signal at 71% can honestly ask for.
- Six of the ten confirmed flags are copies of three distinct classes across corpora, so the distinct-finding count is nearer three. The reviewer also noted that all ten sit in throwaway analysis scripts. Both facts are recorded here rather than netted out of the headline.


---
id: REQ-DESIGN-991
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v6.3
satisfies: [ARCH-DESIGN-061]
---

# Advisory data cannot inherit a verdict

## Description
> `_map.json` is freshness-gated, and until ADR-0126 it also carried the design review's rows.
> One blank line in a file no requirement claims moved a `line:` there, which made the committed
> map stale and failed `gate` with zero requirement errors (issue #243). The engine writes no such
> rows now, but a map committed by an older engine still has them until its next `sync`.

Every bullet below is binding.
- The engine writes no design data into `_map.json` or `_map.md`.
- A design block an older `_map.json` carries, and the design line of an older `_map.md`, are left
  out of every freshness comparison, so updating the engine alone never makes a committed map stale.
- Determinism is not the test for what may be gated. A freshness-checked payload stays
  stable under edits that change nothing it describes, and per-line findings do not.

## Cases
CASE-1 — an older map's design rows are not staleness
  Given  a map committed by an older engine, with a design finding whose `line` has changed
  When   the freshness check runs
  Then   no artifact is reported stale

CASE-2 — an older map's design score is not staleness
  Given  a map committed by an older engine, with a different design score
  When   the freshness check runs
  Then   no artifact is reported stale

CASE-3 — a changed requirement still is
  Given  a committed map and a requirement whose title has changed
  When   the freshness check runs
  Then   `_map.json` is reported stale

CASE-4 — a changed health number still is
  Given  a committed map and a different health score
  When   the freshness check runs
  Then   `_map.json` is reported stale, because health is derived from the corpus and not
         from line numbers in files no requirement claims

CASE-5 — the engine writes no design block
  Given  a repository with one program file
  When   the map is built and written
  Then   `_map.json` has no `design` key
