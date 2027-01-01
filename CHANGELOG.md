# Changelog

## [Unreleased]

- Two requirements over the limit of seven cases are split: REQ-TESTLINK-1224 (a test named by a sentence) and REQ-DESIGN-1225 (the files the design review reads) are new. Text and tags only: nothing works differently.
- The engine is ready for PyPI as `requirement-manager`; the command stays `reqmap` (ADR-0110). The wheel now carries the viewer template, so `sync` writes `_map.html` after a pip install. `publish-pypi.yml` uploads a release tag when started by hand.
- `ROADMAP.md` is triaged: three items in `Now`, eleven in `Later`, each with the condition that brings it back. The removed ones were shipped, repeated elsewhere, or waiting on something nobody has asked for.
- Requirement texts answer open questions: thirteen cases are new, each with its test, four clauses say what the code does (the program-file extensions, C and C++ in member drift, a cache or a site page that cannot be written), three name their subject, and two statements about `review` that bind nothing moved to Context. No engine change.
- `clarify` keeps asking about a gap of one clause: 3 of 20 such questions were real here, 11 of 20 in a consumer corpus (ADR-0108).
- Publishing the map waits until GitHub lists the uploaded site and names it per attempt, so a slow list or a re-run no longer fails the deploy.
- The engine's physical line ceiling moves from 23,000 to 23,500 (ADR-0106). REQ-TESTLINK-1166 is confirmed.
- The presentation page's quickstart starts with the two commands that install the plugin in Claude Code; the local example follows. A sentence under the headline says what the tool does, and a shared link shows a title, a description and an image. The page has the project's favicon.
- The presentation page no longer crashes phones on load. Each of the sculpture's three planes stacked 11 rim layers, a shadow and a face in `preserve-3d`, so iOS Safari composited 39 layers of 720×440 at the phone's pixel ratio and ran out of GPU memory. Touch and narrow viewports now draw each plane flat (one layer each), with the rims' depth kept by an in-plane offset that follows each plane's tilt and roll (a fixed offset inverted the depth cue on a vertical drag: plates turned face-on grew thicker, plates laid flat went paper-thin); a landing test pins both.
- The presentation page's night mode follows the phone's system theme on load and remembers a manual toggle across visits (guarded storage for private browsing); the browser chrome picks up both palettes via `theme-color`. Fixes the mount crash the first cut introduced: theme initialization ran before its variable was declared, killing the sculpture's layout on every device.
- The presentation page's drag rotates the sculpture with the hand, keyboard arrows agree with the drag, a fullscreen touch gesture no longer flips between rotating and scrolling mid-swipe, and a second finger can no longer hijack the rotation. The "Replay example" modal lost its GPU backdrop blur — the pattern that crashed iOS Safari — and a landing test now bans `backdrop-filter` page-wide.

## plugin `v12.3.0` — 2027-01-01

- The offline review viewer adds **Explore Map** (experimental) beside a requirement's title. Inspect clauses and tests in Focus, follow children to source lines in Trace, or select a dependent to see its shortest path in Impact. Escape returns to the same review. The [local guide](app/maps/PLAN.md) explains the diagram limits and complete lists.

## plugin `v12.2.0` — 2026-12-31

**Review a change from the requirement itself.**

- Open **Impact and evidence** to follow a dependency, see other requirements tagged at the same line and inspect the parent separately. Retired dependents stay folded.
- A clean `sync --evidence` page can open a local JSON report from `gate --results`. A reported pass needs the same commit, case and test locations. The report stays in memory. The gate verdict is unchanged.

## plugin `v12.1.0` — 2026-12-31

**Many questions can be answered on one screen, and the gate names a requirement that loses its proof.**

- **The clear questions are in one table on the review page.** Under "Questions", a question with one recommended option and a source for it is a row: tick the recommended answer or the other one, and send all the ticked rows together. Nothing is ticked for you, a row left alone stays open, and each answer can be undone. A question whose requirement has an open P0, P1 or P2 bug is never in the table.
- Questions come in the order of what waits: the worst open bug first, then the question that decides the most requirements, then drafts. The list shows 12 and says how many there are in all.
- A draft also shows the open questions of other requirements that decide it, and a question names an id under `*Also decides:*` that does not exist.
- The page and the engine have to be from the same version: `/answer` now takes a list. `sync` and an engine update already copy both.
- **Fewer questions reach the person who answers them.** The assistant now reads all open questions side by side before it hands them over: it merges the ones a single answer closes, removes what is already decided, and puts first what holds up the most. One question can name the other requirements it settles on an `*Also decides:*` line, and an answer leaves a dated `Decided` line under Notes, so nobody asks again.
- **`gate` warns when a confirmed requirement loses its proof** (`RM039`, ADR-0131): its test is gone, or every test tagged for one of its cases is empty, asserts a constant or is skipped. Gaps you already have are not reported: the first `sync` writes them to `requirements/_prooflock.json`, which you commit. `--strict` makes the warning an error.
- `gate --risk` and the map also list tagged tests that are always skipped: `@pytest.mark.skip`, `@unittest.skip`, `pytestmark`, a skip as first statement, `DISABLED_`, `GTEST_SKIP`, `TEST_IGNORE` and `IGNORE_TEST`.
- `examples/tool-comparison` compares this tool with Checkwright and spec-kit-trace on 29 planted mistakes and 8 harmless edits, with the script to run it again and what the figures do not show.

## plugin `v12.0.0` — 2026-12-31

**Code that changed under a confirmed requirement stays reported until someone accepts it.**

- **Breaking for `--strict` and `DRIFT_SEVERITY: "error"`: `sync` no longer dismisses changed code.** When the code of a confirmed requirement changes and its text does not, `sync` keeps the old baseline and names it, and `gate` reports it until you accept it with `sync --accept-drift "why"`. The reason is kept in `_driftlog.json`. Code put back to what it was is no longer reported. The default is still a warning (ADR-0130).
- `sync --accept-drift "why" --only ID` accepts the change of the requirements you name and of no other.
- The Next block of `gate --risk` and the RM019 message give the command to accept one requirement.
- **The Action is `check@v12`.** `check@v11` stays on v11.2.2. To move, change the line in your workflow and update your copy of the engine.

## plugin `v11.2.2` — 2026-12-31

**`init` no longer breaks a file by tagging its first line.**

- A script that must open with `export const meta = {...}` keeps that statement first, and gets its tag under it. A `.yml` file that holds JSON is left as it is, because JSON has no comments, and `init` prints it with `source not tagged`.
- "Tests that cannot fail" in `gate --risk` no longer lists a test that reports a failure by returning it, such as `return False, "message"`, when the file runs its own tests. Under `unittest` and `pytest` a returned value is ignored, so there such a test is still listed.
- The advice under "Untagged files" no longer sends you to `init` for pages `init` never drafts (a README, `docs/`, HTML). It suggests a `generated-from: <ID>` tag or `.reqmapignore`. `sync` counts these as files, not as code files.
- The engine's line ceiling moves from 21,500 to 23,000 (ADR-0129).

## plugin `v11.2.1` — 2026-12-31

**The code shown on the review page no longer loses lines.**

- `sync --evidence` dropped a line of code that starts with a triple-quoted string or with `*` (`*args,` in Python, `*p = 1;` in C), and did not count it as left out. Such lines are now shown; docstrings and comments are still left out, a block comment with every one of its lines.
- A tagged file with a single line of code now gives that line.
- A function with a name of one or two letters, such as `go`, is found when the requirement names it.
- The engine's line ceiling moves from 21,400 to 21,500 (ADR-0128).

## plugin `v11.2.0` — 2026-12-31

**After an audit, the assistant can write the missing tests and show that they notice.**

- **The skill has a new step after an audit.** For each clause whose tests would not notice a mistake, the assistant writes a test from the text of the requirement, in the repository's own framework, then breaks the code on a copy to see that test fail. You ask for it or accept the offer; everything stays uncommitted for you to read.
- A new test that is right by the requirement but fails on the unchanged code is reported as a possible defect, apart from the others. The assistant changes neither the test's expected result nor the code.
- Instructions only: `gate`, `sync` and the engine are the same.

## plugin `v11.1.0` — 2026-12-30

**An audit says `ok` only when a test noticed the broken code, and commented-out tests no longer count.**

- **An audit calls a clause `ok` only after it broke the code on a copy and a test failed.** Two labels are new: `partial`, when the tests notice a missing part but not a smaller mistake such as a limit off by one, and `unverified`, for a clause it could not settle; the procedure used to ask for `ok` with a note there. A `bug` comes with the input, the expected result and the actual one.
- **A commented-out test no longer counts as a test in Kotlin, Java, C#, Swift and Scala.** The test-link check (RM012) skips comments and multi-line strings in these files. A C# test is also found after an attribute whose text holds a bracket, such as `[Trait("a", "b[0]")] [Fact]`.
- The viewer's menu shows a number beside Roadmap, Problems and Text checks: the one its screen opens on.

## plugin `v11.0.0` — 2026-12-30

**The first `init` confirms only what a test proves, C and C++ projects get fewer drafts, and the design review is a skill of its own.**

- **Breaking: the design review is a skill of its own, `design-review`** (ADR-0126). `ask --design` is gone, and so are the design rows of `_map.json`, `_map.md`, `gate --risk`, `gate --audit` and the end of `sync`. The skill's script runs without the engine and reads the same `DESIGN_*` limits from `requirements/_config.json`. `DESIGN_RULES` stays in the engine.
- **The first `init` with an assistant confirms only the rules a test proves** (ADR-0127). A clause no test proves moves to a draft of its own. Before, an assistant could confirm behaviour it had noted as untested, and with it a bug.
- **`init` drafts fewer files in a C or C++ project**: 10 requirements instead of 71 on a program of 2,401 lines. A file with no function in it gets no draft, `unit-test/` is a test directory like `unit_test/`, and `SECURITY.md` and similar files are left alone. `init` says how many C files it left.
- C and C++ tests written with Unity, cmocka, Check, Catch2, doctest or NASA UtAssert no longer get "contains no test function" (RM012).
- `sync` no longer reviews the code's design, so it is faster: 10 to 12 seconds on this repository, from 19.
- Updating the engine no longer makes a committed map stale because the engine's list of commands changed.
- **The Action is `check@v11`.** `check@v10` stays on v10.0.1. To move, change the line in your workflow and update your copy of the engine.

## plugin `v10.0.1` — 2026-12-29

**One `verifies:` tag can name several cases, and Kotest, Spek and ScalaTest specs count as tests.**

- A `verifies:` tag with a comma-separated list of cases counts all of them. Only the first was read, and the second was reported as having no test.
- A `tested-by:` file that holds a Kotest or Spek spec class, or a ScalaTest sentence such as `"x" should "y" in`, no longer gets "contains no test function" (RM012).
- The page's "Have an assistant check it" button is gone when a requirement has only a `TODO` rule. The text it copies names the requirements under a grouping, and asks for the code line, the test line and any setting that makes a rule false.
- The assistant's steps say how to prepare many drafts for a person to confirm: a second reading that tries to refute each one, a bug row for each defect found, and a `sync` between the text and the status.

## plugin `v10.0.0` — 2026-12-29

**`init` and `gate` each have one form, and the first `init` with an assistant confirms the rules that are clear.**

- **Breaking: `init` writes only requirements** (ADR-0124): `requirements/`, `.reqmapignore`, the map's lines in `.gitignore`, and a draft and a tag per untagged source file. It no longer writes a roadmap, a dated plan, a changelog, a release workflow, MCP configs or a project page. Files you already have are not touched. Ask your assistant for one of them: the skill has a template of each.
- **Breaking: `init --plan`, `--wipe`, `--dry-run` and `--apply` are gone.** Each exits 2 and writes nothing. To undo a first run, use git.
- **Breaking: `DRIFT_SEVERITY: "error"` blocks on more** (ADR-0125). It now gives `gate` the verdict of `--strict`, so test links, plan input, the config and the lock can fail a build that only drift failed before.
- **`gate` runs every rule.** It prints what is broken and counts the rest as advice on its last line; `gate --risk` lists the advice, and `--json` gives the count under `advice`. If you read the warnings of `gate --full`, use `gate --risk --all`.
- **Older scripts still run:** `init --minimal`, `init --no-site` and `gate --full` are accepted and change nothing.
- **The first `init` with an assistant** (ADR-0123) fills every draft and confirms it, unless it holds a possible bug or an open question. A rule nobody has read keeps `owner: auto`. Later runs confirm nothing, and neither does the command on its own.
- **The Action is `check@v10`.** `check@v9` stays on v9.12.1. To move, change the line in your workflow and update your copy of the engine.
- `BUS_FANIN_THRESHOLD` and `SPLIT_LOC_THRESHOLD` in `_config.json` are ignored in silence.
- A release heading shown as an example inside a fence of four or more backticks, or of tildes, is no longer read as a release.
- `gate --risk` no longer lists a Python test under `Tests that cannot fail` when its only assertion is `assert False`: such a test fails when it reaches that line.

## plugin `v9.12.1` — 2026-12-28

**`gate` and `sync` say one thing when the requirements are in another folder.**

- `gate` no longer prints `All clean` or calls the map stale when it read no requirement. It gives the command for the folder that has them.
- `sync` run there writes nothing. It used to leave a `requirements/` folder with an empty map.

## plugin `v9.12.0` — 2026-12-28

**One plugin, `requirement-manager`. An install that had only the Markdown skills now gets a Python engine and a session-start hook.**

- **You had `requirement-manager`, the skills as Markdown:** this update adds the engine and a hook. At the start of a session the hook runs a Python script that reads the repository's requirements and tells the assistant which questions wait. It writes nothing. With auto-update on, it arrives without a question. To stay without it, pin v9.11.0 or uninstall: [how](docs/integrations.md#one-plugin-since-v9120).
- **You had `requirement-manager-full`:** run `/plugin marketplace update requirement-manager` and start a new session. The plugin continues as `requirement-manager`, and its command is `/requirement-manager:requirement-manager`. If it is missing, run `claude plugin install requirement-manager@requirement-manager`.
- **You had it for one project:** it is missing after the rename. Run the same install there with `--scope project`.
- **You had both:** run `claude plugin update requirement-manager@requirement-manager` too. Until then you keep the old version without the engine.
- The Markdown-only edition gets no more versions (ADR-0122). A vendored engine and the GitHub Action are not affected.
- `plugin-full/README.md` named a wrong `apm install` path, one without the engine.

## plugin `v9.11.0` — 2026-12-28

**The gate reads your test results, and a new repository starts without three false stops.**

- `gate --results FILE|FOLDER` reads JUnit XML and says, for each case of a confirmed requirement, whether its test passed, failed, was skipped or did not run. It runs no test and leaves the verdict as it is. `--results-commit REF` names the commit the tests ran on, so old results are told from current ones (ADR-0120, ARCH-TESTRESULT-085).
- It reads tests in Python, GoogleTest, JavaScript and TypeScript. A tag that is not on a test, or that fits two, is `unclear`. A report that cannot be read exits 2.
- A stale map that git does not track no longer fails `gate` or the hook. `init` puts the map in `.gitignore`, so the old message asked for a commit nobody could make (ADR-0121).
- Writing the first clauses of an empty draft and setting `status: confirmed` in one edit now holds. `sync` sent it back to `draft`.
- The bare `gate` names a confirmed requirement whose Description has no clause. It printed `All clean`.
- The messages for a repository with no requirement name `init --minimal`, or the file to write.
- Engine `2026-12-28.9`.

## plugin `v9.10.0` — 2026-12-28

**A changed function that several requirements tag is one review row with every id.**

- `gate --since REF` compares code that several requirements tag with the commit where the branch left REF. Each changed place is one row under `REVIEW`, with all its requirements, however many times `sync` ran (ADR-0119, REQ-MEMBERDRIFT-1172). It replaces `Read by hand`, which named every shared place in a changed file, changed or not.
- Shared code that was removed, renamed or left without a tag is a row that says so, and so is code whose earlier version git cannot read.
- The rows ask for a reading. They change neither the verdict nor the exit code, also with `--strict`.
- Engine `2026-12-28.6`.

## plugin `v9.9.0` — 2026-12-28

**A change in code a requirement shares with its parent is reported again.**

- Code tagged by a requirement and by its parent has member drift again: the change belongs to the child (ADR-0118, REQ-MEMBERDRIFT-982). Here 224 of 326 confirmed code requirements have a hash, up from 131. The first `sync` after the upgrade records the new hashes and reports no drift for them.
- `gate --since REF` names the code several requirements tag in the changed files, under `Read by hand`, also when it has nothing else to list. It said nothing when only such code changed (REQ-MEMBERDRIFT-1172).
- Engine `2026-12-28.5`.

## plugin `v9.8.2` — 2026-12-28

**Three texts on the page say the right thing.**

- A draft `need` or `aggregate` is asked "Is this what you want?". It was asked whether the code does what the text says, though neither owes any code. The prompt for an assistant asks which requirements under it cover each rule.
- The classic outline calls the requirements under an architecture requirement children. It called them clauses.
- "The gate stops: 1 error." has its singular, in the three languages.

## plugin `v9.8.1` — 2026-12-28

**`init` keeps an architecture draft you renamed, and `init --plan` names the ids `init` writes.**

- The text of an architecture draft asks for a better name. After that rename, the next `init` wrote the old id again and put the new file's draft under it, so the group was split in two. It now finds the parent through the drafts of the directory, also when the parent was moved to another file or merged with a second one (REQ-EXTRACT-981).
- When a directory's drafts are under several parents, `init` and `init --plan` print a note with their ids instead of choosing without a word. `init` also names an existing parent whose text it left as it is.
- `init --plan` gives `a.js` and `a.py` the two ids `init` writes, `DRAFT-A` and `DRAFT-A-2`; it gave both the first. A file that already has its draft is no longer planned again (REQ-PLANDRAFTID-1010).
- Engine `2026-12-28.4`.

## plugin `v9.8.0` — 2026-12-28

**A later `init` lists a new file's draft in the parent it already wrote.**

- A second `init` gave the draft of a new file its `satisfies:` line, but the architecture draft of that directory did not list it. It now gets the missing `[[ID]]` line, and `init` says so (REQ-EXTRACT-1216).
- Only a parent as `init` wrote it is changed: still `draft`, still `level_source: auto`, with nothing but links in its Description. One a person wrote in is left as it is, and `sync` names the missing link as before.
- An architecture draft no longer states how many children it has: the number was wrong after the next file.
- REQ-EXTRACT-981 says what `init` does: when it writes the system placeholder, and that the new link is the one change it makes to an existing draft. No behaviour change.
- The engine's line ceiling moves from 22,500 to 23,000 (ADR-0117).
- Engine `2026-12-28.3`.

## plugin `v9.7.2` — 2026-12-28

**What the engine writes and says about levels is right in more cases.**

- `clarify --levels --apply` and `init` no longer write a second `ARCH-…-001` or `SYS-NEEDS-A-NAME-001` when the corpus already defines that id in a file with another name. The copy failed the gate with a duplicate id and hid the requirement a person wrote.
- The plan `clarify --levels` prints names the system placeholder only when it would point something at it, counts the children a parent already has, and no longer says that every requirement satisfies the rung above it. An empty `satisfies:` or `level:` is filled however it is spelled (`[ ]`, `""`, a comment alone).
- An `[[ID]]` in a code span is an example in every form: double backticks, or a span that wraps to the next line. `sync`'s missing-link line follows the same rule as `RM036`, so a link written as an example no longer counts as one.
- `sync`'s lines about half-made moves are quiet where nothing moved: an empty `level:`, a sub-need that names its apex or a sibling, a deprecated requirement. The wrong-rung line names only the parent on the wrong rung.
- `RM032` says nothing about a deprecated requirement, and a deprecated sub-need no longer makes its parent an apex.
- A parent written twice in `satisfies:` counts its child once in `fan-out`, the map and the audit.
- A second `init` drafts every new file: one whose id was taken (`a.js` beside a drafted `a.py`) was skipped in silence. It goes under the architecture draft of its own directory, also when two directories share a name (`src/lib`, `app/src/lib`), and `init --plan` says the same.
- `init` no longer writes `SYS-NEEDS-A-NAME-001` again after a person named the need, nor a draft that was moved to another file. The draft of the root directory is titled `root`, not `.`.
- The question `init` writes in a prose draft is no longer listed by the next `sync` as an old question to sort.
- `clarify --decompose` keeps the text of a case written as a plain bullet: the child got an empty `CASE-1`. A child with no case has an empty section the gate names once confirmed, not `Given <precondition>`. A second run counts only the cases it copies and says no clause is left, and a scaffold no longer asks how to split nor names the removed `lint` command.
- The guides match the engine: who writes the system placeholder, the `superseded_by` key, what the `need` warning is about, what a draft reads from code, and what `clarify` asks.
- The review page breaks a long word in a title: a parent's or child's link pushed the page sideways, and an area's title ran over its counts.
- The review page says what the gate says about a parent with no code tag of its own. It said only that the code is in the requirements under it, while the gate stopped on that parent.
- A page from a plain `sync` says how many cases have a test when the map counted them, not that the tests are tied to the whole requirement.
- The one `Scenario:` of an atomic requirement shows as a title with its steps, not as one run-on line. A draft without its two sections is told so in plain words, and so is one with lines still to write.
- A requirement with two parents is on the page of both and names both; the second parent said that no code points to it.
- A draft that owes no code (`need`, `aggregate`) is no longer told to wire tests, and `gate --risk`, the map and the health counts ask nothing of a deprecated requirement.
- Engine `2026-12-28.2`.

## plugin `v9.7.1` — 2026-12-27

**`sync` says plainly that a group of requirements has no description.**

- A parent that links to none of its children is now named on its own line, with its child count and what to write. Before, it was one entry in a line that listed every missing child id (REQ-RELEVEL-1215).
- A parent with some links missing shows at most three ids, then how many more and the command that lists them.
- Engine `2026-12-27.20`.

## plugin `v9.7.0` — 2026-12-27

**`sync` names a parent that holds too many requirements while it is still a draft.**

- The `fan-out` check skips drafts, so a parent could pass its ceiling several times over with no word about it. `sync` now prints one note per level, with the count and the largest parent. The ceilings are the same (`system` 10, `architecture` 30), it is only a note, and `gate` does not print it (REQ-FANOUT-1214).
- The guides say how to write a parent: what the area is for, then one obligation per child with its link. Triage counts go in `## Context`. They also say how a parent becomes confirmable, and when `layer: aggregate` fits.
- Engine `2026-12-27.19`.

## plugin `v9.6.3` — 2026-12-27

**The review page lists a requirement's open bugs, and the site has eight new videos.**

- The review page of a requirement shows the bugs recorded against it, as `REQ-BUGS-1131` asks. They were only on the older card.
- In an edited rule, an old and a new last word no longer run together: "50 70", not "5070".
- The presentation page plays eight short videos: an introduction, setup, vague requirements, the review page, tracing, a pull request, MCP and an audit. The new audit video replaces the one recorded with version 8; its slides stay linked from the architecture page. The files are part of the site, in `docs/videos/` (24 MB, each under the 5 MiB the plugin directory accepts).
- No engine change.

## plugin `v9.6.2` — 2026-12-27

**The page is told why the engine refused a request, instead of losing the connection.**

- The server `sync --open` starts closed a refused request while its body was still arriving. On Windows the connection was then reset and the answer lost, now and then on a busy machine. It now reads the rest first, up to 4 MB.
- Engine `2026-12-27.18`.

## plugin `v9.6.1` — 2026-12-27

**The skill says how to check that a linked test can fail.**

- For a rule where a mistake would cost a lot: break the code once in a scratch copy, see the linked test fail on its assertion, put the code back, and leave one line in the pull request or commit. Tried by hand on 20 requirements of this repository, it found five places where code could be broken without any test failing.
- Text only: no new command, tag or gate rule, and the engine is unchanged.

## plugin `v9.6.0` — 2026-12-27

**A requirement can carry a small drawing, made on the review page.**

- **"Add a diagram" on the page `sync --open` serves** opens a board: boxes, links that follow them, notes, a pen, lines, arrows, frames and an eraser. It is saved as `requirements/diagrams/<ID>.svg`, which GitHub shows too. Double click or the button opens it again (ARCH-DIAGRAM-084, ADR-0116).
- **The drawing only illustrates.** A confirmed requirement stays confirmed, `_map.json` and `gate` do not change, and the page says when the text changed after the drawing.
- At most 11 boxes, and none at `level: code`.
- The engine refuses a drawing that could run or load something, and a save over a file or a text that changed since the page read it. The board then keeps the drawing and offers it as a file.
- Five requirements of this repository have a drawing.
- A status is never written into a file whose frontmatter has no closing `---`: the rule is now stated, with a test. Four more tests notice mistakes that none did.
- Engine `2026-12-27.17`.

## plugin `v9.5.1` — 2026-12-27

**The engine is 122 lines shorter and does the same.**

- The command registry names the places a flag is used from once, instead of spelling each path out. Its data, `tool_definition.json` and the command table are unchanged.
- The drift log and the open-question lock are read by one function, and the vague-word and modal-word checks share one loop.
- Engine `2026-12-27.16`.

## plugin `v9.5.0` — 2026-12-27

**Adding or closing a bug no longer scans the repository, and one run takes a whole list.**

- **`sync --bug` and `sync --fix` read the bug files only.** They loaded every code file and every requirement first and used none of it. On a generated repository of 4,300 files one call went from about 1.7 s to 0.27 s, with the files already in the disk cache.
- **`sync --bugs-from FILE` adds and closes many bugs in one run.** FILE is a JSON list; each object is one `--bug` or `--fix` call, its keys the flags without the dashes. A malformed list writes nothing. An object refused on its own is named and the rest still run, so the same list can be given again (REQ-BUGS-1208).
- `sync --bug` and `sync --fix` no longer crash after writing when the repository is on another Windows drive than the current folder.
- The docs say that rows may be written straight into `requirements/bugs/`, and that editing `## Verify intent` leaves a confirmed requirement confirmed.
- Engine `2026-12-27.15`.

## plugin `v9.4.3` — 2026-12-27

**A yes on the review page says something: an empty draft cannot get one, and an open question is shown before it.**

- **An empty draft cannot be confirmed on the page.** `init` leaves drafts with empty sections, and the page took a yes to them; `gate` only warned. The page now says that there is no rule yet, or no case yet, and the confirm button is off. `gate` is unchanged (REQ-REVIEWUI-1206).
- **A draft's open questions stand beside the confirm button.** They were only in the Questions list, so a rule could be confirmed without learning that somebody had asked about it. One click opens the question. The button still works (REQ-REVIEWUI-1207).
- The page says "It cannot be confirmed yet" without naming the gate, since not every reason is the gate's.
- ADR-0113 and ADR-0114 are accepted.
- Engine `2026-12-27.13`.

## plugin `v9.4.2` — 2026-12-27

**The review page no longer lets you confirm a requirement that the gate would then refuse.**

- **A draft that would fail the gate says so before you answer.** The page gives the reason, such as no code tagged with it or more cases than the limit, and the confirm button is off. Nothing is written for it, through `sync --open` or straight from the browser. Until now the yes was accepted and `gate` failed afterwards (REQ-REVIEWUI-1204).
- `REQ-EVIDENCE-1178` is linked to the code that does it. `REQ-PROMOTE-974` had 8 cases, one over the limit: what happens when a newer engine hashes the same text differently is now `REQ-PROMOTE-1205`. No behaviour changed in either.

## plugin `v9.4.1` — 2026-12-27

**Fixes from a check of the requirements against the code: `init` keeps a source file valid, no open question disappears, and `gate --audit` fails when `gate` does.**

- **`init` keeps a source file valid.** It put its tag between a shebang and `# -*- coding: ... -*-`, and a Latin-1 Python file stopped compiling. A Dockerfile's `# syntax=` and `# escape=` lines stay first too.
- **`init` never drafts an id that a requirement in another file holds.** The draft used to win, and a confirmed requirement left the gate.
- `_capmap.json` may start with a byte order mark, and one that is not UTF-8 reads as absent. `*_test`, `*_tests` and `*_unittest` mark a test with every C/C++ extension.
- A generated Python file too deep to parse no longer ends `gate`, `sync` and `init` in a traceback. One with a byte order mark is read by `init` and `ask --design`.
- **An open question that starts with "None of" or "Nonexistent" is listed and counted.** It was taken for the `None — ...` placeholder. A `_findings_triage.json` in another encoding no longer stops `sync`.
- An ignored `parser.c` no longer hides `parser.cpp` from the untagged list and the coverage ratio.
- Requirement sources: an HTML table row over several lines is one requirement, a commented-out one is not read, `**/*Test.cpp` also finds a file at the top, a source is never listed as untagged, and a wrong field map is reported instead of raising.
- **A closed bug's number is not given again**: `sync --bug` stops when the register cannot be read, and the page reads an indented table. `--duplicate-of` works in a module whose name has a space.
- A `BUG_SKIP_SECTIONS` that does not compile, or a `BUG_COLUMNS` of the wrong type, no longer ends in a traceback.
- `clarify --decompose` writes clause 1 when only clause 12 was split before.
- **`gate --audit` fails when `gate` does** for a missing section, a refused config under `--strict` and an unreadable requirement, in `--json` too.
- A `_clarifylock.json` with a wrong inner type no longer stops `sync`. A gate that could not read any requirement says so instead of blaming tags. A bare `reqmap.py --cache` writes no file.
- A mistyped `<!--reqmap:Total-->` claim is named. `sync --evidence` shows a one-line function, and only that one.
- **`init` never tags a PHP file outside `<?php`**, where the tag was printed on the page. The file gets its draft and is reported as not tagged.
- **`sync --open` no longer hangs** when the browser holds a connection it does not use. An answer that no file can hold is refused before the file is opened; it used to leave the file empty.
- **The review page writes into every file the engine reads**: one with a byte order mark, a fenced frontmatter example, a quoted or commented `id:`, or an `id:` that is not the first key. Undo gives back a CRLF file with no last line break, and blank lines above a file with several requirements stay.
- The review page, built without git's history, shows a requirement again when its text changes. Two requirements that name each other as parent are listed. The command is whole on a network share. `sync` names the question of a waiting answer, not its last option.
- **The repository's name in the map never carries a credential** from the remote's URL. With a one-part path, `user:TOKEN@` ended up in `_map.json`.
- **A list where one word belongs** (`status: [draft]`) is a gate error that names it, not a traceback. A comment or a blank line inside a `depends_on:` list no longer drops the items after it.
- `ROADMAP.md`, `TODO.md` and `_planning.json` with a byte order mark are read whole, and a Latin-1 byte in the two Markdown files no longer ends `gate` and `sync`. An impossible date, a cadence such as `on: "²"` and a wrong `exts` in `DESIGN_RULES` no longer stop `sync`.
- **`init` keeps a prompt's frontmatter first** and tags below it, drafts prose under `specs/`, and leaves a `REQUIREMENT_SOURCES` file alone. `init --wipe` cuts tags in UTF-16 files and after `/**`; a file it cannot decode stops the wipe.
- `clarify --levels` for one requirement keeps its family's parent, fills an empty `satisfies:`, and never writes a key between `---` and `id:`, which hid the requirement.
- **Releases**: the entry goes under `## Unreleased` too and never inside a code fence, `VERSION` with two parts finds its notes, and a TOML header with a comment no longer gives another table's version.
- In a hook run from a linked worktree, `gate` finds the repository's root. `gate --risk` and the *Next* block repeat the folders they were given, with `--audit` too.
- C and C++ drift tells `A::operator==` from `B::operator==` and reads past `alignas(16)`, `__declspec(..)` and a macro with a comment. Such members get a new key at the next `sync`.
- `gate --risk` no longer lists sound tests as unable to fail: a not-equal check, strings that differ in spaces, a test that asserts through another one.
- The linter reads a code span over two lines as code, and `<!--` in code hides nothing. The MCP server survives a number too long to read. A path that cannot be opened is an error, not a silent exit 0.
- Two ids that differ by one mark (`SR-1.2`, `SR-1-2`) stay two nodes in the diagrams of `_map.md`.
- **`ask --search` finds words with diacritics or in another alphabet**, a phrase wrapped over two lines, and an exact id in small letters. The page finds the wrapped phrase too, and no longer lists ids past its cap as text matches.
- **`.reqmapignore` with a byte order mark or in UTF-16 keeps every pattern.** Ignoring only `reqmap_engine/` no longer brings a copied `reqmap.py` back as dangling tags, and `gate --reqs . --code ..` run inside the requirements folder does not scan it as code. A damaged `_scancache.json` entry is read again.
- **The project page**: an unclosed region marker no longer costs the page its own text, and the link to the repository never shows a password that contains `@` or points at a `file://` remote.
- **A `tested-by` file is no longer reported as holding no test** when it is UTF-16, a `.mts`/`.cts` file, or has another attribute before `[Fact]`, `@Test` or `func testX()`. `@unit-ish` no longer counts as `@unit`.
- **A translation of a requirement written as a story with a `Scenario:` is dropped when the scenario changes.** Such entries in `_i18n/` go stale once. A locale file with a byte order mark is read.
- `v2.10` and `v2.10.0` are one milestone in the roadmap checks, and `## v2.x ideas` is named as a heading without a version. In `ROADMAP.md`, `unpark:` ends at the next `| key:`, and `req:` may name an id with a dot.
- RM038 reads UTF-16 sources and a value with a C suffix (`60UL`). A UTF-32 file is named by RM033. `satisfies: [A, A]` is one parent.
- `ask --dupes` counts the retired requirements it left out even when one remains, and reads no quote from Context or Notes. A `# comment` in a code block is not a requirement's title.
- `gate --show ID --history` names only requirement files where a trail ends, and says when a requirement is kept in a source file.
- **The Report's PDF prints its charts as filtered**, and Health and Design print only the rows of the chosen chip. Tables and long paths fit a 360px phone.
- **An open question that starts with "None of" is on the page too**, as `sync` lists it. In the classic view, `#/req/SR-1.2` opens that requirement.
- The Roadmap: a joined version pill no longer covers the next milestone, a pre-release is below its release, and a block of one day names two versions. A bar shows an id the map lacks as text.
- The Health chips count and list the rows they name. An estimated priority (`P0*`) sorts with its own in the spreadsheet. Left steps out of a row under a filter. More of the page follows Romanian and German.
- The GitHub Action skips its staleness check when `MAP_ENGINE_VERSION` is not a version; it used to pass or fail on it.
- Engine `2026-12-27.11`.

## plugin `v9.4.0` — 2026-12-27

**The dossier says how much of a requirement is tested, and the page writes answers without a special build.**

- **`gate --show ID` counts the cases that have a test**, at any status and with `test_exempt` too: `Cases with a test: 1 of 5, for 12 rule(s)`, then the cases without one. A linked test that names no case gets the tag to add. In `--json` it is `cases`.
- **`test_exempt` beside a linked test is named**, in the dossier and in a new `gate --risk` bucket, `Exempt, yet tested`. It is advice, never an error.
- **The advice for a draft no longer asks for tests that are linked already.**
- **A page from a plain `sync` writes confirmations and answers** in Chrome and Edge. Until now it needed `--evidence` and pointed to the server. `_map.html` now holds each requirement's file and a hash of its text; code and tests still only with `--evidence`. Where nothing can write, the page says why.
- **The command on the page is whole**: interpreter, real path, and a Copy button. `sync --open --reqs FOLDER` works from any folder.
- A long `sync` in the background prints line by line. Before, its output file stayed empty for as long as the map was being built.
- Engine `2026-12-27.1`.

## plugin `v9.3.1` — 2026-12-27

**`sync --open` and the session note find the requirements of a repository that also holds an example.**

- With two requirement folders below the top, both gave up: `sync --open` asked for `--reqs` and `--code`, and the note at session start said nothing. This repository is one of those. A folder that the `.reqmapignore` at the top leaves out no longer counts.
- Engine `2026-12-27`.

## plugin `v9.3.0` — 2026-12-26

**A review page that opens on what needs you, and writes your answer into the files.**

- **`_map.html` opens on a new page.** It lists what waits for a person: requirements whose text changed since you confirmed them, new drafts, open questions, and missing tests. A changed requirement shows the words that moved, for every version. English, Romanian and German; the previous viewer stays under "Classic view".
- **`sync --open` serves that page to your computer only.** It finds the repository from any folder in it. "I agree, confirm it" writes `status: confirmed` in the requirement's file, for the text you were shown, and can be undone (ADR-0113).
- **`sync --evidence` puts code, tests and history into `_map.html`**, never into the committed map. A page built with it holds source code, so publish it only on purpose.
- **Questions are answered on the page.** Each shows the options written in its text and takes your own words. The answer goes into the file as a dated line, and `sync` lists it until the assistant has written it into the rules.
- **A question has to earn its place (ADR-0114).** The skill asks only when two answers change what the product does or promises and nothing says which was meant. It no longer turns `clarify` output into questions.
- **New: a Claude Code hook.** When a session starts in a repository with requirements, the plugin names the answers to apply and the questions written before this rule. The assistant handles them after what you asked for, at most 10 questions a session, and commits nothing.
- The engine's line ceiling moves from 21,800 to 22,500 (ADR-0115). Engine `2026-12-26.8`.

## plugin `v9.2.1` — 2026-12-25

**A gate run in the wrong directory says where the requirements are.**

- With no requirement loaded, every tag dangles. From this repository's root that was 358 errors
  and a last line that did not name the cause. `gate` now prints three findings of a rule, counts the
  rest, and ends with the command for the corpus it finds up to two directories below.
- The exit code stays 1, so a deleted corpus still fails CI. `--json` still lists every finding.

## plugin `v9.2.0` — 2026-12-24

**The map no longer needs to be in git, and a release is never numbered after a milestone that is not ready.**

- **`init` leaves the map out of git.** Every `sync` rebuilds `_map.json` and `_map.md`, and a committed copy makes parallel branches conflict and the gate fail for nothing but an old map. A repository that already commits its map keeps it until it decides otherwise; when that map is 1 MB or more, `sync` prints the command that untracks it. The steps are in `references/setup.md` (ADR-0111).
- **An engine upgrade is told from an edited contract without the map in git**: `_memberlock.json` names the engine that wrote it. Before this, untracking the map could send confirmed requirements back to `draft` at the next upgrade.
- **`sync --release` refuses a planned milestone that is not ready.** When it is due later, or `TODO.md` holds open items under it, the command stops and asks for the version by name (ADR-0112).
- **`sync` and `gate --audit` name a planned version whose due date passed** without a release.

## plugin `v9.1.0` — 2026-12-23

**Code that changed under a confirmed requirement stays visible until it merges, and the assistant fills the drafts `init` leaves.**

- **`gate --since REF` lists the confirmed requirements whose code changed**, compared with the baseline committed at REF. `sync` named such code once; after a second `sync`, even `gate --strict` said nothing. The verdict does not change.
- **The gate's last line counts what it holds the code to**: `359 confirmed, 0 draft (text not enforced)`. A repository of empty drafts no longer looks checked.
- **`gate --risk --untagged` counts public Python functions no requirement names** in files that already carry a tag, and with `--since REF` lists the new ones.
- **The skill fills drafts.** After `init`, the assistant writes clauses and cases from the code and its tests, gives the source of each clause, and asks where they disagree. The status stays `draft`.
- **The skill reviews before a merge**: the first 5 requirements of that list, clause by clause.

## plugin `v9.0.0` — 2026-12-23

**Smaller command surface: eighteen flags nobody used are gone, and a bare `init --wipe` only previews.**

- **Breaking: removed flags** (ADR-0109). Each is now an unknown flag, exit 2:
  - `sync --retire` and `--delete`: set `status: deprecated` in the requirement instead.
  - `sync --audit-plan`, `--ranked`, `--random`, `--seed`: the audit session, its `_audit.json` and the viewer's Audit page. The review prompt stays in the skill.
  - `ask --mutation` and `--max`, `ask --i18n`.
  - `init --watch`, `--propose`, `--propose-files`, `--out` (redirect the output) and `--md-glob`.
  - `sync --strict` (use `gate --strict`), `sync --findings`, `sync --attach`, and `gate --badge` (use `gate --risk --json`).
- **Breaking: `init --wipe` alone writes nothing.** It lists what it would delete, names `--apply` and exits 1. `init --wipe --apply` deletes.
- **The six verbs stay**, the MCP server and its tools included.
- **The Action is `check@v9`.** `check@v8` stays on the last 8.x release, so change the line in your workflow to move.
- An `AUDIT_*` key left in `_config.json` is ignored in silence, and an `_audit.json` is no longer read.
- The engine loses about 1,900 lines; its line ceiling moves from 23,500 to 21,800.

## plugin `v8.40.1` — 2026-12-23

**The 36 open bugs in the register are closed.**

- **Reading the tree.** `.reqmapignore` is case-sensitive on every system, so a map built on Windows matches one built on Linux. `gate --show` run from `plugin-full/` no longer calls the engine's requirements unimplemented. A Python file with a byte order mark keeps its per-definition drift keys and its empty-test check. A `REQUIREMENT_SOURCES` glob works in a folder whose name holds brackets, and such a requirement is named from the code root.
- **Requirement files.** A file that starts with a blank line is read. A quoted list item keeps its comma and loses its quotes.
- **`clarify`.** `--json` answers an unknown id in JSON. "No errors" no longer counts as a failure case. It reads the same vague words as lint, asks for a threshold only of a speed or a time, and asks about a case with no Given, When or Then.
- **Lint.** The statement of an atomic requirement is checked. A question option that hands the decision on is named.
- **Planning.** `gate --audit` names a ROADMAP heading whose items are not read. A null container or a lane listed twice is reported. A release drops every spelling of its version from the plan and keeps the CHANGELOG's line endings. A cited `./path` resolves.
- **MCP.** A resource id is held to the same rule as a tool's id, a deeply nested message is a parse error instead of the end of the server, and `reqmap_dupes` no longer offers `top`, which did nothing.
- **Design review and drafts.** Rust lifetimes and C++ digit separators no longer hide functions, two recursive methods that differ are not duplicates, an `#else` branch is not dead code, and a form feed moves no line number.
- **Map and viewer.** `_map.md` carries no date, and a `#name;` in a title stays text. Version pills no longer cover plan bars, the chart is as wide as its last title, and one message gained its Romanian and German text.
- Five contracts changed with their code and wait as drafts: REQ-CLARIFY-956, ARCH-CLARIFY-062, REQ-LINT-864, REQ-ROADMAP-998, REQ-PLANINPUT-1086. Engine `2026-12-23.2`.

## plugin `v8.40.0` — 2026-12-23

**`init` no longer hands you a list of TODOs, and leaves test files alone.**

- A draft has no `TODO` line. A section nobody has written is empty, under a comment that says what belongs there.
- A draft asks at most one question, about the first line the scan found worth asking about. The other lines are notes under Context. A file with nothing to ask about gets no question.
- A test file gets no draft and no tag, `init --plan` no longer proposes one, and no report counts it as untagged. The coverage ratio can rise for that reason alone. `init` prints how many test files it left. `init --wipe` still strips `tested-by:` tags, and they are not written back.
- A confirmed requirement that still holds a `TODO` clause or case gets an `empty-section` warning.
- Existing drafts are not changed. ADR-0107. Engine `2026-12-23.1`.

## plugin `v8.39.0` — 2026-12-23

**Every viewer page opens on a phone and from the keyboard, and the CLI's messages say what is true.**

- At 820 pixels or less the viewer hid its page list. It is now a strip above the page. The page list, the Explorer outline, the search hits and the rows of Problems, Questions and Bugs answer the keyboard.
- The Roadmap opens on today, the theme survives a reload, and the smallest grey text has more contrast. An empty Problems page names what its other tabs hold, and the Questions count's tooltip names the Low questions it leaves out.
- After `sync` sets an edited contract back to draft, it no longer says to re-run with `--accept-drift`, which did nothing at that point. The flag's help says when it works.
- `gate` over no requirements says `nothing checked` and the path it read, instead of `PASS`. The exit code is still 0.
- A mistyped verb or flag prints three lines with the nearest name, instead of every flag.
- `sync --help --all`, `ask --help --all` and the command table list the bug register's flags under their own heading. Two messages no longer name commands that were removed.
- `ROADMAP.md` keeps only open items. Engine `2026-12-23`.

## plugin `v8.38.0` — 2026-12-23

**Problems and questions are grouped by system need, so the list fits a screen.**

- Where a map's requirements sit under two or more system needs, the Problems and Questions pages group rows under the nearest need instead of the architecture requirement. On this repository the Questions page goes from 66 groups to 9. A requirement with no need above it keeps its architecture requirement as the group, and a map with fewer needs is grouped as before.

## plugin `v8.37.1` — 2026-12-22

**Every page of the viewer fits a phone's width.**

- The top bar needed 607 pixels and widened every page. On a narrow screen it now shrinks, tab bars wrap, and the Report's charts follow the space they have. From 360 pixels up, only the Roadmap's plan scrolls sideways, inside its frame.
- The contract history (`gate --show ID --history`) has unit tests beside its git ones.

## plugin `v8.37.0` — 2026-12-22

**Problems and questions are listed by module, as bugs already were.**

- The Problems and Questions pages put each row under its module: the architecture requirement it sits under or, in a map without levels, its area. Each heading counts its rows by severity or priority. A group with an ERROR comes first and starts open, and one button opens or closes them all. A map that names no modules keeps the plain list.

## plugin `v8.36.11` — 2026-12-22

**Real Kotlin, Java, C#, Swift and Scala tests no longer read as "contains no test function".**

- The test-link check (RM012) knows JUnit annotations, xUnit, NUnit and MSTest attributes, Swift `func testX()` and `@Test`, and Scala `test(`, `it(` and `property(`. Each counts only in files of its own language and at the start of a line, so an import, a line comment or `@TestOnly` is still no test. Kotest, Spek and ScalaTest's `should … in` form are not recognised yet.
- The warning names the new forms. Engine `2026-12-22.6`.

## plugin `v8.36.10` — 2026-12-22

**Fixes to the hooks, the release job, the cache sync and the docs.**

- The shipped and dev pre-commit hooks and `sync_reqmap.sh` use `python3` only when it runs. The Windows Store alias is on `PATH` but exits 49, which blocked every commit.
- The shipped hook still reads the working tree, and now says so: it names tracked files with unstaged changes before the gate runs. It does not block or stash.
- An engine over its line budget now stops a release: the step runs with `pipefail`. The `check@v8` alias no longer moves back when an older run finishes last, and release runs are serialised.
- `sync_reqmap.sh` accepts a repository path ending in a slash.
- `scripts/check_versions.py --fix` keeps LF files LF on Windows.
- The plain-CLI install steps copy `reqmap_engine/`, and `app/README.md` names `sync` where it named retired verbs. The retired-name guard now reads `app/*.md` and `docs/*.md`.

## plugin `v8.36.9` — 2026-12-22

**A release bumps the version it reads, a wipe leaves no tag behind, and four crashes are gone.**

- `sync --release --apply` moves the top-level JSON `version`, not a nested one that comes first. In a `VERSION` file only the number changes: a `v`, the line endings and the other lines stay.
- `init --wipe` cuts tags on inner lines of multi-line comments and several tags sharing one comment, which the next gate reported as dangling.
- `ask --mutation` lists a member git does not track yet as skipped. `init` no longer crashes on a `.gitignore` that is not UTF-8, and `sync --release --apply` refuses a CHANGELOG that is not UTF-8 without writing.
- A plan bar written with `name` and `reqId` keeps its text in the CHANGELOG. `init` in a subdirectory of a repository writes no release workflow, which GitHub would never run, and says so. Engine `2026-12-22.5`.

## plugin `v8.36.8` — 2026-12-22

**The bug register no longer loses history, rows or numbers.**

- **The register is never overwritten.** `sync --bug --module _fixed`, or a module named like `BUG_REGISTER` in any case, replaced every closed bug with one new row. It now exits 2, as it does for any existing file the bug list does not include.
- **A commit's old `Fixes-bug:` trailer no longer closes a new bug.** A number a trailer names is taken, so it is not given again after its row was deleted by hand.
- **A table without trailing pipes is read in full**, and so is one indented by up to three spaces. It lost its last column, so `ask --bugs` reported no bugs and `sync --bug` added a second table.
- **`sync --fix` on a read-only module file writes nothing.** The register was written first, leaving the bug both closed and open.
- **A byte order mark and CRLF line endings survive** `sync --bug` in a bug file and `sync --fix` in the register.
- **An id with a space, such as `pay:BUG 12`, can be closed**, by `--fix` and by a commit's trailer.
- The viewer's `Add bug` refuses the register's name and reads a table without trailing pipes. Engine `2026-12-22.4`.

## plugin `v8.36.7` — 2026-12-22

**Ten fixes in the scan cache, member drift, the site page and the value check.**

- `gate --cache` re-reads a file after `TRACE_TAGS`, `TEST_FILE_PATTERNS` or the engine changes. It kept the tags the old settings had found, so it could fail a passing repository or pass a failing one.
- `sync` takes the member hashes and the map again when it rewrites a site page that is itself a member, so the next `gate --strict` no longer reports the page as drifted.
- `sync` no longer crashes on a `docs/architecture.html` that is not UTF-8, and no longer changes the page's line endings.
- Member drift works again for a Python file holding a form feed and for a C++ file holding a digit separator (`1'000`). Two definitions with one name (`def _` under `singledispatch`, C++ `const` overloads) are both hashed; a file without such a pair keeps its hashes.
- `gate --since` sees a last tag removed from a UTF-16 file.
- An escaped `\"""` inside a Python docstring no longer closes the string and hides the tags after it.
- `RM038` no longer reads a JS or TS comment as a definition, or `60 // 2` in Python as 60. Engine `2026-12-22.3`.

## plugin `v8.36.6` — 2026-12-22

**The viewer's Report, Problems page, exports, search and explorer say what the engine says.**

- **The Report counts dangling tags.** It looked for `RM001` in lines that hold no rule code, so it read `Dangling tags 0` and `Nothing is open` while the gate failed.
- **The Problems banner gives the gate's verdict.** The map's health record now carries the RM002 and RM003 errors beside RM001 and RM006, and the banner reads its count, so a missing `depends_on` target blocks and a `gate_exempt: [RM006]` requirement does not. `health` counts the same four.
- **Saving a bug refuses a module file that is not UTF-8** instead of replacing its bytes. The page folds `ß` as the engine does.
- **The XLSX export keeps identifiers** (`_config.json`, `MAX_RETRIES`, globs), and a bug's Requirement column names its requirements.
- **Search ranks alike on both sides.** `ask --search` and the search box both index the whole intent quote, and both take the first id matches in id order. `ask --dupes` is unchanged.
- **The explorer keeps the chip you click** after a rail tally row, says `not in this map` for an unknown id instead of opening another requirement, and draws missing ids as text.
- **Smaller:** `**` inside a code span no longer turns bold; a printed question list counts what it prints; dismissals and duplicates leave the last 30 days' fixes; the bug chart names no peak when nothing was open; the Audit page is translated into Romanian and German. Engine `2026-12-22.2`.

## plugin `v8.36.5` — 2026-12-22

**`retire --delete` no longer deletes more than it was asked to, and two fence shapes no longer hide text.**

- **A source file is never deleted for one requirement.** `sync --retire ID --delete` on a requirement read from a `text`, `html`, `csv` or `json` source removed the whole file. It now refuses, names the file, and says so in the plan too; `--force` does not override it.
- **An `md` source with text above its first block is written in the right block.** Deleting one requirement removed its neighbour, and a drift demotion set `draft` on the wrong one.
- **Inline code written with three backticks no longer opens a fence, and a fence opened on a list item does.** Either one hid everything after it from the drift hash, the cases, the map and the tag scan. A requirement with such a line may report drift once: text that was hidden is now read, or a list-item example is now left out. A list-item fence that is never closed ends with its item.
- **`retire --delete` rewrites a member file that is not UTF-8** with its other bytes unchanged, instead of crashing after it had stripped earlier files.
- **A status change keeps U+2028, U+0085, `\x0b` and `\x0c`.** Retiring and demoting deleted them.
- **`sync --retire --apply --json` writes one JSON document to stdout**, the dirty-tree refusal included. Engine `2026-12-22.1`.

## plugin `v8.36.4` — 2026-12-22

**The published map shows each release's span again.**

- The job that publishes the map cloned the repository without tags, so all 219 releases were drawn as points, including the 23 worked on for more than a day. It now clones the full history. The newest release stays a point until the next push to `main`, because its tag can arrive after the map is published. The `v8.36.3` entry said the published map already had the tags; it did not.
- `gate` no longer crashes on a `_map.json` whose `history` or `entries` is not a list. It reports the map stale, as before `v8.36.3`. Engine `2026-12-22`.

## plugin `v8.36.3` — 2026-12-21

**A release tag no longer makes the committed map stale.**

- The map draws each release from the commit after the previous tag through its own tag. Before the tag exists, a release is a point on its CHANGELOG date. The release job adds the tag without a commit, so after any release worked on for more than a day, `gate` on `main` reported the committed `_map.json` stale (`v8.36.2`: 2026-12-21 became 2026-12-18 → 2026-12-21). The freshness check now leaves a release's `first_commit` and `last_commit` out of the comparison, as it already does for `repo` and `engine_version`. The published map is rebuilt with the tags. Engine `2026-12-21.1`.

## plugin `v8.36.2` — 2026-12-21

**`gate --full` runs a third faster and `ask --dupes` two fifths faster, with the same output.**

- **Each file is masked once.** The scan masked every file twice, once for `verifies:` coverage and once for membership tags; both now read one pass. A line without a colon is skipped, since every built-in tag has one; a custom `TRACE_TAGS` pattern still sees every line.
- **A requirement body is walked once.** The section walk and the acceptance parse are memoised per body text (512 bodies, none over 16 KiB). Each caller gets its own copy, so editing a returned criterion never changes what the next caller reads.
- **`dupes` computes each vector's norm once**, not once per pair. A C/C++ definition's line numbers come from one sorted list of newline offsets instead of a recount from the start of the file per block.
- Measured on this repository, Windows, median of five runs: `gate --full --code ..` 7.06 s → 4.68 s, `ask --dupes` 2.45 s → 1.48 s. `_findings.md`, `_reqlock.json` and the output of `ask --dupes`, `--search` and `--design` are byte-identical. Engine `2026-12-21`.

## plugin `v8.36.1` — 2026-12-18

**The presentation page and the viewer's bars stop crashing iOS Safari; the drift demo tells its story from the beginning.**

- **Sticky bars lose their backdrop blur.** The presentation page's header and the viewer's top bar and tab bar blurred the content scrolling beneath them on every frame; on iOS Safari, over a page with two videos or a large graph, the renderer died after a few scrolls ("a problem repeatedly occurred"). All three now sit on a solid `--surface` background. The APM install line on the presentation page also names `plugin-full`, where `apm.yml` actually lives.
- **`examples/hello-drift` starts green.** The spacing rule was part of the requirement from its first confirmation, and `hello.py` implemented it (`greet(" Ada ")` → `Hello, Ada!`); CASE-1 uses the spaced name. The contract then gained a rule for an empty name — `Hello, there!` — and `hello.py` was not touched, which is what RM018 reports. Viewer `8.36.1`.

## plugin `v8.36.0` — 2026-12-17

**Ask about missing boundary examples and overwritten Python keys. Keep a removed implementation visible in review.**

- `clarify ID` asks what happens exactly at a threshold when cases give values on both sides in one unit. Python drafts flag a later duplicate dictionary key at its source line. Both are advisory.
- `gate --full` compares named constants without rounding large integers. RM038 skips C/C++ comments, strings and compound macro expressions, and Python comments and strings.
- `gate --since` reads prior tags as well as current ones. A failed comparison falls back to the full gate. JSON null and malformed lock records get diagnostics. A damaged contract baseline must be restored before sync can replace it.
- Wiping tags preserves code after block comments and literals beside real tags. The trace scanners ignore C/C++ string and character literals. Engine `2026-12-17.1`.

## plugin `v8.35.3` — 2026-12-17

**`sync` and `gate` run faster, with byte-identical output.**

- **The JS mask no longer costs quadratic time on long lines.** Deciding whether a `/` opens a regex literal searched an end-anchored pattern over the whole line before it, retried at every offset, once per `/`. `jsmask._regex_before` reads backwards from the `/` instead; the old pattern lives on only in `test_reqmap_speed.py` as the oracle. A 200 KB line with 5,000 slashes went from 9.6 s to milliseconds.
- **A passing `sync` reviews the design once.** The advisory tail took the design summary from a second review of the whole tree; it now takes the one the map just wrote (`Workspace.map_data`). `_design_candidate_line` still computes it for any caller that passes none.
- Every generated file and the stdout of both commands stay byte-identical. Engine `2026-12-17`.

## plugin `v8.35.2` — 2026-12-16

**The directory edition names no web address.**

- `plugin/.claude-plugin/plugin.json` drops `homepage` and `repository`. `references/workflow.md` cites ADR-0017 and ADR-0022 by name instead of by link.
- The directory edition no longer names the published `check@v8` action. Its `SKILL.md` drops the sentence, and `workflow.md` and `references/ci.md` show the plain `- run:` gate step instead. `ci.md` is therefore no longer a copy of `plugin-full/`'s, and `scripts/sync_directory_edition.py` keeps four pages in step instead of five.
- `SKILL.md` and `workflow.md` say "never copy engine code into the repository" instead of "never download".

## plugin `v8.35.1` — 2026-12-16

**The directory edition no longer gives an install command or address for the full edition, and no longer names an MCP server.**

- The plugin directory refused the directory edition: its text pointed at an MCP server the edition does not declare. `plugin/README.md` drops the `/plugin marketplace add` and `/plugin install` commands and the link to `plugin-full/`. It names `requirement-manager-full` only.
- `plugin/README.md`, `plugin/skills/requirement-manager/SKILL.md` and `plugin/.claude-plugin/plugin.json` no longer mention an MCP server.

## plugin `v8.35.0` — 2026-12-15

**Release v8.35.0.**

**A call with no verb names the next commands to run, `<verb> --help` shows the everyday flags first, and `init --wipe` can be previewed and stops when it fails.**

- **A call with no verb says what to run next.** `reqmap.py` (with any `--root`/`--code`) prints up to three commands with the reason for each: `gate` on an error, `sync --accept-drift` for an edited confirmed contract, `sync` for a stale map, then `gate --show ID` per risk bucket. Same block at the top of `gate --risk`. Still exits 2, stdout empty, writes nothing. `<verb> --help` lists the everyday flags; `--help --all` lists all of them ([ADR-0102](docs/adr/0102-a-call-with-no-verb-says-what-to-run-next.md)). Engine `2026-12-14.3`.
- `init --wipe --dry-run` lists every requirement file a wipe would delete and every source file it would strip, then stops: nothing is written, scaffolding included ([ADR-0101](docs/adr/0101-a-wipe-is-previewed-before-it-runs.md)). `init --wipe --apply` performs the wipe and is the spelling that keeps deleting after v9.0.0; a bare `init --wipe` still wipes and says so on stderr. `--dry-run` or `--apply` without `--wipe`, or the two together, exit 2. A real wipe now names each path it could not read, delete or rewrite and exits 1 before drafting, where it used to skip the path in silence and draft over what was left. `sync --strict` prints one stderr line naming v9.0.0 and `gate --strict`. Engine `2026-12-14.2`.

## plugin `v8.34.0` — 2026-12-14

**Release v8.34.0.**

**`ask --mutation` names the small changes to a requirement's code that its traced tests miss, and `sync_reqmap.sh` no longer accepts a consumer's drift.**

- `ask --mutation ID [--max N] [--json]` reports how many small changes to one requirement's def-level Python code its traced unittest tests notice, and names each change they miss as `file:line:operator` ([ADR-0100](docs/adr/0100-requirement-linked-mutation-testing-is-a-report-on-ask.md)). It runs those tests in a temporary copy of the git-tracked files, never in the working tree, refuses to score when the baseline, null-mutant or canary guard fails, and always exits 0. The module is lazy: `sync` and `gate` never load it. Engine `2026-12-14.1`.
- `sync_reqmap.sh` no longer runs `sync --accept-drift` in consumer repos. It reads each repo's drift before copying the engine; a repo with an edited, unreviewed confirmed contract gets the engine but no sync, and a warning naming the drifted ids.

## plugin `v8.33.7` — 2026-12-10

**Release v8.33.7.**

**A CRLF checkout of `CHANGELOG.md` no longer makes the map stale, and the engine is never re-seeded from an older plugin.**

- The release history read into `_map.json` translates line endings, so an LF and a CRLF checkout of one commit give the same map; before, `gate` failed with "map is stale" on whichever checkout had not run `sync`.
- `update-engine` compares `MAP_ENGINE_VERSION` in the plugin and in the repo first and copies only when the plugin's is newer; an older plugin stops it instead of downgrading the vendored engine.
- `gate`'s staleness notice also names the opposite case: an installed plugin older than the vendored engine says to update the plugin, not to re-seed from it.
- `sync` writes `_map.json`, `_map.md`, `_findings.md` and the lock files with LF on every platform, so their bytes no longer depend on the machine or on `core.autocrlf`.
- `update-engine` and the re-seed steps in `setup.md` spell the compare out: the date, then the `.N` suffix as a number; a copy seeded before v7 keeps the version in `reqmap.py`; equal versions still refresh the viewer; the old `reqmap_engine/` is deleted before the copy so it cannot nest.
- `sync_reqmap.sh` skips a plugin cache or consumer repo whose engine is newer than the checkout it runs from, and names both versions; `--force` copies anyway.

A consumer repo keeps the CRLF-dependent stale map until it re-seeds to engine `2026-12-10` or later.

## plugin `v8.33.6` — 2026-12-08

**Release v8.33.6.**

**The authoring commands are idempotent, and `sync` stops reporting the drift it just resolved.** Fixes 3 bugs from the register.

- `clarify --levels --apply` counts a family's size over every code requirement, including those that already declare `satisfies:`, and sends a new requirement to an existing `ARCH-<FAMILY>-001` instead of `ARCH-NEEDS-A-NAME-001`.
- `clarify --decompose --apply` on contract groups skips a group whose `decomposed-from: <parent>#group:<SLUG>` marker is already on disk, so a re-run no longer writes a second set of children.
- `sync` no longer reports RM018 on a requirement it just demoted and re-baselined, so it passes with `DRIFT_SEVERITY: "error"`.

## plugin `v8.33.5` — 2026-12-08

**Release v8.33.5.**

**Paths with spaces or non-ASCII names, the `auto` trace role and three parsers read what they were meant to.** Fixes 5 bugs from the register.

- `gate --show ID --history` no longer crashes with a `ValueError` when a requirement file path contains a space and the file was ever deleted (`git:B1`).
- Every git call runs with `core.quotePath=false`, so `init --watch` sees changed and untracked files with non-ASCII names (`git:B3`).
- The `auto` `TRACE_TAGS` role judges "test file" by the repo-relative path, so a repo cloned under a `tests/` folder no longer reads every file as a test (`scan:B2`).
- The C/C++ definition reader keeps `operator==`, `!=`, `<=`, `>=`, `+=` and templates with a default argument (`scan:B1`).
- RM038 reads a definition followed by a trailing comment, at the end of the file, or with a numeric underscore such as `1_000` (`parse:B2`).

## plugin `v8.33.4` — 2026-12-08

**Release v8.33.4.**

**A hand-edited file with a wrong type or value is now a warning that names it, never a traceback.** Fixes 6 bugs from the register.

- `_audit.json`: one shape check reads the whole file before the report indexes it. A `plan.ranked` that is not a list of ids, `bands` that is not an object of numbers, a non-numeric `min_positives`, or `findings` that is not a list is one `INPUT:audit` line. An unhashable id in a finding or decision is a named entry. `AUDIT_MIN_POSITIVES=0` no longer reaches the band with no interval: a rate over no cases is never judged.
- `_findings_triage.json`: one reader accepts a triage document only when it is an object with an `items` list, drops entries that are not objects, and reads a text field that is not text as absent. `sync` and the bare `gate` fall back to the raw view instead of raising.
- `_config.json`: a whole-number constant refuses `3.7` and non-finite values; an `AUDIT_BANDS` entry that is not a number is skipped by name.
- `_planning.json`: a date that is not on the calendar (`2026-04-31`) is read as malformed, so it no longer erases the release cadence. RM037 names a `lanes`, `bars` or `milestones` container of the wrong type once, instead of a misleading line per key or silence.

## plugin `v8.33.3` — 2026-12-08

**Release v8.33.3.**

**Source and changelog files that are not plain UTF-8 are read, and rewritten, without losing bytes.** Fixes 5 bugs from the register.

- `init` no longer deletes non-UTF-8 bytes (cp1252, latin-1) from a source file it tags, and a UTF-8 BOM stays the first bytes of the file: the tag line goes after it. A UTF-16 file is left untagged instead of being rewritten as UTF-8. `read_source_text(path, exact=True)` is the one reader for a caller that writes the file back.
- `read_history` reads CHANGELOG.md as `utf-8-sig`, so a BOM no longer hides the newest release, and an undecodable byte no longer crashes `sync` or `gate --risk`.
- The untagged-source list reads files through `read_source_lines`, so a UTF-16 source with tags is no longer listed as untagged.

## plugin `v8.33.2` — 2026-12-07

**Release v8.33.2.**

**Each concept is read by one function, so surfaces that showed the same fact no longer disagree.** Fixes 17 bugs from the register.

- `ask --review` gives the AI reviewer each case's text. Before this, `acceptance` was empty for every requirement. `verify_intent` lists only open questions, and `more_contract_than_acceptance` leaves out a clause that hands its cases to a child requirement, the same rule `clarify` uses.
- `clarify` reads a requirement's cases through the same reader the case count uses, so an atomic `Scenario:` that is the failure path no longer triggers `no-failure-case`. RM013 counts a repeated case label once.
- The prose lint skips HTML comments, code spans and the line of dashes that separates two requirements in a module file. A sentence no longer ends at `e.g.`, `i.e.`, `etc.`, `vs.` or `cf.`. The dash line no longer leaks into Context notes or the map's `accept` block.
- `retire --delete` removes only the retired id from a tag that names several ids. `sync --bug` reads the next bug id from the ID column wherever that column sits.
- The Req→Code diagram colours red exactly what the gate calls unimplemented: a requirement with only `tested-by:` members is red, and a need or an aggregate never is. RM018 under `--since` no longer claims that a requirement with members has none. Plan drift checks a cited path against the repository's files, so a file outside the scan is no longer reported gone.
- Viewer: the note on a Gantt bar opens that bar's ROADMAP item. The toolbar's next due milestone uses the reader's local day, the same day the chart uses.

## plugin `v8.33.1` — 2026-12-05

**Release v8.33.1.**

**The directory edition no longer tells Claude or the user how to install a local MCP server.**

- The plugin directory refused v8.32.0 because the directory edition's text gave the install commands for `requirement-manager-full`, which carries a local MCP server, and told the reader to run ordinary `init`, which writes `.mcp.json`. `SKILL.md`, `README.md` and the manifest now only name the other plugin, and `workflow.md`'s export note says what `init --minimal` creates.
- Nothing in `plugin-full/` changes.

## plugin `v8.33.0` — 2026-12-04

**Release v8.33.0.**

**`sync --history` puts each requirement's contract revisions in `_map.html`, and the map shows them under the requirement (ADR-0099).**

- The spec in the viewer gains a History section: newest revision first and open, the clauses and cases each one removed and added, the trail end with the files or ids that left, an uncommitted edit, or why git could not answer. A page built without the flag shows none.
- The record is the one `gate --show ID --history --json` returns. `_map.json` never carries it, a plain `sync` does not read git for it, and the published map has none.
- The whole corpus is read with one `git log` per requirement file and one `git cat-file --batch` for every blob: about half a minute for this repository's 85 files, against a minute with a `git show` per commit. `gate --show ID --history` reads its blobs the same way.
- `ROADMAP.md`'s Later item for the viewer is gone.
- Engine change: `MAP_ENGINE_VERSION` is `2026-12-04.1`.

## plugin `v8.32.0` — 2026-12-03

**Release v8.32.0.**

**`gate --show ID --history` shows how a requirement's contract changed, read from git and never stored (ADR-0098).**

- A revision is a change of the contract hash along the first-parent history of the requirement's file; a reworded intent quote, the Context, the frontmatter or another block in the same file is not one. Revisions print newest first, each with the clauses and cases it removed and added, and the pull request title for a merge.
- A shallow clone, a directory outside git or a file with no commit prints `History: unavailable (<reason>)`. An id that first appears in an existing file, or a file created beside deleted requirement files, prints `trail ends at <sha>` with what left in that commit, so a history that starts late never reads as complete. An uncommitted contract edit is reported.
- `reqmap_show` takes `history`; `--json` carries it under `history`. The exit code is `--show`'s.
- Nothing enters `_map.json`, the locks or the frontmatter, and `sync` and `gate --full` never load the module.
- `ROADMAP.md`'s "Not now" line that `git log -L` was enough is gone; the release anchor, the viewer and following an old id are parked under Later.
- Engine change: `MAP_ENGINE_VERSION` is `2026-12-04`.

## plugin `v8.31.0` — 2026-11-28

**Release v8.31.0.**

**The design review's thresholds move to the looser end of common linters, and a file past 1000 lines is told to split (ADR-0097).**

- `DESIGN_PARAMS_MAX` is 7 and `DESIGN_NESTING_MAX` is 5 (were 6 and 4).
- `DESIGN_FILE_MAX_LINES` is 750 (was 500), and a new `DESIGN_FILE_SPLIT_LINES`, 1000, turns a longer file's `file-too-long` into one `file-must-split` naming that limit. Both stay advice and never enter the gate (REQ-DESIGN-953 CASE-5).
- A `smoke/` directory is test code, like `tests/` and `e2e/`: the design review, `draft --plan` candidates and every other test-path reader skip it. A viewer's render checks under `app/scripts/smoke/` were reported as two overlong production files (REQ-CANDIDATES-827 CASE-2).
- This repository's engine shape is checked by the suite: no file of `reqmap.py` or `reqmap_engine/` over the lines, and no line over the columns, that `CLAUDE.md` states (REQ-SELFGATE-990 CASE-6).
- The candidates the review still named are fixed by naming a step: wide translation lines wrapped, `BugChart`'s legend and week targets as components, and `sync --fix --duplicate-of` checking against the ids it already read instead of reading them again. `ask --design` reads 0 candidates in this repository.
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-28`.

## plugin `v8.30.2` — 2026-11-27

**Release v8.30.2.**

**The last three families' `clause-without-case` questions, read one by one (ADR-0075), and a 500-line file is no longer 501.**

- A file of exactly 500 lines that ends in a newline is no longer reported as `file-too-long`: the final newline ends the last line instead of starting another (REQ-DESIGN-953 CASE-2 now uses 500 lines).
- `sync --bug` warns when the new row reads like a row in another module's file, or names the same `--where`, and still adds it. One audit split per module had left the same bug in up to four files and inflated the P1 count; a row in the same module still needs `--force` (REQ-BUGS-1126 CASE-6).
- ARCH-MAP-007: new cases REQ-MAP-873 CASE-5 (`show` prints a repeated intent once), REQ-MAP-1144 CASE-6 (`sync` writes the trace block; the gate never builds it) and CASE-7 (a bad design rule is reported, hits are capped at 50); cases that touched a clause without asserting it now assert it.
- ARCH-DESIGN-061: REQ-DESIGN-950..955 gain new cases (950 CASE-5, 952 CASE-5, 954 CASE-4, 955 CASE-5 and CASE-6), and existing cases assert the clauses they only touched.
- ARCH-SELFGATE-039: new cases REQ-SELFGATE-1072 CASE-4, REQ-SELFGATE-990 CASE-5 and REQ-SELFGATE-1011 CASE-7. REQ-SELFGATE-1011's clause now names what the guard already did: a retired verb right after a bare `reqmap.py` is reported too. `DocsAreTrue` is skipped in a seeded copy instead of erroring, and its git-tracking test is linked to ARCH-SELFGATE-039 instead of a REQ-SELFGATE-990 case no clause of 990 describes.
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-27`.

## plugin `v8.30.1` — 2026-11-26

**Release v8.30.1.**

**A fixed bug with an estimated priority is counted in the Report's chart.**

- `_map.json`'s `bugs_fixed` now splits a register row's priority as it splits an open bug's: `P4*` reaches the map as `prio: P4` with `estimated: true`. The row kept the raw `P4*`, so every viewer filter on P0–P4 dropped it: the Report's bug chart, and the per-priority mix and median in Bugs → Fixed, while the weekly table, which does not filter, counted it. A register where most priorities are still estimated drew a chart far below its table (REQ-BUGS-1129 CASE-1).

## plugin `v8.30.0` — 2026-11-26

**Release v8.30.0.**

**Bugs and questions drawn in the Bugs tab and the Report, and two answers that read as something else.**

- Bugs → Fixed draws a line chart under the weekly table: what was fixed so far (green) against what is still open (red), on one axis from 0, with the total found behind a `Show total` checkbox. Each line has a legend entry, a label at its last point and a tooltip, so none is named by colour alone; the two colours are new tokens (`chart-fixed`, `chart-open`) chosen to stay apart under deuteranopia and protanopia, which the status pair does not. A week chosen in the chart is the week chosen in the table. Romanian and German translate every string (REQ-BUGS-1154, draft).
- The Report's Results in numbers carry the same bug chart and a questions chart: a bar per priority (High, Medium, Low), split into questions on confirmed requirements and on drafts. Each chart has a priority filter, P0–P4 (only the priorities the register holds) and High/Medium/Low, and the PDF prints them as filtered. The map has no date for a question, so its chart shows now, not a trend (REQ-VIEWER-1155, draft).
- `sync` ends with one line when it demoted anything: `Demoted N confirmed -> draft (contract changed): <ids>`. The per-requirement lines scrolled past among the rest of the output, and a drop in the confirmed count was found only by comparing file lists (REQ-PROMOTE-974 CASE-7).
- `ask --bugs --module X` where no module's name contains X now says `no module named 'X'` and lists the modules, instead of `no known bugs match`, which read as "no bugs recorded" to someone asking about an area filed under another module (REQ-BUGS-1120 CASE-6).
- `sync --fix "TITLE" --new --module M` records a fix that never had a row: it goes straight to the register under the module's next free number, found on `--date`, else the day of the `--commit`, else today. The module's file is untouched. Fixes made before the register existed, or found and fixed in one commit, were left out of its counts (REQ-BUGS-1156, draft).
- `sync --fix ID --duplicate-of OTHER` closes a row as a duplicate: version `duplicate`, note `duplicate of OTHER`, and `ask --bugs` prints `closed as its duplicate: …` under the kept bug. A duplicate counts as no fix in the chart, the weekly table and the median, as a dismissal already did; before, the only way to close one was `--note`, which recorded `not a bug`.

## plugin `v8.29.4` — 2026-11-26

**Release v8.29.4.**

**The Bugs family's `clause-without-case` questions, read one by one (ADR-0075).**

- All 8 on ARCH-BUGS-078's requirements were read against their cases: 3 were real gaps, 4 had a clause only partly proven, 1 (REQ-BUGS-1129) was a false alarm and is unchanged.
- New cases, each with a check: `sync --bug`'s defaults and the columns its flags name (REQ-BUGS-1119 CASE-6); a chip or a search narrows the Bugs list and opens its groups (REQ-BUGS-1121 CASE-7); a saved bug shows at once and is counted (REQ-BUGS-1122 CASE-6); cancelling the folder picker keeps the form (REQ-BUGS-1122 CASE-7).
- Partly proven clauses gained an assertion in an existing case: headers read without regard to case and two modules each holding a `B1` (REQ-BUGS-1116); an opened row's fields (REQ-BUGS-1121); `BUG_SKIP_SECTIONS`, the register never chosen as a target and `bug_format` in the map (REQ-BUGS-1126); `--version`/`--commit` and their `—` fallbacks (REQ-BUGS-1127).
- REQ-BUGS-1123 CASE-2's check now filters the list and prints its report, instead of passing the filter's label by hand.
- The Bugs panel's add path moves into `addOutcome`, and the report's filter label into `reportScope`, so both can be checked without a browser. Behaviour is unchanged.
- This repository's root `.reqmapignore` now excludes `.claude/worktrees/**`, as the one `init` seeds for consumers already did. With agent worktrees present, a local `sync --code ..` read each as a second copy of the repository: 13,052 members and three dangling-tag errors.

## plugin `v8.29.3` — 2026-11-26

**Release v8.29.3.**

**The viewer's `clause-without-case` questions, read one by one (ADR-0075).**

- All 11 on ARCH-VIEWER-007's requirements were read against their cases: 6 were real gaps, 4 had a clause only partly proven, 1 (REQ-VERSIONTODOS-1097) was a false alarm and is unchanged.
- New cases, each with a smoke check: the outline's tally row and active chip clear a slice (REQ-VIEWER-945 CASE-4); the Design tab groups by pillar, gives each kind's advice once and says it is advisory (REQ-VIEWER-977 CASE-4); the plan's track fills the room the lanes leave and keeps a long plan's scale (REQ-PLANSTACK-1012 CASE-7); a printed row, card or table line avoids a page break (REQ-VIEWER-1151 CASE-5).
- A bar's panel showed a requirement id the registry does not hold as a button that opened nothing. It is now plain text, as REQ-VIEWER-999 said; CASE-7 proves both sides and fails on the old code.
- Partly proven clauses gained an assertion in an existing case: Enter and Space open a cross-reference (REQ-VIEWER-944), the Low tab's rule chips (REQ-VIEWER-1101), the panel's close button (REQ-VIEWER-1114), and the trace block's duplicates, empty confirmed requirements and design rule hits (REQ-VIEWER-1145).
- REQ-VIEWER-1139 had five clauses with no case and room for one more. The section contents (Summary, How it was checked, Problem types, Deliverables, a listed requirement opening, the full-length PDF) move verbatim to a new REQ-VIEWER-1153 with a case and a check each.

## plugin `v8.29.2` — 2026-11-25

**Release v8.29.2.**

**`sync --accept-drift` no longer reports the drift it has just accepted.**

- The gate rules ran against the old lock, so after `accepted drift on N confirmed contract(s)` and `lock updated.` the same run still printed RM018 for those requirements. A contract the run re-baselined (accepted, or re-baselined because only the engine's hash changed) is now dropped from that run's RM018 findings. REQ-PROMOTE-974 CASE-3 says so and its test fails without the fix. Engine change: `MAP_ENGINE_VERSION` is `2026-11-25.1`.
- The same run printed RM019 for every member drift the member lock it was writing had just cleared. That sync now prints `member drift re-baselined: ID (file)` instead, so the change stays visible to someone who runs only `sync`, and a gate after it is quiet. REQ-MEMBERDRIFT-880 CASE-5.

**A release waits for the published-action smoke test.**

- The Action smoke test (`published-action`, running this repository's gate through `./check`) moves from its own `dogfood.yml` workflow into `ci.yml`, and `release` now needs it: a workflow cannot wait on a job in another workflow, so a red smoke test could still be tagged. REQ-SELFGATE-916 CASE-4.

**The words about `sync` match what it does.**

- `docs/commands.md` and the `reqmap_sync` MCP description said `sync` refuses an edited confirmed contract; it demotes it to draft. `app/scripts/sync-data.mjs` pointed at `reqmap.py export`, which no longer exists; it now names `sync --code ..`.

## plugin `v8.29.1` — 2026-11-25

**Release v8.29.1.**

**`sync` no longer crashes on a plain pytest `assert` (ADR-0092).**

- A consumer repo with plain pytest tests crashed `sync` with `AttributeError: 'Assert' object has no attribute 'func'`. `_assertions` returns `ast.Assert` and `ast.Call` nodes and `_constant` handles both, but `_self_equal` read `.func` off every node; it was reached whenever a tagged test's assertions were all bare `assert` and not all constants. `_self_equal` now returns False for anything that is not a call. A regression test (`assert f(1) == 2` is judged, `assert True` is named) failed with that traceback before the fix. Engine change: `MAP_ENGINE_VERSION` is `2026-11-25`.

**The directory edition stops drifting from `plugin-full/`.**

- `plugin-full/.../references/bugs.md` lacked the bullet telling a reporter to write the broken requirement's id in `--source` or `--why` (ADR-0083, commit `dbaf283`); it had landed only in `plugin/` before the engine moved to `plugin-full/`. Restored.
- `plugin/.../references/assistant-steps.md` lacked `plugin-full`'s paragraph for assistants with no question tool (lettered `a)`-`d)` options, `(default)` marker, never applied unanswered). Refreshed.
- New `scripts/sync_directory_edition.py [--check]` keeps the five copied pages (`ci.md`, `triage.md`, `prose-buckets.md`, `assistant-steps.md`, `bugs.md`) byte-equal; `workflow.md`, the quality-review `SKILL.md` and `manual-mode.md` differ by design and are never touched. `check_versions.py` compared only the version field, so nothing caught either gap above. Wired into the `gate-and-tests` CI job (with `test_sync_directory_edition.py`) and `.githooks/pre-commit`; `plugin/README.md` names the command.

## plugin `v8.29.0` — 2026-11-23

**Release v8.29.0.**

**Every list page prints, and Bugs and Questions export a spreadsheet.**

- Questions, Audit, Health and Design gain Export PDF, as Bugs had; a requirement in the Explorer has a PDF button beside its status and layer badges. The printed sheet keeps the page's own look (badges, cards, colours) under a header naming the tool, the repository, the title, the date and the page's facts, and prints on the Paper theme whatever the screen shows, putting the screen's theme back afterwards. The Bugs report becomes a card per bug with its priority badge. REQ-VIEWER-1151
- Bugs and Questions gain Export XLSX: Bugs as priority (`P2 - Medium`), requirement, description (the title, then why); Questions as priority, requirement, question, answer options. A `clarify` question's answer column is its suggested fix; a Verify-intent question's is read from an `Options:` list or `(a) … (b) …` in its text, else left empty. The workbook is written in the browser with no library: one sheet, bold frozen header, filter on. REQ-VIEWER-1152
- Viewer only: the engine is unchanged. The two requirements are drafts under ARCH-VIEWER-007.

## plugin `v8.28.0` — 2026-11-22

**Release v8.28.0.**

**`.mcp.json` works in every client that reads it (ADR-0096).**

- `init` wrote `.mcp.json` with every path under `${CLAUDE_PROJECT_DIR:-.}`, Claude Code's own expansion. Copilot CLI and VS Code's Copilot read the same file and are not known to expand it, so the server could fail to start there or show up twice. The file now holds relative paths (`./scripts/reqmap.py mcp --root .`) and no variable; the server already resolves them against `CLAUDE_PROJECT_DIR` when a client sets it, else against the directory it starts in. `.vscode/mcp.json` keeps `${workspaceFolder}`. A test starts the seeded entry in the repository root with no `CLAUDE_PROJECT_DIR` and lists its tools. REQ-MCPSEED-1029
- This repository's own `.mcp.json` and the example in `docs/integrations.md` follow.
- An existing `.mcp.json` is still never edited: a consumer seeded before keeps the variable until it rewrites the file.
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-22.5`.

**The design record is clean: 158 of 158 source files (ADR-0095).**

- The 25 design candidates `sync` named (88% of files clean) are cleared by naming steps, not by exemptions: long functions give up their steps, deep nesting becomes an early `continue` or a generator, a long parameter list becomes the object its values already form, and a long file is split where it already divides. `gate --risk` reads `Design pass-rate: 100%`.
- In the viewer: the Report's tables move to `views/report/ReportSections.jsx` and its sections take one `ctx`; the Romanian tables move to `i18n.ro.js`, as German already had its own file; every translation line fits 120 columns; the plan's smoke checks split into `plan.jsx` and `plan-notes.jsx`; `BugsPanel`, `ShippedBand`, `QuestionPanel`, `ProblemTabBar`, `VersionNote` and `PickedNote` are shortened. Nothing a reader sees changes.
- In the engine: `reqmap.py`'s `main` and `_dispatch_sync` lose their steps, and what a passing `sync` rebuilds moves to `reqmap_engine/synctail.py`; `apply_config`, `bugs._parse`, `bracedefs._blocks`, `customtrace.validate_sources`, `draftquestions._py_signals`, `candidates._build_candidates` and `mcp._param` are split or flattened. Output and flags are unchanged.
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-22.4`. The core is 7,168 logical lines; `CORE_LOGICAL_BUDGET` moves to 7,500 by the maintainer's decision (ADR-0095).

**Every draft is confirmed; requirement health 100/100.**

- The 20 drafts left after the 2026-11-21 read are confirmed, and `gate --full --strict` passes with them: `gate --risk` now reads `Nothing pending`.
- Thirteen code-level requirements tested only `@integration` (RM010) gain a `@unit` link: the tests that already call the engine directly are tagged as such, and REQ-BUGS-1118, 1120, 1128, 1129, 1149, REQ-CHECK-1135, REQ-MAPSTAMP-1124 and 1125 gain unit tests. REQ-SCAN-1136's tests call `scan_members` directly and are relabelled `@unit`.
- Three requirements with more than 7 cases are split, each moved criterion going to the child that owns it: REQ-BUGS-1116 → REQ-BUGS-1148 (a file's heading and skipped sections), REQ-BUGS-1119 → REQ-BUGS-1149 (`sync --bug` refusals), REQ-BUGS-1127 → REQ-BUGS-1150 (`sync --fix` refusals). The tests' `verifies:` tags follow their cases.
- ARCH-MAPSTAMP-079 gains its code, its tests and two cases; REQ-CHECK-1135 gains a third case.
- ARCH-BUGS-078, REQ-CHECK-1133 and REQ-VIEWER-1145 keep one capability across several directories, exempted from `file-spread` with the reason in their Context.
- `scripts/bundle_skill_engine.py` and its test are tagged to ARCH-SELFGATE-039; `docs/copilot-audit.md` joins the prose pages the scan skips.
- The plan keeps only what is open: the shipped MCP-server bar, the done licence line and the shipped CSV/JSON item go, and so does the outside-evaluator item, by the maintainer's decision. The two Next items with no bar get dates.
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-22.3` (tags only).

**JS and TS strings are not tags (ADR-0094).**

- The scan blanks the content of quoted strings, template literals and regex literals in `.js`, `.jsx`, `.ts`, `.tsx`, `.mjs` and `.cjs` files, as it already did for Python strings; `//` and `/* */` comments are read as before. `retire --delete` no longer cuts a tag's text out of a JS/TS string. A template literal is blanked to the end of its line only, so a backtick in a regex literal cannot hide the tags below it. On this repository the member set is unchanged. REQ-SCAN-992 REQ-RETIRE-1130
- A JSON source row whose contract is a list and has no title takes the list's first item as its title; it used to take the list's Python text (`['A refund goes to the card.', ...]`). REQ-CUSTOMTRACE-1138
- The three determinism tests (binding hash, `review`, `clarify`) compare two interpreters with different `PYTHONHASHSEED` values instead of one call with itself, which `gate --risk` named as tests that cannot fail.
- `TOTAL_LINE_CEILING` moves from 21,000 to 23,000 by the maintainer's decision.
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-22.2`. The core rises to 7,139 logical lines (ADR-0094).

## plugin `v8.27.0` — 2026-11-22

**Release v8.27.0.**

**C and C++ tests that cannot fail are named too (ADR-0093).**

- The `Tests that cannot fail` bucket, `trace.vacuous` and the Report now read C and C++ tests as well as Python: a GoogleTest (`TEST`, `TEST_F`, `TEST_P`, `TYPED_TEST*`), Catch2 (`TEST_CASE`, `SCENARIO`), CppUTest (`TEST`) or Unity (`test*`) test that a `// verifies:` tag sits in or directly above is named when it asserts nothing, only a constant (`EXPECT_TRUE(true)`), or only an `EQ`/`EQUAL` macro whose two arguments are the same (`EXPECT_EQ(f(x), f(x))`). A same-file helper that asserts, or a call named `check_*`/`expect_*`/`verify_*`, counts as an assertion; comments and strings are blanked first. REQ-TESTGAPS-1147
- The bodies come from the C/C++ brace reader of ADR-0089, loaded only when a tag sits outside Python; a file whose braces do not balance is skipped.
- Confirmed after a clause-by-clause read against the code and tests.
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-22.1`. The core rises to 7,132 logical lines (ADR-0093); 20,995 physical lines in 89 files, 5 under the ceiling.

**The worklist and the map name tagged tests that cannot fail (ADR-0092).**

- A `# verifies:` tag closed its case whatever the test under it did. `next` (`gate --risk`) now prints a `Tests that cannot fail` bucket: each Python `test*` function a tag sits in or directly above that asserts nothing, asserts only a constant, or only compares an expression with itself, with its file, line and the cases it closes. A call to a same-file helper that asserts counts as an assertion; a function not named `test*` and other languages are not judged. Here it names 3 tests, each an `assertEqual(f(x), f(x))` determinism check. REQ-TESTGAPS-1146
- `sync` writes the same list as `trace.vacuous` in `_map.json`, outside the freshness comparison. The Report counts it in Results in numbers, lists it under Problem types, recommends a fix, and exports it in the Markdown. A map without it reads `not measured`. REQ-TESTGAPS-1146
- A requirement with no negative case was measured and left out: read from the shape of the assertions it went from 58 to 15 requirements after one rule changed, and still named a test that feeds a broken corpus. ADR-0092 records why.
- Confirmed after a clause-by-clause read against the code and tests.
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-22`. The core rises to 7,129 logical lines (ADR-0092); 20,897 physical lines in 88 files.

**The trace block counts the same files on every checkout.**

- `coverage` in the map's `trace` block counted every file the tag scan reads, prose included, and files git ignores. A local copy holding documents kept in `.git/info/exclude` wrote different numbers into the committed `_map.json` than CI did (298 code files against 291 here). It now skips prose (`.md`, `.html`) and whatever git ignores, the same set the coverage ratio skips. Here `code_files` falls from 291 to 190: about a hundred documents were being counted as code. REQ-MAP-1144
- The member lock is read in one place in `tracecover.py`; the core shrinks and its budget moves down with it.
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-21.8`.

**The Report reads an audit, and the map carries the trace's reach (ADR-0091).**

- `sync` writes a `trace` block in `_map.json`: the share of code files with a tag and of production files the drift lock watches; for each requirement with code and no `tested-by:`, a suggestion by tier (A: a test paired by name already names it; B: paired by name only; C: none found); duplicates and confirmed requirements with no clause; and, with `DESIGN_RULES` in `_config.json`, each local design rule's hits with file and line. Advice only: the gate's freshness check neither computes nor compares it. REQ-MAP-1144
- The Report page shows the audit session (read out of planned, agreement and precision), counts the audit's findings (`Observed (audit, KIND)`) by kind and no longer lists them as questions, shows the trace block, opens each list from a chip, and downloads as Markdown beside the PDF. New recommendations follow from each. REQ-VIEWER-1145
- The Report reads as a document: a title with the build stamp, a numbered contents list that marks the section in view, key numbers as tiles, the main conclusions with chips, Results in numbers as an indicator and value table, and a seventh section, Deliverables, naming the files the report and the audit leave in the repository. A date, branch or engine the map does not carry is left out instead of reading `not measured`. REQ-VIEWER-1139 REQ-VIEWER-1145
- Both requirements are drafts until they are read.
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-21.7`. The core rises to 7,062 logical lines (ADR-0091); 20,772 physical lines in 87 files.

**The viewer speaks German.**

- `DE` joins `EN` and `RO` in the language switch, translating the viewer's own text (241 strings) and the command descriptions; dates follow the language. `P4`'s name, `minor`, was missing from the Romanian table and is added to both. Requirement text and engine words (`confirmed`, `draft`, the gate's severities) stay as written. REQ-VIEWER-943
- `MAP_LANGUAGE` accepts `de`, so a repository can open its map in German. REQ-MAPSTAMP-1125
- The Bugs tab has a legend under the priority chips: `P0` critical, `P1` high, `P2` medium, `P3` low, `P4` minor, in the colours the rows use, and `*` for a priority an assistant estimated and no user has confirmed yet. REQ-BUGS-1121
- Every bundled language must translate the same strings: a smoke check fails when one table names a string the other does not.

**Six more drafts are confirmed, each read clause by clause against its code and tests.**

- REQ-BUGS-1122, REQ-BUGS-1123, REQ-CUSTOMTRACE-1137, REQ-INIT-1132, REQ-MAP-1144 and REQ-MEMBERDRIFT-1134. Every clause was traced to the code that does it and every case to a test that asserts it; confirming them adds nothing to `gate --full --strict`.
- Two drafts passed the gate but not the read, and stay drafts. REQ-CUSTOMTRACE-1138: a JSON row whose contract is a list and has no title gets the list's Python text as its title. REQ-RETIRE-1130: "a tag's text inside a string literal stays" holds for Python only; in JavaScript or TypeScript the scanner reads such a literal as a tag, and `retire --delete` cuts it.
- The other 18 drafts stay drafts for what the strict gate reports once they are confirmed: a code-level requirement tested only `@integration` (RM010, 13 of them), more than 7 cases, fewer than 3, or code spread over 3+ directories. ARCH-MAPSTAMP-079 has no code of its own (RM006).
- Health goes from 93 to 94: 329 of 349 requirements green.

**Six requirements are confirmed.**

- REQ-VIEWER-1139 (the Report page) and REQ-BUGS-1121 (the Bugs tab, with Expand/Collapse all) were read and confirmed.
- REQ-MEMBERDRIFT-1140, REQ-CANDIDATES-1141, REQ-EXTRACT-1142 and REQ-RULES-1143 were read and confirmed. REQ-RULES-1143 gains a `@unit` test of its claim grammar and definition reader beside the `@integration` one, as a confirmed code-level requirement needs.

## plugin `v8.26.0` — 2026-11-21

**Release v8.26.0.**

**The Bugs tab opens or closes every module at once.**

- `Expand all` sits at the right of the priority chips, under `Export PDF`, which moves to the right of the bar; once every group is open it reads `Collapse all`. Searching or picking a priority still opens the groups it narrows to. REQ-BUGS-1121
- Viewer-only change; the engine does not change.

**C and C++ in an audit: tests, draft questions, stated values (ADR-0090).**

- A C/C++ test is known by GoogleTest's names (`foo_test.cc`, `foo_unittest.cc`, `foo_tests.cpp`), a `UnitTests/` or `unit_tests/` directory, or the framework it includes: GoogleTest/GoogleMock, CppUTest, Unity, Catch2, Boost.Test, cmocka, doctest. A CamelCase `FooTest.cpp` is a test, and pairs with `Foo`, only when it includes one, because `RamTest.c` is often a production self-test. REQ-CANDIDATES-1141
- `init`'s draft of a C/C++ file asks about the lines that look like accidents, inside each definition: a compared number other than 0, 1, 2, -1; a return value cast to `(void)`; a statement after an unguarded `return`/`break`/`continue`/`goto`. Unbalanced braces are said, not read as clean. REQ-EXTRACT-1142
- `RM038` (`gate --full`): a clause that gives a constant a value ("`MAX_RETRIES` is 3", "`TIMEOUT_MS` = 1,000", "`MASK` (0x10)") is compared with that name's definitions in the requirement's own code (`#define`, `NAME = v`, brace initializer, enum member), by value. A difference names both sides and asks which is right. The bare gate does not run it. REQ-RULES-1143
- All three requirements are drafts until they are read.
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-21.4`. The core rises to 6,932 logical lines (ADR-0090); 20,583 physical lines in 86 files. `csignals.py` is lazy.

**C and C++ definitions key member drift (ADR-0089).**

- A tag inside a top-level C/C++ definition, or in the comment block right above it, keys that definition in `_memberlock.json`, as Python's do since ADR-0085. A file several requirements share now has member drift per function or class instead of none. REQ-MEMBERDRIFT-1140, a draft until it is read
- The reader is narrow: comments, literals and preprocessor lines are blanked; `namespace` and `extern "C"` are read through; a class/struct/union/enum body is one definition; an overload's key carries its parameter list; braces that do not balance keep the whole-file key. It loads only for a C/C++ member (`.c .h .cc .cpp .cxx .hh .hpp .hxx .inl`).
- On the first `sync` after an upgrade a C/C++ key moves from the file to the definition; a key with no recorded hash is skipped, so no drift is reported for it.
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-21.3`. `bracedefs.py` is lazy; the span helpers move from `locks.py` to `memberspans.py`. The core rises to 6,840 logical lines (ADR-0089); 20,353 physical lines in 84 files.

**Questions have a priority, and one page reports what is open.**

- A question is High, Medium or Low. High: a `clarify` question resting on `structure`, and a Verify-intent question a person wrote. Medium: one resting on a `count`, and an `Observed` bullet. Low: one resting on `wording`. The Questions page has four tabs, All (every question, first), High, Medium and Low, and each `clarify` question is labelled with its priority; Low filters by rule. The rail still counts High and Medium. REQ-VIEWER-1101
- A Report page, last in the rail, in six sections: Summary, How it was checked, Results in numbers (bugs open, by priority and fixed; questions by priority; requirements with no `implements:`, confirmed and draft; code with no `tested-by:`; cases no `# verifies:` proves; dangling tags; drift), Problem types with the requirements behind each, the Top 10 questions (High first, then confirmed, then the most depended on) and Recommendations, one per open problem, most severe first, each with the command or edit that closes it. A count the map does not carry reads `not measured`. `Export PDF` prints it with every list in full. REQ-VIEWER-1139, a draft until it is read
- Viewer-only change; the engine does not change.

## plugin `v8.25.0` — 2026-11-21

**Release v8.25.0.**

- Retire: comments only, writes checked (ARCH-RETIRE-064)
- Read and confirm REQ-EXTRACT-1099, REQ-VIEWER-1101, REQ-DRIFT-1103 and REQ-DRIFT-1104, the four drafts v8.24.0 to v8.24.4 shipped (REQ-DRIFT-1103)
- An audit is a recorded session (ADR-0076). Done when: `sync --audit-plan` writes a seeded plan to `requirements/_audit.json` once, `gate --audit` reports each audit rate as k/n with a Wilson 95% interval and its band, `_map.html` has an Audit view, `reqmap_review` carries the review prompt, and the MCP tool set and the six verbs are unchanged (ARCH-AUDITRUN-076)
- clarify knows failure words beyond its list (ARCH-CLARIFY-062)
- The map's release history reads the same on a branch and on its merge. Done when: a release's `first_commit` does not change when its branch is merged, so a pull request's gate and the branch's agree on map freshness (PR #405 failed on it) (ARCH-MAP-007)
- MCP docs count the tools a client sees (ARCH-MCP-073)
- The viewer makes no network request (ARCH-VIEWER-007)
- A repository describes its own trace convention (ADR-0077). Done when: `_config.json` can set extra tag forms (`TRACE_TAGS`), test-file globs (`TEST_FILE_PATTERNS`) and requirement sources kept as text, HTML or Markdown (`REQUIREMENT_SOURCES`), a repository written only in such a convention is read by the gate, and with no config the module is never loaded (ARCH-CUSTOMTRACE-077)

**The requirement document wraps long text cleanly.**

- The `depends on` list wraps only between ids: a line used to be able to start with the comma of the previous id, because each id is a button and the bare `, ` before it was a break point. Each id and its comma now sit in one unbreakable item; the last has no comma.
- A title holding one long unbreakable token (a camelCase signal name, a path) wraps inside the sheet instead of running past its edge; the breadcrumb does the same. Viewer-only change; the engine does not change.

**The skill takes "check these folders against those requirements" as one request.**

- A seventh action, `check`, in the `requirement-manager` skill (`references/check-existing.md`): read the code folder, the requirements and the output folder from the request, refuse an output folder inside the code, write the folder's `_config.json` only when absent (otherwise show the change and ask), run `sync` and `gate --risk` with today's flags, print the absolute `_map.html` path, and end with the person's own steps. No engine change.
- Questions relayed without a question tool (Copilot and most other assistants) come as `a)` to `d)` with the recommended one marked `(default)`; the default is never applied without the person's answer.

**Requirements kept as CSV rows or a JSON list (ADR-0088).**

- `REQUIREMENT_SOURCES` takes `format: csv` and `format: json` with a `fields` map (`id` required; `title`, `contract`, `cases`, `status`, `depends_on`, `satisfies`). A CSV loses its byte-order mark and takes a `delimiter`; a JSON source is a list or one under `items`. A row with no id is a problem; the rest are read. REQ-CUSTOMTRACE-1138
- Rows marked structural (`fields.structural: {field, values}`) are layer `aggregate`, exempt from code and tests; more than half of a file marked so is reported. YAML stays parked.
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-21.2`. The new `sourcerows.py` is lazy; the core does not change.

**A requirement source can read from the repository (ADR-0087).**

- A `REQUIREMENT_SOURCES` entry takes `"root": "repo"`: its glob is read from the repository holding the code root (the nearest folder with `.git`), so checking one folder with `--code` still finds requirements kept in `specs/`. Without `root` nothing changes. A glob that matches only from the repository is reported with that hint, never read silently. REQ-CUSTOMTRACE-1137
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-21.1`. The core does not change; `customtrace.py` stays lazy.

**A guide: check an existing repository with GitHub Copilot.**

- `docs/copilot-audit.md` walks a repository that already has its requirements and tags: install the skill where Copilot reads it, declare where the requirements are, `sync`, read the map, keep checking every change, audit what the engine cannot see, and let Copilot run it over MCP. Every command in it was run as written on a scratch repository. It says which difference is found by the engine and which only by the audit, and which steps stay the person's.

**A copied engine is not scanned (ADR-0086).**

- A skill installed where an assistant reads it (`.github/skills`, `.agents/skills`, `.claude/skills`) carries the engine, whose tags name this repository's requirements: the repository's gate failed with about 290 dangling tags. In a directory holding `reqmap.py` beside `reqmap_engine/`, the scan now skips the engine and its viewer, whatever `.reqmapignore` says; the directory's other files are scanned as before. REQ-SCAN-1136
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-21`. The core rises to 6,828 logical lines. The physical ceiling moves from 20,000 to 21,000 by the maintainer's decision (ADR-0086); the total is 20,000.

**Drift holds on a repository that already has its requirements and tags (ADR-0085).**

- A tag on the comment line right above a Python function (or above its decorators) now keys that function in the member lock. Such a tag used to fall back to the whole file, and a file several requirements share was dropped, so a changed function was never reported. REQ-MEMBERDRIFT-1134
- A confirmed requirement read from a text or HTML source, edited, used to be absorbed by the next `sync`: it could not be set back to draft, and the lock advanced anyway. Its baseline is now kept and the gate reports the drift until `sync --accept-drift`. REQ-CHECK-1135
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-20.4`. The core rises to 6,825 logical lines; the physical total stays under 20,000.

**The map is written when the gate fails.**

- `sync` writes the map whatever the gate's verdict and keeps the gate's exit code, so a first check of an existing repository, which fails, can be read. On a failing gate only the map is rebuilt; the findings digest, the site page and the advisories wait for a passing one. REQ-CHECK-1133
- The message no longer tells you to run `map`, a verb that no longer exists.
- The map's health record carries the gate's link-sync error lines (`gate_error_lines`), and the Problems page shows a tag that names no requirement as an error, counted in the build-blocking banner. REQ-CHECK-1133
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-20.3`. The core does not grow: the map call moved out of the success branch.

**Text stays inside its box in the Explorer.**

- A tree row keeps its id and title in one block that wraps: the title stays beside the id while it has room for a few words, drops under it otherwise (it was squeezed to one letter), and shows in full on hover. A long id breaks at a hyphen instead of pushing the clause count out of the pane.
- The tree pane is at least 380 px wide (30%), so the longest ids fit on one line.
- In the neighbourhood graph the selected requirement's card is centred, and a long word in a card's title or id wraps inside the card.
- A breadcrumb that wraps is left-aligned, not centred.

**What Copilot reads, per surface, and the rules `init` prints for it (ADR-0084).**

- `init` ends by printing four rules to paste into `.github/copilot-instructions.md` or `AGENTS.md`: run `gate --full` before finishing, read a requirement with `gate --show` first, tag code and tests, a person confirms. Each command names the engine the repository runs, no line reads as a tag, and `init` writes neither file. REQ-INIT-1132
- `docs/integrations.md` gains a GitHub Copilot section: for each surface, where it reads the skill, the MCP server and its instructions, and what runs the gate. The server's start directory and `${CLAUDE_PLUGIN_ROOT}` in `SKILL.md` are marked not observed until a Copilot client is run against them.
- The skill's `references/mcp.md` says resources are listed by Claude Code and Visual Studio, and that elsewhere the assistant calls `reqmap_show`.
- `docs/integrations.md` says no Copilot surface reads `tool_definition.json`; the file stays.
- ROADMAP's licence line names Apache-2.0 and ADR-0069.
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-20.2`. `init.py` is lazy, so the core does not grow.

**A requirement shows the open bugs that name it (ADR-0083).**

- A bug names a requirement by writing its id whole in the title, where, why or source; no new column. `_map.json` gives each bug `reqs`. REQ-BUGS-1131
- `gate --show ID` lists the open bugs that name `ID` under `Open bugs`, highest priority first, and its `--json` carries them as `bugs`. A bug in the register is not listed. REQ-BUGS-1131
- A requirement's page in the map lists them too (`Buguri deschise` in Romanian). REQ-BUGS-1131
- The gate's verdict does not move: an open bug, of any priority, still adds no finding. The warning for a confirmed requirement with an open P0 or P1 was considered and not added (ADR-0083).
- `bugreqs.py` stays lazy; the core rises to 6,814 logical lines for the two call sites in `show.py`.

**A retirement that fails says so, and the map loads nothing from the network.**

- `retire --delete --apply` reports `applied` only when the tags, the block and the lock entries are all gone. A member file it cannot read or write, or a block it cannot remove, fails the step with exit 1 and leaves the requirement and its lock entries in place; the message goes to stderr, so `--json` stays a document. REQ-RETIRE-1130
- A failed step stops a batch, so the base of a consumer whose retirement failed is not retired. REQ-RETIRE-1130
- The tag strip cuts only what the scanner reads as a tag: a tag's text in a string literal, a fenced example or a backtick span stays. A line that held only `<!-- implements: X -->` is removed instead of left as `<!-- -->`. REQ-RETIRE-1130
- `clarify`'s default failure words gain " fault", "defect" and "degraded". " fault" carries a leading space because the match is a substring and "default" is not a failure path; on this corpus the count of `no-failure-case` questions is unchanged (16).
- `_map_viewer.html` no longer links three Google web fonts no style used; the viewer already set system fonts only.
- `docs/commands.md` and `docs/integrations.md` say eleven read-only MCP tools, and two writing ones behind `--allow-writes`. The skill's `references/mcp.md` no longer names `reqmap_new` nor promises that no client asks before a call.
- CI measures the engine budget on every pull request, as ADR-0053 says it does. Only a release is blocked by it (ADR-0046).
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-20`. The core stays at 6,810 logical lines.

**A fixed bug leaves the list for a register (ADR-0082).**

- `sync --fix ID` moves a row to `requirements/bugs/_fixed.md` with its found and fixed dates, version and commit. `--note` closes without a fix. REQ-BUGS-1127
- A `Fixes-bug: ID` commit trailer closes the bug on the next `sync`, with that commit's SHA, date and version. `BUG_FIX_TRAILERS` renames it. REQ-BUGS-1128
- `sync --bug` and the page write into the module's existing file, in its columns, under its priority's section, and a number is never given twice. A title the module already holds needs `--force`. REQ-BUGS-1126
- `_map.json` gains `bugs_fixed` and, for a repository's own format, `bug_format`. The Bugs tab gains a Fixed view with found against fixed by week and the median days to fix by priority, and the export a section of the last 30 days. REQ-BUGS-1129
- Fixed lists its rows only for a chosen week or a search, and the tab's lists come in pages of 25. REQ-BUGS-1129

**Known bugs are listed by module, on the map and from the command line (ADR-0080).**

- `requirements/bugs/<module>.md` holds a repository's bugs: a heading that names the module, and a table of `ID`, `Bug`, `Priority`, `Date`, `Where`, `Why it matters`, `Source`. REQ-BUGS-1116
- `BUG_SOURCES` in `_config.json` names files a repository already keeps, and `BUG_COLUMNS` names their columns. They are read and never written. REQ-BUGS-1117
- `sync` carries both in `_map.json` under `bugs`. With neither, `bugs.py` is not imported and the map has no `bugs` key. REQ-BUGS-1117
- A row that cannot be read is an `INPUT:bugs` warning, an error under `--strict`. An open bug of any priority adds no finding, and bugs reach no lock. REQ-BUGS-1118
- `sync --bug TITLE --module M` (`--prio`, `--date`, `--where`, `--why`, `--source`) adds one row instead of syncing, and `ask --bugs` (`--module`, `--prio`, `--json`) lists them. The verbs stay six. REQ-BUGS-1119, REQ-BUGS-1120
- The skill's `references/bugs.md` makes an assistant the usual way to add a bug: check the list, check the code, add it with `--prio P2*`. The `*` marks an estimate until a person edits the row. REQ-BUGS-1119
- Problems gains a Bugs tab (Buguri in Romanian): bugs grouped by module, with the date under the priority, priority chips and a search. REQ-BUGS-1121
- The tab adds a bug. With the File System Access API the row goes into the module's file in a folder the reader picks; elsewhere the form prints the `sync --bug` command. REQ-BUGS-1122
- `Export PDF` in the tab prints the filtered list with every group open and every field out, through the browser's print dialog. REQ-BUGS-1123
- `BUG_SKIP_SECTIONS` is a regex on `##` headings whose tables are not open bugs (ADR-0081). REQ-BUGS-1116
- Spellings of a module that differ only in case, diacritics or punctuation are one group, under the first one read. REQ-BUGS-1117
- `ask --bugs --prio` takes a list (`P0,P1`), `--module` ignores diacritics and punctuation, and the text output ends with a total. A bug carries the line of its row, and selecting text in an open row no longer closes it. REQ-BUGS-1116, REQ-BUGS-1120, REQ-BUGS-1121
- `MAP_LANGUAGE` in `_config.json` (`en`, `ro`) sets the language the map opens in. `LANGUAGE`, retired in ADR-0047, stays ignored, and the viewer now stores a language only when a reader changes it. REQ-MAPSTAMP-1125
- The rail's footer shows the engine version, the branch and the time `_map.html` was written, so an old map in a second checkout can be told from a new one. `_map.json` carries neither of the last two. REQ-MAPSTAMP-1124
- `docs/integrations.md` says a vendored engine is extended through `_config.json`, because a refresh replaces it whole
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-02.1`. The core rises to 6,788 logical lines, and `bugs.py` stays lazy

**An audit is a recorded session: a fixed plan, one file of findings, and a report that gives every rate as k/n with its interval (ADR-0076).**

- `sync --audit-plan` (`--ranked N`, `--random N`, `--seed S`) writes `requirements/_audit.json` once: the ranked set (untested cases, then `clarify` questions, then linked files), a seeded random set of the rest, and the decision bands from `AUDIT_BANDS`. Only confirmed requirements that carry code are planned; an existing file is never replaced. REQ-AUDITRUN-1105
- Findings and decisions are edits to that file, as confirming a requirement is. A malformed entry, an id outside the plan or a second decision for one finding is an `INPUT:audit` warning in the bare gate, an error under `--strict`; the engine never rewrites the file. An `ok` nobody contradicts needs no decision. REQ-AUDITRUN-1106
- `gate --audit` gains an audit section, in text and `--json` (`audit_session`): each counter, Copilot precision, the miss rate on the random set and the agreement between runs, each as k/n with a Wilson 95% interval, and the band. A finding whose runs disagree counts as unresolved; a rate on fewer than `AUDIT_MIN_POSITIVES` cases is printed and not judged. The exit code stays the gate's. REQ-AUDITRUN-1107
- `sync` copies the section into `_map.json` under `audit`, and the viewer gains an Audit view: the plan and its seed, each requirement's state, runs and decisions, the counters and the rates. No MCP tool is added and none writes. REQ-AUDITRUN-1108
- `ask --review` (and `reqmap_review`) carries the review prompt and each requirement's place in the plan while a session is open; the skill's `references/audit.md` holds the method for an assistant. REQ-AUDITRUN-1109
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-19.1`; 18,617 physical lines in 77 files (the README says so). The core rises to 6,706 logical lines (ADR-0076); `auditrun.py` loads only while an audit runs

**A repository describes its own trace convention in `_config.json` (ADR-0077).**

- `TRACE_TAGS` adds tag forms: a regex whose first group is the id, and a role (`implements`, `tested-by`, or `auto`, which is tested-by in a test file and implements elsewhere). A configured tag is a member, can be dangling (RM001) and counts against the untagged-file report. The built-in forms stay. REQ-CUSTOMTRACE-1110
- `TEST_FILE_PATTERNS` adds globs that make a file a test file, beside the built-in convention. REQ-CUSTOMTRACE-1112
- `REQUIREMENT_SOURCES` reads requirements kept as text, HTML or Markdown, from any folders: `start` is the regex of the line a requirement starts on, each sentence is a clause, and an HTML table row reads as one line. A text or HTML requirement is not held to the Markdown format, while every link check applies; a source file is not untagged code; a source matching no file is an `INPUT:requirements` error. REQ-CUSTOMTRACE-1113
- A bad entry is an `INPUT:config` warning, an error under `--strict`. With none of the keys set nothing changes, and `customtrace.py` is never imported
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-19.2`; 18,888 physical lines in 78 files (the README says so). The core rises to 6,741 logical lines (ADR-0077)

**`clarify`'s `vague-term` stops asking about words that count or size (ADR-0078).**

- "several", "many", "various", "small" and "large" raise no question. They were 23 of the rule's 27 questions on this corpus, and 1 of 20 sampled questions was real, on "best-effort". `clarify` asks 160 questions here instead of 183. REQ-CLARIFY-1102
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-19.3`; the core stays at 6,741 logical lines

**A code draft no longer observes a signal quoted in a string, and a partial scan says what it did not look for.**

- `s = "# TODO: example"` and `t = "# noqa"` in Python, and `const text = "catch (e) {}";` in JS, each raised an `Observed at` question about a comment or handler that does not exist. A Python marker or suppression now counts only in a comment token, from `tokenize`, and none counts in a file that does not tokenize (before 3.12 an unclosed string turned the rest of its line into a comment). Elsewhere string literals are blanked before the patterns run, and comments too before an empty `catch` is looked for, so `// catch (e) {} is wrong` is prose. REQ-EXTRACT-1099
- A Python file that does not parse, and a file in a language with no parser, returned no parsed signal exactly as a clean file did. Its draft's Context now says that swallowed errors, unnamed numbers and dead code were not looked for; the generic question stays open. REQ-EXTRACT-1099
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-19.4`; 18,928 physical lines in 78 files (the README says so). The core stays at 6,741 logical lines; `draftquestions.py` loads only when `init` drafts code

**`clarify` says what its counts measure and nothing more.**

- `clause-without-case` named a number of clauses with no case, from the difference of two counts; in ADR-0075's sample that number matched the real gap in 4 of 7 real questions, because one case often proves two clauses. It now reads "There are 5 clauses and 2 cases. Does each clause have a case that proves it?" and says the check compares counts, not coverage. REQ-CLARIFY-956
- `case-monoculture` said "Every case starts from the same kind of input" while it fires at 75%. It now reads "3 of 4 Given lines open on the same word", and its suggestion says a repeated word need not be a repeated kind of input. REQ-CLARIFY-956
- The skill's `references/assistant-steps.md` quotes the new wording
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-19.5`; 18,927 physical lines in 78 files (the README says so). The core drops to 6,740 logical lines

**The real questions a sample of `clarify` found are answered in the requirements, and the one that needs a decision is asked.**

- Seven requirements gain the case their own clause already promised, each with a test: `show` with no tagged member (REQ-SHOW-918), a draft in a language with no parser (REQ-EXTRACT-851), a link outside the Description (REQ-CHECK-1035), a small or tagged docs file (REQ-DOCBUNDLE-840), a body with no quote (REQ-MAP-873), a repository with nothing to compare (REQ-VERSIONALIGN-1016) and a body with no normative section (REQ-DRIFT-841). REQ-MAP-871 and REQ-CANDIDATES-826 replace "best-effort" with the order and the patterns the code follows
- A Python file that does not parse no longer counts as clean in the design score: it is left out of `files` and the score, `design` names it on one line, `design --json` lists it under `unparsed`, and the summary record carries `unparsed` only when such a file exists, so a badge payload keeps its shape. The question was asked in REQ-DESIGN-952's Verify intent and answered there. REQ-DESIGN-952
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-19.6`; 18,938 physical lines in 78 files (the README says so). The core rises to 6,748 logical lines: the eight are the unparsed list, its key and its report line in `design_report.py`, which `sync` loads for the summary
- `clarify` asks 149 questions here instead of 160

**Choosing a question on the viewer's Questions page shows it beside the list instead of leaving the page.**

- A row opened its requirement, so the reader lost the list for every question. It now opens a panel with the requirement's id, title and status, its questions as the current tab shows them (a decision question's options on their own lines), and its Description clauses and Cases. A button opens the requirement and another closes the panel; the Problems inbox still opens a requirement from its row. REQ-VIEWER-1114
- The panel's buttons come before its questions, so a long requirement never pushes them out of sight; below 820px the panel is a sheet fixed to the bottom of the screen. Seen in a headless render at 700px, the narrow layout had put the panel under a 150-row list, where a chosen row never showed it. REQ-VIEWER-1114

**`clarify`'s word lists are a repository's to set, so a corpus written in another language is not judged by English words (ADR-0079).**

- `CLARIFY_HEDGES` and `CLARIFY_FAILURE_WORDS` are `_config.json` keys. A list set there replaces the default, as the `LINT_QUESTION_*` lists do, and is compared without regard to case; a value that is not a list of strings is reported and the default stays. Measured read-only on three consumer corpora written in Romanian, the English lists made `vague-term` 0 of 19 real and `no-failure-case` 5 of 20, mostly because cases proving a failure path in Romanian words or by status code were not recognised. REQ-CLARIFY-1115, a draft until it is read
- `case-monoculture` reads a Given's head word in any script: a word with a diacritic lost its first letters. REQ-CLARIFY-1115
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-19.7`; 18,949 physical lines in 78 files (the README says so). The core rises to 6,750 logical lines: the two are the function that builds the hedge pattern from the configured list

## plugin `v8.24.8` — 2026-11-14

**`plugin/` is now the directory edition, and the engine edition moved to `plugin-full/`.**

- The plugin directory's submission reads `plugin/` and ignores `marketplace.json`, so v8.24.7 was refused again for the engine files there. The 12 Markdown and JSON files of the directory edition now live in `plugin/`.
- The engine, its MCP mode, the pre-commit hook and the offline map viewer moved to `plugin-full/`. The engine path in this repository is now `plugin-full/scripts/reqmap.py`.
- Marketplace installs are unaffected: `requirement-manager` is still the directory edition and `requirement-manager-full` the engine edition. Plugin-cache paths go by plugin name, so they do not move.
- CI, the dev hooks, `sync_reqmap.sh`, `check/engine_staleness.py`, the root `.mcp.json` and `.vscode/mcp.json`, the packaging scripts and the docs follow the move. The Action still runs a consumer's own `scripts/reqmap.py`.
- `scripts/check_directory_edition.py` fails CI when `plugin/` gains a file the directory refuses: code, a `#!` file, runnable configuration, or anything in `.claude-plugin/` but the manifest and images. REQ-SELFGATE-1130
- `scripts/check_engine_bump.py` reads the engine across the move as renames, so the version bump is still seen.
- Engine change: `MAP_ENGINE_VERSION` is `2026-11-14`. Only the source-repo probe changed behaviour; it now looks for `plugin-full/.claude-plugin/plugin.json`.

## plugin `v8.24.7` — 2026-11-14

**The marketplace lists two plugins: `requirement-manager` is now the directory edition, and the engine edition is `requirement-manager-full`.**

- Installs of `requirement-manager` from this marketplace now receive the directory edition (`directory-plugin/`): the two skills as Markdown, the manifest and the icon, and nothing that runs. The Claude plugin directory refuses local MCP servers, scripts and hooks from organizations that are not Verified, and it reads the plugin from this entry. The skill runs a repository's vendored engine when it has one and otherwise follows `references/manual-mode.md`, which states what it cannot do
- The engine, its MCP mode, the pre-commit hook and the offline map viewer stay in `plugin/`, renamed `requirement-manager-full`. To keep them, install it: `/plugin install requirement-manager-full@requirement-manager`. An existing `requirement-manager` install updates to the directory edition and does not move to `requirement-manager-full` by itself
- `sync_reqmap.sh` refreshes the engine in the `requirement-manager-full` cache directory. `plugin/README.md`, `directory-plugin/`, `docs/integrations.md` and `docs/architecture.html` name the new install line
- `scripts/check_versions.py` also holds `directory-plugin/.claude-plugin/plugin.json` to the canonical version, `--fix` rewrites it, and its tests cover a stale directory manifest and a stale second marketplace entry
- The GitHub Action's `@v8` alias is unaffected: the major is unchanged. No engine change; `MAP_ENGINE_VERSION` stays `2026-11-02.2`
- This patch is cut outside the plan so the directory sees a new version. The engine changes listed under [Unreleased] are already on main, so installed copies receive them with this version; their notes stay there until the v8.25.0 milestone closes

## plugin `v8.24.6` — 2026-10-19

**Twelve drafts are read and confirmed, the ADOPT requirements join the V, and the gate's eight readability warnings are gone.**

- Confirmed after reading each contract against its code and tests: ARCH-ADOPT-075, REQ-WATCH-1092, REQ-PROPOSE-1093, REQ-EXTREPO-1094, REQ-SURFACE-1095, REQ-DRIFT-1103, REQ-DRIFT-1104, REQ-EXTRACT-1099, REQ-LINTCHECKS-1089, REQ-PLANVERSIONBAR-1091, REQ-VIEWER-1090 and REQ-VIEWER-1101. `gate --risk` now lists no unreviewed requirement
- ARCH-ADOPT-075 and its four children declared no `level:` and no `satisfies:`. They now sit under SYS-SHIP-108, as one architecture requirement and four code ones
- REQ-EXTREPO-1094 and REQ-SURFACE-1095 had no `implements:` member, which RM006 makes an error once they are confirmed. `--root`'s default in `cliflags.py`, the registry in `commands.py` and `pyproject.toml` now carry them. REQ-EXTREPO-1094 gains CASE-2 (`gate --strict` on the copy exits 1) and CASE-3 (`gate --root` reaches it from another directory); REQ-SURFACE-1095 moves the licence into CASE-3; ARCH-ADOPT-075 gains CASE-2, CASE-3 and an `@integration` test link
- Confirming brought two requirements under `ac-count-high` for the first time. REQ-WATCH-1092 merges CASE-4 and CASE-7, two cases of one clause (a ref git cannot read). REQ-VIEWER-1101 merges a person's and an observed question (CASE-1 and 2) and the placeholder and a deprecated requirement (CASE-3 and 9), and is renumbered to seven
- Eight readability warnings on confirmed text are reworded, with no change in behaviour: ARCH-CLARIFY-062's REQ-CLARIFY-1102 bullet and CASE-4, REQ-CONFIG-949's numeric and band clause (now three bullets), REQ-MCPTOOLS-1028 CASE-7, and REQ-PROMOTE-974's demotion and unchanged-file clauses (the latter now two bullets, without the redundant `must`). ARCH-VIEWER-007 is exempt from `file-spread`: its twelve directories are all the viewer, under `app/`
- A `ROADMAP.md` item that quoted `| req: ID` in its own text was read as a link to a requirement named `ID`, and reported as an id that does not exist and an item with no bar. It is reworded. The item asking to confirm the version-bar count is done and leaves
- `docs/case-studies.md`, `docs/stability.md`, `plugin/README.md` and `plugin/apm.yml` join the root `.reqmapignore`, beside the other prose pages and manifests
- The plan drops the item and the bar that waited for green runs in one consumer repository, and two engine comments (`gate.py`, `scan.py`) stop naming it
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-19`, for tag comments only; 18,136 physical lines in 76 files (the README says so). The core stays at 6,688 logical lines

## plugin `v8.24.5` — 2026-10-18

**`clarify` asks for a split only where `lint` warns, calls a clause-against-case count a guess, retires `number-without-unit`, and says what `sync` tracks (ADR-0075).**

- `over-scoped` compared a requirement's clauses with `LINT_AC_MAX`, the acceptance ceiling, so it asked "which of them is a separate requirement?" of 28 requirements that `lint`'s rule of the same name passes. Both now run one predicate: more than `LINT_CONTRACT_MAX` clauses and more than `LINT_AC_MAX` cases. On this corpus the 28 questions go. REQ-CLARIFY-1102 CASE-5
- `ambiguous-actor` fired on "the system" anywhere in a clause, so "the system placeholder" and a user story's "the shape of the system" were asked who acts. It now fires only when the clause opens with "It" or "The system" followed by a lower-case word, never on a name such as "The System Map". The 4 questions it asked here were all false. REQ-CLARIFY-956 CASE-6
- `sync`'s new-question report tracks only `no-contract` and `no-cases`, but REQ-CLARIFY-975 said an edit adding a vague term or a unitless number would be reported. The text now says what the code does, and CASE-7 pins that an advisory question is not reported
- A clean `clarify <ID>` points at `gate --show <ID>`, as ARCH-CLARIFY-062 CASE-1 now says (it named the retired `implement`), and a clean corpus run points at `gate --risk` instead of printing `<ID>`
- `clause-without-case` moves from basis `count` to `wording`, so it leaves the viewer's "to check" tab for Optional. Read against their cases, 7 of 20 randomly drawn questions were real and 9 were not; the number of uncovered clauses it states was right in 4 of the 7, because one case often proves two clauses. It still asks. REQ-CLARIFY-1100 CASE-4
- `number-without-unit` is retired: none of its 9 questions here was real ("at line 1", "a score of 2", "4 Mermaid code blocks"). A number asks nothing. REQ-CLARIFY-956 CASE-2; REQ-CLARIFY-1102 loses its clause about values
- `no-failure-case` asks nothing of a `layer: need`, a story with one Scenario; 9 of its 30 questions were on needs. REQ-CLARIFY-956 CASE-3
- REQ-CMDREGISTRY-1031 CASE-1 said `gate` has eleven flags; it has twelve, as the clause and the test say
- `clarify` asks 177 questions on this corpus instead of 227, all of them Optional
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-18`; 18,135 physical lines in 76 files (the README says so). The core falls to 6,688 logical lines and the budget with it (ADR-0075)

## plugin `v8.24.4` — 2026-10-17

**A confirmed contract can no longer change unseen, and an unusable baseline is named (ADR-0074).**

- `init` accepted drift without being asked: over an existing baseline it kept an edited contract `confirmed`, advanced the lock and wrote a waiver with `reason: null`. `cmd_check` no longer accepts unless the caller asks, so `init` demotes an edited confirmed contract as `sync` does and writes no waiver. REQ-PROMOTE-974 CASE-6
- The exception that keeps a confirmation when a lock hash moves under unchanged text now needs the map committed beside that lock to name an engine other than the running one. A lock committed with a contract edit it never took up used to be read as an engine upgrade. REQ-PROMOTE-974 CASE-5
- RM016 now also names a `_reqlock.json` that holds an id with no hash, and a `_memberlock.json` that is unreadable, of another schema or not `{id: {file: hash}}`. A `null` hash used to turn RM018 off, and a schema-99 member lock member drift, with nothing said; under `--strict` both are now errors. An absent baseline, first use, stays quiet. REQ-DRIFT-1103
- A waiver is no longer recorded over a `_driftlog.json` this engine cannot keep (not JSON, not an object, a newer schema, `accepted` not an object). `sync --accept-drift` used to rewrite a schema-2 log as schema 1 and drop every waiver in it. It now exits 1 with `INPUT:driftlog` and leaves the log, the lock and the status untouched. REQ-DRIFT-1104
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-17.6`; 18,150 physical lines in 76 files (the README says so). The core rises to 6,694 logical lines (ADR-0074)

## plugin `v8.24.3` — 2026-10-17

**A read-only MCP tool can no longer write, a malformed message no longer ends the server, and a bad fan-out band is reported (ADR-0073).**

- `reqmap_release_plan`, declared read-only, built `sync --json --release --apply` from `version: "--apply"`, which would have bumped the version files and written the CHANGELOG. A flag and its value are now one argument (`--release=v1.2.0`), so a value that looks like an option stays a value, and a requirement id or a version that is not one is -32602 and runs nothing. REQ-MCPTOOLS-1028 CASE-7, ARCH-MCP-073 CASE-5 (a read-only call leaves a real workspace byte-identical)
- A `method` that is not text, `params` or `arguments` that are not objects each ended the server with a traceback; they are now -32600 or -32602, and a call that raises is -32603. The server keeps reading after each. REQ-MCPPROTOCOL-1027 CASE-3 and CASE-5
- A `LINT_FANOUT_BANDS` entry that is not `[low, high]` (`high` a whole number, `low` one or null, no more than `high`) crashed the lint or was accepted as a band nothing fits. It is now named on stderr, shown as an `INPUT:config` warning (an error under `--strict`) and leaves that level on its default. REQ-CONFIG-949 CASE-6
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-17.5`; 18,056 physical lines in 76 files (the README says so). The core rises to 6,644 logical lines (ADR-0073)

## plugin `v8.24.2` — 2026-10-17

**`clarify` retires `unbounded-quantity` (ADR-0072).**

- The rule asked for an upper bound wherever a clause said "all", "every" or "any". Read one by one, 1 of 20 randomly drawn questions was real; the other 19 ranged over a finite set the engine owns ("every candidate", "on every push to `main`") or were a negation or a remainder ("any other value"). It was 192 of the 427 questions `clarify` asked
- The words now ask nothing. REQ-CLARIFY-1102 says so with CASE-4, and REQ-CLARIFY-956 no longer lists the rule. On this corpus `clarify` asks 235 questions: 129 to check and 106 optional, down from 298
- The one real question, REQ-SIMILAR-923's unbounded pair list, can be asked by hand in its Verify intent
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-17.4`; 18,017 physical lines in 76 files (the README says so). The core falls to 6,637 logical lines and the budget with it (ADR-0072)

## plugin `v8.24.1` — 2026-10-17

**`clarify` stops asking about values and handed-on clauses (ADR-0071).**

- A number inside a code span, a date, a version, a code point, and the number after "default" or an exit-code phrase ("exits with code 0", "the exit code stays 0") no longer ask for a unit. A unit may follow a hyphen or a plus sign (`12-character`, `3+ letters`), `50,000` is one number, and the unit list gains words, letters, columns, blocks, cases, members, dependents and requirements. `number-without-unit` falls from 47 questions to 9 on this corpus
- A hedge counts only as a whole word outside a code span, and "how many" is not a hedge. `vague-term` falls from 46 to 26
- A clause that ends by naming another requirement (`… [[ID]]`) hands its cases to it, so neither `clause-without-case` nor `over-scoped` counts it: 115 → 98 and 36 → 29
- On the 323 requirements this change found, `clarify` asks 425 questions instead of 507: 127 to check, 298 optional. REQ-CLARIFY-1102 says so, with three cases
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-17.3`; 18,025 physical lines in 76 files (the README says so). The core rises to 6,640 logical lines (ADR-0071)

## plugin `v8.24.0` — 2026-10-17

**Questions get a page of their own, and a code draft asks about the lines it found (ADR-0070).**

- A code draft written by `init` asks one Verify-intent question per line where the scan finds a signal, naming `file:line` and the code on it: a `TODO`/`FIXME`/`HACK`/`XXX` marker inside a comment, a suppression (`noqa`, `type: ignore`, `eslint-disable`, `@ts-ignore`, `NOLINT`) and an empty `catch` in every language; in Python, also an `except` that only passes or returns nothing, a number other than -1/0/1/2 in a comparison or keyword argument, and a statement after an unconditional exit. At most eight per file, the rest counted under Context. A file with no signal keeps the generic question it always had. REQ-EXTRACT-1099
- `_map.json` carries every `clarify` question per node (`clarify`: rule, severity, basis, where, quote, question, suggest), computed by the same function the CLI runs. REQ-CLARIFY-1100
- A deprecated requirement asks nothing: `clarify` returns no question for it, and the Questions page skips its Verify-intent bullets too. That removes 21 questions from 7 deprecated requirements. REQ-CLARIFY-956 CASE-7, REQ-VIEWER-1101 CASE-9
- Every `clarify` question names the basis its rule rests on: `structure` when a section is absent (`no-contract`, `no-cases`), `count` when two numbers disagree (`clause-without-case`, `over-scoped`), `wording` when a word on a list matched (the other six rules). `clarify` prints it beside the rule. In a sample of four questions per rule on this corpus, most `wording` questions were false positives. REQ-CLARIFY-1100
- The viewer has a Questions page in the Workspace rail, below Commands, with one tab per kind of question, in the tab bar Problems uses: All, Must fix (only while a section is missing), Asked by a person, Observed in code, one tab per `clarify` rule resting on a count (Clause without case, Over-scoped), and Optional. A requirement's questions are ordered by basis and marked `structure` red as "must fix", `count` amber as "to check" and `wording` grey as "optional". All leaves Optional out, and the rail shows All's count like every other entry's: 158 on this corpus, with 367 more on the Optional tab, filterable by rule. Problems loses its Questions tab. REQ-VIEWER-1101 supersedes REQ-VIEWER-966, now deprecated; ADR-0070 supersedes ADR-0028
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-17.2`; 18,000 physical lines in 76 files (the README says so). The core rises to 6,638 logical lines (ADR-0070): four for the map export, three for the rule-to-basis table and the deprecated check, two for the call into `draftquestions.py`, which is imported at call time and stays out of the core

## plugin `v8.23.3` — 2026-10-15

**RM036 reads an id with the same pattern as the tag scan.**

- `wikilinks.py` builds its `[[ID]]` pattern from `tags._ID_PAT` instead of a hand-kept copy of the same id shape, so RM036 and the tag scan cannot disagree on what an id is. The pattern is unchanged character for character. The single-use code-span pattern is inlined at its one call, so the import costs no logical line
- `docs/commands.md`: the scan recipe puts the shared flags in one variable, so no line in the section exceeds 100 columns
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-15.1`; 17,834 physical lines in 75 files (the README says so), the core unchanged at 6,629 logical lines

## plugin `v8.23.2` — 2026-10-15

**A GoogleTest suite counts as a test.**

- RM012 warned "contains no test function" on every C++ `tested-by` link, because no pattern matched a GoogleTest macro. `_DEF_TEST_RE` now also matches `TEST(`, `TEST_F(`, `TEST_P(`, `TYPED_TEST(` and `TYPED_TEST_P(`, case-sensitively and as a whole word, so `self_test(` and `MY_TEST(` still do not count. `MOCK_METHOD` is left out on purpose: a mock-only header is a helper, not a test
- The pattern joins the unguarded markers, like Go's `func TestX(`, rather than getting an extension guard of its own like JS `it(`: the guard cost four logical lines over the core budget, and the shape is distinctive enough that REQ-TESTLINK-931's accepted lexical false positive covers it
- REQ-TESTLINK-932 says so, with CASE-5 (each macro passes) and CASE-6 (a mock-only header and a lowercase `test(` call fail); ARCH-TESTLINK-018 names GoogleTest
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-15`; 17,834 physical lines in 75 files (the README says so), the core unchanged at 6,629 logical lines

## plugin `v8.23.1` — 2026-10-13

**Release spans no longer depend on the checked-out branch.**

- `history._spans_from_git` walked `git log --first-parent` from HEAD. On a branch that merged the default branch, the newest release tag is the merge's second parent, so HEAD's first-parent line never reached it and that release fell back to its changelog date. The map committed on the branch then disagreed with the one CI recomputes on the PR's merge commit, and `gate` failed map freshness ("map is stale: _map.json") although the branch was in sync. The walk now starts at the tags (`--tags`); on a history whose tags all sit on the default branch the spans are unchanged
- REQ-HISTORY-1003 says so, and its CASE-7 now covers a branch that merged main, verified by a real-git test that it gives the same spans as main itself
- Engine change: `MAP_ENGINE_VERSION` is `2026-10-13.1`; 17,832 physical lines in 75 files (the README says so), the core unchanged at 6,629 logical lines

## plugin `v8.23.0` — 2026-10-13

**The licence is Apache 2.0 (ADR-0069).**

- `LICENSE` holds the Apache License 2.0; `pyproject.toml`, `plugin.json` and `apm.yml` say `Apache-2.0`, and ARCH-ADOPT-075's package-metadata clause names it. ADR-0066 (MIT) is superseded: the engine ships inside other plugins by the same author that moved to Apache 2.0, and Apache 2.0 adds the express patent grant ADR-0066 named as its revisit condition
- Releases up to v8.22.4 stay under MIT. Contributions from this version on are under Apache 2.0
- No engine change: `MAP_ENGINE_VERSION` is unchanged

## plugin `v8.22.4` — 2026-10-12

**The README names the environment variables the engine reads.**

- `plugin/README.md` lists the four: `REQMAP_EXTRA_CODE_EXTS`, `REQMAP_REPO`, `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PROJECT_DIR`, none a secret, and says the pre-commit hook runs `"$PY" -X utf8 scripts/reqmap.py gate` locally. A directory scan reads those two together as a credential leaving the machine in two steps; the README is where a reviewer looks for what each one does
- No engine change: `MAP_ENGINE_VERSION` is unchanged

## plugin `v8.22.3` — 2026-10-12

**The plugin has an icon, and its README says why two files may look like a credential and minified code.**

- `plugin/.claude-plugin/icon.png` (1024 x 1024, 57 KiB): a smiling requirement card, its nose a check, above three code members, in the viewer's accent colour. A directory listing takes its icon from the first submission and does not change it afterwards, so it is committed before one
- `plugin/README.md` explains `github.token` in the release-workflow template inside `release.py`, and that `_map_viewer.html` is the built viewer whose source is `app/`. A directory scan reads both as findings; the README is where a reviewer looks
- No engine change: `MAP_ENGINE_VERSION` is unchanged

## plugin `v8.22.2` — 2026-10-12

**The plugin folder has its own README, and `plugin.json` names a homepage.**

- `plugin/README.md` says what the plugin runs, reads, writes and sends. A plugin directory reads the README in the plugin folder, which is `plugin/`, not the repository's front page, and an installer gets only that folder
- `plugin.json` gains `homepage`, and `repository` takes the repository's real capitalisation
- No engine change: `MAP_ENGINE_VERSION` is unchanged

## plugin `v8.22.1` — 2026-10-12

**An APM install of `requirement-manager` has an engine to seed.**

- `plugin/skills/requirement-manager/scripts/` holds `reqmap.py`, `reqmap_engine/` and `_map_viewer.html`, laid out as under `plugin/scripts/`. v8.22.0's APM install copied only `skills/<name>/`, so the skill's seeding commands pointed at files that were not there. `REQMAP_PLUGIN_ROOT` may name the plugin or the skill, and `SKILL.md` says so (ADR-0068)
- The copy is generated by `scripts/bundle_skill_engine.py`, committed, and compared byte for byte by CI and the dev hook, the trade ADR-0005 makes for the viewer. Both `.reqmapignore` files exclude it, so no member is counted twice; the gate's member count is unchanged
- No engine code change: `MAP_ENGINE_VERSION` is unchanged

## plugin `v8.22.0` — 2026-10-12

**The skills install through APM, and `requirement-quality-review` loads under a strict YAML parser.**

- `plugin/apm.yml` is the [APM](https://github.com/microsoft/apm) manifest for the two skills: `apm install alxmax/requirement-manager/plugin` deploys them into whichever agents APM detects. It carries `name`, `version`, `description`, `author` and `license`
- The frontmatter `description` of `requirement-quality-review` was a plain scalar holding `Trigger words: ...`, which a strict parser rejects (`mapping values are not allowed here`). It is a `>` block now, like `requirement-manager`'s
- Every skill `description` is ASCII-only (APM rejects anything else; there was one `—` in each) and says it works with any assistant that can run shell commands
- `check_versions.py` also asserts `plugin/apm.yml`'s `version:` equals `plugin.json`'s, and `--fix` rewrites it
- `plugin.json` and `marketplace.json` descriptions say the engine is driven by any assistant, not only Claude Code
- No engine change: `MAP_ENGINE_VERSION` is unchanged

## plugin `v8.21.1` — 2026-10-11

**Follow-ups to v8.21.0: a watch that skips dot directories, a budget probe that does not read the machine's TEMP, and contracts that say what the code does.**

- `init --watch` no longer suggests files under a dot directory. A leading `./` was stripped with `lstrip("./")`, which also took the dot off `.github/x.py`, so the dot-directory test never saw it and the file was suggested as `github/x.py`. A ref git cannot read is now said on stderr as well as in the report; the exit stays 0 (REQ-WATCH-1092)
- The core budget probe builds its fixture one level inside its temp directory. The engine reads `TODO.md` from the parent of the root, and the parent of a bare temp directory is the machine's TEMP, where a stray `TODO.md` loaded `todoparse.py` into the measured core (6,664 against 6,629). The core is 6,629 logical lines and has no headroom: the next line in the core has to move code out in the same commit
- REQ-HISTORY-1081 says a release is a lone one when it is the only release of its minor version in the export, and ARCH-VIEWER-007 no longer says every release is drawn first commit to last. REQ-TODODETAIL-1096 says what the parser does: a trailing `|` segment that starts with a word and a colon is metadata, every such segment is read (`| lane: bug | req: X` keeps its lane, which only the last segment did before), and any other `|` stays in the name; `a|b: c` is cut at the pipe. REQ-HISTORYWEEK-1098 gains a case for an ISO week that spans New Year
- **One-time drift.** REQ-HISTORY-1081, REQ-HISTORYWEEK-1098, REQ-TODODETAIL-1096 and ARCH-VIEWER-007 were reworded. Re-read them; the behaviour they describe is the one v8.21.0 shipped
- 17,826 physical lines in 75 files; the core is unchanged at 6,629 logical lines

## plugin `v8.21.0` — 2026-10-11

**A plan version lists the `TODO.md` items filed under it, and the shipped band stops stretching a series over weeks.**

- `todos` in `_map.json` carries an item's indented lines as `detail`, dedented. An item with none has no `detail` key, so a `TODO.md` without indented lines produces the same map as before (REQ-MAP-871#CASE-8)
- A version opened on the Plan lists its open `TODO.md` items in file order; an item with a `detail` opens to show it. Done items and other versions' items are not listed (REQ-PLANCADENCE-1000#CASE-8)
- **The shipped band no longer stretches a patch series over weeks it did not ship in.** Patch releases of one minor version are drawn one block per ISO week, from the first to the last of their changelog dates; a series that runs over several weeks is labelled `v3.2.0-v3.2.3`, `v3.2.4-v3.2.9`, and a week with no release draws nothing. The commit dates stay on each release in the note. A release with no sibling is drawn as before (REQ-HISTORYWEEK-1098)
- **A `|` inside an item's title stays in its name.** Only trailing `| key: value` segments are metadata, so `` - [ ] Split on `a|b` `` is no longer cut to ``Split on `a``. One behaviour change: a trailing `| text` that is not `key: value` used to be dropped from the name and is now part of it (REQ-MAP-871#CASE-9)
- **One-time drift.** `REQ-HISTORY-1081` now says a `vX.Y.x` block is one ISO week on changelog dates, where it said first commit to last commit. Re-read it
- The engine's core falls from 6,646 to 6,629 logical lines (17,819 physical lines in 75 files): TODO.md parsing moved to `todoparse.py`, which loads only where a `TODO.md` exists

## plugin `v8.20.0` — 2026-10-11

**MIT, and a first run that does not ask you to tag the whole tree.**

- The licence is MIT (ADR-0066). ADR-0013's Business Source License 1.1 is superseded. The copyright holder is the sole human author, and the 2030-06-05 change date no longer applies
- `init --watch REF` prints draft suggestions for code files changed since REF that no requirement claims, and the commit subjects in between. The ref is resolved to a commit before git sees it; a value that starts with `-` is not passed to git. A path matching `.reqmapignore` is not a suggestion. It writes nothing and exits 0, including when git cannot read the ref, so it can run on a pull request without failing the build. Issue trackers are not read (REQ-WATCH-1092)
- `init --propose TEXT` prints one requirement draft. `status` stays `draft`. A person sets `status: confirmed` after reading it. These two jobs are command-line flags. The MCP server stays the thirteen tools it already had (REQ-PROPOSE-1093, REQ-MCPTOOLS-1028)
- The six verbs are the stable command line from this version. Removing or renaming one is a major. `pip install .` from a checkout installs the same engine as the `reqmap` command; copying `reqmap.py` and `reqmap_engine/` stays the offline install (REQ-SURFACE-1095, [docs/stability.md](docs/stability.md))
- `gate` on a copy of `examples/hello-drift` outside this repository is now a test (REQ-EXTREPO-1094). [docs/case-studies.md](docs/case-studies.md) asks for a write-up from a tree this project does not maintain. None is published yet
- **One-time drift.** `REQ-MCPTOOLS-1028` stays the thirteen-tool freeze. Re-read it; this release accepts that the wording is the freeze, not two extra tools
- The engine's core rises from 6,640 to 6,646 logical lines (17,788 physical lines in all): the dispatch for `--watch` and `--propose`. The work itself loads only when those flags are used (ADR-0067)

## plugin `v8.19.0` — 2026-10-06

**The viewer no longer invents requirements when it has no map.**

- With no map to read (the template opened directly, or `npm run dev` before `npm run sync`), the viewer used to render a built-in demo: 15 requirements, three of them made up, under a "local repo" label, indistinguishable from a real map. It now shows one screen saying there is no map and naming `python scripts/reqmap.py sync`, in English and Romanian. A `_map.html` written by `sync` always carries its map and is unaffected
- The vendored `_map_viewer.html` is about 20 KB smaller (286,219 → 266,034 bytes)
- RM017, which compared the demo with this repository's corpus, is retired with it, along with `check_viewer_data_sync` and the `only_source_repo` switch on gate rules that only RM017 used. It never ran in a consumer repository. The code is never reused, and an `RM017` left in a `gate_exempt:` list is ignored (ADR-0065)

## plugin `v8.18.0` — 2026-10-06

**One source for every colour, and the four text pairs that missed WCAG AA are fixed.**

- `design/tokens.json` is now THE source for every colour in the product. `app/src/styles/colors_and_type.css` and the `<style>` block in `plugin/scripts/reqmap_engine/site_template.py` are generated from it by `scripts/gen_tokens.py`, between `/*##TOKENS:KEY##*/` markers — the same idea as the engine's `<!--##REQMAP:KEY##-->` regions, so authored prose outside a marker is untouched. CI runs `gen_tokens.py --check` and fails on divergence
- The generated project site now shares the viewer's palette. It had its own eight hardcoded custom properties with a terracotta accent and no name in common with the viewer's sixty, so the two had drifted apart with nothing able to notice — the map rendered in one brand inside a page rendered in another
- `--ink-2` `#827a68` → `#6d6554` and `--ink-3` `#a29a87` → `#89816f`. Four pairs were under AA on paper: muted text (4.02:1), faint text (2.64:1), the draft pill (3.33:1) and the exempt badge (2.19:1). The aliases carry the fix, so two values repair all four. Every correction moves only `L` in OKLCH — hue and chroma are untouched, so the mark does not shift
- New `--border-control`, for a control identified by its edge (`btn-secondary`, `btn-icon`, inputs): 3:1 on surface, where `--border` sits at 1.4:1. `--border` stays decorative — darkening it would have thickened every hairline in the product
- New `hc` theme (`<html data-theme="hc">`, and automatic under `prefers-contrast: more`): a delta over the light theme, sixteen values, text and marks at 7:1 on the sheet. Weakest pair in the theme is 4.52:1

## plugin `v8.17.0` — 2026-10-05

**The level axis is a tree, and a bar too short for its title draws it beside the bar.**

- RM032 warns when the levels stop forming a tree: a requirement satisfying two requirements on the rung above, a `system` need under a sub-need, or an `architecture` requirement on an apex that has sub-needs. An apex whose satisfiers are sub-needs is a complete group. The shape is checked on drafts that declare a `level:` too. Still a warning (ADR-0064, REQ-TRACE-934)
- `ARCH-SECTIONS-068` now satisfies `SYS-READ-103` instead of the apex
- `init` and `clarify --levels` print a `note:` when a placeholder holds more children than its level's `LINT_FANOUT_BANDS` ceiling, which the lint never saw on a draft (REQ-EXTRACT-981, REQ-LEVELRETROFIT-987). The `SYS-NEEDS-A-NAME-001` placeholder says it can become the apex of sub-needs
- `gate --audit` counts the plan bars that are a version, not work: no `req:`, and a title opening with the bar's own milestone (REQ-PLANVERSIONBAR-1091)
- In the Plan, a bar too narrow to wrap its title draws the title whole on one line beside it, and rows are packed with that title included, so one-day bars no longer zig-zag or show `v1.` over three lines. The bar keeps the width of its dates (REQ-PLANSTACK-1012)
- `docs/planning.md` says a version is a milestone and a bar is the work, with a one-version-a-day example. `docs/requirements.md` shows the tree and states the fan-out bands as configured. `update-engine` warns that local edits to the vendored files are overwritten
- The engine's core drops from 6,677 to 6,675 logical lines (17,562 physical lines in all): the tree checks load only for a corpus that declares `level:`, the reverse `satisfies:` index is one helper instead of three copies, and an uncalled helper is gone

## plugin `v8.16.0` — 2026-10-04

**`status: in-progress` is rejected, and a rail reading's routing is its own requirement.**

- A requirement file that still says `status: in-progress` fails RM002. Change it to `draft` before upgrading from `v8.15.0` or earlier; `v8.15.1` already dropped the status, and this release is where that is called out as incompatible
- `REQ-VIEWER-1084` is split: `REQ-VIEWER-1090` takes which tab a rail ring opens, `REQ-VIEWER-1084` keeps what the tabs list. It starts as `draft`. `ARCH-VIEWER-007` stays whole, and its `file-spread` warning stands (ADR-0063)

## plugin `v8.15.1` — 2026-10-04

**Each shipped release is its own block, as wide as the work.**

- The Plan draws one block per release, from the first commit after the previous tag to that release's own tag. A changelog date inside that span cuts it: the block starts the day after the latest such date, so a release with no tag is not drawn in the middle of a later one (REQ-HISTORY-1003, REQ-HISTORY-1081)
- The block shows the version, and for a patch group how many releases it holds. Releases that start on the same day share one block, labelled from the lowest version to the highest (`v5.10.x-v6.3.0`). Opening it shows the CHANGELOG entry, not only the headline. With no git history, or no tag, both dates are the changelog date, so the block is a single day
- The engine's core rises from 6,612 to 6,677 logical lines, and its budget with it (ADR-0061, ADR-0062)
- The Roadmap tab no longer offers Versions. The Plan is the only picture; the chip columns and their requirement (`REQ-VIEWER-995`) are retired
- Gate errors and warnings are listed on the Health tab. The Errors and Warnings tabs are gone (REQ-VIEWER-1084)
- The Map page is gone. A requirement's spec opens on its title. At the end the viewer draws what uses it and what it depends on, and the four trace links follow that picture (REQ-VIEWER-942)
- `in-progress` is no longer a status. A requirement is `draft`, `baseline`, `implemented`, `confirmed` or `deprecated`; `ENFORCED` is `implemented` and `confirmed`, and a file that still says `status: in-progress` fails RM002 until it says `draft`

## plugin `v8.15.0` — 2026-10-02

**A shipped month opens onto the CHANGELOG entry, not only its headline.**

- Each parsed release carries `body`, the text under its heading, and the month's `entries` carry it too (REQ-HISTORY-1003)
- A headline past 1000 characters is cut on a word and ends with an ellipsis. A shorter sentence is kept whole, so a title is no longer sliced mid-word at 120 characters
- The month note opens with one contents line per release, then every release unfolded: sections, nested bullets and paragraphs, without a second copy of the headline. The note scrolls inside itself and is brought into view when it opens (REQ-HISTORY-1081)
- No new core lines: the engine's core stays at 6,612 logical lines

## plugin `v8.14.0` — 2026-10-01

**Six edges the gate's own corpus did not show.**

- An `*Answer (YYYY-MM-DD):*` line closes a verify-intent question when it is indented or written as the nested bullet `_findings.md` uses, and only when the date is a real day. `2026-02-31` leaves the question open (ADR-0058, REQ-FINDINGS-853)
- A `---` / `id:` pair inside a ``` or ~~~ fence is an example, not a second requirement, so it can no longer shadow the real id (REQ-MODULEFILE-056)
- The drift hash treats a ~~~ fence the way it already treats a ``` fence: the example is not part of the contract (REQ-SECTIONS-994)
- A plan bar's `progress: true` is not 1%. A boolean is not a percentage, and the chart drops it
- `gate --audit --json` includes the plan-drift lines the text audit already prints (REQ-AUDIT-970)
- The fence reader is one function, now in `sections.py` where `tags`, `parse` and the section reader all import it downward: a fence opens on three or more backticks or tildes and closes on a bare line of the same character at least as long, so a closing line with an info string, or a shorter run, stays inside it. A fence that never closes hides nothing: the file is split as written, so a stray fence cannot swallow the requirement blocks after it (REQ-SECTIONS-994, REQ-MODULEFILE-056)
- A fenced line is no longer read as the statement or the scenario of an atomic requirement
- **One-time drift.** The drift hash reads fences more strictly than before, so a confirmed requirement whose normative text holds a `~~~` fence, a fenced `>` or `Scenario:` line, or a closing line with an info string can report DRIFT once. Re-read it, then run `sync --code .. --accept-drift`
- No new core lines: the engine's core stays at 6,612 logical lines

## plugin `v8.13.0` — 2026-10-01

**A decision question is checked for whoever has to answer it.**

- Six warnings on a `## Verify intent` question asked as a decision (a bold question, then `a) …` option lines): `question-too-long`, `default-has-code`, `context-repeats-question`, `recommendation-without-source`, `option-defers-decision` and `question-no-audience`. They never fire on a plain or an answered question, are warnings under `--strict` too, and skip a draft (ADR-0059, REQ-LINTCHECKS-1089)
- Nine `_config.json` keys set the limits and the label spellings: `LINT_QUESTION_WORDS`, `LINT_QUESTION_SENTENCES`, `LINT_QUESTION_OVERLAP`, `LINT_QUESTION_DEFAULT_LABELS`, `LINT_QUESTION_CONTEXT_LABELS`, `LINT_QUESTION_RECOMMENDED_MARKS`, `LINT_QUESTION_SOURCE_LABELS`, `LINT_QUESTION_DEFER_WORDS` and `LINT_QUESTION_AUDIENCE_MARKERS`. A repo that writes its labels in another language lists them there; an empty list switches a check off
- The authoring rules gain a short-question template with its word targets, an audience marker, a `*Recommendation source:*` line and a `*For the developer:*` line, and the clarify answer steps say to write for whoever answers
- Fire rate: one consumer corpus held 79 decision questions in 51 requirements before it was rewritten, and this repo holds none (ADR-0059)
- The engine's core rises from 6,533 to 6,612 logical lines, and its budget with it (ADR-0060)

## plugin `v8.12.0` — 2026-09-30

**An answered question is closed where it stands.**

- An indented `*Answer (YYYY-MM-DD):* …` line under a `## Verify intent` question closes it: it leaves `_findings.md`, the map, the Problems tab and `gate --risk`'s `unverified-intent` signal, and stays in the file where it was asked. An answer line with no date, or any other shape, leaves the question open (ADR-0058, REQ-FINDINGS-853)
- A `_findings_triage.json` item carrying `"status": "resolved"` leaves the triaged view and its counts, so a resolved bug no longer sits under "Confirmed bugs" and no longer trips the raw-vs-triaged staleness note (REQ-FINDINGS-855)
- The authoring rules describe a question asked as a decision, and the Problems tab names both ways to close a question: fold the answer in and delete the bullet, or keep it as an answer line
- No new core lines: the engine's core stays at 6,533 logical lines

## plugin `v8.11.0` — 2026-09-30

**A decision's options read one per line, and the rendered map stays out of git.**

- `_findings.md` writes a decision question's options and labels as nested bullets under the question, so any Markdown renderer shows each on its own line. v8.10.1 wrote them as indented lines, which a renderer joins back into one paragraph (REQ-FINDINGS-853)
- The viewer shows the same question with each option and label on its own indented line, the question in bold and a line-start label such as `*Default:*` in italics, on the Spec page and in the Problems list. A cross-reference in an option is a link; a one-line question shows exactly as before (REQ-FINDINGS-853)
- `init` adds `requirements/_map.html` to `.gitignore`, once, appending to an existing file. The rendered viewer is rebuilt from `_map.json` on every sync (ADR-0034), and a committed copy conflicted on every parallel branch (REQ-INIT-860)
- When git already tracks `_map.html`, `sync` says so once and names `git rm --cached` (REQ-VIEWER-940)
- The setup guide says what to commit, how to keep local-only tagged files out of the scan with `.reqmapignore`, and how to resolve a conflict on generated files: take either side, run `sync`, commit
- `init` is imported only when it runs, like the release code. The engine's core falls to 6,533 logical lines, and its budget with it

## plugin `v8.10.1` — 2026-09-30

**A question asked as a decision counts once, with its options on their own lines.**

- A `## Verify intent` question followed by indented options `a) …` / `b) …` and an indented `*Default:* …` line is one open question. Options written as sub-bullets, `- a) …`, used to count as questions of their own, with the default glued onto the last option; indented options were run together on one line (REQ-FINDINGS-853)
- `_findings.md` writes the options and labels on their own lines under the question. A sub-bullet that is not an option is still a question of its own
- Measured before shipping on eleven corpora on the maintainer's machine, 2,208 requirement blocks and 528 open questions: no count changed, and 61 decision-shaped questions gained their line breaks
- The engine's core falls to 6,701 logical lines, and its budget with it

## plugin `v8.10.0` — 2026-09-30

**A plan bar can name its ROADMAP item, and a TODO.md section can say it is not a milestone.**

- A bar in `_planning.json` takes an optional `"roadmap": "<item name>"`. The bar then answers to that item instead of its title, for the note the Plan opens, the done state, the unscheduled-item count, the items a release suggests ticking, and the CHANGELOG line. A bar's title is drawn at its width, so a count or a short form in it used to break the link silently (REQ-PLANDATES-1022, REQ-VIEWER-999, REQ-RELEASEROADMAP-1023, REQ-UNPLANNED-1024)
- `sync --release` words a linked bar's CHANGELOG bullet as its ROADMAP item and falls back to the title (REQ-RELEASECMD-1018)
- A `roadmap:` that names no ROADMAP item is an RM037 plan-input warning, never a silent fallback to the title (REQ-PLANINPUT-1086)
- A bar that carries out ROADMAP items is done only when all of them are ticked. An open item used to be outweighed by the bar's requirement being confirmed, so a bar on an umbrella requirement read done with its list still open, and `sync` suggested moving its `end` to the last commit (REQ-PLANDATES-1022)
- A `TODO.md` heading ending in `<!-- reqmap: not-milestone -->` ends the milestone above it: its items belong to no version, and `sync` no longer warns about it. An unmarked non-version heading still files its items under the milestone above and is still reported, and the warning now names the marker (REQ-ROADMAP-907)
- The engine's core falls to 6,703 logical lines, and its budget with it

## plugin `v8.9.3` — 2026-09-29

**A plan bar opens its own note, and the seeded release workflow no longer publishes an empty release.**

- The Plan panel matches a bar to its ROADMAP item by the engine's rule: the item named like the bar's title, or else the one carrying its `req:` when no other bar carries it. It used to join on `req:` alone, so every bar sharing a requirement opened the first item that had it (REQ-VIEWER-999)
- The Plan chart's vertical guides are dotted and drawn under the bars and version pills, and the bars and shipped-month boxes are opaque, so neither a guide nor a month rule shows through a title. The guides used to be drawn on top, and the solid ones crossed every title they passed through (REQ-PLANSTACK-1012)
- The release workflow `init` seeds creates no release when the declared version has no CHANGELOG entry. It used to publish one whose notes were the bare version name (REQ-RELEASEWORKFLOW-1019)
- It runs only on a push that touches a version file or the CHANGELOG, instead of on every push, and can be re-run by hand (`workflow_dispatch`). Its line continuations now reach the written file: the template's `\` was swallowed and joined two lines into one (REQ-RELEASEWORKFLOW-1019)
- An existing `reqmap-release.yml` is never rewritten; a repository that wants these changes edits its copy or deletes it and re-runs `init`

## plugin `v8.9.2` — 2026-09-29

**A bar that waits on something is no longer read as finished by unrelated commits.**

- A bar tied to a requirement that was already confirmed or implemented before the bar started — say, a bar waiting for a consumer's CI to stay green — produces nothing on that requirement. `sync` used to read every later commit to that requirement's code as the bar finishing, and suggested moving its `end` to the date of an unrelated edit. The status is now read from the requirement file's last commit before the bar's `start`. For such a bar only `progress: 100` or its ticked ROADMAP items count as done, and past its `end` it is reported as overdue. When git cannot say, the older reading holds (REQ-PLANDATES-1022)

## plugin `v8.9.1` — 2026-09-28

**A release that CI could never tag is refused, and the worklist names the tests the gate cannot see missing.**

- `sync --release --apply` refuses with exit 2 in a repository that has neither a version file nor a tag. It used to write the CHANGELOG entry and drop the milestone from the plan while CI, which tags only a version a file declares, never tagged it. It now asks for a `VERSION` file holding the version already shipped (REQ-RELEASECMD-1018)
- With tags but no version file the release still goes through, and says that nothing is bumped and the release is tagged by hand (REQ-RELEASECMD-1018)
- On a GitHub repository with no `.github/workflows/reqmap-release.yml`, `sync --release` says that nothing may tag the release. It never writes the workflow; `init` does (REQ-RELEASEWORKFLOW-1019)
- The JSON carries these as `notices`, beside the `notes` CI publishes
- `gate --risk` names the tests the gate cannot see missing, in three buckets. `Cases without a test` lists confirmed requirements whose cases carry no `# verifies:` tag, including those with none at all, which the gate's case check never looks at. `Shared test files` lists a file that is the `tested-by` of three requirements or more and tags none of their cases. `Empty exemptions` lists a `lint_exempt`, `test_exempt` or `gate_exempt` key left with no value. None of them is a gate finding (REQ-TESTGAPS-1088)
- The release code loads only for `sync --release` and `init`, and the test buckets only for `gate --risk`. The engine's core falls to 6,704 logical lines, and its budget with it
- The physical line ceiling, the maintainer's alarm, moves from 17,000 to 20,000 by decision

## plugin `v8.9.0` — 2026-09-28

**The gate names plan input the engine drops or misreads.**

- New rule RM037: `gate` reports each value in `_planning.json` that the reader drops, repairs or cannot use. That covers invalid JSON, a bar with no date or a bad `end`, a bar ending before it starts, an undeclared lane, a milestone entry with no `due` or label, an unknown `cadence`, and a bar `req:` that is missing or deprecated. It warns in the bare gate and fails `--strict`, like `INPUT:config` (ADR-0057, which supersedes ADR-0040 Decision 5 for plan input only) (REQ-PLANINPUT-1086)
- Measured before shipping on the eight repositories with a corpus on the maintainer's machine: one fired, with two findings, both bars naming deprecated requirements. A check on milestone names that are not versions was dropped, because it would have warned five times a commit in a repository that plans named phases
- A key `_planning.json` carries and nothing reads, such as a milestone's `items` list, is one advisory line in `sync` and `gate --audit`, never a gate finding (REQ-PLANINPUT-1086)
- One predicate decides whether a bar is done: `progress: 100`, every ROADMAP item it carries out ticked, or its requirement confirmed or implemented. A bar is no longer reported overdue when its requirement stays `draft` after its items were ticked (REQ-PLANDATES-1022)
- The Plan chart keeps every milestone visible when several are due within a few days of each other. In the release lane their pills take separate rows; on the ruler they share one pill that names each. A consumer had merged two milestones to get a hidden one back (REQ-VIEWER-1087)
- The planning checks load only for a repository that keeps a plan. `plandrift` and the new `planschema` are imported when they are needed, and only the small RM037 rule loads with the gate. The engine's core falls to 6,891 logical lines, and its budget with it

## plugin `v8.8.3` — 2026-09-26

**`gate --audit` counts the exemptions `gate --risk` counts.**

- The audit's exemptions list now includes `test_exempt:`, as silencing the tested-by check, with the value as its reason. On Consilium-Dev the audit read "0 in force" while the health line read "21 with an exemption": all 21 were `test_exempt` (REQ-AUDIT-971)
- `ask --design` reports a line as too long above 120 columns, not 80. `DESIGN_LINE_MAX` still overrides it in `_config.json` (ADR-0056) (REQ-DESIGN-953)
- The engine's core is 7,045 logical lines, and its budget with it

## plugin `v8.8.2` — 2026-09-26

**`sync` no longer writes into a page another tool owns.**

- Without `--attach`, `sync` refreshes `docs/architecture.html` only when the page already carries an engine region. Before, it inserted the `nav` and `stats` regions into any page at that path: in a consumer that builds its own `docs/architecture.html`, every `sync` made that builder's freshness check fail. `--attach` and `init` still insert the regions (REQ-SITE-924)
- The engine's core is 7,047 logical lines, and its budget with it

## plugin `v8.8.1` — 2026-09-26

**What the engine said about its own repository, fixed.**

- The untagged-files report and the per-directory coverage ratio skip what git ignores: a file kept out of the repo is not code the repo forgot to trace. Without git nothing is skipped (REQ-UNTAGGEDSET-1007)
- `clarify` no longer asks for the unit of an exit code: the number after "exit", "exits" or "exit code" is a value, not a quantity (REQ-CLARIFY-956)
- ARCH-CONFIG-060 and REQ-CONFIG-949 state one condition per clause, clearing two `stacked-conditions` warnings
- Six requirement pairs `ask --dupes` flagged are recorded as distinct: in each, one side is the engine's data and the other its rendering, or one defines a list and the other ranks it
- The two Now items of the roadmap have dated bars in `_planning.json`; the MCP bar ends on the day it shipped
- The engine's core is 7,049 logical lines, and its budget with it

## plugin `v8.8.0` — 2026-09-26

**Help drawn from the command registry.**

- `reqmap.py <verb> --help` lists that verb's summary and its own flags; `reqmap.py --help` lists the six verbs, one line each, with `ask` and `mcp` marked for assistants and `init --minimal`, `gate`, `gate --risk` and `sync` named as where to start (REQ-CMDREGISTRY-1085)
- A bare `reqmap.py` prints that overview instead of an argparse error, still exits 2 and scans nothing
- The parser's flags carry no help text of their own: eight of them still described flags of verbs removed in v4.0.0. The engine's core falls to 7,050 logical lines, and its budget with it

## plugin `v8.7.0` — 2026-09-26

**One verdict in text and JSON, input the gate can trust, a smaller skill.**

- `gate --json` runs the same stages as the text gate. It used to return the rule verdict alone, skipping readability and map freshness, so the two formats could disagree on pass or fail (REQ-CHECK-1036)
- Duplicate requirement ids, unreadable requirement files and a corrupt drift baseline under `--strict` fail the gate instead of shrinking the corpus in silence; `sync` does not advance the lock over them (ADR-0054, ARCH-PARSE-001, ARCH-CHECK-006)
- A bad `_config.json` entry is still reported and skipped, and the gate now lists it as an `INPUT:config` warning that `--strict` promotes (ADR-0054, ARCH-CONFIG-060)
- `init --minimal` sets up requirements, locks and map without the planning, release, MCP and site scaffolding (ARCH-INIT-012)
- `MAP_PROFILE` (`full`/`compact`) and `MAP_LOCALES` choose how much the committed map carries; full stays the default and this repository keeps it. The offline viewer embeds minified JSON and map freshness compares JSON by content (ADR-0055, ARCH-MAP-007, ARCH-MAPDIAGRAMS-055, ARCH-TRANSLATE-044)
- The Action takes a `code` input, passed to the gate as `--code`, for a repository whose tagged code lives outside `working-directory`; this repository now gates itself through it (ARCH-SELFGATE-039)
- The two skill entry points shrink from 72.5 KB to 18 KB by sharing `references/workflow.md`, now the skill's one authoritative contract, and a test checks every relative skill link (ARCH-CMDREGISTRY-033)
- The MCP server, the audit report, retirement and review load only when asked for: the engine's core falls from 7,603 to 7,056 logical lines, and its budget falls with it

## plugin `v8.6.0` — 2026-09-23

**The design review and the site are back, with no exemptions.**

- `ask --design` works again: OOP candidates plus files of at most 500 lines and lines of at most 80 columns, advisory and outside the gate (ADR-0051) (ARCH-DESIGN-061)
- `sync` refreshes docs/architecture.html again; `init` writes the site, `sync --attach` and `init --no-site` work again (ARCH-SITE-026)
- The Health and Design rings open Problems on their own tabs, filterable by axis and by pillar; Health leaves out what Review already lists (ARCH-VIEWER-007)
- Every `lint_exempt`, `test_exempt` and `gate_exempt` in this corpus is gone and the finding each one silenced is fixed
- The engine's core is budgeted in logical lines, and its speed is reported (ADR-0052, ADR-0053)
- The roadmap and the changelog are in English

The engine is 16,680 lines, and `ask --design` finds no candidate in its own 117 source files. `gate --full` is 27% faster. Health is 100: 285 of 306 requirements are confirmed.

## plugin `v8.5.1` — 2026-09-22

**The viewer without design leftovers.**

- The viewer no longer shows the design ring and tab; the engine has sent no design data since v8.2.0 (ARCH-VIEWER-007)

## plugin `v8.5.0` — 2026-09-22

**Viewer debt: ARCH-VIEWER-007 split.**

- Split ARCH-VIEWER-007: the HTML artifact (ARCH-VIEWERFILE-074) vs. what it renders (ADR-0050) (ARCH-VIEWER-007)

## plugin `v8.4.1` — 2026-09-22

**A new agent starts from 40 lines.**

- SKILL.md: the first screen is 37 lines and takes a new agent from the seed to `gate` (SYS-AUTHOR-101)

## plugin `v8.4.0` — 2026-09-22

**A gate you can read.**

- `gate` without noise: it runs only what says something is broken; `--full` runs everything (ADR-0049) (ARCH-CHECK-006)

`gate` with no arguments now runs only the errors and the warnings about broken links, drift and the committed map (`DEFAULT_RULES`), and prints readability errors only. The advice (RM007 and the rest, and the lint warnings) appears with `gate --full` or `gate --audit`. No rule changed its severity. Measured on 4 corpora, no rule fires above 50% in two of them.

## plugin `v8.3.0` — 2026-09-22

**The map without duplicates.**

- `_map.json` carries each list once: the viewer computes `acc`, and `deps` and `targets` go (ARCH-MAP-007)
- RM036 confirmed: an `[[ID]]` with no target in a Description (ARCH-CHECK-006)

`_map.json` drops from 1.94 MB to 1.60 MB. A node no longer carries `acc` (except in the atomic form) or `deps`, and the map no longer carries `targets`: read `accept`, `depends_on` and `planning`. The vendored viewer still reads older maps.

## plugin `v8.2.0` — 2026-09-22

**The engine under budget: 14,910 -> 13,372 lines.**

- The engine has a line budget, checked at release (ADR-0046) (ARCH-SELFGATE-039)
- The design review leaves the engine; `ask --design` no longer does anything (ADR-0047) (ARCH-DESIGN-061)
- The site and the i18n detector leave the engine; the RO translations already made stay (ADR-0047) (ARCH-TRANSLATE-044)

The engine is 13,372 lines (`wc -l plugin/scripts/reqmap.py plugin/scripts/reqmap_engine/*.py`), under the 13,550 budget. `ask --design`, `ask --i18n`, `init --no-site` and `sync --attach` are accepted until v9.0.0: they print one line on stderr and exit 0. The `reqmap_design` MCP tool is gone. A `DESIGN_*` or `LANGUAGE` key in `_config.json` is ignored without a warning.

## plugin `v8.1.3` — 2026-09-22

**Decomposing no longer loses contracts.**

- `clarify --decompose` copies into the children and no longer empties the parent; RM036 flags an `[[ID]]` with no target (ARCH-DECOMPOSE-050)

## plugin `v8.1.2` — 2026-09-21

**SKILL.md under 400 lines.**

- SKILL.md: 683 -> 399 lines; the occasional sections move to references/ (SYS-AUTHOR-101)

## plugin `v8.1.1` — 2026-09-21

**The ROADMAP by category.**

- A `###` in ROADMAP.md is the category of the items under it, not the note of the one above (ARCH-ROADMAP-038)

## plugin `v8.1.0` — 2026-09-21

**The health score names its exemptions.**

- The health score says how many requirements carry an exemption (gate --risk, --audit, badge, viewer) (ARCH-HEALTH-017)

## plugin `v8.0.1` — 2026-09-21

**What the first re-vendoring broke (Consilium-py).**

- An engine upgrade no longer demotes requirements whose text did not change (ARCH-PROMOTE-011)
- Ignoring `reqmap.py` also ignores the `reqmap_engine/` beside it (ARCH-SCAN-002)
- `sync --release` also moves the versions in `marketplace.json` (ARCH-RELEASE-072)

## plugin `v8.0.0` — 2026-09-21

**The CLI surface: `new` and the `gate --…` aliases removed, foreign flags refused.**

- Removes the `new` verb and `new --from-todo` (ADR-0045) (ARCH-NEW-004)
- Removes the `gate --search` / `--dupes` / `--design` / `--review` / `--i18n` / `--top` / `--threshold` aliases (ADR-0044) (ARCH-CMDREGISTRY-033)
- Every verb refuses another verb's flags (`gate --wipe` exits with 2) (ARCH-CMDREGISTRY-033)

**Breaking change.** `new`, `gate --search` / `--dupes` / `--design` / `--review` /
`--i18n` / `--top` / `--threshold` and `gate --implement` (accepted with no effect since v7.4.0) no
longer exist: each exits with 2 and names the right verb. A flag given to a verb that does not own
it (`gate --wipe`, `sync --search`) is no longer silently ignored. The Action is used as
`alxmax/requirement-manager/check@v8`; `@v7` stays on v7.23.0.

`--no-lint` and `--no-map-check` (`gate`), `--attach` (`sync`) and `--apply` (`clarify`) join the
command registry, and so `tool_definition.json` and the table in `SKILL.universal.md`.

## plugin `v7.23.0` — 2026-09-20

**An honest README + health on one page.**

- A 90-line README: the problem, `init` / `sync` / `gate`, the worked example, the Action. No V-model on the first screen (SYS-SSOT-001)
- Health: one snapshot, untagged files, the new horizon signals (ARCH-HEALTH-017)

## plugin `v7.22.1` — 2026-09-17

**`new` is deprecated** (ADR-0045). `new` and `new --from-todo` still work and now print one line
on stderr: they are removed in **v8.0.0**, and a requirement is written as a file instead, by
hand or by an assistant asked for one (REQ-NEW-1032). `init` and `gate --risk` name the file to
write rather than the verb, and README, CLAUDE.md, both skills, the architecture page, the MCP
tool description and the viewer's Romanian command text say the same.

**Condition:** v8.0.0 removes `cmd_new`, `cmd_promote_todo`, the `reqmap_new` MCP tool and the
`--id` / `--from-todo` / `--mark-done` flags, retires ARCH-NEW-004 and ARCH-PROMOTE-TODO-001, and
adds `new` to the retired-name guard.

## plugin `v7.22.0` — 2026-09-17

**`gate` is the verdict; every other question is `ask`** (ADR-0044). `gate` drops from sixteen
registry flags to nine — `--audit`, `--risk`, `--show`, `--all`, `--untagged`, `--badge`,
`--strict`, `--json`, `--since` — and the new read-only verb `ask` takes `--search`, `--dupes`,
`--design`, `--review`, `--i18n`, `--top`, `--threshold` and `--json` (REQ-CMDREGISTRY-1031). No
capability is retired. `ask --review` with no id plans the whole corpus, which the review skill
always documented and the `gate` dispatch refused. `ask` exits 2 on a flag another verb owns or
with no mode. The MCP tools `reqmap_search`, `reqmap_dupes`, `reqmap_design` and
`reqmap_review` now run `ask`, and `check_retired_verbs.py` reports a moved flag passed to its
old verb (REQ-SELFGATE-1011), so every doc, skill, engine hint and requirement was moved with it.

**Condition (review of 2026-09-17):** the seven
spellings `gate --search`, `gate --dupes`, `gate --design`, `gate --review`, `gate --i18n`,
`gate --top` and `gate --threshold` are accepted through v7.22.x only, each printing one
migration line on stderr, and are removed in **v8.0.0**, where `gate` with any of them exits 2.

## plugin `v7.21.15` — 2026-09-16

**README and `docs/architecture.html` describe the MCP server, and the skill files lose three
stale verbs.** README counts six verbs, lists `mcp` in the verb table, notes `--json` on
`--show`, `--search` and `--dupes` and `distinct_from` on `--dupes`, and lists `mcp.py` and the
client configs in the layout; its layout no longer repeats the diagram skill's files, which
left the repo at v6.1.0. The architecture page gains an MCP section — client configs, one call
from stdin to a fresh `reqmap.py` process, the fifteen tools, the resources — and a `mcp` card
among the verbs. Both `requirement-manager` skill files named `draft` as a creation verb, where
`init` does that work, and the universal file still called `check` a supported alias of
`gate`; it was removed in v4.0.0.

## plugin `v7.21.14` — 2026-09-16

**`SKILL.md` says when to use the MCP tools.** Both `requirement-manager` skill files gain a
section on `reqmap.py mcp`: ask the corpus through the `reqmap_*` tools when a session has
them, a table from each question to its tool and the CLI it runs, attaching
`reqmap://requirement/<id>` before implementing a requirement, that the writing tools exist
only with `--allow-writes` and that confirming, the drift reason and retiring stay a person's
call, and how `init` sets the client configs up.

## plugin `v7.21.13` — 2026-09-16

**`gate --show`, `--search` and `--dupes` emit JSON, and the MCP server offers resources.**
`--json` on `--show` prints the dossier with the requirement's frontmatter and body, and an
object carrying `error` for an unknown id (REQ-SHOW-919); on `--search`, the matches in the
order shown with how each matched and its score (REQ-SEARCH-913); on `--dupes`, every pair
whatever `--top` says, and the counts of what was skipped (REQ-SIMILAR-923). The three MCP
tools that returned text now return that JSON.

The server offers `reqmap://map`, the committed `_map.json`, and one
`reqmap://requirement/<id>` per requirement it names, so a client can attach a requirement as
context; the listing reads the map file and runs no scan (REQ-MCPRESOURCES-1030). Search moved
out of `similar.py` into its own module, `search.py`, which JSON would have taken past the
500-line bar.

## plugin `v7.21.12` — 2026-09-16

**`reqmap.py mcp`: the engine as an MCP server.** An assistant can now reach the engine over
the Model Context Protocol on stdio, with fifteen tools named for the question they answer —
`reqmap_gate`, `reqmap_next`, `reqmap_health`, `reqmap_show(id)`, `reqmap_search(query)`,
`reqmap_audit`, `reqmap_dupes`, `reqmap_design`, `reqmap_untagged`, `reqmap_review(id)`,
`reqmap_clarify`, `reqmap_release_plan`, and, only with `--allow-writes`, `reqmap_sync`,
`reqmap_new` and `reqmap_release`. Each call is one `reqmap.py` invocation in a fresh process,
so the CLI stays the only code path, and a test holds every verb and flag a tool uses to the
command registry (ARCH-MCP-073).

Stdlib only, protocol revision `2025-06-18`, with a conformance test over real stdio. `init`
writes `.mcp.json` (Claude Code) and `.vscode/mcp.json` (VS Code with Copilot) when absent,
with paths under each client's project-root variable. The plugin does not declare the server,
and the gate does not warn when the configs are missing. ADR-0043 records why, and supersedes
the deferral of 2026-06-21. `sync` gained `--json` in the registry: `--retire` and
`--release` already emitted it.

## plugin `v7.21.11` — 2026-09-16

**A pair a reviewer read and found distinct stops coming back from `dupes`.** `dupes` measures
shared words, and on this corpus a real duplicate scored 0.54 while a pair checking different
things scored 0.51, so no threshold could separate them. A requirement may now list
`distinct_from: [ID]`; `dupes` skips that pair from either side and counts it, and the entry is
listed with the exemptions in force, warned about by RM030 when the prose never names the id
(REQ-SIMILARDISTINCT-1026). `dupes` also stops comparing `deprecated` requirements.

Reading all 27 pairs found one more real duplicate: REQ-CHECK-831 restated REQ-VLEVEL-946's
unvalidated-need and `@system`-only warnings word for word. It now keeps only the legacy-schema
and cycle warnings and the `--since` rule, with its cases renumbered. The other 23 pairs are
marked `distinct_from:`, each with the reason written beside it; `gate --dupes` now reports none.

## plugin `v7.21.10` — 2026-09-16

**`dupes` no longer compares requirement ids.** Every ARCH clause ends with the `[[REQ-...]]` it
delegates to, so the token `req` sat in 80 of 281 bags of words and an id's stem repeated the
topic word the prose already carried. `dupes` now removes ids, `[[ID]]` links and `req: ID`
fields before tokenizing (REQ-SIMILARIDS-1025); `search` keeps them, so its text still matches
the viewer's port. On this corpus the pair count stays 27: three pairs that matched on ids
left, and three that the id tokens had been diluting took their place.

## plugin `v7.21.9` — 2026-09-16

**Two overlaps `gate --dupes` found are resolved.** REQ-ATOMICFORM-053 specified the atomic
story/Scenario parity checks a second time, in a clause and CASE-5 that restated
REQ-LINTCHECKS-867; it now points there, and the two tests verify 867 only. REQ-PLANSTALE-1013
carried a clause and CASE-7 about how the Versions view lists bars, which is viewer behaviour;
it moved to REQ-VIEWER-999 as CASE-6. No code changed.

## plugin `v7.21.8` — 2026-09-16

**A retired requirement no longer lowers the health score.** The headline score divided the
green count by every requirement, and a `deprecated` one can never be green, so each retired
requirement capped the score for good: this repo read 97/100 with nothing wrong, 8 retired
requirements in the denominator. The reviewed score already left them out. `health --json`
gains `scored` (the denominator) and `deprecated`; the console, `gate --audit` and the viewer's
rail read `healthy/scored` (REQ-HEALTH-858 CASE-5). This repo now reads 100/100.

REQ-PLANSTALE-1013 named `plugin.json` as the version source while the code reads every
version file (REQ-VERSIONFILES-1014); the clause now says so. `CLAUDE.md` is corrected where a
run of the engine against it showed it wrong: id numbers are not unique on their own, the
Action alias ships with plugin 7.x, the CLI has five verbs, and it now covers the viewer's
commands and the planning/release flow.

## plugin `v7.21.7` — 2026-09-16

**Every roadmap line names the edit that clears it, and `init` says when the roadmap is
inert.** The three roadmap lines `sync` and `gate --audit` print stopped at the finding: the
roadmap is behind, the requirements stop before shipped work, a heading is not a milestone.
Each now ends with its fix — add the `## vX.Y` heading, add `milestone:` to the requirements
after the named version, start the heading with its version. `init` prints once that the
roadmap chart stays empty when `TODO.md` has headings and none is a version, because that
silence read the same as a clean result (REQ-ROADMAP-983 CASE-4, CASE-5).

`ROADMAP.md` is current again: the two items this release carries out and "Plan and Versions
read one list" (v7.20.0) are ticked, the Consilium-py adoption item moved to Later with its
`unpark:` condition, and the remaining Next items have bars on v7.22.0 and v8.0.0, so `sync`
no longer reports Now/Next items with no date.

## plugin `v7.21.6` — 2026-09-16

**The corpus's readability report is empty: `file-spread` counts directories, and the rest
was fixed in the prose.** `file-spread` counted files while the engine was one file; since
the package split a behaviour computed in one module, reported by `audit` and exported by
`mapjson` spanned three files by design, and 35 of its 38 warnings said nothing else. It now
counts the distinct directories of a requirement's `implements` members (ADR-0042); the key
and its default of 3 are unchanged. The three requirements that still cross the engine and two
viewer areas carry `lint_exempt: [file-spread]` with the reason written beside it. Eight
clauses that stacked conditions, used a redundant modal or opened on "It" were split or named,
and six requirements with fewer than three cases gained a third case and the test that
verifies it. `gate --code ..` now reports 0 errors and 0 warnings.

## plugin `v7.21.5` — 2026-09-16

**A requirement already at `level: code` is no longer offered for decomposition.** `sync`
counted REQ-REVIEWEDSCORE-109 as a candidate because its Description carries three group
labels, and `clarify --decompose` planned three draft children with no cases — children
below the code rung, which the V-model does not have. `decomposable` now excludes the code
rung for both the `sync` line and the corpus-wide plan; named by id, the run says the
requirement is at the code rung and writes nothing (REQ-DECOMPOSE-994 CASE-4).

## plugin `v7.21.4` — 2026-09-16

**Two of the engine's four design findings are fixed; the other two are kept on the record
(ADR-0041).** `cmd_check` takes six parameters: the reason for accepting drift travels in
`accept_drift` itself (`True`, `False` or the reason), read by one `_drift_acceptance` with
`is not False`, so `--accept-drift ""` still accepts. `_map_check` and `_stale_artifacts`
take the workspace instead of `reqs`, `reqs_dir` and a root. `apply_config`'s module write
and `rules.py`'s 32 definitions stay: one IS the configuration design, the other IS the rule
registry, and rewriting either to satisfy the detector would hide the finding without
changing the code. `gate --design` reports two findings on the engine, and CLAUDE.md says so.

## plugin `v7.21.3` — 2026-09-16

**The viewer's fallback fixture is JSON, and the gate reads it as data.** The demo
requirements the viewer shows with no engine present were a 190-line JavaScript literal in
`app/src/lib/data.js`, compared with the registry by RM017 through a bracket-counting scanner
and a regex over the source. They now live in `app/src/lib/baked.json`, which `data.js`
imports, and `check_viewer_data_sync` reads it with `json.load` — the scanner, the three
regexes and the escaping rules they needed are gone.

Reading it as data showed what the regex had missed: `DRAFT-cache-utils`, an invented demo
draft, was never compared, because the id pattern only matched upper-case ids. It is now
marked `demoOnly`, like the other two invented entries. The top of `data.js` also carried a
stray array of `confirm` bullets pasted into its header comment; that is gone. `gate --design`
reports nothing outside the engine's four documented findings.

## plugin `v7.21.2` — 2026-09-16

**The viewer's components fit in 100 columns, and three messages stop naming commands that
no longer exist.** Long JSX, style objects and one-line loops in `App`, `Rail`, `TopBar`,
`SpecDoc`, `ProblemsView`, `CommandsView`, `layout.js`, `loadData.js`, `search.js`,
`timeline.js` and `useDragPan.js` are wrapped or pulled into named constants; long strings in
`i18n.jsx` and the icon paths in `icons.jsx` are concatenations of the same text. `SpecDoc`
is split into section components on the way. Nothing renders differently.

- The Problems inbox told a reader to run `reqmap.py findings` and `req promote <ID>`, and the
  translated badge credited `reqmap.py translate`; all three were removed long ago. They now
  point at `_findings.md`, `status: confirmed` and nothing, respectively.
- `COMMAND_RO` carried Romanian summaries for twelve commands the map no longer exports
  (`draft`, `confirm`, `implement`, `next`, `show`, `dupes`, `design`, `review`,
  `suggest-verifies`, `translate`, `retire`, `search`); only the five live verbs remain.

`gate --design` now reports, outside the engine's four documented findings, only the baked
fixture `data.js` and the smoke test file.

## plugin `v7.21.1` — 2026-09-16

**The viewer's largest components are split, and every structural design finding outside
the engine is gone.** `gate --design` had flagged the viewer for a 401-line `PlanGantt`
nested seven deep in a 614-line file, a 261-line `RoadmapView`, 105- and 108-line `MapView`
and `ExplorerView`, components taking 8 to 14 parameters, and a Design panel nested five
deep. None of that is left:

- `PlanGantt.jsx` is now a 50-line composition over `ganttLayout.js` (every position, computed
  once), `GanttRuler.jsx` (lane names and ruler), `GanttLanes.jsx` (shipped band, lanes,
  guides) and `PlanNotes.jsx` (the notes). The old exports are re-exported.
- `RoadmapView.jsx` keeps the controls; the Versions data is `versionsData.js` and its table
  `VersionsTable.jsx`.
- `MapView`, `MapParts`, `ExplorerView`, `ExplorerFilters` and the Design panel take grouped
  objects (`sel`, `marks`, `size`, `pan`, `filters`, `tree`) and smaller parts.

Rendering is unchanged: every SSR smoke check passes as before. `ZoomedCanvas` took a
`codeCounts` prop no caller ever passed, so code counts were never drawn on the map; the
prop is gone and nothing visible changed. The engine's four documented design findings
are untouched, and what remains elsewhere is lines over 100 columns and the length of the
smoke test file.

## plugin `v7.21.0` — 2026-09-16

**A release is cut from the plan, and this entry was written by it.** `sync --release`
takes the lowest milestone planned above the version already declared, and with `--apply`
bumps the version files, writes the dated CHANGELOG entry and drops that milestone and its
bars from `_planning.json` (ADR-0040, ARCH-RELEASE-072). This repository's own 7.21.0 was
cut that way; only `marketplace.json` still needs `check_versions.py --fix`, which the
engine does not know about. It refuses with exit 2 when nothing is planned, when a named
version is not above the baseline, or when the gate has errors. Tagging stays in CI.

**The version is read where each ecosystem keeps it.** `package.json`, `pyproject.toml`,
`Cargo.toml`, `.claude-plugin/plugin.json` and `VERSION` are probed; `VERSION_FILES` in
`_config.json` names any other. A bump rewrites the version text and nothing else. A list
default in `_config.json` (`DOC_CLAIM_FILES`, now `VERSION_FILES`) was rejected on every
override by the numeric type check; lists are accepted now.

**CHANGELOGs are read in every common form** — this repo's ``## plugin `vX.Y.Z` — date``,
Keep a Changelog's `## [X.Y.Z] - date`, `## vX.Y.Z - date` and `## X.Y.Z (date)` — and a new
entry is written in the form the file already uses, under `Unreleased` when it has one.

**`sync`, `gate --audit` and `health` report where the version sources disagree**: version
files with different versions, a CHANGELOG behind or ahead of them, a tag above them.
Read-only, never a gate rule.

**Every day on the Plan is labelled.** Under the week row each day carries `day/month`
(`15/9`); today is in the accent colour and the weekend is fainter. A day is 22px wide
instead of 11, so a month, a week and every bar are twice as wide at the same zoom. The guides now start at that day: a bar's start (solid) and end
(dotted) run from the centre of their day cells down to the bar and stop there, and a
version's guide runs from its due day to its pill.

**`sync` suggests a bar's date when the work moved.** A bar whose `req:` names a finished
requirement — confirmed or implemented, with code — gets the date of the last commit to that
code suggested as its `end` when the two differ; a bar past its `end` whose requirement is
not done is asked to move. The plan is never rewritten: the dates stay the author's.

**ROADMAP.md and the plan are checked against each other, read-only.** `sync --release`
names the open ROADMAP items its bars carry out, to tick by hand — by title, or by a `req:`
only one open item carries. `sync` counts the Now and Next items no bar schedules, since
an item there with no date is a commitment nothing tracks.

**`init` sets a repository up to release**: it seeds a Keep a Changelog `CHANGELOG.md`,
prints where the version is read from, and on GitHub writes
`.github/workflows/reqmap-release.yml`, which tags and releases the declared version once
when its tag does not exist yet. None of these is ever overwritten.

- CD: deploy automat pe git (ARCH-RELEASE-072)

## plugin `v7.20.0` — 2026-09-16

**A plan that schedules a version already declared is now reported.** `_planning.json`
had scheduled a shipped version three times (v7.4, v7.9, and v7.19 while `plugin.json`
already said 7.19.0), each found by rereading the file. The only comparison the engine had
read `TODO.md`, which this repo archived. `gate --audit` and `health --json`
(`plan_shipped`) now name every milestone key or bar `milestone` at or below the highest of
`plugin.json`, the newest `v*` tag and the newest CHANGELOG heading. Every version is
compared in one form, `vX.Y.Z`: `plugin.json`'s `7.19.0` reads as `v7.19.0` and a short
key `vX.Y` as `vX.Y.0`. It is read-only and registers no gate rule (REQ-PLANSTALE-1013). This was the
blocking finding of a review of 2026-09-16.

**Plan and Versions read one list.** A bar planned for a version created that version's
column and never appeared in it, because the column read `milestones[].items[]`, a second
list no milestone in this repo carried. Versions now lists `bars` by `milestone`, skipping
a bar whose `req:` or title is already in the column, and `items` is no longer parsed.

**Releases default to the end of the week, and the chart stops ruling through the
lanes.** A `cadence` that names no period now runs every week on Friday, in the engine, in
the plan `init` seeds and in this repo's plan; `every` and `on` still choose another
rhythm. Each release date was also drawn as a full-height line through every lane, which
at a weekly cadence is a rule through the bars every five working days. The date stays as
a tick on the ruler. The version pills (`v7.21.0`, …) moved down into the lane the cadence
names, at their due dates: a version is a release, and the ruler above every lane now
carries only `today` and the ticks.

**Shipped months and versions open like bars do.** Selecting a month in the shipped band
lists every release in it, newest first, with its date and CHANGELOG headline (`history`
rows now carry `entries`). Selecting a version lists its due date, its label and the bars
planned on it; a bar in that list opens its own note. The solid and dotted guides at a bar's
start and end are drawn through that bar's own lane only, instead of across the shipped
band and every empty lane. This repo's milestones now fall on Fridays (2 Oct, 30 Oct,
27 Nov), and the CD bar ends by its milestone's due date instead of two days after it.
The design ring on the rail is drawn in one neutral ink, as REQ-VIEWER-969 always said:
it is advice the gate never enforces, and a red ring read as a failure.

**The hand-typed `scores` targets are gone.** A review of 2026-09-14 accepted their
deletion, and it had not shipped. Nothing calibrated 95 and 85 against a measured reading.
The rail's rings show the engine's numbers without a target mark.

**This repo's plan moved past the release line, and names versions in full**: v7.19 →
`v7.21.0`, v7.20 → `v7.22.0`, v8.0 → `v8.0.0`, the same form as tags and CHANGELOG
headings; the plan `init` seeds says to write them that way. `until` stays pinned, and the
file's comment now says why: the computed horizon only applies to a plan with no dates.
Once bars exist, the calendar ends at the last of them. The seeded comment no longer
promises otherwise.

## plugin `v7.19.0` — 2026-09-16

**And the gap beside the sticky lane names is plugged.** The scroller pads itself 20px
and `left: 0` sticks to the PADDING box, not the border box — so scrolled bars slid
through that band and appeared next to the lane names, which is the one place a reader
reads them. The column now paints its own background across the band with a box-shadow
the scroller clips at the same edge: it plugs the gap exactly and spills nowhere.

**Three follow-ups from reading the rendered chart.** The wrap promised three lines and
the box had room for two and a half: 3 x 11px x 1.3 is 43px of text, plus the bar's 8px
of padding, against a row of 50 that left it 44 — so the third line was clipped through
its glyphs. The row is 58 now, and the line count is a named constant rather than a 3
written in two places. The work guides take the weight the date rules used to carry (1px
to 2px), since they are the only full-height lines left. And the second lane is `Fix`,
not `Bug`, in this repo's plan and in the one `init` seeds.

**The lane names were sliding away while the note panel stayed, and the reason was one
word.** The bordered box around the chart declared `overflow: hidden` for its rounded
corners, which made it the sticky column's scrollport — and a scrollport that never
scrolls never lets its sticky child stick. The note panel sits outside that box, so it
worked, which is exactly the difference a reader would notice. The radius moves to the
children that touch the corners and the overflow goes.

**A day is 11px now, not 7.** At 7 a week drew 43px and the readable-width floor inflated
it to 72 — nearly three days of borrowed room, which is what pushed a bar into its
neighbour's week. At 11 a week is 71px of its own and never meets the floor, which drops
to 30 and now only catches bars under three days, where no scale would give room for a
label. Titles wrap to three lines and the bar is tall enough to hold them, rather than
being cut mid-word on one.

That changes what the stacking net is FOR, and the tests say so: the week-apart pair no
longer clashes at all and must stay on one row, while the case that remains is two
one-day bars on consecutive days — 30px of bar, 11px between starts.

**Two bars a week apart were drawn on top of each other.** They do not overlap as dates,
so the row chooser put them on one row — and the renderer then drew each at the 72px
floor from starts 49px apart, so the second covered 23px of the first, its title with it.
The chart floors a bar at a readable width (a week asks for 43px), so `stackBars` was
comparing what was scheduled while the renderer drew what was floored. One function now
answers where a bar sits and how wide, and both read it: two bars whose DRAWN boxes
intersect take different sub-rows, and two far enough apart still share one, so a lane
grows only where it must.

The full-height vertical guides move with it. They ruled lines through the bars they were
meant to help read; now a solid rule marks each bar's start and a dotted one its end — a
start is a commitment and an end an estimate. `today` and the milestones keep their header
pills, so the dates are still findable on the ruler without a rule through the work.

And the track fills the width the lane column leaves instead of stopping short of it,
while keeping its true scale when the plan runs longer than the viewport.



**The plan was scheduling versions that had already shipped, for the second time.** It
placed `v7.9` on 30 September while the plugin stood at 7.18.0 and `v7.11.0` was already
a tag — the exact failure this file's own comment records from the last time, when it
planned v7.4 for a December that came after v7.4.0 went out. Milestones are renumbered
ahead of the release line (v7.19 / v7.20 / v8.0).

Ordering was checked and is not at fault: `_version_key` in the engine and `semverCmp`
in the viewer both compare numerically per segment, so v7.9 sorts before v7.10 by design
rather than by luck. Zero-padding the labels to `v7.09` was declined for the same
reason — it would diverge from the real tags (`v7.8.0`, `v7.11.0`) and from semver,
which does not pad.



**The lane column and the note panel stay put now.** Both scrolled away with the chart:
scroll two months right and the lanes had no labels and the note clipped its own first
words. Both are `position: sticky, left: 0`, because a lane the reader cannot name is a
row of bars with no subject, and the note belongs to the reader rather than to the month
the bar happens to sit in.

**The shipped band is named by the branch git is on.** "Shipped" said nothing a reader
did not already know from the band's position; what they could not see is which branch
they were looking at, and a map opened from a feature branch looked identical to one
opened from `main` right up to the moment someone acted on the wrong plan. `_map.json`
carries `branch` when git can answer, and it is excluded from the freshness diff exactly
as `repo` is — both are git-derived, so comparing them would fail `map --check` on every
branch and every fork. A detached HEAD answers the literal `HEAD`, which is not a branch:
absent beats a name that names nothing, and the band keeps its old label.



**A plan file a repo does not have is a plan nobody writes.** `init` scaffolded neither
`ROADMAP.md` nor `_planning.json`, so a fresh repo's Plan tab said "add milestones with
due dates or bars in _planning.json" — the empty case being the one with nothing to look
at, which is backwards: the repo that has planned nothing is exactly the one that needs a
calendar to plan ON. `init` now writes both, once, and never overwrites an edited one.

The seeded `_planning.json` deliberately carries **no `until`**. A horizon written into a
file goes stale by definition — this very file planned a version that had already
shipped, once. `default_horizon` computes it instead: the end of the current year, or
three months out, whichever is later. Mid-year that is the year end; from October it
rolls forward, so asked in December 2026 it answers March 2027 rather than showing one
month at the point a reader most needs the next quarter. Lanes start as Feature / Fix /
Release, which are a vocabulary, not a schema.

**Two deliberate "no"s are reversed, and named as such.** `_plan_span` returned
`(None, None)` for a plan covering no dates, reasoning that "a cadence needs something to
run alongside, and inventing a span from today would put markers on an empty chart"; it
now runs from today to the horizon. The chart's empty-plan message no longer fires when a
cadence alone is present. `REQ-PLANCADENCE-1000` CASE-5 asserted the old behaviour and is
replaced by `REQ-PLANHORIZON-1010` CASE-2.

**And a bug the seeding exposed twice.** `ROADMAP.md` is now in `init`'s `.reqmapignore`
seed: seeded before the extraction pass, the extractor read it as untagged prose and
drafted a requirement whose subject was the plan file, then stamped a membership tag into
it. `_read_roadmap` opens the file by name, so the scanner never needed it. Separately,
release dates did not extend the chart's range — a cadence running past the last bar
emitted dates the in-range filter then dropped, so the engine said a release lands and
the chart, never having grown to reach it, showed nothing and reported nothing.

This repo's own `_planning.json` is rebuilt to match: lanes Feature / Fix / Release, one
bar (the MCP server at W39), v7.9 / v8.0 / v8.1 kept, calendar through 31 December.
## plugin `v7.18.0` — 2026-09-15

**Four numbers in this repo's own front page were wrong, and every check passed.**
`CLAUDE.md` claimed 68 architecture requirements against 63, 159 code against 191, 236
total against 263, and 197-in-71-files against 263-in-72. An outside reader found it, not
a check — the exact failure this tool exists to prevent, sitting in the file every
contributor and every agent reads first. Three smaller things surfaced with it, each one
a number or a label that had stopped describing the code.

- **New `ARCH-DOCCLAIMS-071` / `REQ-DOCCLAIMS-1012` and gate rule `RM035`**
  (`reqmap_engine/docclaims.py`): a number a prose document marks as a corpus count is
  re-measured against the live corpus, and the gate warns when the two disagree. Opt-in in
  two independent ways — a document carrying no `<!--reqmap:KIND-->` marker yields nothing,
  and the new `DOC_CLAIM_FILES` config key names which documents are read at all — so a
  repository that wants none of it is untouched and pays one failed `open`. Warn, never
  error: `.githooks/pre-commit` runs the gate on every commit, and an error here would
  block every commit that adds a requirement until its author re-edited a paragraph.
  A marker naming a kind the engine cannot count is reported rather than skipped, because
  a mistyped kind that quietly checked nothing would be this rule's own failure mode.
- **`DocsAreTrue.test_the_corpus_counts_in_claude_md_are_current`** is the binding half for
  this repository: RM035 is portable but warn-only, and a warn inside a run that already
  prints thirty-odd warnings is detection in principle. The test asserts the marker SET
  before the numbers, so deleting a marker fails loudly instead of silently reducing what
  is checked.
- **The last line of a `gate` run is now the gate's own verdict.** `cmd_check` prints its
  counts where it runs, which is FIRST — a hundred lines above the end on this corpus — so
  the number a run finished on was the readability sub-report's. An auditor read that as
  the gate under-reporting itself by 32 warnings; the gate's count was right and its
  position was wrong. The sub-reports now name the check they belong to
  (`readability: N non-draft requirement(s) linted …`) and a final `gate: PASS — …` line
  closes the run. Nothing may print below it.
- **`design OOP: N/100` is now `design pass-rate: N%`.** The number at
  `design_report.py` is `round(100 * clean / files)` — the percentage of source files
  carrying zero advisory findings of any kind. It is not an object-orientation measure and
  not a graded score: a file with one flag and a file with fifty score identically. Renamed
  at all four engine sites, including the `_strip_generated` prefix in `mapcmd.py` that
  keeps the advisory number out of the map-freshness diff — changing the label without that
  prefix would have made `RM027` fail every time the design score moved.
- **Eight temporal terms added to `LINT_VAGUE_TERMS`**: `promptly`, `timely`,
  `periodically`, `regularly`, `frequently`, `soon`, `eventually`, `shortly`. A deadline
  with no unit is not testable, and the list had no temporal word at all. The obvious
  candidates `immediately`, `later` and `recent` are deliberately excluded: measured over
  this corpus they scored 12 hits and 12 false positives, every one positional rather than
  temporal ("a block starts at a `---` line immediately followed by `id:`"). The eight
  scored zero hits — silent here, firing on the shape that produced them.

## plugin `v7.17.0` — 2026-09-15

**A Gantt bar was a title and two dates.** It said when something was scheduled and
nothing about what it is, so the reader who did not already know went to look elsewhere
— and the place they would look, `ROADMAP.md`, already held the answer: the lines an
author writes under an item are where the reasoning lives, and the parser has been
collecting them as `context` all along. Selecting a bar now opens a panel below the
chart with that note, the bar's milestone, its horizon, and its requirement.

The join is `req:`, the one id both a bar and a roadmap item carry. A bar no item claims
opens the panel with its own title and dates and no note, rather than nothing happening.
Context written as an HTML comment renders as its text: the `<!-- -->` markers are how a
plan file hides a note from a Markdown reader, not part of what the note says.

**The Horizons mode is gone with it.** A plan with dates and a plan with horizons were
two pictures of one file, and the dated one is the one people read. `Horizons.jsx` is
deleted and the Roadmap tab offers Versions and Plan; a reader whose stored choice was
Horizons lands on Plan instead of on a mode with no matching option.

What did NOT go is the data. `_map.json` still carries `roadmap`, every item with its
horizon, `req:`, `unpark:`, done flag and context — the panel reads it, and `gate
--audit` still reports a `req:` that names nothing and a `Later` with no `unpark:`,
both straight from the file. Dropping the payload to remove one of its renderings is
the mistake `REQ-DESIGN-991` already refused once: the data stays in the artifacts.

`REQ-VIEWER-999` is rewritten rather than retired — one of its two binding clauses was
about the payload and still holds. Its five cases are replaced, and the five SSR smoke
checks that asserted the three columns are replaced by seven for the panel, the join
and the comment stripping.

## plugin `v7.16.0` — 2026-09-15

**`clarify` counts; it does not read — and until now nothing told the assistant to do
the reading.** The engine says so in its own output: *"there are 6 clauses and 5 cases.
This check counts, it does not read, so it cannot say WHICH — that is the part only you
can do."* That sentence described a job no instruction assigned, so an open question
reached the user as the engine's own wording — a count, with no way to act on it.

Both `SKILL.md` and `SKILL.universal.md` grow an **Advisory clarify answers** step,
sibling to the Advisory doc-sync step and built the same way: the engine's deterministic
half is the count, the assistant's semantic half is reading the requirement. Whenever an
open question reaches the user — from `clarify <ID>` or from `gate --risk`'s buckets —
the assistant now owes two things instead of a relay: ONE synthesized question naming
the specific undecided thing in the requirement's own vocabulary (several findings that
are the same ambiguity collapse into one; one that turns out to be already answered is
reported as answered), and **2-4 concrete answer options** the user can pick — "add
CASE-6 asserting X", "fold clause 4 into CASE-2", "move clause 4 to [[OTHER-ID]]" —
recommendation first, each with what it costs. Never a restatement of the question,
never "clarify this", and never a `lint_exempt`, which is the reflex this step exists to
replace. The picked option is written into the requirement and the command re-run, so
the question disappears because it was answered rather than silenced.

No engine change: `clarify --json` already emits every field this needs. The Claude Code
variant presents the options with `AskUserQuestion`; the universal variant as a numbered
list, since that tool is not available to every assistant.

## plugin `v7.15.0` — 2026-09-15

**Two freshness verdicts could come back green after measuring nothing.**
`_stale_artifacts` reads an absent artifact as "nothing committed to be stale against"
— right for a consumer who never runs `map`, wrong for a file git is tracking, where
the absence is a gap. With `_map.json` gone from the working tree the gate still
printed `OK  map is fresh.`, a verdict reached by comparing zero files, in a repo
whose whole thesis is anti-drift. New `_absent_tracked_artifacts` asks git whether the
missing artifact is tracked and reports it when it is; `map --check` fails on it and
RM027 warns, so both read the same answer as before. A run that compared no artifact
at all now says `OK  no committed map to check.` instead of claiming freshness it did
not measure. The consumer convention is untouched: no git, no work tree, or an
untracked file all still mean "not tracked", so a repo that never committed a map
passes exactly as it did.

The same shape in CI: `npm run sync` exits 0 when it cannot find the engine export and
the app falls back to a baked dataset, so the `artifacts` job's SSR smoke — added
precisely to run the viewer against this repo's REAL registry — would have run against
the stand-in and reported green. `sync-data.mjs` grows `--require`, which makes that
fallback fatal, and the workflow passes it. A local `npm run sync` still falls back.

**And the seam that lets a dropped field disappear in silence is now asserted.**
`adaptNode` turns any key it cannot find into `[]`/`""`/`null`, so a field the engine
stops emitting renders as an empty panel with nothing going red — as `roadmap` and
`history` did for two releases (v7.6.0–v7.8.0). No test described the payload's SHAPE,
only a few of its values. `MapPayloadShape` freezes the 26 keys `_build_map_data` puts
on every node and the three top-level graph keys, and names `clauses`/`covered`/`i18n`
as attached afterwards by `cmd_map`. Drop a key and it fails with the key's name and a
pointer to `loadData.js`, which forces the adapter to change in the same commit.

No schema change: not one emitted key was added or removed.

## plugin `v7.14.0` — 2026-09-15

**The stale-instruction guard was a member of a requirement that said nothing about it.**
`check_retired_verbs.py` carried `implements: ARCH-SELFGATE-039` while that requirement had
exactly two obligation sentences — the five files that wire the gate, and the documentation
checks — and neither described a guard that reads the engine's live CLI surface and fails a
merge when an instruction names something gone. Its own suite carried no `tested-by:` either,
so 12 passing tests linked to nothing.

- **New `REQ-SELFGATE-1011`**, the third child of `ARCH-SELFGATE-039`: seven clauses for what
  the guard actually promises — the live surface read from `COMMANDS` and from the parser's
  own `add_argument` calls; an invocation reported but a mention not; a removal note (English
  or Romanian) retracting the line it appears on; a flag belonging to the call it follows and
  not to a neighbour command after a backtick, quote or shell operator; the flag half skipped
  rather than accusing everything when the engine cannot be read; a missing extra root exiting
  2 rather than passing; a finding exiting 1 with file, line and kind.
- **Six cases, all six tagged.** The suite's 12 tests now carry `verifies:` per case and the
  file a `tested-by: ... @unit`. Verified by mutation: dropping the removal-note skip fails
  CASE-4 (three tests), reading a call's flags to end of line fails CASE-5 (two), and removing
  the fail-open fails CASE-6.
- The guard caught the requirement's own prose while it was being written — an intent
  blockquote quoting `findings` as an example of a stale instruction reads as a live one. The
  sentence now names the verb without the invocation form, which is the repo's convention.
- `gate --risk` reports **"Nothing pending"** for the first time: no untagged file, and every
  confirmed requirement implemented, tested and intent-checked.

## plugin `v7.13.0` — 2026-09-15

**A sentence in `CLAUDE.md` said the engine reported three design findings on itself. It
reported ten.** Each of the seven was arguably fine on its own; the defect was that the
document had stopped describing the code — the one failure this repo exists to catch, found
by reading `gate --design`'s own output instead of the paragraph about it.

- **Seven undocumented findings closed.** `reqmap.py` was 502 lines against a 500 bar: the
  117 lines of `add_argument` wiring moved to `reqmap_engine/cliflags.py`, leaving the CLI
  at 385 (parser assembly, dispatch, the Python floor). `site.py` was 496 and my own line
  wrapping pushed it to 501, so the 300-line HTML literal moved to
  `reqmap_engine/site_template.py` — the template is data, and the module is now 196 lines.
  Fourteen over-wide lines wrapped across five modules; `_parse_roadmap_from_text` and
  `_parse_cadence` each lost a level of nesting to an extracted helper (an `elif` chain is
  one nesting level per branch in the AST, which is what put both at five).
- **`rules.py`'s 32 top-level definitions stay, and are now argued rather than silent.** The
  file IS the gate registry (ADR-0026, one `@gate_rule` function per check), so splitting it
  to satisfy a count would fragment the single place the rules live.
- **The claim is now a test** (`DocsAreTrue.test_the_engine_reports_the_documented_design_findings`,
  `REQ-SELFGATE-990` CASE-4). It reads the number out of `CLAUDE.md`, runs the design review
  over the package, and fails naming both numbers and every finding reported. A second test
  pins the module count, which had read 49 against 51 files before this change. Accepting a
  finding is now a decision that must be written down, not a number that can quietly grow.
- **`history.py` was traced to nothing.** `REQ-HISTORY-1003` had six members across four
  files — every place that calls or renders the shipped history, and not the 121-line module
  that parses it. Four of its six contract clauses live there, unwatched by `_memberlock`.
- `ROADMAP.md` is in `.reqmapignore`: it is INPUT the engine reads, not an artifact derived
  from a requirement, so a `generated-from:` tag would have the drift gate call a
  hand-written plan stale whenever the requirement that reads it changed.
- Two prose warnings fixed (a clause opening with a bare "It", a `must` the Contract header
  already binds). `check_retired_verbs.py` learned that the CLI's flags now live in two
  files — its own suite caught that the guard had gone silent on all 41.

## plugin `v7.12.0` — 2026-09-14

**The Gantt header now says which week of the year it is, and two dead things stopped
pretending to be alive.** (Review of 2026-09-14.)

- **ISO week-of-year labels on the plan Gantt.** `buildWeekBands` was dead code that took
  a day count and numbered from 1, so the same calendar week read `W1` in one chart and
  `W5` in another. It now takes the chart's origin and emits the real ISO-8601 week
  (Monday start, week 1 holds the year's first Thursday) — the number two people can say
  out loud and mean the same thing by. A band under four days wide renders no label
  instead of a clipped one.
- **The ghost-bar branch is gone** (`app/src/lib/planBars.js`, 66 → 44 lines). It minted
  bars from `milestones[].items[]`, dating each two weeks before its milestone's `due`.
  Every milestone in the corpus carries `items: []`, so it produced zero bars for its
  whole life while standing as a second, undocumented way to author the same object. The
  dashed border in `PlanGantt` that only `kind: "ghost"` could select went with it.
- **One source for the plan was proposed and rejected on measurement**
  (`docs/plan-source-audit.html`). Five of six bars already match a roadmap item, so the
  measured divergence is 1, not the 10 the proposal's headline claimed — that zero came
  from the instrument, not the corpus. `ARCH-ROADMAP-038`'s Notes carry the reopen trigger
  as two numbers: ≥ 2 item/bar divergences AND ≥ 1 freshness recurrence, refuted if on
  2027-03-14 they read under 2 and zero.
- **The `ROADMAP.md` header named two files that do not exist** —
  `docs/roadmap-preview.html` and `docs/planning/roadmap.excalidraw`, both gone with the
  excalidraw split at `v6.1.0`. It now names the surface you actually edit.
- The hand-kept `scores` pair in `_planning.json` was audited for deletion and **kept**:
  `Rail.jsx` reads it as *targets* compared against the computed health and design scores
  (95 vs 97, 85 vs 62), not as a duplicate of them. Deleting it would have removed the
  only signal that says design is 23 under its goal.

## plugin `v7.11.0` — 2026-09-14

**What a review of three open items actually returned: one of them was a
release-blocking bug filed as a courtesy, one was a capability this repo deleted six days
earlier, and the cheap one surfaced three broken links in our own corpus.**
(Review of 2026-09-14.)

- **`pyramid.py` was untracked while `levels.py` imported it.** `levels.py:7` does
  `from .pyramid import (...)` at module scope and sits in the CLI's startup chain, so a
  fresh checkout of the previous changeset raised `ModuleNotFoundError` on `import reqmap`
  — `gate --help` included. Not a stale map: a **dead engine**, invisible on the author's
  machine because the working tree has the file and `sync_reqmap.sh` copies from it.
  Now tracked, and `DocsAreTrue.test_every_engine_module_is_tracked_by_git` fails the suite
  for any engine module git does not have.
- **New RM034: a `verifies:` tag that points at nothing** (`ARCH-ACVERIFY-019` /
  `REQ-DANGLINGVERIFY-1009`). RM013 read one direction only — a labelled case with no tag.
  The reverse was unguarded, and it is worse than cosmetic: a bogus label is exactly what
  switches RM013 ON (coverage becomes non-empty), so one typo printed
  `0/2 automatable criteria carry a verifies: tag` for a file that plainly carries one.
  RM034 also reports a `verifies:` naming a requirement that does not exist — `RM001` reads
  `members` and never the per-case coverage, so that link was unreported by both rules.
  - First run on this repo's own 1061 hand-written tags found **three** real dangling
    labels (`ARCH-DECOMPOSE-050#CASE-8` of seven, `ARCH-MAP-007#CASE-7` of five, and four
    copies of `REQ-TRANSLATE-938#CASE-5` of three) plus a phantom `REQ-X#AC-1` that the
    grammar's own doc comment had been feeding the scanner. All four are fixed here; in
    every case the child-level tag on the same line was already correct.
  - It compares against `_labeled_acs`, every declared label — not RM013's
    `_automatable_acs`, which drops inspection-only criteria a tag may legitimately name.
- **`init --plan` now states the id `init` will mint**, as `draft_id` beside `suggested_id`
  (`REQ-PLANDRAFTID-1010`). Disclosure, not unification: `suggested_id` is a group-level
  authoring name that may span several files, while the writer mints one id per file whose
  `DRAFT-` prefix is a marker asserted in `ARCH-EXTRACT-008`'s confirmed cases and keyed on
  by `init --wipe` and the risk report. Renaming either side would break a live marker to
  fix a reporting gap. `_draft_id` moved into `candidates.py` so the plan can call it —
  `draft.py` imports `candidates.py` and never the reverse — with its behaviour unchanged.
- **Declined: `clarify --link-cases`.** It is `sync --suggest-verifies` / `verifies.py`
  (197 lines), retired six days ago in `be78724` as ADR-0037 decision 4's own first pass,
  with `ARCH-SUGGESTVERIFIES-047` still at `status: deprecated`; the proposed TF-IDF matcher
  is looser than the whole-token + distinctive-id + refuse-on-ambiguity guards that were
  deleted. Its premise ("per-case linking never happens by hand") is falsified by this
  repo's 1061 hand-written tags, and RM013's `if labels and covered:` guard means it would
  have *started* warnings on a zero-tag corpus rather than stopped them. If it is ever
  wanted, the instrument is un-deprecating that requirement under a superseding ADR, with a
  published hold-out precision against the measured 0.2414 chance baseline.

The vendored viewer is rebuilt from `app/` (`npm run build:viewer`), since the BAKED
fallback fixture and the SSR smoke both changed with the contracts above.

Engine `2026-09-14.5`. 1126 tests (+9); gate 0 errors.

## plugin `v7.10.0` — 2026-09-14

**Five gaps the Dashboard_Sync feedback found, each one a place where two parts of the
engine answered the same question differently**
([the report](docs/audit/2026-09-14-feedback-flat-corpus-dashboard-sync.md), items A–E).

- **A file the scan cannot decode is now named, not half-read.** Four call sites opened
  source files with `errors="ignore"`, which turns a UTF-16 file into its text interleaved
  with dropped NULs: every tag in it silently stopped being a member and its line count
  doubled (a 2041-line `.mq4` reported 4089). One decoder — `read_source_text` /
  `read_source_lines` in `scan.py` — now serves `scan_all`, `_walk_code_lines`,
  `candidates._file_facts`, `orphans.orphan_code_files` and the draft writer. A UTF-16 BOM
  is decoded, so tags inside a MetaEditor-saved file are ordinary members; a file that stays
  undecodable is reported by the new **RM033** (warn, exit 0) instead of counting as
  untagged forever. Splitting is `io.StringIO(..., newline=None).readlines()`, not
  `str.splitlines()`, which would break on form feed and shift every later tag's line
  number. New `ARCH-UNREADABLE-070` / `REQ-UNREADABLE-1004`.
  - The BOM-less test is NUL **density**, not "contains a NUL": this repo's own
    `app/src/lib/search.js` is valid UTF-8 with two deliberate NUL sentinels in a string
    literal, and the presence test dropped four real member tags — the exact failure the
    decoder exists to prevent, inverted. It errs toward reading the file.
- **`--plan` and the write path now share one definition of "already accounted for".** The
  plan counted only `implements:`, the write path counted every role, so a test file linked
  by `tested-by:` was reported as a NEW draft `init` would never write — 123 reported
  candidates on a 96%-tagged corpus, about 120 of them tests. Both now read
  `tags.tagged_files`. New `REQ-PLANTAGGED-1005`.
- **`--plan` carries the pyramid it would write.** `plan.json` held zero `level` keys, so
  the only way to see what rungs a run would produce was to let it write every file first.
  Each candidate the write path would draft now carries `level` and `arch_id`, and the plan
  carries `pyramid: {architecture, system}` — minted by the same function the writer uses,
  which moved one layer down into `candidates.py` for the purpose. A candidate that is
  already linked carries `null` for both: it is not drafted, so no rung is claimed. New
  `REQ-PLANLEVEL-1006`.
- **`init` links each source to the draft it wrote.** It wrote the stub and left the file
  untagged, so the stub had zero members, the file stayed in the untagged bucket, and
  `gate --risk` kept proposing the `init` that had already run; a consumer deleted fifteen
  such orphans by hand. The tag is spelled in the file's own comment form (`#`, `//`,
  `/* */`, `--`, `<!-- -->`), goes after any line that must stay first (shebang, XML/HTML
  preamble, `@charset`), preserves the file's line endings, and is `tested-by:` for a test
  path. Already-tagged and undecodable files are skipped. `init --wipe` now drops a
  whole-line tag rather than leaving a blank line, so wipe-then-init is a fixed point. New
  `REQ-INITTAG-1008`.
- **The two untagged reports name one list.** The risk bucket skipped files that carry no
  tag by contract (decision records, CHANGELOG, LICENSE, issue templates) and the
  per-directory ratio counted them, so a consumer who tagged everything the bucket named
  still read 270/272 — two files named nowhere, holding the ceiling below 100% forever.
  `orphans.untaggable_by_design` is now the one predicate both use, and the ratio states how
  many files it excluded and points at the other report. The JSON form gains
  `excluded_by_design`. New `REQ-UNTAGGEDSET-1007`.

Engine `2026-09-14.3`. 25 new regression tests (1116 total); gate 0 errors.

## plugin `v7.9.0` — 2026-09-14

**The level retrofit writes the whole pyramid, in `init`'s shape**
([ADR-0038](docs/adr/0038-the-retrofit-writes-the-whole-pyramid-in-inits-shape.md)).

Measured on the first real consumer corpus the retrofit met (194 requirements, 152
confirmed, none levelled): `clarify --levels --apply` produced **193 architecture / 0 code**
and took the gate from **0 to 304 warnings**, all RM032. The corpus has 0 `verifies:` tags
and 122 `tested-by:` files, so the old rule — `code` only with a `verifies:` tag — put every
per-file behaviour group one rung too high, and then RM032 correctly said so twice per
requirement. The model was right; the classification was wrong.

- **`code` is the default for a requirement bound to code.** `architecture` is proposed only
  where the engine has evidence of a GROUP: two or more contract groups (the bold labels
  `clarify --decompose` splits on) or a `lint_exempt: [over-scoped]`/`[ac-count-high]` entry,
  and the reason names `clarify <ID> --decompose --apply`. Under-specification (few cases,
  no test) stays lint's finding and never moves a requirement up a rung.
- **`--apply` writes the two upper rungs and the edges**, exactly as `init` does for a fresh
  repo: one draft `ARCH-<FAMILY>-001` per id-prefix family with `LEVEL_FAMILY_MIN` (3,
  tunable) or more code members (`JS-TIMELINE-001` → `ARCH-JS-001`; smaller prefixes share
  `ARCH-NEEDS-A-NAME-001`), `SYS-NEEDS-A-NAME-001` at the apex — written by `init`'s own
  function — and `satisfies:` from every code requirement to its family and from every
  placeholder or unlinked architecture requirement to the apex. `draft` stubs get no edge;
  a requirement that already points somewhere is untouched; an existing placeholder is
  reused; a second run writes nothing. The family is the prefix the author typed —
  `depends_on` is still never read as the level axis (ADR-0036 stands). The read-only run
  prints the whole plan beside the rung proposals.
- **RM032 is unchanged**: every `code` has an `architecture`, every `architecture` has a
  `code` and a `system`. What the retrofit writes passes it by construction.
- New engine module `reqmap_engine/pyramid.py` (the upper rungs, the edges, and the
  frontmatter-edit helper the rung writer now shares). `REQ-LEVELRETROFIT-985` bullets 3–4 +
  CASE-2 and `REQ-LEVELRETROFIT-987` CASE-2/3 change accordingly. Engine `2026-09-14.2`.

## plugin `v7.8.1` — 2026-09-14

**Fix: `loadData` dropped `roadmap` and `history` on the floor, so the Horizons mode and
the Shipped band never rendered in a real viewer.**

`loadData()` copied the engine export into the app key by key. That hand-kept whitelist
was never extended when `roadmap` shipped in `v7.6.0` or `history` in `v7.8.0`: the engine
emitted both, `window.__REQMAP_DATA__` carried both, and the app received neither. The
Roadmap tab offered only `Plan | Versions`, the Gantt had no `Shipped` band, and the rail
badge read `0`.

**Every existing check passed through it.** The SSR smoke adopts the export *directly*, so
seventeen green assertions about Horizons and the Shipped band were all testing a path the
viewer does not use. The fix is the shape, not the list: the export is forwarded whole with
only `nodes` adapted, since `adoptMapExport` already validates each key it knows — so the
next key added needs no edit here, and cannot go missing the same way.

- New smoke checks go through `loadData`, and fail without the fix (verified by reverting it).
- The rail's Roadmap badge counts open `ROADMAP.md` horizons as well as open `TODO.md`
  items. It read `0` the day this repo retired its own `TODO.md`, with ten open items one
  click away — which reads as "nothing here", and is most of why the tab looked missing.
- **Plan is the landing view** when a plan exists; Horizons is one click away. Plan answers
  both questions at once — what shipped, on the band, and what is scheduled, right of today.

## plugin `v7.8.0` — 2026-09-14

**A monthly release cadence, and the past on the same timeline as the plan.**

- **`every: month`** joins `every: week` in `_planning.json`'s `cadence` block. `on:` means
  a different thing per period — a weekday for a week, a day-of-month for a month — so each
  carries its own default: Friday, and the month's **last day**. A day number is capped at
  28 on purpose: a plan pinned to the 30th silently skips February. This repo switched to
  monthly, which turns 37 Friday rules into 9 month-ends.
- **Shipped history** (`REQ-HISTORY-1003`). `_map.json` now carries `history`: one row per
  calendar month of releases, read from `CHANGELOG.md` — the dated `## plugin` headings a
  repo following the release discipline already writes. Each row has its release count,
  first and last date, every version in it, and the headline of its **landmark** release.
  The Plan Gantt draws it as a `Shipped` band left of the today line, so "what happened"
  and "what is next" share one timeline instead of living in two charts that cannot be
  compared across a `today` they do not share.

On this repo: **100 releases, 2026-06-04 → 2026-09-14**, four month rows.

| | | |
|---|---|---|
| 2026-06 | 10 releases, `v1.11.0` → `v2.8.1` | **v2.0.0** — Breaking — intent-verb CLI |
| 2026-07 | 4 releases, `v2.11.0` → `v2.13.0` | **v2.13.0** — Ranked requirement search |
| 2026-08 | 22 releases, `v2.14.0` → `v2.29.2` | **v2.29.0** — Ten findings from a consumer session |
| 2026-09 | 64 releases, `v2.29.3` → `v7.8.0` | **v7.0.0** — The engine is a package behind a thin CLI |

Three decisions worth naming, each of which was a wrong answer first:

- **Derived, not stored.** The history comes from `CHANGELOG.md`, not a sidecar and not
  `git log`. A sidecar drifts from what was actually released; tags record every commit,
  including the ones that fixed the previous commit. A CHANGELOG heading is the author's own
  statement that something shipped, which is what "in broad strokes" asks for.
- **An undated heading is skipped, not guessed at.** This repo carries
  `## plugin \`v3.5.0\` — superseded, never released`. A version that never shipped has no
  place on a timeline of what shipped, and its body must not be absorbed into the dated
  entry above it either.
- **The month's landmark is its biggest step, not its first or last release.** The first is
  whatever happened to land first, often a patch on the month before; the last is the same
  problem at the other end. A major beats a minor beats a patch, newest among equals.

One bug found while building it, in this repo's own data: the headline extractor skipped
every line starting with `*`, which is a bullet — and also every `**bold**` headline, which
is how all 100 entries open. The chart was labelled with the second line of each paragraph.
`* ` with the space is the bullet.

## plugin `v7.7.0` — 2026-09-13

**Plan drift: which planned items cite code that has moved on without them.**
(`ARCH-PLANDRIFT-069`, closing §15/§16 of the Management_Dashboard feedback.)

The bridge between a plan and the code ran one way: `new --from-todo` turns a written item
into a requirement, and nothing ever checked the item again. The failure a consumer lived
four times is the other direction — the code gets fixed, the note stays written. On
2026-09-05, fourteen of sixteen candidate items in their repo were already done; they found
out by opening each file by hand.

`gate --audit` now reads the code references an open plan item cites — file paths and
backticked identifiers — and reports two things:

- **`sure`** — a cited path that names no file, or a cited identifier absent from the code.
  Mechanically checkable. A human still decides what it means.
- **worth re-reading** — every citation resolves, but a cited file was committed after the
  item's own date. Never a reason to close anything: in the case that motivated this, the
  path, the symbol AND the line were all still correct and the code had been fixed
  underneath them.

**Nothing here closes an item, edits a plan file, or changes an exit code.** A list that
verifies itself is the very error this exists to catch.

**Six false-positive classes, each paid for rather than theorised.** Four came from the
consumer's first run over their own 56-item list and are quoted in their report; two more
were found on this repo's plan the first time the check ran here. They are written as
behaviour with a test each, so removing a guard fails a test instead of quietly re-admitting
nine false positives:

1. **Extension ordering.** `ts` before `tsx` in the alternation makes
   `EmployeeDocumentList.tsx` match `.ts`, leaving an orphan `x` and a file that "does not
   exist". Nine false positives from one ordering. The list is now sorted longest-first, so
   it can be extended without re-learning this.
2. **A shortened path is not a wrong one.** `app/common/errors.py` for
   `apps/api/app/common/errors.py` is benign — the cited segments are a suffix. But
   `app/documents/x.py` for `apps/api/app/signing/x.py` is wrong: the module differs.
   Matching whole SEGMENTS separates them; a plain `endswith` would call `errors.py` a
   match for `my_errors.py` and quietly rehabilitate real typos.
3. **Symbol scope is the whole tree, not the cited files.** Notes cite ambiguous paths with
   dozens of namesakes; confronting a symbol only with the resolved files reported
   `to_response`, `decrypt_cnp` and `EmployeeDosar` as missing when all three exist. Prose
   files are indexed for paths and NOT for symbols — a changelog records what a name used
   to be, and counting that as existing makes the check permanently silent.
4. **The date is inherited from the section.** Items in an audit batch carry their date
   once, in the opening paragraph, not per line. Without inheritance the freshness check
   skipped exactly the items it was written for.
5. **A version is not a date.** `\b\d{4}-\d{2}-\d{2}\b` matches the date half of
   `2026-06-19.1`, because `.` is a word boundary — the item was then dated off a version
   string it merely quoted, and every file it cited looked changed since.
6. **A plan target is not a stale reference.** `TODO.md → docs/history/TODO-archive.md`
   cites a file the item exists in order to CREATE. One signal cannot separate that from
   trap 2's wrong-module case, where the directory is equally absent and the report IS
   wanted; two can. Basename elsewhere → wrong path, report. Basename gone but the
   directory occupied → deleted, report. Neither → new ground, silent.

**The limit, stated in the module's own docstring:** a fix that leaves the path, the symbol
and the line exactly where they were is invisible to any check of form. The only signal
there is the date, and a date is not proof — it is a reason to read. A detector claiming
more would be worse than none, because it would make the list look self-verifying.

Also: `_parse_roadmap_from_text` now carries each item's trailing comment block as `context`
and its section's first date as `section_date`, which is what lets the two rules above read
citations and dates from wherever the author put them. Run on this repo's own `ROADMAP.md`:
0 sure, 0 to re-derive.

## plugin `v7.6.0` — 2026-09-13

**A Horizons tab, a weekly release cadence, and one tab fewer.**

- **Roadmap → Horizons** (`REQ-VIEWER-999`). `_map.json` now carries `roadmap`, the parsed
  `ROADMAP.md` items, and the Roadmap tab renders them as three columns — Now, Next, Later.
  An item whose `req:` resolves opens that requirement; one that does not renders as plain
  text rather than a link to nowhere. A `Later` item shows its `unpark:` condition. The mode
  is offered **only** when the export carries horizon items, so a repo with no `ROADMAP.md`
  sees exactly the modes it saw before. `Not now` is parsed and deliberately not drawn: a
  decision against doing something is not work, and does not belong in a column beside work.
- **Release cadence** (`REQ-PLANCADENCE-1000`). `_planning.json` may carry
  `cadence: {every: "week", on: "friday"}`; the engine computes one release date per week
  across the span the plan's own bars and milestone dues already cover, and the Gantt draws
  a rule at each. The dates are computed **once, in the engine**, and only placed by the
  chart — weekday arithmetic in two languages is how a chart comes to disagree with the tool
  that fed it. A period the engine does not implement yields no cadence rather than a series
  computed on a guess, and a long span truncates at `CADENCE_MAX` (120) instead of drawing an
  unreadable rule per week. `every: week` is the only period today; the key is shaped so
  adding more is a configurator, not a rewrite.
- **The Spec tab is gone.** `ExplorerView` already rendered `SpecDoc` — the same document
  component — beside a hierarchy tree, filters, a breadcrumb and the link panel. The Spec tab
  was that document beside a 220px flat list, so it was the poorer half of a duplicate.
  `SpecView.jsx` is now `SpecDoc.jsx` and exports the document and `ENFORCED`; only the tab
  and its nav went.

**One test was passing for the wrong reason.** `i18n: requirement title stays in the
author's language` asserted `specRo.includes(title)` against `ARCH-MAP-007`, whose title this
repo's own `_i18n/ro.json` cache DOES translate — it passed only because the Spec tab's nav
listed every title untranslated beside the document. Removing the tab exposed it. It now
asserts what it means, on a requirement with no cache entry: the chrome toggle alone never
translates content. A cached translation still renders, with its badge — that is
`REQ-TRANSLATE-938`'s axis and a different question.

## plugin `v7.5.0` — 2026-09-13

**The Specification Hierarchy diagram is gone, `--suggest-verifies` is gone, and the
engine finally reads `ROADMAP.md`.**

- `_map.md` is back to **4** Mermaid blocks: System Map, Req→Code, Dependencies, Risk.
  `_mermaid_hierarchy` and its legend entry are deleted, `REQ-MAPDIAGRAMS-875` is
  `deprecated`, and `ARCH-MAPDIAGRAMS-055`'s cases renumber 3/4/5 → 2/3/4 (the three
  `verifies:` tags that pointed at them moved in the same commit). CLAUDE.md already
  said four; the document now agrees with it again.
- `sync --suggest-verifies` no longer parses. Its one-release alias window opened in
  v7.3.0 and stayed open through v7.3.4; the flag, its dispatch branch and the mention
  in `--apply`'s help are all removed. `gate --implement` keeps ITS window until v7.6.0.
- **`ROADMAP.md` is read** (`REQ-ROADMAP-998`). `- [ ]` / `- [x]` items under the four
  reserved horizons — `Now`, `Next`, `Later`, `Not now` — are parsed with their `req:`
  id and `unpark:` condition. `gate --audit` reports the two claims in a plan file that
  a machine can actually check: an item whose `req:` names an id the corpus does not
  have, and an open `Later` item with no `unpark:`. Both advisory; a repo with no
  `ROADMAP.md` sees nothing.

**Consumer feedback (Management_Dashboard), two items closed:**

- **§14** — `gate --audit` now prints the roadmap-lag lines, and `--json` carries them
  under `roadmap`. They existed since `REQ-AUDIT-973` but were reachable only from
  `sync`'s tail, so the report named "audit" was blind to the one signal that says the
  roadmap feature is *inert for this repo*. A consumer reported reading the engine's
  source to find that out. Deliberately not added to the bare `gate`: the commit hook
  runs that on every commit and ADR-0020 draws the line there.
- **§12** — the `depends_on` cycle warning now names its visible symptom. The map
  layout ranks by longest path, which does not converge on a cyclic graph, so a cycle
  stretches the canvas and its edges render as near-horizontal lines. "The map looks
  like stripes" does not read as "the graph has a cycle" to anyone who has not been told.

**`ROADMAP.md` corrected.** Four `Now` items were checked `[x]` while the code said
otherwise — the roadmap parser, the viewer's Now/Next/Later columns, the `roadmap_unmapped`
next-step, and a Hierarchy threshold that never existed. Two are now true (this release
made them so), two are unchecked with the evidence recorded inline.

## plugin `v7.4.0` — 2026-09-13

**ADR-0037 pass 2: `gate --implement` is retired.** The brief it printed is the
requirement itself — obligations, cases, required tags — and `gate --show <ID>` prints
the same facts from the same corpus. `ARCH-IMPLEMENT-063` and its two children are
`deprecated`; `reqmap_engine/implement.py` is deleted. Measured yield: 12,306 → 12,168
lines over `reqmap.py` + `reqmap_engine/` (−138).

- `--implement` is still ACCEPTED by argparse for one release and prints a sentence
  naming its replacement, then exits 0 — the alias window `--suggest-verifies` got in
  v7.3.0, so a consumer following an older doc does not meet `unrecognized arguments`.
- `clarify` now ends at `next: reqmap.py gate --show <ID>`. It was the one caller that
  issued the retired advice, and ADR-0037 named it as the only blocker on this pass.
- Registry: the `--implement` entry is gone from `COMMANDS`, so `tool_definition.json`
  and the `SKILL.universal.md` command table regenerate without it.

## plugin `v7.3.4` — 2026-09-13

**Planning Gantt in Planificare, plus map zoom and a viewer split.** Optional
`requirements/_planning.json` declares score targets, milestone due dates, lanes and
dated bars. The viewer Planificare tab has two modes: **Plan** (months on X, swimlanes
on Y, today line, milestone flags) and **Versions** (the existing chip grid). Map zoom/fit
is shared with Roadmap. The viewer Design-OOP split extracts `Rail`, `TopBar`, `canvasZoom`,
and per-view parts.

- `_planning.json` is exported on `_map.json` as `planning` (legacy alias `targets`).
- Rail gauges show target vs current (health / design OOP).
- Engine: `reqmap_engine/targets.py`; vendored viewer rebuilt.

## plugin `v7.3.3` — 2026-09-13

**Planning sidecar in the viewer.** Optional `requirements/_planning.json` (legacy:
`_targets.json`) declares milestone due dates, planned items not yet in `TODO.md`, and
optional score targets; `sync` exports it in `_map.json` and the viewer shows it on the
Planificare tab and the rail gauges — including future milestones with no work filed yet.

- `_planning.json`: `{ milestones: { "vX.Y": { due, label, items[] } }, scores?: { health, design } }`.
- Planificare tab: ghost chips for `items`, due date + label per column, “next due” in toolbar.
- Rail: target marker on the gauge ring + “target N — on track / N below”.
- Engine: `reqmap_engine/targets.py`; vendored viewer rebuilt.

## plugin `v7.3.2` — 2026-09-13

**Map zoom and viewer refactor.** The interactive map gains zoom/fit controls
(shared with Roadmap), and the viewer's Design-OOP candidates are cleared by
extracting shared components (`canvasZoom`, `Rail`, `MapParts`, `SpecParts`,
`ProblemsPanels`).

- Map toolbar: zoom −/+ , reset, **Fit**, ctrl+scroll — persisted per reader in
  `localStorage`.
- Hierarchy layout (`computeHierarchyLayout` in `layout.js`) uses `satisfies` /
  `satisfied_by` edges top-down; each architecture node shows its code-child count.
- `adoptMapExport()` replaces six `set*` functions in `data.js` (prefix-family fix).
- Vendored viewer rebuilt (`plugin/scripts/_map_viewer.html`).

## plugin `v7.3.1` — 2026-09-09

**A milestone whose work has all shipped is a finished column, not a missing one.**
`RoadmapView` derived its milestone axis from open TODO items only, so a version whose
every `TODO.md` item was ticked reached the axis through no signal at all: the column
disappeared and the chart jumped to the next version, reading as a milestone that was
skipped. A milestone is real once `TODO.md` groups anything under it, done or not.

- The chips inside the column are unchanged — still filtered to the open items, so a
  finished milestone renders as an empty column rather than as a gap. `REQ-VIEWER-995`'s
  clause that a completed item renders nowhere still holds, and is still verified.
- One new clause and `CASE-4` on `REQ-VIEWER-995`, with the SSR smoke check that fails
  without the fix and passes with it. Drift on a confirmed contract accepted with this
  entry as the reason.
- The vendored viewer (`plugin/scripts/_map_viewer.html`) is rebuilt, which is what makes
  the fix reach a consumer's `_map.html`.

## plugin `v7.3.0` — 2026-09-08

**Pass 1 of the command-surface cut: `sync --suggest-verifies` is retired.** The first and,
for now, only mode the 2026-09-08 review cleared,
recorded as [ADR-0037](docs/adr/0037-the-command-surface-is-already-five-the-cut-is-one-mode-per-release.md).
It was chosen over the smaller `gate --review` because blast radius measured in test
functions missed that `--review` is the only engine command a shipped skill invokes:
`--suggest-verifies` has zero references in the consumer repo and no surviving command
prints its name.

- **`verifies.py` deleted** (197 lines) and its registry entry removed (11 more), so
  `reqmap_engine/` falls 11,842 → 11,634 lines. The yield is booked as a measured
  post-condition, not a projection: had the requirements been deprecated while the line
  count stood still, the retirement would have removed the specification and kept the
  code, and it would have been reverted.
- **`ARCH-SUGGESTVERIFIES-047` and its three children are `deprecated`, not deleted** —
  `sync --retire --apply`, reversible, already exempt from the gates. `--delete` and the
  block removal wait for the release after, per ADR-0027's own two-step. The retire plan
  reported 0 dependents, 0 prose referrers and no `refusing:` line; `SYS-QUALITY-104` keeps
  5 other satisfiers, so no rung is orphaned. Its `leaves_unused: ARCH-ACVERIFY-019` line
  was **not** acted on — that requirement backs gate rule RM013 on the bare-gate path, and
  the hint is a graph artefact of losing the last `depends_on` pointer.
- **The flag survives one release as a no-op shim.** `sync --suggest-verifies` still parses,
  prints one line naming what replaced it, and exits 0. `v5.0.0` shipped its fold with no
  alias at all and a consumer met `invalid choice`; this is the window that audit asked for
  and did not get. The shim goes in the next release, at which point the retired-name guard
  starts reporting any instruction that still names the flag.
- Per-pass discipline from ADR-0037, met here: 453 changed lines against a 500 cap
  (excluding the four generated artifacts), 11 `verifies:`-tagged test functions against a
  cap of 12, gate at 0 errors, 1067 tests green.

**Not in this pass:** `clarify --levels` (needs an ADR superseding 0031, whose own revisit
date is 2027-03-06), `gate --review` (the `requirement-quality-review` skill's only engine
command), `gate --show` (`REQ-VLEVEL-946` is confirmed with `show.py:12` as its sole member —
deleting it without re-pointing is RM006), and `init --plan` (one registry entry with
`--md-glob`). `sync --retire` is permanently KEEP.

## plugin `v7.2.1` — 2026-09-08

**The stale-instruction guard learns flags, reads the consumer, and finds fifteen live
defects at home.** A fifth verb/flag fold was proposed and reviewed
(review of 2026-09-08, superseding the still-open review
of 2026-09-05). The cut itself did not ship — the review measured its ceiling at ~854
engine lines, not the bulk the TODO item assumed, because `sync` runs `_audit_summary`
on every clean gate and eleven of the eighteen mode flags therefore free nothing. What
shipped is the precondition the review made blocking: the guard that has to be able to
see such a cut before anyone makes one.

- **`check_retired_verbs.py` checks retired FLAGS, not just verbs.** The verb-only form
  read `gate --show` as the live verb `gate`, so a cull of mode flags — the change
  actually on the table — passed it green. The flag half is **derived, not enumerated**:
  the live set is read from `reqmap.py`'s own `add_argument` calls, because the parser is
  what actually accepts or rejects a flag. (This deviates from the audit's literal
  `RETIRED_FLAGS` anchor, and deliberately: a hand-kept list is one more thing to forget,
  while a derived one starts firing the moment a flag is cut with nobody updating
  anything.) Unreadable engine ⇒ no flag verdict, never a blanket accusation.
- **An invocation no longer needs a delimiter.** `.githooks/pre-commit` wrote its own
  repair hint as `(fix: reqmap.py map ...)` — a live instruction naming a verb folded at
  `v7.0.0`, in a file the guard already scanned, that the delimited pattern could not see.
- **The guard reads consumer checkouts.** `check_retired_verbs.py [EXTRA_ROOT ...]` scans
  a consumer against **this** engine's live surface, which is what it gets when it
  re-vendors. On `alxmax/Management_Dashboard` it currently reports 25 stale instructions.
  Removal notes are recognised in Romanian as well as English, and a flag is attributed to
  the call it belongs to rather than to whatever command follows on the same line.
- **Fifteen live stale instructions repaired in this repo**, none of which any check had
  been able to see: the hook's own repair hint, the README's description of the Action,
  four printed strings in `site.py` (three of them naming `--regions` / `--diagram` /
  `--detect`, flags argparse rejects), the shipped `requirement-manager` SKILL.md section
  that instructed those same three flags, and three acceptance criteria in
  `ARCH-SELFGATE-039` / `REQ-SELFGATE-916` that still described CI as three commands.
- **`REQ-RELEVEL-997`**: `v7.2.0` shipped `relevel.py` — 204 lines, five detectors — with
  no requirement at all, which the gate reported as `RM024` and this release closes. Six
  cases, one per detector plus the silence of a corpus that declares no `level:`, each
  linked to the test that already covered it.
- New suite `scripts/test_check_retired_verbs.py` (12 tests), wired into CI ahead of the
  guard it tests. Every case in it is a defect the audit found by measurement.

**Not shipped, on purpose:** no mode was retired. `clarify --levels`, `gate --review`,
`gate --show` and `init --plan` stay out of scope until their ADR, shipped-skill and
blast-radius questions are settled; `sync --retire` is permanently KEEP under ADR-0027.

## plugin `v7.2.0` — 2026-09-07

- **`sync` tails a read-only re-level residue report.** New module `relevel.py` adds
  five detectors over the `level:` axis — a `satisfies:` group's children split off its
  shared file, an architecture parent's Description missing the `[[ID]]` wikilink to one
  of its code children, a system requirement's prose still mentioning an id that no
  longer satisfies it, a `satisfies:`/`depends_on:` edge naming the same id twice, and a
  requirement satisfying a target at the wrong rung (reusing RM032's own `axis.py`
  adjacency check rather than reimplementing it). Wired into `_audit_summary`, the same
  tail `sync` already prints after a clean gate: stdout only, no lock write, no file
  write, no exit-code effect, and not a `@gate_rule` — silent on a corpus that declares
  no `level:` at all, because every detector is itself scoped to a `level:`-declaring
  requirement rather than gated by a bolted-on early return. Stays report-only forever,
  by design: ADR-0031's "Why not on sync" already refused a write path inside the hook
  every commit runs, and ADR-0036 keeps the axis a decision the author makes by hand,
  not one the engine infers and applies. From the review of 2026-09-07.

## plugin `v7.1.1` — 2026-09-07

- **Design candidates are counted as problems and listed only under Design.** `v7.1.0`
  made `gate --design`'s candidates `WARN` rows of the viewer's inbox, so each appeared
  twice — under Warnings and under Design. Now each candidate is one computed signal at
  its own severity: the rail's Problems number includes it, and it behaves like a warning
  in that it blocks no CI run and no merge, but it is a row of the Design tab alone —
  neither `All` nor `Warnings` lists it (`REQ-VIEWER-977` CASE-3).

## plugin `v7.1.0` — 2026-09-07

**The pyramid is built upward, and the gate says when a rung is empty.** The maintainer's
model: the code is what matters; because there is a lot of it, it is grouped into
architecture teams, and the teams into system needs. Every SYS has at least one ARCH, every
ARCH at least one REQ, and every REQ and ARCH belongs to a group one rung up. A review
the same day ([ADR-0036](docs/adr/0036-decomposition-builds-downward-the-system-rung-is-the-authors.md))
had refused to let the engine invent the missing top; this release keeps that refusal and adds
the check.

- **RM032: the level axis is complete in both directions.** A warn-only gate rule in its own
  module `axis.py`: a `system` need whose satisfiers include no `architecture` requirement,
  an `architecture` requirement no `code` requirement satisfies, a `code` or `architecture`
  requirement that satisfies nothing, or a parent on the wrong rung. Only for enforced
  requirements that declare a `level:`; a corpus without the axis sees nothing (ADR-0019).
  It fired on 5 of 67 architecture requirements the day it was written; the review had
  refused the upward half alone (A2) at 0 of 67, and ADR-0036 records both the refusal and
  the maintainer's decision.
- **Six childless architecture requirements became code-rung members of their teams.**
  Each was its own leaf — cases and code, no `REQ-*` below it — so each moved down one rung
  into the file of the group it belongs to, id prefix and all: `REQ-ATOMICFORM-053` and
  `REQ-MODULEFILE-056` under `ARCH-PARSE-001`, `REQ-DESCRIPTION-057` under
  `ARCH-SECTIONS-068`, `REQ-REDUNDANCY-058` under `ARCH-SIMILAR-016`, `REQ-VRUNGS-054` under
  `ARCH-VLEVEL-037`, `REQ-REVIEWEDSCORE-109` under `ARCH-HEALTH-017`. Every parent gained the
  one obligation sentence naming its new member; every `# implements:`/`# verifies:` tag and
  wikilink was renamed with them (the tails `-053` … `-109` are unchanged, so an ADR citing
  the old id still resolves). `ARCH-REVIEWEDSCORE-109`'s three-way `clarify --decompose` of
  the same morning was undone: the requirement is one behaviour group of five cases.
- **`dupes` skips siblings.** Two children of one parent restate that parent's clauses, so
  they shared vocabulary by construction and were 23 of the 38 pairs the report named on the
  committed corpus. They join the tested-by and parent-child pairs in the skipped count; a
  cousin under another parent is still compared (`REQ-SIMILAR-921` CASE-7). The one lever
  the review authorised from a five-lever menu.
- **The corpus answers its own report.** `gate --risk` listed 16 files traced to no
  requirement: the five that implement something are tagged (`reqmap_engine/__init__.py`,
  the shipped `plugin/hooks/pre-commit`, `scripts/changelog_notes.py` and its test, the two
  viewer scripts under `app/scripts/`); the README/page-shell/config/dev-tooling rest is
  listed in `.reqmapignore`, and so are the suite's entry point and shared fixtures, which
  hold no test function a `tested-by` tag could point at. The two architecture requirements
  that did not name a child (`ARCH-CLARIFY-062`, `ARCH-DESIGN-061`) now do. The repo-root
  Python tooling passes `gate --design` too; the viewer under `app/` is the one place the
  review still reports, a separate, npm-bound pass.
- **Design candidates are warnings in the viewer's inbox.** The Problems screen kept
  `gate --design`'s candidates in a tab of their own and out of `All` while there were
  123 of them; at 32 they join `All` and the Warnings count as `WARN` rows about a file
  (kind, detail, advice, `file:line`), sorted after the corpus warnings and opening no
  requirement. The Design tab keeps the reading by pillar (`REQ-VIEWER-977` CASE-3).
- `TODO.md` carries the next cut: reduce the engine's 18 mode flags (27 `cmd_*` entry
  points) to 5 commands, retiring the rest with code, requirements and tests — the only lever
  in this repo that reduces lines.

## plugin `v7.0.0` — 2026-09-07

**The engine is a package behind a thin CLI.** `reqmap.py` was one 10,711-line file; it is
now the command line only — parser, dispatch, the Python floor, 499 lines — and the logic lives
in `scripts/reqmap_engine/`, 47 stdlib-only modules, one per capability, layered as a bus
(`config → model → parse → scan → git → locks → features → workspace → rules → gate`) with no
import-time cycle.
[ADR-0035](docs/adr/0035-the-engine-is-a-package-behind-a-thin-cli.md) records the decision,
what it reverses (ADR-0014 and ADR-0033, at the maintainer's direction) and what it cost.

- **BREAKING — seeding copies two things.** A consumer vendors `scripts/reqmap.py` AND
  `scripts/reqmap_engine/` together; the skill's Setup, `sync_reqmap.sh`, the cross-tool test
  and the `.reqmapignore` that `init` seeds all name both. The action alias moves to
  `check@v7` with the major (ADR-0029). A copy that takes only the file fails on its first
  import, loudly, rather than running an older engine in silence.
- **`MAP_ENGINE_VERSION` lives in `reqmap_engine/__init__.py`.** Every probe that reads it —
  the engine's own staleness warning, `check/engine_staleness.py`, `check_versions.py`,
  `check_engine_bump.py`, `sync_reqmap.sh` — reads the package first and falls back to
  `reqmap.py`, so a single-file engine seeded before this release is still measured.
- **Tunables are read through `config.py`.** Every `_config.json` key is `cfg.NAME` at its
  readers, so an override applied at startup is what every module sees.
- **`import reqmap` still answers for every name** through a module-level `__getattr__`; a test
  that patches an engine name now patches the module that looks it up (`R.git._git`).
- **The package passes the engine's own design review.** `gate --design` on the split reported
  78 findings; the second cut fixed the file standards (no module over 500 lines or 30
  definitions) and a third pass the function-level ones: 30 gate rules, 7 lint checks and 9
  design helpers renamed off their `_rule_`/`_lint_`/`_design_` prefixes, 13 long functions and
  14 deep nestings split into named helpers (each carrying its parent's `# implements:` tag),
  every line under 100 columns. `--help` and every printed line are byte-identical. Three
  findings stay, by decision: `cmd_check`'s 7 parameters, the `reqs/reqs_dir/root` clump in
  `mapcmd`, `apply_config`'s module write.
- The committed `_map.*`, `_reqlock.json` and `_memberlock.json` were regenerated: every
  member the engine carried moved under `reqmap_engine/`, and the extracted helpers add
  163 tagged members.

## plugin `v6.5.0` — 2026-09-07

**The Roadmap has one lane: Implementations.** It had four — bus, feature, need, ops, the
engine's own layer taxonomy laid on the Y axis — and then two, Bugs and Features, in
`v6.4.0`. Bugs rendered empty and stayed empty, because nothing on this roadmap is a
defect: the items are work that was not specified up front, which is a different thing. An
axis with one populated value sorts nothing and still costs a row, so the lane stops
classifying and names what the chips are.

- **Everything lands in it.** Every open `TODO.md` item, whatever its `lane` says, and
  every requirement carrying a `milestone:` that is not deprecated. Completed items (`[x]`)
  still render nowhere.
- **`lane:` is not gone and is not rejected.** The engine still parses it and still emits
  it in `_map.json` — `bug`, `feature`, and the older `bus`/`ops` values alike. A repo that
  files its items by lane loses the split and nothing else. No engine data changed.
- The SSR smoke asserts the rule on a synthetic registry, not on whatever `TODO.md` holds
  today: exactly one lane label, every lane value inside it, a done item outside it.
  `REQ-VIEWER-995` is the contract; the viewer is rebuilt.

## plugin `v6.4.0` — 2026-09-07

**A repository declares its requirements language.** `"LANGUAGE": "en" | "ro" | "both"` in
`requirements/_config.json`, default `en`, any other spelling reported and ignored like the
other enum keys.

The Romanian layer already existed — a cache the map reads, a toggle in the viewer — but
nothing said whether a repository *wanted* it, so nothing could say it had fallen behind.
Measured here before this change: **67 of 246 entries missing or stale**, and no command
noticed. Now, under `ro` or `both`:

- **`sync`'s tail reports the gap**: *"N requirement(s) have no fresh translation for
  LANGUAGE `ro` (M missing, K stale) — `reqmap.py gate --i18n --json` emits the entries to
  fill."* Under `en` it says nothing, because nothing is owed.
- **`gate --i18n`** lists every gap with locale, id, reason and title. **`--json`** is the
  hand-off: each entry carries `title`, `intent`, `contract`, `acceptance` exactly as the
  cache key was computed over them, plus that `hash`. Whoever translates — the skill, an
  assistant, a person — writes the four translated fields under the id with the same key,
  and the next `sync` serves it.
- **The viewer opens in Romanian** under `ro`, in English under `en` and `both`, with the
  EN/RO toggle offered whenever a translation exists. A locale the reader chose earlier is
  kept — a preference beats a default. Read from the inlined blob at mount time, so the
  single-file viewer consumers actually open gets it right on first paint.
- `_map.json` carries `language` at the top level.

**The engine still translates nothing.** That is `REQ-TRANSLATE-937` and it holds: the
emitter says what is owed and by what key. `SKILL.md` gains a *Language* section telling an
assistant exactly how to fill the cache — translate the prose, keep ids, `CASE-N` labels,
`Given`/`When`/`Then`, backticks, paths and numbers verbatim.

Authoring requirements *in* Romanian — the linter reading Romanian modals, connectors and
vague terms — is a different feature and deliberately not this one. `REQ-TRANSLATE-996`.

## plugin `v6.3.0` — 2026-09-06

**The Roadmap has two lanes: Bugs and Features.** It had four — bus, feature, need, ops —
which is the engine's own taxonomy (a requirement's position in the graph) laid on the Y
axis. A roadmap answers a different question, *what is broken and what is coming*, and four
thin rows nobody read as a plan answered neither.

- `lane: bug` on a `TODO.md` item files it under **Bugs**.
- Everything else is a **Feature**: a TODO item with any other lane (`feature`, and the
  older `bus`/`ops`, which still parse and are never rejected), and every requirement with a
  `milestone:`. A requirement describes a capability by definition; a bug is a TODO until it
  is fixed, at which point it stops being on the roadmap.

No engine data changed — `lane` already travelled to the viewer in `_map.json`, so a
vendored engine that reads `TODO.md` today files `lane: bug` correctly the moment its viewer
is rebuilt. `MAP_ENGINE_VERSION` moves for one comment. Also folds a doubled `# Changelog`
heading that the v6.2.0 rebase left at the top of this file.

## plugin `v6.2.0` — 2026-09-06

**A tagged corpus can now reach the code rung.** `clarify <ID> --decompose` splits a
requirement into `level: code` children along the bold group labels its author already
wrote in the Description. `--apply` writes them and rewrites the parent; without it you get
the whole plan. With no id, every requirement in the corpus that carries two or more groups.

```
$ reqmap.py clarify SCRIPTS-UTILS --decompose
SCRIPTS-UTILS  (4 contract groups, 3 cases)
  -> SCRIPTS-UTILS-MODULE                     4 clause(s), 0 case(s), 0 expected member(s)
  -> SCRIPTS-UTILS-FORCE-UTF8-STREAMS         2 clause(s), 1 case(s), 1 expected member(s)
  -> SCRIPTS-UTILS-IS-HEADLESS                2 clause(s), 1 case(s), 1 expected member(s)
  -> SCRIPTS-UTILS-LOAD-JSON-STDIN            3 clause(s), 1 case(s), 1 expected member(s)
  parent keeps 0 case(s)
```

**Why this and not before.** `init` mints the code rung only for files it extracts, and it
extracts only untagged files. `clarify --levels` classifies a requirement but never creates
one. So a corpus that adopted the tool at the architecture rung had no path to `level:
code` at all. Measured on one consumer: **40 of 42 architecture nodes with zero children,
and 160 group labels sitting in their Descriptions** saying exactly where the seams were.
The earlier reading — that the rule would fire on nothing — was measured on this repo, which
happens to be the one corpus that does not write grouped contracts.

**The three hard parts, and what ships for each** (they were named in the request that
asked for this, and they are the design):

- *Assigning cases is the real work.* A case moves to a child only when its text names
  **exactly one** group's subject. Naming none, or two, leaves it on the parent, and the
  run prints how many stayed. On that consumer, 39 of 180 move and 141 are named as
  staying. A run that moves 46 and says so is useful; one that silently distributes 180 is
  the failure mode.
- *Group count is not child count.* More than `LINT_AC_MAX` groups is **refused** with the
  group list and the instruction to merge labels first. Twelve children for one capability
  is ADR-0025 in miniature.
- *Nothing verifies a tag points at the right code.* So **no `implements:` tag is
  written**. Each child lists the members it is expected to claim — the parent's
  `implements:` files searched for the group's subject at a definition — for a human to
  verify and tag.

**The parent IS edited on apply, and that is the point.** Each split group becomes one
obligation line ending in its child's id — the ARCH shape this repo documents. Moved cases
leave; surviving cases keep their labels (a label is what a `verifies:` tag points at). A
parent stripped of every case gets one placeholder naming what the rung still owes: the case
that shows the children work *together*, which the engine cannot write. Everything outside
Description and Cases is byte-identical. A confirmed parent therefore drifts, visibly, and
`sync --accept-drift` is the acknowledgement; `git checkout` the parent and delete the
children to undo.

**`sync` points at it.** Its tail already reported a flat or half-levelled corpus; it now also
reports *"N requirement(s) carry contract groups and no code children — `reqmap.py clarify
--decompose` plans the split, `--apply` writes it"*. Reported there, never written there:
`sync` runs inside the consumer's pre-commit hook, and a write that creates files the
commit does not contain and drifts confirmed parents is what
[ADR-0031](docs/adr/0031-a-tagged-corpus-can-be-given-the-rungs.md)'s "Why not on `sync`"
refuses. Upgrading the engine and running `sync` surfaces the fix by itself; one more
command applies it.

Children carry `status: draft`, `level: code`, `level_source: auto` and `satisfies:` the
parent — ADR-0030 rules 1, 4 and 5. A requirement with no group labels falls through to the
older clause-level path, which is unchanged. `REQ-DECOMPOSE-994` is the contract.

## plugin `v6.1.0` — 2026-09-06

**`excalidraw-diagram` ships from its own repository now:**
<https://github.com/alxmax/excalidraw-diagram>

```
/plugin marketplace add alxmax/excalidraw-diagram
/plugin install excalidraw-diagram
```

It shared this repository and nothing else. No imports in either direction, no shared
runtime, no shared configuration — the only mentions of `reqmap.py` inside the skill were
strings drawn *inside* example diagrams. Anyone who wanted a diagram had to install a
requirements engine to get one, and a change to either took the other's CI with it.

**If you use the skill, install it from the link above.** It is gone from this plugin, so
`/plugin update requirement-manager` removes it. Same code, same 60 tests, same output;
the new repo carries the original 43 commits via `git subtree split`, so `git blame` still
answers. It is **MIT** there, where it was BUSL-1.1 here.

**Its contracts went with it.** `ARCH-EXCALIDRAW-030/031/032` and `REQ-EXCALIDRAW-844`–`848`
describe that builder, and a confirmed requirement whose code has left is eight `RM006`
errors waiting to happen. They were moved rather than retired — retiring says a capability
was withdrawn, and this one was relocated. The new repo vendors the engine and gates them:
9 requirements, 33 members, 0 errors.

**What that took out of this repo besides the skill:**

- `docs/full_architecture.html` and the CI step that checked it against
  `make_full_architecture.py`. The generator lives in the other repo now, so the choice was
  a committed artifact with nothing verifying it, or neither. Neither. `docs/architecture.html`
  — the actual project page — is untouched.
- `REQ-REPRO-905` loses its two diagram cases and keeps its four viewer ones; the
  reproducibility contract still covers `plugin/scripts/_map_viewer.html`.
- Four CI steps across `gate-and-tests` and the portability matrix.

Nothing about the engine changed, so `MAP_ENGINE_VERSION` does not move.

## plugin `v6.0.0` — 2026-09-06

### Breaking: the engine writes one rendered map, not two

`sync` no longer writes `docs/map.html`. `requirements/_map.html` is the only rendered
viewer it produces. See [ADR-0034](docs/adr/0034-one-rendered-map-built-where-it-is-published.md).

**If your repo published that copy, it will now silently freeze at its last committed
content** — nothing errors, the page just stops being current. That is the whole reason
this is a major. Build it where you publish it instead; in a Pages workflow that is three
lines before the upload step:

```yaml
- run: |
    python scripts/reqmap.py sync
    cp requirements/_map.html docs/map.html
```

**Why.** The second copy was byte-identical to the first, and committed. In this repo it
is 2.1 MB and appears in **249 commits** — every requirement edit rewrote it. It also
needed machinery to stay honest: `map --check` compared it against a fresh render, `RM027`
failed the gate when it drifted, and `_strip_generated` had to exclude the git-derived
`repo` field so forks did not fail spuriously. All of that existed because a *derived*
artifact was being stored rather than built. A file built at publish time cannot drift, so
the rule is not lost — it is unnecessary.

`ARCH-PAGES-021` and `REQ-PAGES-889` were retired through `sync --retire --apply --delete`
(the ADR-0027 path), `_docs_publish_path` is gone with the copy write and the freshness
comparison, and `docs/map.html` is untracked and gitignored. Per
[ADR-0029](docs/adr/0029-action-alias-tracks-the-plugin-major.md) the Action alias moves
with the major: **`alxmax/requirement-manager/check@v6`**. `@v5` stays where it points.

Your site page needs no change: `_region_markers` emits the Live Map link only when
`map.html` resolves beside it, so a page without a published copy loses the link rather
than serving a 404.

### `retire --delete` corrupted source files

The tag strip ended its regex in `\s*`. `\s` matches a newline, and the lines it edits
carry their own terminator — so a tag at the **end of a line of code** took the newline
with it and glued the next line into the comment:

```
    x = compute()  # implements: X          x = compute()  #     if x:
    if x:                            ->     (the branch is now comment text)
        return x                                return x
```

Found by running `retire --delete` on this repo's own `ARCH-PAGES-021`, which produced an
`IndentationError` in `reqmap.py`. Loud there; **silent whenever the swallowed line left
the file parseable** — a deleted statement that still compiles.

`code()  # implements: X` is the shape `SKILL.md` documents, and every `Retire` fixture in
the suite put its tag on a line of its own, which is why nothing caught it. The trailing
run is now horizontal whitespace only, a comment marker the strip empties goes with the
tag, and seven cases cover the shapes — inline, alone, two tags on one line, a real
trailing comment, JS `//`, and CRLF sources.

Two cosmetic leftovers are known and unfixed: stripping one of two tags on a line leaves a
doubled `# #`, and an emptied `<!-- -->` survives because `>` is not in the blank-line
character class. Neither affects correctness or the scanner.

### A half-levelled corpus is now visible

`sync`'s tail keyed its level line on `_corpus_shape`'s `flat` — `levelled * 10 < total`.
A repo 85% of the way through adopting the axis got **no line at all**, and a partly
levelled corpus is exactly what a retrofit leaves behind, so the one state this signal
exists to report was the state it could not see. It now reports at any ratio and names
`reqmap.py clarify --levels`, instead of leaving the remedy in `gate --audit` to be found.

The `level_source: auto` line prints beside it rather than instead of it: "some rungs are
missing" and "some rungs are guesses" are two facts, and a corpus mid-retrofit is usually
both.

`init` on an already-tagged repo printed "nothing to do" when it meant "I could not reach
your existing requirements" — it proposes rungs only for code it extracted and extracts
only untagged files, so `by_dir` comes back empty and takes the architecture and system
rungs down with it, the chain
[ADR-0031](docs/adr/0031-a-tagged-corpus-can-be-given-the-rungs.md) recorded. It now prints
the count and points at the command that can reach them. Both are read-only; nothing writes
a `level:` without `--apply`.

**A corpus mid-retrofit was the one shape `sync` could not see.** The tail that reports
corpus health keyed its level line on `_corpus_shape`'s `flat`, which is
`levelled * 10 < total` — fewer than 10% of requirements carrying a rung. A repo 85% of
the way through adopting the axis therefore got **no line at all**, and a partly-levelled
corpus is precisely what a retrofit leaves behind. The state the signal exists to report
was the state it was blind to.

It now reports at any ratio, and names the command: `reqmap.py clarify --levels`. The
`level_source: auto` line is reported beside it rather than instead of it — "some rungs
are missing" and "some rungs are guesses" are two facts, and a corpus mid-retrofit is
usually both.

**`init` on an already-tagged repo said "nothing to do" when it meant "I could not reach
your requirements".** `init` proposes rungs only for code it extracted, and it extracts
only untagged files (`ARCH-EXTRACT-008`), so on a repo that already carries membership
tags it writes nothing — and `by_dir` being empty takes the architecture and system rungs
down with it, which is the chain [ADR-0031](docs/adr/0031-a-tagged-corpus-can-be-given-the-rungs.md)
recorded. It now says so, with the count and the command that can reach them.

Both are read-only. Nothing writes a `level:` without `--apply`, which is what
[ADR-0030](docs/adr/0030-the-engine-drafts-the-pyramid.md) rule 4 and the review
behind it require.

## plugin `v5.19.1` — 2026-09-06

**The regression suite is five files.** `test_reqmap.py` had reached 12,132 lines and 177
classes: finding the class that covered a behaviour meant grepping, and adding one meant
appending to the bottom whatever the subject — which is how a `v_tag` helper came to be
defined twice, 4,000 lines apart, with the second silently shadowing the first.

ADR-0014 is about the ENGINE. It argues for one file on the grounds of hermetic
deployment — a consumer vendors `reqmap.py` and nothing else — and that argument says
nothing about a test suite no consumer ever receives.

`test_reqmap.py` is now the entry point and re-exports four parts:

| part | lines | subject |
|---|---|---|
| `test_reqmap_common` | 87 | fixtures the parts share (runtime-built tag strings) |
| `test_reqmap_scan` | 1,621 | reading the tree: parser, scanning, masking, walk, git |
| `test_reqmap_gate` | 2,824 | the verdict: gate rules, drift, `--since`, test links |
| `test_reqmap_author` | 2,958 | writing requirements: new, init, lint, clarify, retire |
| `test_reqmap_report` | 4,740 | what it prints: map, viewer, site, health, audit, design |

Every documented invocation is unchanged — `python scripts/test_reqmap.py`, `python -m
unittest test_reqmap`, `python -m unittest test_reqmap.Gate.test_name` — and CI needs no
edit. A part also runs on its own (`python -m unittest test_reqmap_gate`).

No test was rewritten: the split moves source text verbatim and the same 1,056 tests run
with the same result. No engine change, so `MAP_ENGINE_VERSION` does not move; the semver
does, because the shipped plugin's file list did.

## plugin `v5.19.0` — 2026-09-06

**One section reader instead of nine** (`ARCH-SECTIONS-068`). A requirement body is read
by the drift hash, the linter's two prose passes, the clause reader, the criteria parser,
the map, `show` and `dupes` — and each one first has to answer the same two questions:
where does this section start, and is this line inside a fenced example. Eight of them
carried a copy of the same loop. `binding_hash` carried a ninth copy that did not track
the fence at all, and `_has_section` tracked nothing — it scanned every line for a `## `.

That produced a real disagreement. Given a requirement whose only `## Description` sits
inside a fenced example:

| reader | before |
|---|---|
| `_has_section` | the section is present |
| `_bullets`, `_section`, `_contract_clauses` | the section is empty |
| the linter | `empty-section` (warn) |
| `binding_hash` | the fenced example is part of the contract |

Now `_body_lines` yields `(is_heading, line)` for every line outside a fence, and
`_section_lines` yields one section's lines; every reader asks them, `binding_hash`
included. The same requirement is now correctly reported as `missing-section` (an error —
it genuinely has no Description), and a fenced example of a heading neither opens a
normative span nor closes one.

Checked before shipping, over all 255 requirement blocks in this repo: every reader
returns exactly what the previous engine returned, and **no `binding_hash` changes** — so
no confirmed contract re-baselines and no consumer's lock goes stale. What a caller does
with a section's lines — bullets, clauses, prose, criteria — is still entirely the
caller's; only the boundary is shared.

**Upgrade note.** A requirement whose only normative heading lives inside a code fence
moves from a warning to an error. That requirement has no contract, so the error is the
right answer, but it is a build that was green and is not. `gate --audit` names it.

## plugin `v5.18.0` — 2026-09-06

**One runner for every git question** (`ARCH-GITRUN-067`). Eleven call sites had each
hand-written the same six lines around `subprocess.run(["git", ...])`, and they disagreed
about the detail that decides whether a check fails open:

| | sites |
|---|---|
| `encoding="utf-8"` | 3 of 11 |
| `text=True` with no encoding (locale codec) | 6 of 11 |
| `check_output(...).decode()` (locale codec again) | 2 of 11 |
| caught `Exception` | 5 |
| caught `(OSError, SubprocessError)` only | 6 |

With `text=True` and no `encoding=`, Python decodes git's output with the **locale**
codec. On a Windows console that is cp1252, so a non-ASCII path or a remote URL with a
non-ASCII character either mojibakes or raises a `UnicodeDecodeError` — which five of the
sites caught and six did not. A caught one reads back as "git found nothing", which for
`untracked_members`, `untracked_locks` and `_since_changed_files` means *a check passing
because it could not run*. Three sites already carried the encoding, each added after
someone was bitten; the fix was never generalised.

`_git(args, cwd, timeout)` now runs every git command in the engine and returns stdout or
`None` — `None` being the single way a caller learns git could not answer. Decoding stays
**strict** on purpose: a path git cannot hand over as UTF-8 must surface as `None` and
send the caller to the full, safe answer, never as a replacement character that silently
fails to match a real file.

Two helpers ride on it because they were also duplicated: `_git_root` (three spellings of
`rev-parse --show-toplevel`, two of them via `check_output().decode()` — a repo where they
disagreed would publish `docs/map.html` to one directory and check its freshness against
another) and `_git_remote_url` (two identical copies). A test walks the engine's AST and
asserts the only `subprocess` process start in the file is inside `_git`.

No behaviour changes on an ASCII path in a healthy checkout. What changes is what happens
off that path.

**One walk, one ignore.** Six loops carried a copy of the `os.walk` discipline, and they
had drifted in ways that only show up on someone else's repo:

| loop | what its copy was missing |
|---|---|
| `untagged_doc_bundles` | `dirs.sort()` — descent order came from the filesystem |
| `orphan_code_files` | `dirs.sort()` |
| `cmd_draft` | `code_root`/`ignore` on `_prune_dirs`, so `build/**` still descended into build/ |
| `_collect_files` | the same |
| `cmd_coverage` | `_prune_dirs` entirely — a hand-rolled `(.git, __pycache__, node_modules)` list that never matched the SSOT directory by realpath and never pruned an ignored tree |

`_walk_files(code_root, reqs_dir, accept)` is now the walk, and `accept(filename, rel)` is
all a caller decides. `_walk_code` is that with the code-file filter. The pruning gaps
cost time rather than correctness — a file under an ignored directory was dropped by the
per-path `fnmatch` anyway — but the two missing `dirs.sort()` calls were a real
reproducibility hole in a generated artifact, and `cmd_coverage` was counting files in the
SSOT directory on any repo where the realpath check would have mattered.

Verified equal to the previous engine on this corpus, output for output: members,
doc bundles, orphan files, the candidate file list, the code walk and the full
`gate --risk --untagged` report.


## plugin `v5.17.0` — 2026-09-06

Four bugs found by reading the engine rather than running it. Three of them made a check
report a green answer it had not earned; the fourth let a bad id into the corpus with no
legal way out.

**A `verifies:` tag inside a code fence counted as real coverage.** The engine has three
tag scanners, and each carried its own hand-copied masking pass. They had already drifted:
only member discovery knew what a Markdown fence was, so this —

```markdown
Show your team how to link a case to its test:

    ```python
    # verifies: REQ-LOGIN-042#CASE-3
    ```
```

— registered `CASE-3` as tested. `RM013` warns once per requirement naming every *untagged*
case; the example silenced the warning for the one case nobody had written a test for. A
masking rule that lives in three places cannot be half-applied to two of them.

The fix is one generator, `_visible_lines`, that yields the lines a tag may legitimately
live on: prose fences and Markdown indented blocks dropped, Python string literals blanked,
comments kept. `_scan_file_tags`, `_extract_coverage` and `_walk_code_lines` all read
through it, so `scan_all` and the three standalone scanners cannot disagree about a
position. `REQ-SCAN-992` states the rule; there had been no clause for it anywhere.

Verified against this corpus: 1031 `verifies:` hits and 14 levelled `tested-by:` hits before
and after, byte-identical — no requirement here was leaning on a phantom tag. The hole was
open; nothing had fallen through it yet.

**`--since` could fail CI on half a tag pair.** `RM008` (a confirmed `need` with no
`validated-against:` member) read the `--since`-*narrowed* member set, and so did the
`any_validation` opt-in probe. A push touching one validation file therefore switched the
rule on corpus-wide and reported every *other* need as unvalidated — its tag was outside the
diff, not absent. `--since` narrows which requirements a rule REPORTS on; it must never
narrow the facts a rule reads. `GateContext.roles()` now has no way to ask for the narrowed
set, and the rule carries the `in_scope` guard the neighbouring rules already had.

**`new` accepted an id no tag could ever spell.** `reqmap.py new "my req"` wrote
`requirements/my req.md` with `id: my req` — a requirement `TAG_RE` can never match, so
`RM006` errored forever and the only legal fix was deleting the file. `new --id ../evil`
wrote outside the requirements directory. Both are refused at the door now, exit 2, nothing
written.

**`gate --audit` could exit 0 after the gate crashed.** `_audit_section` swallows a section
that raises, because advice must not fail a build — and it returned rc 0 for the *gate*
section too, whose rc IS the audit's exit code. A crashed gate printed `Gate  clean` and
exited 0. Advice that crashes is missing advice; a gate that crashes reached no verdict, and
reporting one is worse than reporting nothing.

## plugin `v5.16.0` — 2026-09-06

**`gate` could exit 1 on a purely advisory metric.** Closes
[#243](https://github.com/alxmax/Requirement-manager/issues/243), found by the post-vote
skeptic of the deliberation that produced `v5.15.0` — the three voices before it had all
measured `RM027`'s severity and concluded, wrongly, that the design pass was contained.

`ARCH-DESIGN-061` says in a binding clause that *"the pillar stays advisory and never
enters the gate"*, and `cmd_design`'s docstring says the same. It was not true:

```
$ printf '\n' | cat - scripts/benchmark_scan.py > /tmp/b && mv /tmp/b scripts/benchmark_scan.py
$ cd plugin && python -X utf8 scripts/reqmap.py gate --code ..
249 requirements (244 confirmed), 1179 members, 0 errors, 0 warnings.
244 non-draft requirement(s) linted · 0 error(s) · 0 warning(s)
FAIL  map is stale: _map.json, map.html
$ echo $?
1
```

Zero requirement errors, zero lint errors, exit 1 — from one blank line inserted into a
file **no requirement claims**.

**Why** (`REQ-DESIGN-991`). `_map.json` is *one* freshness-gated artifact carrying three
classes of data with three different severities: the requirement graph (normative),
`health` (derived), and `design` (advisory by its own contract). `_strip_generated`
excluded only four environment-derived lines, so the comparison was all-or-nothing — and
**any number that landed in that document acquired ERROR severity by construction**,
whatever its own contract said. A design finding carries a per-`line:` row; inserting a
blank line above it moves that number; the committed map goes stale; the gate fails.

`_design_summary`'s docstring held the confusion in one sentence: *"Deterministic, so it
can live in the committed `_map.json` and be checked for freshness."* Determinism was the
wrong test. What a freshness-checked payload needs is **stability under unrelated edits**,
and per-line findings have none.

**The fix.** The design payload is excluded from every freshness comparison — the `design`
block of `_map.json` and of the injected viewer blob, and `_map.md`'s one-line
`design OOP:` summary. It is the same exclusion `"repo":` already carried, for the same
reason: a value that legitimately differs without the corpus having changed must not be a
verdict.

- **The data stays in the artifacts.** The viewer renders those rows in its Design tab
  (`app/src/views/ProblemsView.jsx`), so dropping them would have deleted a feature to fix
  a severity mistake.
- **`health` stays inside the verdict.** It is derived from the corpus, not from line
  numbers in files nothing claims, so it is stable under exactly the edits that broke
  `design`.
- A `try/except` around the design pass would have fixed nothing: that catches a crash, and
  this was never a crash. `RM027` was *already* wrapped in `except Exception` — the crash
  channel had been closed before anyone noticed the content channel was open.
- Accepted cost, stated plainly: the committed design rows may lag the code until the next
  `sync`. That is the correct trade for advice nobody should be blocked by.

**Also corrected:** `ARCH-DESIGN-061` now says that "advisory" is a property of the whole
path rather than of the printer. `cmd_design` always exited 0 and no gate rule read its
output, and the review could still fail a build — because severity is inherited by whatever
an artifact is gated on. The claim has to be defended where the data lands, not only where
it is printed.

## plugin `v5.15.0` — 2026-09-06

Three of the five prescriptions from an external competitive review, taken after a
three-personality deliberation measured them against the code. The two it rejected —
drift as an error by DEFAULT, and a =<1000-line `gate.py` — are recorded as rejected,
with the measurements that decided it, in [ADR-0032](docs/adr/0032-the-eight-thousand-line-trigger-fired.md).

**The escape hatch left no trace.** `--accept-drift` advances the baseline on a contract
nobody re-validated. It is the one waiver in the gate, and until now the lock hash moved
while the reason lived in someone's head. A waiver a reviewer cannot see is a waiver
nobody reviews.

**`--accept-drift` takes a reason** (`REQ-DRIFT-988`).

- `sync --accept-drift "why"` writes the reason and the hash it excuses to
  `requirements/_driftlog.json`, so both land in the pull request.
- A bare `--accept-drift` still works and is still recorded, with a null reason —
  recording only the *explained* waivers would make the unexplained one the invisible one.
- A demotion writes nothing: nothing was waived, so there is nothing to justify.
- The record is a versioned sidecar. Nothing new was added to `_reqlock.json`, which stays
  the byte-stable cross-repo contract an older seeded engine still reads (ADR-0003).

**Drift severity is a repo's own call** (`REQ-RULES-989`).

- `"DRIFT_SEVERITY": "error"` in `requirements/_config.json` promotes `RM018`/`RM019` to
  errors for that repo, without `--strict`.
- **The default does not move.** ADR-0002's evidence is unchanged: a spec-first edit
  legitimately puts the contract ahead of the code, and a check that fails on correct work
  gets `continue-on-error` bolted onto it and is never read again. Which side of that trade
  a repo wants is the repo's call, not the tool's.
- A requirement's own `gate_exempt:` is honoured first — a repo-wide dial never overrules a
  decision written down per requirement.
- The promotion is resolved per run and never written back onto the registered rule: the
  registry is module state that two checks inside one `audit` share.
- `apply_config` learned string-valued keys, declared as enums in `CONFIG_ENUMS`. Before
  this, its numeric type guard rejected every string outright, so no repo could have set
  one at all — and a mistyped value is now named on stderr rather than silently ignored.

**The repo's own documentation is checked, not trusted** (`REQ-SELFGATE-990`).

A drift detector whose own front page has drifted is an argument against itself. Three
claims were false and nothing noticed, because nothing read them:

- `README.md` stated the engine at **9,223 lines** against a **10,066-line** file — stale by
  843 lines. The suite now asserts that number against `wc -l` and fails when it rots.
- The ADR index said **"Twenty-three decisions"** eight records after there were 23. The
  count is gone: the index *is* the count.
- **ADR-0027 existed on disk and in no index for nine days.** The suite now fails on any ADR
  file with no index row.
- `README.md` also called `requirements/*.md` "one file per capability", which
  `ARCH-MODULEFILE-056` stopped being true of; and `ARCH-DESIGN-061`'s own notes described a
  "7,800-line file". Both corrected.

**A remedy that no-ops is worse than no remedy** (`REQ-DECOMPOSE-839`,
`REQ-AUDIT-971`). Reported from a consumer repo where nine auditors hit it independently.

`ac-count-high` and `over-scoped` are ERRORS under `--strict`, and `gate` runs the lint
strict unconditionally. Both findings named `clarify <ID> --decompose` as the fix. That flag
acts on `statement-size` findings **only** — a narrowing the engine's own NOTE and docstring
already recorded — so an author who followed the advice got `All clean` and zero files, from a
command the same run had just called an error. The only remaining route to exit 0 was
`lint_exempt:`, which the skill names as the reflex to avoid. The tool routed every author of
an over-scoped requirement into the one action it tells them not to take.

- Both findings now name a remedy that can act on them, and say plainly that `--decompose`
  does not cover them.
- `over-scoped`'s trigger is a conjunction — `contract_n > 10 AND ac > 7` — so clearing
  **either** number clears the finding. The message now says so; before, an author could not
  tell that bringing the criteria under the ceiling was enough on its own.
- A `--decompose` run that scaffolds nothing says which finding the flag acts on. Printing
  `All clean` and stopping read as agreement, from a run that had just been told to split
  something.

**[ADR-0032](docs/adr/0032-the-eight-thousand-line-trigger-fired.md): ADR-0014's line-count
trigger fired.**

`wc -l plugin/scripts/reqmap.py` crossed 8,000 — the numeric condition ADR-0014 pre-committed
to. It is recorded rather than acted on, because ADR-0014's own instruction on a trigger is to
re-run the audit *with cost data*, and splitting on the strength of a number would repeat the
error that record named. The audit is scheduled for **2026-12-06** with a named owner; a date
with neither is a wish. What today's evidence already settles is in the record: the file went
5,544 → 10,202 lines in sixteen days, the other two triggers are unmet, the bare gate executes
2,297 of 10,066 lines (so =<1000 is arithmetic, not ambition), and the in-engine `implements:`
count that a split would have to relocate has gone from 175 to 356.

## plugin `v5.14.0` — 2026-09-06

**Retiring a class of requirements cost one commit per member, or `--force` on every
step after the first.** Field report from a consumer repo that folded twelve test-suite
requirements back into the capabilities they tested: `sync --retire` takes one id, so the
group needed twelve invocations — and each of those was refused, because the requirement
retired in step one still appeared as a `depends_on` dependent in step two. The
clean-tree guard then asked for a commit between every pair. Two correct safeguards
cancelling each other out on exactly the case they exist for.

**A deprecated dependent no longer blocks** (`REQ-RETIRE-961`).

- A `deprecated` requirement is already out of service and exempt from every gate, so its
  pointer cannot make a retirement unsafe. It is still listed in the plan; it just stops
  counting as a blocker.

**`sync --retire` takes a batch** (`ARCH-RETIRE-064`, `REQ-RETIRE-963`).

- `sync --retire A B C` — one aggregated plan, one working-tree check, one `--apply`.
- The order is computed from the graph: a requirement goes only after everything inside
  the batch that declares `depends_on` or `satisfies` on it has gone. Input order is kept
  inside a layer; a cycle leaves its members at the end rather than dropping them.
- A pointer from another member of the same batch never blocks — the ordering is what
  makes it safe.
- The corpus is re-read between steps, so retiring one requirement cannot cut the wrong
  lines out of a module file that holds the next one.
- A single id is byte-for-byte what it was: same printed plan, same `--json` document.

**`_map.json` answers to the documented name** (`REQ-MAP-870`).

- Each node now carries `depends_on` beside the historical `deps` — the same list under
  the name the frontmatter, `CLAUDE.md` and `SKILL.md` all use. A consumer that asked for
  the documented key got a silent `None` and built the wrong graph from it. `deps` stays;
  the vendored viewer reads it.
- `--retire`'s entry in the generated function-calling schema is an `array` of strings
  rather than a lone `string`, for the same reason: a caller that believes the schema
  would have sent one id and never learned the other eleven were dropped.

## plugin `v5.13.0` — 2026-09-06

**A corpus that was already tagged had no path to the three rungs.** `init` writes the
V-model levels only onto requirements it EXTRACTED from untagged source files, and it
mints the architecture and system rungs from those drafts — `by_dir` is populated inside
the per-file draft loop and `_write_arch_drafts` runs after it. So a repository whose
files already carry membership tags proposes zero drafts, and zero drafts is zero
pyramid. Its requirements, hand-authored before the axis existed, had no command that
could give them the axis at all; adopting it meant editing every file by hand.

**New: `clarify --levels`** ([ADR-0031](docs/adr/0031-a-tagged-corpus-can-be-given-the-rungs.md),
`ARCH-LEVELRETROFIT-066`).

- Proposes one rung per requirement that **declares none**, and prints the reason beside
  each. A requirement whose author already declared a level is never overruled.
- `layer: need` proposes `system` and `layer: aggregate` proposes `architecture`, because
  each layer already states what the rung would say.
- **`code` is proposed only on evidence**: an `implements:` member, at least `LINT_AC_MIN`
  labelled cases, and at least one of those cases linked to a test by a `verifies:` tag.
  `code` is the rung an author reaches by DECOMPOSING a capability, not by renaming one,
  so a corpus that reaches only two rungs is told what the third is and which command
  reaches it — a two-rung corpus is an end state, not a half-finished one.
- **Read-only without `--apply`**, exit 0 always, and no gate rule reads it. It lives on
  `clarify` and not on `sync`, because the shipped pre-commit hook runs `sync` on every
  commit and this writes into files a human authored.
- **`satisfies:` edges are never proposed or written.** `satisfies:` is the level axis and
  `depends_on` is the composition axis; deriving one from the other is the conflation the
  engine refuses to make everywhere else.
- Writes preserve the file's own line endings and touch one block of a module file,
  leaving its siblings byte for byte — the same two hazards `_apply_status` handles, and
  the new path mirrors it deliberately rather than inventing second mechanics.

**And the report that found the problem now names the fix.** The flat-corpus block in
`gate --audit` ended at "Adopting it is a decision, not a defect" and stopped: a reader
learned they were flat and not what to do about it. It now names `clarify --levels` and
says it writes nothing without `--apply`.

Recorded honestly in ADR-0031: ADR-0030's reversibility is cleaner than this one, because
there the whole FILE was engine-written, while here two lines are added to a file a human
wrote — which is the entire reason the write is opt-in, printed first, and marked
`level_source: auto`. And the rung is inferred from SHAPE, which is not intent; the run
says so in its own last sentence. The ADR carries a dated revisit: if nobody runs it
within six months, or if authors routinely correct the rung it proposed, it should be
deleted rather than kept for symmetry.

## plugin `v5.12.1` — 2026-09-06

**`v5.12.0`'s roadmap controls, written down and asserted.** New `REQ-VIEWER-984`, and
three checks in the SSR smoke that each fail when the behaviour they name is broken
(verified by mutation: swapping CSS `zoom` for `transform: scale` fails CASE-1 and CASE-3,
dropping the compact truncation fails CASE-2, and moving the default off 100% fails CASE-3).

- `RoadmapView` accepts `initialZoom` / `initialDensity`, the seam `I18nProvider` already
  opens with `initialLocale`: a host or a render test presets the controls, and absent both
  the reader's stored choice is used, falling back to 100%/`comfy`.
- The requirement records what is NOT covered and why: `renderToString` has no DOM and
  dispatches no events, so the `ctrl`+wheel handler — where both of `v5.12.0`'s real bugs
  lived — is exercised by hand, not by the harness. Read the absence of a case as
  untested, not as passing.
- `ARCH-VIEWER-007` gains its eleventh child, which pushed it to 11 contract clauses and 8
  criteria and turned the `over-scoped` lint from silent to **ERROR**. The check is right,
  so the exemption added here is a deferral with its reason in the requirement's own prose,
  and the split is filed in `TODO.md` under v5.13 with the seam named: the ARTIFACT (`map`
  writes one self-contained file, and the escaping that makes the graph safe inside
  `<script>`) versus WHAT IT RENDERS. They already have different test surfaces — Python
  for the first, the SSR smoke for the second — which is the honest sign the seam is real.
  It needs an ADR, and it is exactly the change that must not happen as a side effect of
  the next viewer feature, which is how it reached eleven.

Also filed for v5.13, from a consumer repo (a real consumer, 42 hand-authored confirmed
requirements): an already-tagged corpus has no path to the three rungs. ADR-0030 works, but
rung 1 fires only on a requirement `init` extracts from an untagged source file, and the
architecture and system rungs are minted from those drafts — so zero drafts is zero
pyramid, confirmed in the engine (`by_dir` is fed only inside the per-file draft loop, and
`_write_arch_drafts` runs after it). The item deliberately refuses the request as put
("generate the levels at `sync` too"): `sync` runs on every commit via the hook, the most
automatic placement available and the opposite of the audit anchor. It also names a
second-order effect on ADR-0019's 2027-03-03 review — a consumer whose non-use of the axis
is STRUCTURAL is evidence of a missing retrofit path, not of a missing reader.

## plugin `v5.12.0` — 2026-09-06

**The Roadmap chart was 15,600px wide and showed three versions at a time.** One
column per milestone and a chip carrying the full requirement title made the table as
wide as its longest title times its column count, so reading the plan meant panning
across it. Two controls, because they trade away different things.

- **Zoom, 40-150%, continuous.** `ctrl`/`⌘` + scroll over the chart, or the
  `− / 100% / +` control in the new toolbar; clicking the percentage resets it. A bare
  wheel still scrolls — a table this wide needs the wheel more than it needs a
  shortcut. The point under the cursor is held still while zooming, so zooming out to
  find a version does not lose the one you were reading.
- **Density, `comfy` or `compact`.** Compact narrows the chip instead of shrinking it:
  row height 24—18px, cell padding 6/10—3/5, and the title truncates at 108px with the
  full text in the tooltip the chip already carried. The type stays crisp, which zoom
  cannot do.
- Both are remembered per reader (`localStorage`, guarded like the locale is: SSR has no
  `window`, and a hardened `file://` browser throws on the accessor itself). The
  defaults are unchanged — 100% and `comfy`, so a reader who touches nothing sees what
  they saw before.

Two details worth recording, because both were wrong in the first cut and caught by
driving the built viewer rather than by reading it:

- The zoom uses CSS `zoom`, not `transform: scale`. A transform leaves the scroll
  container at full size, so the reader pans across empty space to reach the last
  column; `zoom` shrinks the scroll extent with the content (measured: 15,604px at
  100% — 8,766px at 56% — 6,285px at 40%).
- A trackpad flick delivers several wheel events inside one frame. Reading the current
  zoom from a ref synced at render handed all of them the same stale value, collapsing
  the flick into a single step (six zoom-out events moved 100% to 91%, not 56%). The
  handler now writes that ref synchronously.

The wheel listener is registered natively and non-passive: React's `onWheel` cannot
`preventDefault`, and without that the browser's own page zoom fires instead.

## plugin `v5.11.0` — 2026-09-06

**The roadmap check watched one direction, and the drift ran the other way.**
`_roadmap_behind` asked only whether `TODO.md` had fallen behind the requirements. It
had not. What had happened was the reverse: requirements stopped declaring
`milestone:` after v4.0 while the roadmap recorded work shipped through v5.8, so the
Roadmap tab's newest column read two majors behind the product and 27 requirements sat
in the chart's `unscheduled` block instead of on it. A one-directional check reports
nothing in that case, and reads as a clean result.

- **New signal, `roadmap_unmapped`** (`health --json`, and one line in the `gate`/`sync`
  info block). It fires when the newest requirement `milestone:` is older than the newest
  milestone `TODO.md` marks **shipped** — shipped meaning at least one `[x]` item under
  that heading. An open item under a later heading is a plan, not a gap, so a roadmap
  that looks ahead of the code raises nothing; warning there would fire on every roadmap
  worth keeping. One line naming the two versions, never one finding per milestone.
  Read-only, like the behind-signal it mirrors: no exit code changes, no score change.
  `_roadmap_signals` gains `newest_shipped`; `_roadmap_behind` returns a third value that
  `_audit_summary` and `cmd_health` both read, so the two still cannot disagree.
  New `REQ-ROADMAP-983`, `ARCH-ROADMAP-038` +CASE-6.
- **The 27 requirements are back on the chart.** Every `ARCH-*`/`SYS-*` requirement
  written between v2.15 and v4.2 without a `milestone:` now carries the plugin minor it
  was introduced in, derived from `plugin.json` at the commit that added it to
  `plugin/requirements/`. The Roadmap axis goes from 26 columns ending at v4.0 to 37
  ending at v4.2, and the `unscheduled` block drops from 27 to 0. Frontmatter only — the
  drift hash reads the body, so no contract changed.
- Two acceptance criteria that were missing rather than deliberate: `REQ-TRANSLATE-937`
  gains the `TRANSLATOR_VERSION` cache-invalidation case, `REQ-TRANSLATE-938` the
  malformed-cache case — whose test already existed, untagged, because there was no
  criterion for it to point at. The corpus lints clean at 0 warnings.
- `scripts/check_engine_bump.py` carries `implements: ARCH-SELFGATE-039`; its own test and
  both sibling checks already pointed there. `.reqmapignore` excludes `TODO-feedback-*.md`
  (gitignored local notes, same class as the caches beside it).

## plugin `v5.10.1` — 2026-09-06

**A second audit pass, landed on top of `v5.10.0`.** The overlap with that entry was
resolved in its favour; what remains here is what the first pass did not cover.

Bugs fixed:

- **`sync` reported a stale `confirmed` count.** `n_confirmed` was snapshotted before
  the loop that demotes a drifted contract from `confirmed` to `draft`, so the summary
  line printed the pre-demotion number. It is recomputed just before the print.

Fewer recomputations, no behaviour change:

- `_walk_code_lines` no longer duplicates `_walk_code`’s walk loop; it iterates over it.
- `compute_member_hashes` calls `_file_sha` for a whole-file member instead of
  re-implementing it inline through a `1 << 30` sentinel span.
- `cmd_candidates` precomputes a `stem -> test files` index once (was O(groups × files)).
- `_verifies_proposals` reads each `tested-by` file once per requirement, not once per
  missing criterion.
- `_build_map_data` computes `_verify_bullets` once per node (was twice).
- `_lint_readability` computes `_contract_clauses` once (was twice) and iterates
  `CONTRACT_LABELS + ACCEPTANCE_LABELS` instead of indexing the first two of each.
- `cmd_coverage` normalises each path once per file.
- `_audit_summary` and `cmd_health` share one `_roadmap_behind` helper, so the two
  cannot disagree on whether the roadmap trails the requirements.
- The viewer memoises its search tokenisation (was re-tokenising the whole corpus on
  every keystroke) and computes `computeProblems()` once per render, not two-three times.

Flag help in the parser now names the surviving verbs (`clarify --decompose`,
`gate --dupes`, `gate --search`, `gate`) instead of the standalone ones removed at
consolidation.

## plugin `v5.10.0` — 2026-09-06

**A full audit of the engine, and the fixes it was safe to land in one change.** The
report itself (bugs by priority, efficiency diffs, removable code with a line budget) is
`docs/audit/2026-09-06-full-audit.md`; this entry is what changed.

Bugs fixed, worst first:

- **The advisory design review could kill the gate.** `_design_py_nesting` recursed into
  every expression node, so a generated 1,000-term `+` chain or a 1,000-branch `elif`
  in any consumer file raised `RecursionError` straight through `gate`, `sync` and
  `gate --audit` (exit 1, traceback). The walker is iterative and `_design_file` treats
  an overflow like a parse failure: no candidates, not a crashed commit hook.
- **`init --wipe` sliced string literals and README examples.** It cut every `TAG_RE`
  hit, with none of the masking the scanner applies; on this repo it turned a test
  fixture `"# implements: X\n..."` into `"` (a `SyntaxError`) and blanked every fenced
  example of the tagging convention. The wipe now strips only the lines
  `_scan_file_tags` reads as tags, and the `.reqmapignore` is seeded *before* the wipe
  reads it. `_strip_line_tag` also keeps a CRLF ending and knows `/*`, `--` and `;`.
- **A consumer with its own `tool_definition.json` failed its gate on ours** (RM028):
  two directories above a vendored engine is the consumer's repo root. The check now runs
  only where `.claude-plugin/plugin.json` sits beside the engine.
- **`clarify <ID> --decompose` scaffolded for the whole corpus**, ignoring the id.
  `cmd_lint` takes `only=`.
- **`--decompose` could mint a duplicate id**: `_next_free_number` read file names, and a
  module file holds many ids (110 on a corpus whose highest id is 982). It reads the
  loaded ids too.
- **`sync --retire --delete` left `// implements:` tags behind** (it required a `#`) and
  had no right boundary, so retiring `X-001` corrupted the tag of `X-0011`.
- **`health` and `gate` disagreed on `gate_exempt`**: `_link_sync_errors` bypassed the
  exemption filter, so an exempted requirement still counted as a link-sync error in the
  committed map's health block.
- A requirement file with one undecodable byte crashed the whole corpus load (now a
  stderr warning and a skip, as the docstring always promised); `load_ignore` and
  `load_clarifylock` fail open on the same class of input; RM016 now reports a
  `[]`/`null` lock that `load_lock` swallows.
- `_bullets` (the map, `show`, `search`, `dupes`) folded the tail of a multi-line
  `<!-- -->` comment into the previous clause and opened a clause on any `-`; it now
  reads a comment as one unit and a bullet as `- `, the way the linter always did.
- `sync --suggest-verifies` proposed nothing for `test_case3_…`: `_ac_name_re` matched
  `ac` only. The mermaid hierarchy drew a bare node for a parent with no `level:`; the
  site injector missed `<body class="…">`.
- `COMMANDS["sync"]` declared `--apply` twice, so every generated surface listed it twice
  and the OpenAI schema kept only the second help text. The epilog of `--help` is now
  rendered from the registry (the hand-written one named twelve verbs argparse rejects),
  and six parser flags nothing read (`--raw`, `--update-lock`, `--check`, `--regions`,
  `--diagram`, `--detect`) are gone.
- Repo tooling: `sync_reqmap.sh` no longer dies silently when the plugin cache has no
  version dir, nor aborts the consumer loop after copying the engine; the CHANGELOG gate
  uses the same reader as the release job; `check_engine_bump.py` rejects a backwards
  bump; `check_versions.py` rejects `20260906`-shaped engine versions; the shipped
  `SKILL.md` hook ran `gate` three times; `CONTRIBUTING.md` named two retired verbs and
  `check_retired_verbs.py` now scans it.

Faster:

- `gate` assembled the map document twice (RM027 and the explicit freshness check),
  each run re-doing the design review, the health record and the TODO parse — measured
  at 2.48 s → 2.27 s for this repo's gate. `Workspace.map_data()` builds it once.
- The test-link rule opened the same suite once per requirement naming it (206 opens of
  `test_reqmap.py` per gate); `_domain_heads` was recomputed for every requirement in
  the clarify pass (90% of that pass, quadratic in the corpus).

Removed: the orphaned `_RO_*`/`_EN_STOPWORDS` of the deleted `translate` verb,
`Requirement.has`, `_clean_item`, the always-false `lock_blocked`, a duplicated
save-lock branch, duplicate assignments in `lint_requirement`, an unused `dep_count`.

## plugin `v5.9.0` — 2026-09-06

**The member hash now keys on the definition a tag sits in, not the whole file.** Reverse
drift — a member changed while its contract was not re-touched — was computed per file,
and only for files dedicated to a single requirement. A file tagged by several
requirements had to be dropped whole, because a change in it names no single contract.

Measured on this repo before changing anything: **34 member files, 13 hashed, 21
dropped** — and the dropped set included `plugin/scripts/reqmap.py`, a member of **205
requirements**. The engine's own file, the one that matters most, had no reverse-drift
detection at all. By construction.

Ownership is what makes a hash attributable, and the unit of ownership is the unit the tag
sits in. Keyed per definition, each requirement owns the functions tagged with it:

```
_memberlock.json  { "REQ-A-001": { "src/mod.py#alpha": ... },
                    "REQ-B-001": { "src/mod.py#beta":  ... } }
```

Change only `beta` and the warning names `REQ-B-001` and `src/mod.py#beta`, and says
nothing about `REQ-A-001`. Under the per-file scheme neither would have been recorded at
all.

**After: 53 requirements carry a hash over 113 keys, 99 of them per-definition**, and
`reqmap.py` contributes 93 keys where it contributed none.

**A correction, stated rather than quietly restated:** a projection made before
implementing said 204 requirements would gain a hash. It is 53. That projection had not
applied the shared-definition rule — most definitions in this engine carry several
`implements:` tags, so they stay shared and are still dropped, correctly. Sharing a file
is no longer sharing a key; sharing a definition still is.

Python only. The brace languages keep the whole-file hash, because they are read by
heuristics elsewhere in this engine and a wrong span is a wrong drift signal — the key
says which was used, so the lock is self-describing. A tag at module level keeps its
whole-file key. `_span_sha` normalises line endings exactly as `_file_sha` does, so a CRLF
checkout never reads as drift. `_memberlock.json` declares `_schema: 2`; a lock written by
an older engine is rejected and rebaselined on the next `sync`, never half-read.

## plugin `v5.8.0` — 2026-09-06

**`sync` now reports readability, and how much of the pyramid is still the engine's
guess.** Lint had exactly one enforcing caller — the `gate` branch — so nothing unreadable
could ever be committed (the pre-commit hook runs `gate`). That was never a hole in
enforcement; it was a hole in *timing*. `sync` is the moment the corpus was just
rewritten, which is when a finding is cheapest to act on and when the author still has the
clause in mind; at commit time the same finding arrives as an obstacle. The engine already
reasons this way for corpus shape — its own comment says the shape advisory belongs at
`sync` and not in the gate for exactly that reason — and readability simply never got the
same argument.

Errors only. A style warning never breaks the tail's silence: this repo carries two
long-standing ones, so a line keyed on warnings would fire on every sync forever, which is
the habit ADR-0016 rejected. `sync`'s exit code is unchanged and still comes from the gate
alone.

The second line answers a question ADR-0030 created. A corpus can now be *fully* levelled
and still be nothing but the engine's own proposals, in which case every other number in
the shape report reads as healthy. `_corpus_shape` gained an `auto` count, and the tail
says `N of M levelled requirement(s) still carry the rung the engine proposed` — which is
ADR-0030's revisit trigger, made visible on every sync instead of waiting for someone to
go looking.

**The pyramid was already verified at `sync`**, and this was checked rather than assumed:
deleting an auto-generated architecture node without re-pointing its children makes `sync`
print two `RM005 ... upstream trace dangling` warnings. Warn-level is right — an error
there would block a commit in the middle of exactly the triage the tool is asking for.

**`init` now drafts a pyramid instead of a flat field.** The tool's premise is a
stakeholder need, satisfied by capabilities, satisfied by behaviour groups — and
extraction produced the opposite: one flat `layer: feature` draft per source file, no
`level:`, no `satisfies:`. [ADR-0030](docs/adr/0030-the-engine-drafts-the-pyramid.md)
reverses ADR-0019 on exactly one sentence, the one forbidding the engine to infer the
axis, and this ships it.

The three rungs are not equally knowable from source, so the engine treats them
differently and says which is which:

- **`code` is asserted.** Every draft extracted from a source file carries `level: code`.
  A draft describes that file's behaviour; that *is* the code rung. No guess.
- **`architecture` is proposed.** One draft per source directory that produced code
  drafts, its id built from the last two path segments, its body stating in its own words
  that a directory is not a capability and asking to be renamed, merged or deleted.
- **`system` is a named hole.** One `layer: need` placeholder titled `NAME THIS NEED`,
  which every architecture draft satisfies. A stakeholder need is not in the source, so
  the engine refuses to invent one.

**Everything it invented carries `level_source: auto`**, the parallel of the existing
`owner: auto`. That marker is the load-bearing half of the change, not an annotation on
it: ADRs are not shipped inside `plugin/`, so it is the only part of the record that
reaches a consumer — and without it `LINT_FANOUT_BANDS` and `LEVEL_TEST_PAIR` would read a
machine guess as a human decision.

Measured before deciding, and the reason the middle rung is a proposal rather than a
claim: directory inference on this repo would mint capabilities named `scripts`,
`app/src/lib`, `app/src/views` and `check`. None is a capability. A wrong name that says
it is a guess is recoverable; a wrong name that looks decided is not.

Nothing is enforced. Every node minted is `status: draft`, which the gate never touches,
and a second `init` overwrites nothing. On a three-file fixture the result is `1 system /
2 architecture / 3 code` with 5 `satisfies:` edges and a clean gate.

The review that preceded this blocked automatic
assignment. Three of the blocking objections are answered in ADR-0030 on their own terms;
**one objection is recorded unanswered** — whether the three-level shape pays is still
calibrated on one corpus, this one. This changes what `init` produces, not what is known
about whether the shape is worth producing.

## plugin `v5.7.0` — 2026-09-06

**The skill contract now says the specification-level axis exists — and that a flat
corpus is a supported end state, not a waypoint.** A review asked why the
engine does not produce a three-rung corpus on a consumer repo, and
every code candidate was refused. What survived was
documentation, and the review corrected the proposal that raised it.

**What the audit found, verified by running it:** the read-only advisory the proposal
wanted to build **already ships**. On a throwaway three-file repo with no prior
requirement-manager, `gate --audit` prints `0/3 carry a level: - the corpus is flat`,
names all three rungs, names `satisfies:` as the edge that builds the pyramid, and
states that adopting the axis is a decision and not a defect. The claim that no CLI
surface mentions levels was true only of `--help` text.

**And the charge of overselling did not land where it was aimed.**
`plugin/skills/requirement-manager/SKILL.md` — the contract that actually reaches a
consumer — mentioned the axis zero times, and `CLAUDE.md` is not inside the shipped
`plugin/` package at all. The gap was not between the tool and its consumers; it was
that a consumer was never told the field exists.

So: both SKILL files gain one paragraph naming `level: system` / `architecture` / `code`,
saying it is off by default, that nothing infers it, that a corpus declaring none gates
exactly as it did before the field existed, and that it earns itself only once a flat
list stops explaining itself — the rungs were added here at roughly 52 requirements.
`CLAUDE.md`'s three-level section now reads as a description of this corpus rather than a
target, cites ADR-0019's dated review (**2027-03-03**, whose pre-committed remedy is
*removal*, not more documentation), and carries current counts (68/159/236, not
62/126/197).

**One correction to the record:** ADR-0019's Evidence line cited a run-file
glob matching no file. It now names the two
real reviews. The decision is untouched — only the citation was wrong.

Nothing in the engine changed. No new verb, no new flag, no new gate rule.

## plugin `v5.6.2` — 2026-09-06

**Three deep-nesting findings gone, and one silent inconsistency with them.**
`scan_ac_verifies` and `scan_test_levels` were the same twenty lines twice — same prune,
same sort, same read, same Python string-masking — differing only in what they did with a
masked line. Both nested six deep because the per-line work sat at the bottom of four
enclosing loops. They now share `_walk_code_lines`, which yields `(rel, lineno, line)`
already masked.

They also disagreed on one thing, silently: `scan_ac_verifies` passed the ignore patterns
to `_prune_dirs` and `scan_test_levels` did not, so the level scanner descended into
directories the coverage scanner skipped — including, in a repo with agent worktrees, a
full second copy of itself. It filtered them out per file afterwards, so the answers
matched, but it walked the copy to do it. The shared walk prunes.

**`parse_frontmatter` separated finding the block from reading it.** It nested six deep
because the key/value reader sat inside the block detection: two `if`s to locate the `---`
fences, then the reader's own loop and its per-shape branches on top. Now
`_parse_meta_lines` takes the lines between the fences and never has to know where the
block began. 40 lines → 13, with a 32-line helper.

**Both proved neutral, not assumed neutral**, as `TODO.md` requires: the two scanners were
run old-versus-new over two code roots — identical output, 193 and 1 capability keys — and
the parser over all 283 frontmatter blocks in the corpus plus seven hand-made edge cases
(unclosed inline list, empty block list, BOM, no frontmatter, unterminated fence, a `#`
inside a quoted value): **0 differing**.

reqmap.py deep-nesting findings 15 → 13; repo-wide 119 → 117.

## plugin `v5.6.1` — 2026-09-05

**The published Action was broken, and the guard that exists to catch this said OK.**
`check/action.yml` contained two copies of its own steps: a corrected one, and the older
one nobody deleted. The old copy ran `reqmap.py map --check` and `reqmap.py lint --strict`
as separate steps, both on by default — verbs removed in `v5.0.0`. Any consumer on
`check@v5` with a v5 engine got `exit 2, unknown command` on step 2 of 3. This repo's CI
calls the engine directly and never runs its own action, which is why nothing caught it.
The stale copy is deleted; `gate` already performs all three checks and the `freshness`
and `lint` inputs now switch its halves off. The surviving block also read
`inputs.map-check`, an input that does not exist — so map freshness was silently disabled
for every consumer. It reads `inputs.freshness` now.

**`check_retired_verbs.py` had two blind spots and ten dead invocations went out through
them.** It scanned the `requirement-manager` skill's two files *by name*, so the plugin's
other two shipped skills were never read — six stale invocations sat in
`requirement-quality-review`, telling readers to run `reqmap.py lint` and `reqmap.py
review`. And `lint`, `map`, `site`, `scan`, `health`, `coverage`, `export`, `findings`,
`plan`, `check` and `gen-integration` were missing from its retired list, which is how
`reqmap.py site` survived in a file it *does* read. It now walks every `SKILL*.md` under
`plugin/skills/` and knows every folded verb. It also learned that a line saying a verb is
gone is not an instruction to run it, so the migration notes this repo writes on purpose
no longer trip it.

**Six of the ten were in the engine's own output**, including one that reached the
published Pages site: `architecture.html` carried "Auto-injected by `reqmap.py site`", and
`sync --attach`'s usage message told a reader to type `reqmap site`. The five user-story
narratives in requirement Context sections named `health`, `lint`, `map` and `findings`.

The guard's own docstring says folding a verb "has happened four times, and three of those
left behind an instruction that told a reader to type a command that no longer resolves".
It has now happened a fifth time — and the guard's fix is that it would catch it.

## plugin `v5.6.0` — 2026-09-05

**RM031 — the guard that left with the `confirm` verb.** `gate --audit` was run against
this repo's own corpus and reported a coverage gap on `REQ-TRACE-935`. Chasing it found
that the criterion described a command that no longer exists: until `v5.0.0`, the `confirm`
verb refused to promote a `layer: aggregate` requirement whose `depends_on` was empty. The
verb was folded away and **nothing replaced the guard.**

That matters because `aggregate` is exempt from the implements and tested-by rules on one
stated promise — it is covered *downward* by its dependencies. An empty list claims the
exemption and supplies nothing to be covered by. Reproduced before fixing: a confirmed
aggregate with `depends_on: []` passed the gate at **0 errors, 0 warnings**, exempt from
every coverage rule and covered by nothing. RM031 now warns on it (advisory, never a build
failure), `REQ-TRACE-935`'s CASE-2 describes the rule instead of the removed verb, and
`_impl_exempt`'s docstring no longer names `confirm` as a caller.

**Three smaller findings from the same self-audit, all introduced in this session:**
`REQ-VIEWER-977` was confirmed with no `tested-by:` member — the SSR smoke carried its
`verifies:` tags but never declared membership; a `verifies:` tag still pointed at
`REQ-DESIGN-978#CASE-7` after that requirement was renumbered to four cases; and the same
renumbering left CASE-4 printed above CASE-3.

The audit is the point: every one of these was made by the same hand that wrote the checks,
and the checks found them.

## plugin `v5.5.0` — 2026-09-05

**`lint_requirement` was 241 lines and is now 26.** It was a flat run of twelve check
blocks appending to one list, so reading any single check meant scrolling past the eleven
around it. The blocks already clustered — the comments said so — and each cluster reads a
different part of the requirement: `_lint_sections` (are the load-bearing sections there
and non-empty), `_lint_readability` (joins per line, anonymous subjects, sentence and
clause length), `_lint_acceptance` (criteria count, atomic-form parity), `_lint_shape`
(over-scoped, fan-out), `_lint_terms` (vague words, redundant modals) and `_lint_graph`
(file spread, layer mismatch). Every block moved verbatim.

**`cmd_next` was 128 lines and is now 78**, with the analysis in `_next_pending`. It mixed
working out what is pending with printing it, so the ranking rules were read through the
formatting and vice versa.

**Both splits are proved neutral, not assumed neutral.** `lint_requirement` was run
old-versus-new over all 236 requirements: **0 differing findings**. `cmd_next`'s output was
captured from both engines and compared: **byte-identical**. That check earned its keep
twice in this session — it is how a floor check that had started returning an exit code
from a function contracted to return a parser was caught, and how a local left on the wrong
side of a cut was caught. A batch of six splits would have hidden one.

Engine long-function findings 13 → 11; repo-wide design findings 121 → 119. The nine
functions still over 80 lines are listed in `TODO.md`, to be done one at a time with the
same equivalence check — `cmd_check` is the gate's core and is deliberately last.

## plugin `v5.4.0` — 2026-09-05

**The metrics pillar was calibrated, independently reviewed, and is now one metric
instead of three.** v5.2.0 shipped WMC, RFC and LCOM1 on the strength of one repo and no
review; the review refused that (two blocking requests undelivered). All three have
now been measured over seven Python corpora and every flag judged by a reviewer who did
not write them. Two metrics failed and are gone.

**The measurement**, reproducible from the engine over any set of Python trees: 65 unique
classes across 7 corpora, after collapsing 8 byte-identical copies and excluding
`archive/`, `old/` and `backup/` directories — which hold successive saved versions of the
same file, not independent classes. 14 classes flagged, a fire rate of **21.5%**. The
first pass counted 26 and had to be thrown away: it was the same application class counted
fifteen times across repos that hold copies of it.

**The independent review: 10 of 14 confirmed, 4 refused — 71%**, below the 8-in-10 an
independent confirmation is expected to clear. Per metric:

| | confirmed | refused |
|---|---:|---:|
| `wide-class` (WMC) | 0 | 2 |
| `high-response` (RFC) | 10 | 4 |
| `low-field-sharing` (LCOM1) | 2 | 3 |

**`wide-class` is dropped.** Zero confirmed flags, and across 65 classes it never once
fired without `high-response` — RFC's formula is `methods + distinct calls`, so WMC is
literally a term inside it, and RFC's own message already prints the method count.

**LCOM1 was repaired and then dropped anyway.** The reviewer isolated two mechanical
faults: a method touching no field intersected nothing, so every pair containing it counted
as "apart" — six pure helpers on a one-field class scored 26 against a threshold of 20 with
no split anywhere in the class — and LCOM over a single field is not a measurement at all.
Both are fixed (`_design_lcom` now counts only methods that touch state; cohesion needs two
fields). The repair made it *worse* as a signal: it stopped firing on both classes it was
right about and kept firing on the two it was wrong about. Precision 0 of 2, so it is gone
too. `_design_lcom` and `_design_py_fields` stay, tested — the coverage count reads the
fields, and a future cohesion variant starts from this reading rather than from nothing.

**RFC is kept at 71% precision, with its weakness printed rather than hidden.** All four
refusals are the same failure: a class whose call count is *library* calls, not
collaborators — a request router delegating to free functions, a GUI callback class, and a
builder DSL over one shared accumulator. The pillar now names those three shapes in its own
output, so a reader who meets one can dismiss the flag in seconds. That is the most an
advisory signal at 71% can honestly ask for.

**The coverage signal the review's blocking request asked for** (`v5.3.0` delivered half of it):
`design --json` now carries `metrics_scope` and `cohesion_skipped` beside `findings`, so a
machine reading the output gets the same caveats as a human reading the text, and the count
of classes whose cohesion could not be measured is stated rather than inferred.

Recorded in `REQ-DESIGN-980`, including the two facts that deflate the headline: six of the
ten confirmed flags are copies of three distinct classes, and all ten sit in throwaway
analysis scripts.

## plugin `v5.3.0` — 2026-09-05

**The C&K metrics pillar went through a review** (two rounds —
review of 2026-09-05). Four of the
requests are discharged here; two are left open on the record rather than quietly
dropped.

**A declarative class was skipped in silence — a real defect, and the audit found it.**
`_design_py_fields` harvested only names assigned through `self.<name>` and `__slots__`.
A `@dataclass`, an attrs class or a Pydantic model declares its fields as class-body
annotations and assigns them in an `__init__` synthesised at runtime, which the AST never
contains — so the pillar saw no fields, skipped cohesion, and produced output
indistinguishable from a class it had measured and found cohesive. That is the commonest
class shape in modern Python and the shape this engine meets most often in the consumer
repos it is seeded into. Class-body annotations now count as state.

**The kinds were verdicts; they are measurements now.** `god-class` became `wide-class`
and `low-cohesion` became `low-field-sharing`. The old names asserted a defect in a review
whose own footer says a candidate "is a shape worth a look, never a defect", and
`low-cohesion`'s advice claimed methods "share no field" when LCOM1 fires on a *difference*
of pair counts — a firing class necessarily has many pairs that do share.

**The pillar now says what it did not measure.** Whenever the metrics block renders — and
when the whole review comes back empty — the output names DIT, NOC and CBO as not
measured. The reasoning for omitting them lived in a requirement no consumer reads, so on
a subclass-heavy repo an empty metrics block read as "your classes are fine" when it meant
"the two metrics that would have spoken were never computed". That is the
reassuring-wrong-count failure ADR-0016 rejected, and it was reintroduced at the code
layer.

**The thresholds say they are untuned.** C&K (1994) proposed the metrics and no
thresholds; 20/50/20 are textbook conventions with no primary source to cite and no
calibration against any corpus. The code says so where the numbers are defined.

**The fire rate is published rather than asserted**, in REQ-DESIGN-978's Context: 1 of 9
non-test classes (11.1%), which is also 3 of 121 design findings (2.5%) and 1 of 31 files
(3.2%). The audit established that ADR-0016's 5–40% band has **no defined denominator for
a code-level check** — every prior application measured the requirement corpus `lint`
visits — so the band is cited as context, not as a bar this cleared.

**Left open, on the record and not silently dropped:** the confirmation sample is 1 of 1
and was made by the pillar's own author, which ADR-0022 does not accept as independent;
and a request to delete WMC and LCOM1 as redundant with RFC (all three fire on the
same single class, so two of the three have never carried independent signal here) is
recorded, not actioned. Both are tracked in `TODO.md`.

Also in this release: `main` was 290 lines of argparse-then-dispatch and is now 43, split
into `_build_parser` plus one function per verb; and a `confirmed` clause that enumerated
five pillars while six shipped is fixed, with a test asserting the requirement's
enumeration equals `DESIGN_PILLARS` so the next pillar cannot go stale in silence.

## plugin `v5.2.0` — 2026-09-05

**A `metrics` pillar: the half of Chidamber & Kemerer that says something about this
codebase.** Every other check in the design review measures a function or a file, so the
one shape it could never name is the class that quietly became several — `Scene` carries
62 methods over 14 fields and each individual method looks reasonable. The pillar reports
three C&K metrics per Python class: `god-class` (WMC, methods), `high-response` (RFC, own
methods plus the distinct ones they call) and `low-cohesion` (LCOM1, method pairs sharing
no field). Run on this repo it finds exactly one class, `Scene`, on all three counts.

**Three of the six are deliberately absent, and that is recorded rather than left to be
noticed.** DIT and NOC measure an inheritance tree, and a codebase that composes instead
of subclassing has none — they would report zero forever and teach a reader to ignore the
pillar. CBO needs type inference to resolve which class a Python name refers to, and a
coupling number that is wrong is worse than no coupling number. A TODO item asks for a
further review to argue that decision, including whether silence on DIT/NOC reads as
"clean" on a consumer repo where it means "not measured".

**Cohesion is measured over real fields.** A class's state is what `self.<name> = ...`
assigns plus what `__slots__` declares; a class with no such field — a `dict` subclass
keys its data elsewhere — is skipped rather than scored as maximally incohesive, which is
what a naive LCOM does to `Requirement` and `Finding`. LCOM1's own blind spot is recorded
in the requirement's Context: a constructor touching every field pairs with every method,
so a low score is weaker evidence than a high one.

**Every public definition in the engine now carries a docstring.** The standards check
asked for one sentence saying what a caller gets back, and twelve definitions in
`reqmap.py` plus eight across the repo's tooling scripts had none. `missing-docstring` is
now zero across the whole repo.

## plugin `v5.1.0` — 2026-09-05

**The design candidates are in the map, in a tab of their own.** `_map.json` carried the
design *score* and nothing else, so a reader who saw 23/100 and wanted to know which
shapes cost the other 77 had to leave the viewer and run `gate --design` in a terminal —
which is where most readers stop looking. `_design_summary` now takes `with_findings`,
and `map` is the one caller that asks for them: the record gains a `findings` list (one
entry per candidate, with its pillar, kind, file, line, name and detail) and a sibling
`advice` object holding each kind's advice once, because the advice belongs to the rule
and not to the occurrence.

`health --json` is deliberately left alone. It is a CI badge payload, so a caller reading
a score keeps getting the same small object rather than a few hundred rows it never asked
for — which is why the flag is opt-in rather than always on.

**Problems grew a third origin.** The tab lists the candidates grouped by pillar, the
same shape the CLI prints, and is offered only when the map actually carries some — an
older map leaves it unoffered rather than rendering an empty shell. They are kept out of
`All` and out of every severity count on purpose: these rows are about a *file* rather
than a requirement, they gate nothing, and 125 advisory candidates dropped into the inbox
would bury the six signals that are actually open about the corpus. ADR-0028 already made
origin a first-class tab here rather than a severity; this is the third one.

## plugin `v5.0.0` — 2026-09-05

**Breaking: the CLI is six verbs.** `init`, `new`, `gate`, `sync`, `confirm`, `clarify`.
Eleven verbs became flags on those six, and one was deleted outright. Nothing lost a
capability: not one `cmd_*` function was removed in the fold, so every behaviour still
exists and every test that covered it still runs. What moved is the entry point.

    next, dupes, design, audit        gate --risk / --dupes / --design / --audit
    show, search, review, implement   gate --show / --search / --review / --implement
    draft, draft --plan               init, init --plan
    suggest-verifies                  sync --suggest-verifies
    retire                            confirm --retire

The shape follows what the engine already did. `gate` was a three-in-one merge before this
(check + lint + map) done by adding flags rather than renaming the verb; `audit` already
called next, dupes, design and coverage internally; `init` already made the same
`cmd_extract()` call as plain `draft`. Four of the eleven were therefore a registry change
only.

**Breaking: there is no `confirm` command, and an edit takes a confirmation back.** Confirming
was the wrong shape as a command: it let anything that could type — a script, an agent, a habit —
record a human's judgement. Worse, the judgement outlived the thing it was about, because nothing
connected editing a contract to re-validating it. A status is now set by editing the frontmatter,
and `sync` writes `draft` back into any `confirmed` contract whose binding content changed,
naming each one. `--accept-drift` keeps the status: it is the human saying the edit is still
valid, which now has to be said rather than assumed.

The cost is stated rather than hidden: a demoted requirement stops being enforced — no
`implements:` requirement, no drift check — until someone confirms it again. That is why the
demotion prints loudly, by name, with the sentence "These no longer gate". The invariant the
command used to guard survives in the gate, where `RM006` makes a confirmed requirement with no
code an error on every run.

`retire` moves with it, to `sync --retire ID`. Five verbs remain: `init`, `new`, `gate`,
`sync`, `clarify`.

**`translate` is gone, and the map still reads Romanian.** The command that WROTE
`requirements/_i18n/<locale>.json` was deleted, together with everything that spawned a
`claude` subprocess: the language detection, the corpus-majority vote, the
structural-fidelity check. The reading half is untouched, so the viewer's EN/RO toggle works
exactly as before — verified, not assumed: 227 of 231 nodes still carry `i18n.ro` after the
change. No subcommand shells out to anything any more.

The consequence is stated rather than hidden: **the translation cache now decays.** An entry
is served only while its hash matches the requirement, so every requirement edited from here
on silently loses its translation and the engine cannot produce a new one. Refreshing one is
now a manual step.

**New guard: `scripts/check_retired_verbs.py`.** It fails when a live instruction names a
verb the engine no longer has. This project has folded verbs four times, and three of those
left a dead instruction behind — `map` in a consumer's CLAUDE.md, `findings` in a consumer's
script, and the `v4.0.0` cut which shipped a `SKILL.md` documenting `scan` after it was gone.
None failed at merge, none failed in CI; each failed later, when someone typed what the docs
told them to. The check found thirteen more of exactly that in this repo's own skill files.
Wired into the pre-commit hook and CI.

**The published action alias moves to `check@v5`**, per ADR-0029: the alias tracks the
plugin's major. A consumer pinned to `check@v4` keeps the four-verb engine and is unaffected
until it re-pins.

**The command layer takes one `Workspace` instead of six loose arguments.** `gate
--design` named the same clump fifteen times: `reqs`, `members`, `reqs_dir`,
`code_root` and the two coverage views were computed together in `main` and then
threaded, in varying orders, through every `cmd_*` function — `cmd_check` alone took
eleven parameters. They are now one object, built once by `Workspace.load`, and
`GateContext` derives from it rather than re-listing its fields. Each command body is
unchanged: the object is unpacked back into the same locals on the first line, so the
refactor moved the boundary and nothing else. Every command-level long-parameter-list
finding is gone (`cmd_check` 11 → 6, `cmd_retire` 9 → 6, `cmd_audit` 8 → 3,
`cmd_health` 7 → 4, `cmd_site` 7 → 6) and the engine's encapsulation findings fell
from 25 to 8. Internal shape only — no CLI, schema or artifact change.

**The diagram builder grew the value objects its parameter lists were asking for.**
`Rect` (x, y, w, h), `Style` (stroke/fill plus the four Excalidraw modifiers and the
group) and `TextStyle` (size, colour, both alignments) replace the long positional
runs through `_base` (13 parameters), `_text_el` (11), `_iso_polygon` (12) and
`_place` (8). `align`'s six-branch `axis` chain became a dispatch table, `_move_node`
lost four levels of nesting behind two named lookups, `save`'s 125-line body split
into hard checks, a table of advisory checks and the write, and the viewer page and
the `discover` stub moved into module-level templates. 51 findings → 40; all 60
builder tests unchanged and passing. **The public builder API is untouched** — `box`,
`row`, `grid`, `arrow` and `save` keep their signatures, so every existing generator
still runs. The 38 remaining findings all sit on those public signatures; collapsing
them into `Rect`/`Style` is a breaking change and is deliberately not in this release.

**README's command table matched a CLI that no longer exists.** It documented
twenty-four verbs — `map`, `next`, `scan`, `lint`, `show`, `health`, `export`,
`draft`, `plan`, `findings`, `confirm`, `translate` and the rest — every one of which
this release folded into a flag or removed. Rewritten to the five real verbs, with a
table each for `gate`'s read-only questions and `sync`'s write modes, and a note
saying where each removed verb went. The engine's line count in the repo tour was
also three thousand lines stale.

## plugin `v4.2.2` — 2026-09-05

**No more line-ending diff on `SKILL.md` after every `sync` on Windows.** The generated
command region was written with bare LF inside a CRLF file. The freshness check reads that
file with universal newlines, so CRLF collapsed to LF before the comparison and the gate saw
nothing wrong — git did, and the working tree carried a line-ending-only diff after every
regeneration. The region body now takes the file's own convention, the way
`tool_definition.json` already did. `SKILL.universal.md` carried the same LF island and is
corrected once here.

## plugin `v4.2.1` — 2026-09-05

**`SKILL.md`'s command list is generated from the registry.** It is the contract an assistant
reads when it meets the engine on a fresh repo, and a blanket rename in the `v4.0.0` verb cut had
left it documenting `scan` after it was gone, five different verbs under the name `sync`, `gate`
twice (the second describing the lint), and `clarify`, `implement`, `retire`, `review` and
`search` nowhere at all — a wrong name there is a wrong action on the user's repo. The list now
lives in the same `<!--##REQMAP:COMMANDS##-->` region `SKILL.universal.md` already used, rendered
from `COMMANDS` by `gen-integration` as a grouped bullet list, and RM028 fails the gate when it is
stale. The hand-written prose around it is untouched. Both generated surfaces now walk one
region table, so adding a third is one line.

The paragraph claiming `check` "still works" is corrected: it was removed in `v4.0.0`.

## plugin `v4.2.0` — 2026-09-04

**`audit`: every pass that discovers a problem, in one report.** The engine grew one verb per
question — is it linked, is it drifted, is it duplicated, is it tagged, is the design rotting —
and answering "how is this repo doing" came to mean remembering all of them, so a reader who
does not already know the command list never meets most of the answers. `audit` runs the gate,
`next`, `dupes`, `design` and tag coverage together, prints a summary naming what each found and
the verb that produces it, then each section's own output. Read-only, and the exit code is the
**gate's alone**: advice that can fail a build stops being read and starts being suppressed.

**An exemption nobody justified is now a finding (RM030).** `lint_exempt:` was the cheapest thing
in the tool to reach for — one frontmatter token silences a check permanently, nobody has to say
why, and nothing mentions it again. So "split this requirement" and "add one word here" cost a
reader the same, and the wrong one kept winning. Three changes, together:

- `audit` lists **every** exemption in force with its requirement and the check it silences.
- `gate` warns when the requirement's own prose never mentions the check it exempts itself from.
  Warn-only and never promoted by `--strict`: the point is to make silencing cost a sentence a
  reviewer can argue with, not to make it impossible.
- the `ac-count-high` and `over-scoped` findings now name `clarify <ID> --decompose`, which
  scaffolds the extra clause out. They used to say only "consider splitting", while the skill
  contract advertised the exemption as a one-line fix.

The six exemptions in this repo's own corpus that carried no reason now carry one.

**`audit` says whether the corpus has a shape at all.** `level:` ships commented out in the
template, so a corpus never gains the V-model axis by itself and every surface that reads a level
quietly defaults it — a repo can run the engine for months with every requirement on one rung and
nothing ever mentioning the other two. The report states the spread across the rungs, and when
almost nothing is levelled it says the corpus is flat and names the three rungs and the
`satisfies:` edge that builds the pyramid. Nothing about this warns or fails: adopting a level
axis is a decision, not a defect.

**`sync` ends by saying what it found.** One line per signal that is not clean — unjustified
exemptions, a flat corpus, design candidates, untagged code, and a `TODO.md` whose newest
milestone is behind the requirements' — and nothing at all when they are all clean, so a line
that appears is news. It changes neither what `sync` writes nor its exit code.

## plugin `v4.1.0` — 2026-09-04

**The two numbers `next` opens with now travel with the map.** `_map.json` gained a `health`
record beside the existing `design` one, and the viewer's rail renders both as rings under
the navigation — the corpus score and the advisory design score, each with the fraction
behind it. The record is computed once, by `_health_record` in the engine: the viewer
displays what it is handed and computes nothing, because a score defined twice is a score
the terminal and the browser will eventually disagree about.

The health ring is coloured by band and opens the Problems inbox. The design ring stays in
one neutral ink and is not a control — that score is advice the gate never enforces, and a
red ring would read as a failure the repo does not have. A map with neither record renders
no ring at all, so an older `_map.json` degrades to what it always showed.

**Scrollbars are 15px wide instead of 9px**, with a thumb you can hit without aiming.

**`translate` never worked on Windows.** The CLI installs as `claude.CMD`, and CreateProcess
only ever appends `.exe` to a bare program name — so every entry was reported as an
unavailable CLI against a CLI that was installed and on PATH. The name is now resolved
through the platform's own lookup before it is run, still as `argv[0]` and still with no
shell. The suite missed this because its tests mocked `subprocess.run` and nothing else, so
they passed on a machine with no `claude` at all; the CLI's presence is now mocked
explicitly, and the Romanian cache went from 211 to 224 of 226 requirements.

## plugin `v4.0.4` — 2026-09-04

**`cmd_export` is gone.** The `export` verb folded into `sync` in `v4.0.0` and the function has
been unreachable ever since — dead code kept alive by three tests calling it directly. Those tests
assert the JSON payload, which is live behaviour, so they moved to the surviving writer rather
than being deleted with it. `ARCH-MAP-007` stops describing a command that no longer exists.

## plugin `v4.0.3` — 2026-09-04

**RM029: a cached translation may not carry a field the requirement does not emit.** The gate
names the requirement, the locale and the field. A field the *translation* lacks is never
reported — a partial translation is a normal state.

This closes the class of defect that produced the previous release's fix rather than the instance:
two artifacts derived from one requirement, each correct against it, disagreeing with each other.
`translate` read the raw quote while the map emits none when that quote IS the obligation, and
nothing compared the two. The repository already checks one such pair — RM017, the viewer's baked
fixture against the live registry — and the translation cache simply never got the equivalent.
Tests of either side alone cannot see this shape; a comparison can.

**The intent reads like the rest of the document.** It sits below the obligation since `v4.0.2`,
where a lead-paragraph face read as a headline for the section under it, so it now uses the body
type — and its `code` spans render, which they never did: a backticked identifier in the intent
printed its own backticks.

**`scan` is gone from the corpus too, and `retire --delete` was wrong about where code lives.**
`ARCH-SCAN-005` and `REQ-SCAN-910` are deleted, with `cmd_scan` and its two test classes — the
verb went in `v4.0.0` and its code had been unreachable since. Dogfooding the deletion found the
bug: `_strip_member_tags` derived the code root from the requirements directory's parent, which is
only the same directory when `--code` is not used, so it built `plugin/plugin/scripts/...`,
stripped nothing, and said "0 tag(s) stripped" while the gate reported the dangling tags a moment
later. It takes the scan root now, and a file it cannot open is said out loud instead of skipped.

**TODO:** ranking a Romanian query rather than matching it literally. The model indexes the
English text, and the literal layer added in `v4.0.0` finds a query only when it appears verbatim
— "acoperire per criteriu" misses what "Acoperire de test per criteriu" hits.

## plugin `v4.0.2` — 2026-09-04

**A requirement document leads with what it obliges.** `Description` sits above `Why — Intent`
now: a requirement is read to find out what it binds, and the rationale supports that answer
rather than preceding it. The authored `.md` still keeps its quote at the top of the Description
section — this is the reading order, not the file's.

**The cached translation stopped showing a section English hides.** `translate` read
`_first_quote` while the map emits `_distinct_intent`, which is empty when the quote IS the
obligation — the atomic form of the eight `SYS-*` needs, where the story and the single clause are
the same sentence character for character. The Romanian document printed it twice. `translate` now
reads the same field the map does, the viewer will not render a section the engine hid whatever a
cache carries, and the eight stale entries are cleared. The other 217 requirements, whose quote
does say something the clauses do not, are unaffected in either language.

## plugin `v4.0.1` — 2026-09-04

**The Action's major alias tracks the plugin's major** ([ADR-0029](docs/adr/0029-action-alias-tracks-the-plugin-major.md)).
`check@v5` ships with plugin `4.x`. It was a third, independent version axis until now — which is
why `@v2` lived across 2.x through 3.4, and why `v4.0.0` shipped advertised as `@v3`. The
reasoning held (an alias that moves for reasons unrelated to its own interface forces a re-pin for
nothing) and the cost was a third number to hold, visible to the one person least equipped to
know the rule: the consumer copying a `uses:` line out of a README.

`check_versions.py` now asserts the two agree, so a mismatch is a failed build rather than
something a reader has to notice — with the falsifying case pinned by two tests
(`ARCH-SELFGATE-039` CASE-8). `@v1`, `@v2` and `@v3` stay where they point: a consumer pinned to
one keeps the engine that was current then.

## plugin `v4.0.0` — 2026-09-04

**Breaking: 25 commands become 17, and three of them are new.** The CLI had grown one verb per
artifact; it now has one verb per moment of work — author, build, read. Nothing this release
removes is unreachable: five verbs were aliases, debug prints or dry runs of another verb, and
six more were folded into the command that already ran beside them every single time.
`MAP_ENGINE_VERSION` `2026-09-04.8`. The published Action moves to **`@v3`** — its steps changed
shape, so a caller pinned to `@v2` will not silently pick this up.

**Three new commands, the author → code → retirement half of the loop** (`ARCH-CLARIFY-062`,
`ARCH-IMPLEMENT-063`, `ARCH-RETIRE-064`, 8 code-level children, 32 cases, 30 tests):

- **`clarify <ID>`** asks what a requirement has not answered: a hedge word with no threshold, a
  bare number with no unit, an "all/every" with no bound, a clause whose subject is "It", a clause
  with no case, an acceptance that never mentions a failure path. Blocking questions (no
  obligation at all, no labelled case) are separated from advice. Read-only, always exit 0, never
  a gate rule — the point is to resolve the ambiguity in the requirement instead of guessing it in
  code three weeks later.
- **`implement <ID>`** emits the brief a coding agent otherwise reconstructs by reading the repo:
  obligations, cases as authored, existing members, the still-open questions, the literal tag lines
  the new code must carry (one `implements:`, one `tested-by:`, one `verifies:` per labelled case),
  and — by the same TF-IDF the search uses — the two most similar requirements that already have
  code, with their files, which is the honest answer to "where does this kind of thing live here?".
  It writes no code: a deterministic tool can own the contract and the verdict, never the authorship.
- **`retire <ID>`** takes a requirement out of service, blast radius first: dependents, children,
  members, prose cross-references, the files where it was the only tagged requirement — and the
  dependencies it was the last consumer of, which is the dead-code question nothing else answered.
  It refuses while anything still depends on it unless `--force`, deprecates by default
  (reversible), and only `--delete` removes the block, the lock entries and the membership tags.
  Never a function body: deciding what code is now dead needs to understand the code.
  [ADR-0027](docs/adr/0027-retiring-a-requirement-supersedes-grow-only.md) supersedes ADR-0021's
  "the corpus grows only" and records the four rules that make the deletion safe.

**Three merges — one verb per moment, not per artifact:**

- **`gate` is the whole verdict.** It runs link sync + drift + test links, then requirement
  readability, then committed-map freshness. Those were `gate`, `lint --strict` and `map --check`:
  three commands that CI, the dev hook and the shipped consumer hook have run in that exact order,
  together, every time — and the published Action already defaulted both extras to on. `--no-lint`
  and `--no-map-check` opt out; the Action's `lint:` and `map-check:` inputs now switch them.
- **`sync` rebuilds everything derived**: the lock, `_map.*`, `docs/map.html`, an existing
  `_findings.md` (`--findings` creates it the first time), the presentation page's engine-owned
  regions, and — in this repository — the generated integration artifacts. `map`, `findings`,
  `site` and `gen-integration` are gone as verbs; there was no state of the world in which
  regenerating one of them and not the others was what the caller wanted.
- **`next` opens with the health score.** `health` is gone as a verb: `next --json` and
  `next --badge` emit exactly what `health --json`/`--badge` did, and `next --untagged` is the old
  `coverage` listing.

**Five verbs removed:** `check` (the deprecated `gate` alias, scheduled for removal here since
v3.0.0), `export` (`sync` writes `_map.json` anyway), `plan` (now `draft --plan`), `coverage` (now
`next --untagged`), `scan` (a debug print of the member table; `show` gives one requirement's
members, `gate --json` gives them all). `ARCH-SCAN-005` and its child are `deprecated`, not
deleted — they stay visible in the map with their history intact.

**`_map.md` no longer conflicts on every branch.** Its header carried a wall-clock timestamp, so
every regeneration rewrote one line that no content had changed: two branches that produced an
identical graph still collided there, and the resolution was always "regenerate", never "merge".
The header is content-derived now (`generated:` carries the date, `engine:` the engine version),
so two runs over the same corpus produce byte-identical files. `.gitattributes` additionally marks
every generated artifact `merge=ours`, so a merge never stops on one; the gate's freshness check
then tells you to run `sync`, which is the loud, self-correcting signal.

**The viewer, redesigned** (`ARCH-VIEWER-007`, new children `REQ-VIEWER-944`, `REQ-VIEWER-945`):

- **One paper surface, one accent.** The slab-serif display face and the four-brand palette
  (indigo + amber + magenta + coral) are gone. What is left reads like a printed manual: warm paper
  for the chrome, a lighter page for the document sheet, warm near-black ink — and in dark mode the
  same book at night, a browned ground under off-white ink rather than neutral greys. One deep
  ink-blue accent. Saturated colour now means something: requirement status, coverage and severity,
  nothing else. Token *names* are unchanged, so every `var(--...)` reference still resolves.
- **No webfont.** Type is the platform UI stack with a mono for ids. The Google Fonts `@import` is
  gone — the self-contained `_map.html` is opened by double-click from `file://`, where that
  request silently fell back mid-paint.
- **The document reads as a document.** ALL-CAPS tracked eyebrows are sentence-case headings, the
  intent quote is the lead paragraph, clauses wrap at 72ch, and the raw YAML frontmatter block is
  one quiet metadata line.
- **`[[REQ-CHECK-828]]` is a link.** A cross-reference in requirement prose renders as the bare id
  and opens that requirement (click or keyboard) when the map holds it; a dangling one is struck
  through rather than hidden. Escaping still runs first.
- **The registry tally is the filter it describes.** Clicking `draft` in the rail scopes the
  outline to drafts; `orphan` scopes to the gate's own error condition. The applied scope is a chip
  you can clear, and it is part of the first render.
- **Bugs fixed.** The spec header printed `owner: Alex` on every requirement in every repo — a
  field the engine has never exported. Problems' empty state read "Nothing here — no all signals
  open."; Findings' legend named a section renamed in v3.2.0, and its rows collapsed into the
  76px severity column, one word per line. A collapsed parent said "1 clauses". Search results
  stayed open over the document after blur. The nav error badge was white-on-red at ~2.8:1 in
  dark. `Spec`'s rail drew an empty "CORE · bus" heading. The map legend's bus swatch had lost
  its colour.

**The CLI documents itself, in the reader's language** (`REQ-CMDREGISTRY-963`,
`REQ-VIEWER-964`). `_map.json` now carries a `commands` list generated from the command registry,
and the viewer renders it as a reference grouped by the moment of work — authoring, building,
reading — with each verb's invocation, summary and flags. A verb that is removed disappears from
the reference on the next `sync`, which is the only way a command list stays true. Summaries are
translated; flag names never are, because `--accept-drift` is a literal you type.

**The Romanian corpus.** Every requirement's title, intent, Description and Cases are cached in
`requirements/_i18n/ro.json` and served by the viewer's EN/RO toggle behind the
"machine-translated, unreviewed" badge, with the `.md` file remaining the artifact of record. A
translated Description is now rendered as the section it is — a quote and a bullet list — instead
of in the monospace block the acceptance criteria use.

**The structural-fidelity check no longer rejects correct Romanian.** It counted the English
words "given", "when" and "then" wherever they appeared, so a faithful rendering of "When no
requirement scores above the floor…" looked like a dropped identifier. A Gherkin keyword is an
identifier where it opens an *indented* line — the shape of a step inside a Cases block. Measured
over this corpus: all 3091 real step keywords are indented and inside the acceptance block, all 7
line-opening prose occurrences are flush left and outside it, no exception either way, plus 79
mid-sentence occurrences. The narrower rule took the corpus's rejection count from 19 to 0.

**`findings` no longer reports the tool's own authoring hint** (`REQ-FINDINGS-853` CASE-4).
`draft` scaffolds a prose capability with the source file's headings listed under "authoring hint,
not the contract" — inside `## Verify intent`, as bullets, so every heading was collected as an
open question: a 21-draft repository reported 103 findings, 82 of them the hint. The scaffold now
writes that list into `## Context`, and a new `_verify_bullets` cut keeps files drafted before the
fix honest. All seven verify-intent readers go through it, so the viewer, the CLI and the gate
summary cannot report different counts.

Corpus: 221 requirements (9 SYS, 65 ARCH, 147 REQ), 2 deprecated.

## plugin `v3.5.0` — superseded, never released

**The map viewer is redesigned, and a `[[ID]]` cross-reference is now navigation** (`ARCH-VIEWER-007`, new child `REQ-VIEWER-944`). Engine untouched — `MAP_ENGINE_VERSION` stays `2026-09-04.5`; the change ships as a rebuilt `_map_viewer.html`.

- **One paper surface, one accent.** The slab-serif display face and the four-brand palette (indigo + amber + magenta + coral) are gone. What is left reads like a printed manual: warm paper for the chrome, a lighter page for the document sheet, warm near-black ink — and in dark mode the same book at night, a browned ground under off-white ink rather than neutral greys. One deep ink-blue accent. Saturated colour now means something: requirement status, coverage and severity, nothing else. Token *names* are unchanged, so every `var(--...)` reference still resolves.
- **No webfont.** Type is the platform UI stack (SF Pro / Segoe UI Variable) with a mono for ids. The Google Fonts `@import` is gone — the self-contained `_map.html` is opened by double-click from `file://`, where that request silently fell back mid-paint.
- **The document reads as a document.** ALL-CAPS tracked eyebrows are sentence-case headings, the intent quote is the lead paragraph, clauses wrap at 72ch, and the raw YAML frontmatter block is one quiet metadata line.
- **`[[REQ-CHECK-828]]` is a link.** A cross-reference in requirement prose renders as the bare id and opens that requirement (click or keyboard) when the map holds it; a dangling one is struck through rather than hidden. Escaping still runs first — the XSS regression checks are unchanged and a fourth case set now covers the transform.
- **Bugs fixed.** The spec header printed `owner: Alex` on every requirement in every repo — a field the engine has never exported. Problems' empty state read "Nothing here — no all signals open."; it now states what is true. Findings' legend named `## WHAT — Verify intent`, a section renamed in v3.2.0. A collapsed parent said "1 clauses". The search results stayed open over the document after blur (Escape clears them). The nav error badge was white-on-red at ~2.8:1 in dark. `Spec`'s rail drew an empty "CORE · bus" heading. The map legend's bus swatch had lost its colour.
- **The registry tally is now the filter it describes** (`REQ-VIEWER-945`). Clicking `draft` in the rail scopes the outline to drafts and opens it; `orphan` scopes to the gate's own error condition (enforced, no `implements:` member), which is a computed state rather than a status. The applied scope is drawn as an active chip you can clear, and it is part of the first render, not applied by an effect afterwards.
- **`findings` no longer reports the tool's own authoring hint** (`REQ-FINDINGS-853` CASE-4, `MAP_ENGINE_VERSION` `2026-09-04.6`). `draft` scaffolds a prose capability with the source file's headings listed under "authoring hint, not the contract" — inside `## Verify intent`, as bullets, so every heading was collected as an open question: a 21-draft repository reported 103 findings, 82 of them the hint. The scaffold now writes that list into `## Context`, and the new `_verify_bullets` cut keeps files drafted before the fix honest. All seven verify-intent readers go through it, so the viewer, the CLI and the gate summary cannot report different counts.
- **A findings row is readable again.** `.finding-row` carries no severity cell, and under `.prob-row`'s `76px 1fr auto` template its whole body landed in the 76px column, one word per line. Both selectors are a single class and `.prob-row` is declared later, so it won; the override is now `.prob-row.finding-row`.
- Quality floor: visible `:focus-visible` rings, `prefers-reduced-motion` honoured, thin scrollbars, and the narrow layout keeps the problem rows readable. Corpus: 210 requirements.

## plugin `v3.4.0` — 2026-09-04

**New command `design`: an advisory review of the repo's code, in any program-logic language, against the four OOP pillars and a set of house standards** (`ARCH-DESIGN-061`, satisfies `SYS-READ-103`). Python is read through `ast`; JS/TS, C/C++, Java, C#, Go, Rust, Kotlin, Swift, Scala, Dart and PHP through brace-matching heuristics over the source with comments and strings masked out, feeding the same shape checks. It names shapes worth a look — module state written from functions, long parameter lists and data clumps (encapsulation); long or deeply nested functions and prefix families of top-level functions (abstraction); unrelated classes sharing method names or byte-identical method bodies (inheritance); `isinstance` chains and equality switches on one value (polymorphism). A fifth block, standards, reports per file: over `DESIGN_FILE_MAX_LINES` (500), lines wider than `DESIGN_LINE_MAX` (100), public definitions without a docstring, more than `DESIGN_FILE_MAX_FUNCS` (30) top-level definitions — one finding per file per rule. Grouped by block with one advice sentence each, `--json` for tools, exit 0 always, never a gate rule. Every threshold (`DESIGN_*`) is a `CONFIG_KEYS` entry. The same analysis folds into a **design score** — the percentage of non-test Python files with no candidate — that rides in `_map.json` as `design`, in `_map.md`'s header and in `health` (`design_score`), absent when a repo has no Python. Run on this repo it reports the engine's own long functions honestly — the list is advice, not a defect count. `MAP_ENGINE_VERSION` `2026-09-04.5`.

## plugin `v3.3.0` — 2026-09-04

**The gate is a rule registry, the engine has a config file, and one walk serves every scan** ([ADR-0026](docs/adr/0026-gate-rule-registry-and-config-file.md)). `cmd_check` was four hundred lines of inline checks; every other command re-derived the same facts its own way, which is how `gate`, `health`, `next` and `confirm` came to disagree twice before (ADR-0015, v3.1.0).

- **`GATE_RULES`** (`ARCH-RULES-059`): each check is a function registered with `@gate_rule("RMnnn", severity, strict=...)`, run over one `GateContext`. Every printed line now carries its code — `WARN  RM018 ARCH-X: DRIFT — ...` — the message text is unchanged, `gate --json` gains a `findings` list of `{rule, severity, rid, msg}` records, and a requirement can write `gate_exempt: [RM013]` to switch one rule off for itself, the way `lint_exempt:` works. `health`'s link-sync count reads RM001/RM006 from the registry. Codes are permanent: a retired rule's number is never reused.
- **`Requirement` and `Finding`** are dict subclasses (`r["meta"]` keeps working) carrying the derived facts every rule used to recompute (`status`, `level`, `impl_exempt`, `exempt_from(code)`) — the encapsulation half of the OOP request; no class hierarchy, the engine is a pipeline.
- **`requirements/_config.json`** (`ARCH-CONFIG-060`): overrides the constants named in `CONFIG_KEYS` (`LINT_AC_MAX`, `SIMILAR_THRESHOLD`, `ORPHAN_CODE_MIN_LOC`, `LINT_FANOUT_BANDS`, ...) and `extra_code_exts`; read fail-open, an unknown or mistyped key is reported on stderr and skipped.
- **One walk, cached.** `scan_all` is the only scanner and `--cache` now caches all three extractions (members, `verifies:` coverage, test levels); `scan_members` is a view of it. Measured before: `gate --cache` took 1.9 s against 1.5 s without, because the cached members walk was followed by two uncached coverage walks.
- **`_is_source_repo`**: the viewer-fixture rule (RM017) runs only inside this repository; a consumer whose parent directory happened to hold an `app/src/lib/data.js` used to get a false warning.
- **Verified bugs fixed.** `dupes | head` on Windows exited 120 with an "Exception ignored" line after the v2.9 fix — `_pipe_closed` now ends with `os._exit(0)`. `_map.md`'s Req→Code block passed 83,000 characters on the 197-requirement corpus (GitHub renders 50,000) — it draws the system/architecture tiers only. `next`'s header said `11 draft(s)` above a `Drafts to review (572)` bucket — it says `unreviewed` (draft + baseline) and its category count includes the advisory buckets. The untagged bucket no longer lists decision records, issue/PR templates, `SECURITY.md` or dependabot config. `dupes` skips parent-child pairs (a child restates its parent by construction) and honours `--top N`. `lint` names the module file a block lives in instead of `requirements/<id>.md`.
- Corpus: 202 requirements (9 SYS, 64 ARCH, 129 REQ). `MAP_ENGINE_VERSION` `2026-09-03.20`.

## plugin `v3.2.0` — 2026-09-03

**The corpus is folded from 644 to 197 requirements on three levels, in a lean form** ([ADR-0025](docs/adr/0025-three-levels-restored-corpus-folded-to-two-hundred.md), superseding ADR-0024). The 573 one-sentence atomic leaves of the morning's decomposition were regrouped, one code-level requirement per behaviour group of the parent's Description: 9 `SYS-*` needs (`level: system`), 62 `ARCH-*` capabilities (`level: architecture` again), 126 `REQ-*` behaviour groups (`level: code`, 3-7 labelled cases each). Every requirement is `confirmed` with an `implements:` member; 844 members, 0 gate errors.

- An `ARCH-*` Description is now its intent quote plus one obligation sentence per child ending in `[[REQ-…]]`; the detail lives only in the child. The parent's own `## Cases` are unchanged, so every existing `# verifies: ARCH-…#CASE-N` tag still resolves.
- The lean form: frontmatter without comments or empty keys, `## Description` + `## Cases` + optional `## Context`; no `## Verify intent`, `## Links` or `## Members in code (auto)` on a confirmed requirement. `reqmap new`'s scaffold and `lint --decompose`'s scaffold drop the two auto sections nothing ever filled; the audience rule in `SKILL.md` and the scaffold is now "a developer new to the project", not "a first-year student".
- `gate`'s legacy-schema warning keys on the old `## Input`/`## Output` triad only. It used to fire on any sectioned requirement without a `## Verify intent` section, which would have named every requirement in a lean corpus in one warning.
- `LINT_FANOUT_BANDS["system"]` returns to `(None, 10)` (the test is `test_system_ceiling_is_ten` again); `architecture` stays `(None, 30)`.
- Per-case coverage is now real: 624 `# verifies:` tags in `test_reqmap.py` alone, placed by reading each test; 132 cases across 76 requirements have no test yet and the gate names them, one aggregated warning per requirement. `ARCH-VLEVEL-037` warns that it is verified at `@unit` but not `@integration` — the first consequence of the level rungs applying to a populated `architecture` level.
- The viewer's baked demo fixture (`app/src/lib/data.js`) carries the 13 lifted parents' new contracts.
- `MAP_ENGINE_VERSION` `2026-09-03.18`.

## plugin `v3.1.1` — 2026-09-03

**The `architecture` level is promoted into `system`** ([ADR-0024](docs/adr/0024-architecture-level-promoted-into-system.md), superseding [ADR-0023](docs/adr/0023-fan-out-per-level-ceilings-no-floor.md)'s `system` ceiling). A review rejected an earlier, literal 2-level proposal that froze the `system` tier at 9 requirements: flattening 573 `level: code` requirements onto 9 parents averages ~64 children each (one node hits 107), 2–3.5x over any proposed ceiling. The revised design that survived promotes the 62 `level: architecture` requirements into `level: system` instead of deleting them — the middle rung's grouping is unchanged, only its label moves, so no `satisfies:` edge is repointed and no confirmed contract's fan-out changes.

- `fan-out`'s `system` ceiling moves from 10 to 50 (`LINT_FANOUT_BANDS` in `plugin/scripts/reqmap.py`); the `architecture` ceiling (30) is unchanged for a consumer repo that still uses a real 3-tier split.
- This corpus now has 71 `level: system` requirements (9 original `layer: need` stakeholder requirements, fan-out 5–10, plus the 62 promoted `layer: bus`/`feature` requirements, fan-out up to 32), 0 at `level: architecture`, 573 at `level: code`. `level: system` now spans two populations distinguished by `layer:`, not `level:` — see CLAUDE.md's "Ids carry their level" section.
- **`ARCH-FANOUT-052`'s own Contract stated the old ceiling relationship as a binding clause** ("a `system` parent's ceiling is ten … lower than an architecture requirement's"), and a coupled test (`test_system_ceiling_is_lower_than_architecture`) asserted it. Both are corrected to the new ceiling; the test is renamed `test_system_ceiling_is_fifty`. Caught by a Consilium Dialectic deliberation before any file changed, not discovered by a broken CI run.
- `_mermaid_hierarchy`'s diagram label logic decided "show this node's `<N> code` fan-out annotation" by testing `level: architecture` literally — after the promotion every drawn node reads `level: system`, so the 62 promoted nodes would have silently lost their annotation. It now keys on "has counted code-level children" instead, which produces identical output on a corpus that still uses a real 3-tier split and correct output on this one. New test: `test_a_promoted_system_node_still_shows_its_code_count`.
- `VALID_LEVEL` and `LINT_FANOUT_BANDS["architecture"]` are unchanged — `architecture` stays a valid, generic level for any repo (including this one, later) that wants a real 3-tier split; this corpus having zero members there today is a fact of its current shape, not something the engine forgot how to support.

## plugin `v3.1.0` — 2026-09-03

**`next` and `lint` could report a different set of oversize requirements for the same corpus, and `lint --decompose` only ever acted on `statement-size`.** `next`'s Granularity bucket iterated every status with no `lint_exempt` check and its own hardcoded 5-AC threshold; `lint`'s `ac-count-high` check used `LINT_AC_MAX` (7), scoped to non-draft statuses, and honored `lint_exempt: [ac-count-high]`. Two commands, two answers to the same question.

**Corrections from a branch review** (two rounds, review of 2026-09-03). The review found no defect in the engineering — gate 0 errors, `lint --strict` 0 errors, `map --check` fresh, suite green — and four defects in the *record*, three of them in text this release would have shipped as normative:

- **`health`'s reviewed-only denominator counted the wrong population.** `reviewed_total` was `total - drafts`, but `healthy`'s first axis is `status == confirmed`, so a `baseline`/`in-progress`/`implemented`/`deprecated` requirement entered the denominator and could never enter the numerator — it depressed the score with nothing rotting, and a `deprecated` requirement capped it permanently. The denominator is now `confirmed`. Invisible in this repo (all 72 non-drafts are `confirmed`), so `ARCH-REVIEWEDSCORE-109` gains CASE-5 and a test covering all four statuses.
- **A withdrawn measurement is out of a binding contract.** `ARCH-FANOUT-052`'s Description carried "a blind review of all nine findings the old floor produced confirmed none of them as real" — an unfalsifiable historical assertion inside a hash-locked normative span. The number does not reproduce (the floor produced 4, then 6, then 7; nine was a floor-plus-ceiling total) and the one flag it called plausibly real, `ARCH-CHECK-006`, is a *ceiling* finding. The clause now states the behaviour only; the history moved to ADR-0023, and the claim is retracted in ADR-0022 and here.
- **Two leaves contradicted their parent.** `REQ-FANOUT-391` and `-392` still asserted the floor this release removed — one required a 4-child parent to be flagged — so a reader implementing from the leaves would have built a floor the parent forbids. Both restated against the shipped behaviour, and `REQ-FANOUT-393` is restored to cover the still-binding warn-only clause it was deleted from under.
- **Four published figures corrected**: `six of 70 non-draft` → 72 (ADR-0022 said 72 correctly two paragraphs earlier); `551 leaves with an observable` → 546 of 570 at `b0ce92b`; `every one of the 575 leaves is a draft` → 574, since `REQ-PROMOTE-567` was confirmed five commits before that sentence was written; the health snapshots now name the commit they were measured at. `CLAUDE.md` no longer documents Granularity at the removed 5-criterion threshold.

- **New [ADR-0023](docs/adr/0023-fan-out-per-level-ceilings-no-floor.md)**, superseding ADR-0019's fan-out band Decision and its "those 7 are real" Consequence — the reversal previously lived only in a code comment. It also disposes explicitly of the two conditions run `2026-09-02_201621` left open, and notes that ADR-0019's Evidence glob matches no file.
- **New shared `_oversize(rid, r)` predicate**, beside `_impl_exempt` (the `ARCH-TRACE-020` precedent this mirrors): fires on `_count_ac(body) > LINT_AC_MAX`, scoped to `LINT_STATUSES` (drafts excluded — they are TODO stubs, not yet-scoped contracts), honoring `lint_exempt: [ac-count-high]` via the same `_as_list` handling `lint_requirement` already used. Both `cmd_next`'s Granularity bucket and `lint_requirement`'s `ac-count-high` check now call it — the two commands cannot disagree any more. `AC_SPLIT_THRESHOLD` (5) is gone; `LINT_AC_MAX` (7, unchanged) is the one number. No consumer's `lint --strict` gate moves, on purpose — the threshold consumers are already gated on never changed.
- **`lint --decompose` still covers `statement-size` only.** An `ac-count-high` triage-stub path was written for this release and removed before it shipped: `_oversize` fires on 0 of this corpus's 72 lintable requirements (all six over `LINT_AC_MAX` carry `lint_exempt: [ac-count-high]`), so the path reached nobody, and ADR-0022 — adopted in the same release — forbids shipping on a signal with no published fire rate and no human-confirmation sample. `ac-count-high`'s post-exempt rate is 0.0%, which is the profile ADR-0022 used to *reject* its sibling proposal. A test asserts `_decompose_ac_count_high` and `AC_COUNT_TRIAGE_TEMPLATE` do not come back.
- **`ARCH-DECOMPOSE-050` and `ARCH-NEXT-013` narrowed to match reality.** `ARCH-DECOMPOSE-050` now states the measured reachability: `statement-size` has never fired in this corpus (`LINT_STATEMENT_WORDS` 150 vs. a 61-word longest clause), and `ac-count-high` is reachable in principle but 0.0% post-exempt today (6 of the 72 non-draft requirements exceed `LINT_AC_MAX`, all 6 deliberately exempt). `ARCH-NEXT-013` gained the Granularity/Redundancy buckets its own contract had omitted since `ADR-0020` shipped them.
- **Expected, not a bug: Granularity goes from 38 items to 0 in this corpus.** All 6 over-threshold requirements are exempt, and the 32 requirements in the old 5–7-AC band no longer qualify under the unified threshold.
- Five new tests, plus three pre-existing threshold-coupled `next` tests (`test_next_granularity_counts_labeled_acs`, `test_granularity_at_threshold_warns`, `test_granularity_truncates_to_top_n`) updated for the new boundary. The baked `app/src/lib/data.js` viewer fixture re-synced for `ARCH-NEXT-013`'s new clauses.
**`health`'s score could not tell "not reviewed yet" from "rotting".** The first axis of green is status `confirmed`, so a `draft` can never be green, and `total` counts every requirement — each draft therefore caps the headline score by construction. A repo that runs `init` over legacy code reads near-zero health forever while nothing in it is actually decaying. This repo read `10/100` at `1eea8f1` while all 71 of its confirmed requirements were green on every axis.

- **New reviewed-only score**, additive: the percentage of green requirements among those whose status is not `draft`. `health` prints it as a `reviewed only:` line and `--json` gains `reviewed_score` + `reviewed_total`. This repo read `10/100` overall and `100/100` across the 71 confirmed at `1eea8f1`; the corpus only grows, so run `health` for today's figure.
- **`score` itself is unchanged**, deliberately: `ARCH-HEALTH-017` CASE-2 binds an all-draft corpus to zero, and every consumer badge already reads that key. Redefining the denominator would have moved every badge silently.
- **Absent, not zero**, following the `untagged` precedent (`ARCH-COVERAGE-029`): the key is omitted when nothing has been reviewed (zero of zero is not zero per cent) *and* when there are no drafts (it would restate `score` under a second name). An existing `--json` consumer's schema is unchanged.
- `ARCH-HEALTH-017` gained CASE-8 and CASE-9; four new tests.
- **Grow-only asymmetry recorded as [ADR-0021](docs/adr/0021-corpus-grows-only-by-design.md).** Five paths create a requirement file; none removes one. The single `os.remove` lives in `_wipe` (`init --wipe`), which resets to zero rather than pruning. The decision is to keep that asymmetry — growth writes a reversible draft, shrink deletes a file and rewrites `satisfies:`/`depends_on:` edges across a possible drift boundary — pinned by a `NoShrinkVerb` test that fails when a second delete path appears. The record also corrects two figures the deliberation got wrong: dropping the `ac-count-low` atomic exemption fires on 14/70 lintable (20.0%), not 621/691 (90%), because `lint` never examines drafts; and the 621 detailed-design leaves do *not* cost nothing — they are why the headline score reads 10.
- **`intent` no longer duplicates the Contract.** In the atomic form the `>` quote IS the single obligation, so `_build_map_data` emitted it as both `intent` and `contract` and every surface printed one sentence twice — the viewer drew a `Why — Intent` blockquote directly above an identical `Description` bullet, and `show` printed the line under the title and again under `Contract:`. Measured: **588 of 646 nodes, 91% of the corpus**. New shared `_distinct_intent` returns `""` when the quote and the joined Contract are the same text (whitespace-normalised), read by both `_build_map_data` and `cmd_show`; the viewer now omits the block rather than drawing an empty one. Sectioned requirements, whose quote is real rationale, are untouched — 58 keep theirs. `ARCH-MAP-007` gained CASE-4 and CASE-5.
- **Authoring rule: split by failure mode, never by sentence.** `SKILL.md` and `SKILL.universal.md` now state that a clause earns its own requirement only when it names a behavior that can fail on its own, and name the three shapes that never do — an element of an enumeration ("a Rust `#[test]` counts" is one arm of *the engine recognises a test function*), an attribute of a behavior ("warn-only and never changes the exit code"), and a rationale that restates a sibling's obligation. The test is mechanical: try to write the `Then`; if the observable only repeats the clause, the clause is not a capability.
- **[ADR-0022](docs/adr/0022-no-minimum-requirement-size-check.md) — no minimum-size lint check, and a standing launch discipline for every future one.** A review (2 rounds, three reversals to a blocking position on the evidence) rejected a word-count floor: measured over the 72 requirements `lint` actually visits, it fires on **1 — 1.4% — identically at N = 8, 10, 12, 15 and 20**, below ADR-0016's floor at every threshold, and its single flag is a correct 8-word contract (day-one precision 0/1). "Contract" also has two live senses on the atomic form — 140 findings under one reading, **zero** under the one `binding_hash` uses. The standing rule adopted instead: **no lint check ships without publishing both a fire rate and a human-confirmation sample of its own findings.** Verified across the whole lint surface — every check carrying an exemption launched without a sample (`ac-count-high` 6, `file-spread` 4, `over-scoped` 1, `ac-count-low` 1); `fan-out`, the one that published both halves, carries none.
- **`fan-out` gets per-level ceilings and loses its floor.** One band for the whole hierarchy was wrong in both directions: an `architecture` requirement groups detailed design, where a dozen children is ordinary, while a `system` need groups architecture, where ten is already a lot. Ceilings are now **30** for `architecture` and **10** for `system`; a parent declaring no `level:` keeps the old uniform 5–20 band, so a repo that never adopts the level axis sees exactly what it saw before (ADR-0019's doubly-opt-in rule). The **floor is dropped, not retuned** — measured at `b0ce92b` the old uniform band produced **10** findings, **7** of them below the floor, and several of those had appeared *because* commits `e254a34` and `72213fc` correctly folded away leaves that should not have existed. A check that gets louder as the corpus gets better is measuring the wrong thing; the distribution (3:1, 4:6, 5:5, 6:8, 7:5, 8:9) has no natural floor to find, while the ceiling has a real break at 19 → 22 → 23 → 32. Findings go **10 → 1**, the survivor being `ARCH-CHECK-006` at 32. ADR-0019 pre-committed this response: "the band is wrong for this shape of corpus and should be widened or dropped — not lived with." Recorded as **ADR-0023**, which supersedes ADR-0019's fan-out band and withdraws its claim that the band's seven findings were confirmed real.
- **[ADR-0022](docs/adr/0022-no-minimum-requirement-size-check.md) gains the procedure for discharging its own confirmation half**, applied for the first time on the change above: an independent reviewer decides (AI is allowed — independence and executed evidence are what mattered, not species), every verdict cites executed output, "false positive" is a costless answer, a person ratifies the batch, and the refusal rate is recorded so a rubber stamp is detectable. The reviewer's most useful output was two corrections to the proposal — a comment carrying a false measurement, and an unreachable floor — both fixed before shipping.
- **Two new atomic-form checks close a blind spot every existing signal shared: `_count_ac` counts the one `Scenario` regardless of how many facts an atomic story's `>` quote bundles into it, and `ac-count-low` explicitly exempts the atomic form, so a story listing 3 facts with a Scenario proving 1 passed every check that existed before this — the same shape as `REQ-FANOUT-391`/`-392` (a leaf asserting behaviour its parent forbade, unnoticed). `atomic-bullet-then-mismatch` warns when a story's `- ` bullet count does not equal its Scenario's `Then`-line count; `atomic-story-overlong` warns past `LINT_ATOMIC_STORY_BULLETS_MAX` (3) bullets — a story may enumerate up to 3 facts, not just 1. Both are `warn`, promoted to error under `--strict` via `STRICT_PROMOTE`, the same mechanism `ac-count-high`/`over-scoped` already use — not unconditional error, since `missing-section` is the only unconditional-error check across all 17 severity assignments in `lint_requirement` and every other structural/count check in the file, including these two's closest relatives, is `warn`-based.** Fires on **0** of the corpus's atomic-form requirements today — no existing story lists more than one fact — so [ADR-0022](docs/adr/0022-no-minimum-requirement-size-check.md)'s launch discipline is satisfied only on the fire-rate half; there is no live finding to sample against. Recorded as an explicit exception, not a silent one: the check is deterministic and structural (a bullet count either equals the `Then` count or it does not), the same class as `missing-section` rather than a heuristic threshold like the rejected minimum-size proposal, and it ships `warn`-first so a plain `lint` run stays exactly as quiet as before. `ARCH-LINTCHECKS-025` gains a new "Atomic-form parity checks" bullet group, CASE-11/CASE-12, and two new leaf `REQ-LINTCHECKS-476`/`-477`.
- `MAP_ENGINE_VERSION` → `2026-09-03.15`. 733 tests.

## plugin `v3.0.1` — 2026-09-03

**The architecture poster describes the `v3.0.0` corpus again.** `docs/full_architecture.html` still said "36 specs", `check@v1`, a `layer:` enum without `aggregate`, `satisfies: [ NEED-... ]` and `WHY / WHAT / WHERE / HOW`. Every one of those changed in a requirement the poster was not tagged with, so the deterministic drift check stayed silent and only the advisory doc-sync pass caught them. Regenerated from the maintained `make_full_architecture.py`; its `generated-from:` lineage now also names `ARCH-DESCRIPTION-057`, `ARCH-LEVEL-051` and `ARCH-TRACE-020`, so the next rename of a section, level or layer flags the poster without anyone reading it. Engine unchanged.

## plugin `v3.0.0` — 2026-09-03

**How a requirement is written changed shape.** Three specification levels, one `## Description` section in place of a `> WHY:` quote plus `## WHAT — Contract`, `## Cases`/`CASE-N` in place of `## HOW — Acceptance`/`AC-N`, many requirements per file, and the first advisory that points at covering the code with *fewer* requirements rather than more.

**Nothing in an existing corpus has to change.** Every old section name and both criterion-label spellings parse unchanged, `level:`/`satisfies:` are optional, and a repo that adopts none of this behaves exactly as it did on `v2.30.0`. The major is about the shape this tool now asks for in new work, not about anything it stopped accepting.

**`check` survives the major it was scheduled to die in.** The deprecated alias for `gate` arrived in `v2.0.0` (2026-06-15) saying "removed in the next major version", in five places. `v3.0.0` is that major and the alias is still here: nothing else in this release breaks a caller, and removing a command consumer hooks may still invoke would have been the only thing that did. All five references now name **`v4.0.0`** instead — "the next major" was a moving target by construction, and a promise that slips once slips silently.

This release folds what was developed as `v2.32.0`–`v2.34.0`; none of those three were tagged. `v2.31.0` was released and keeps its own entry below.

### Covering the code with fewer requirements

**The tool gets an opinion about covering the code with FEWER requirements.** `next` has advised in one direction for a year — *Granularity*, "this requirement does too much". Nothing ever said the opposite.

- **New `Redundancy` bucket in `next`, and a one-line count from `sync`.** Requirements whose `## Description` clauses are identical once case and whitespace are normalised, grouped, with how many could be folded away. Exact match, no threshold — a group is a duplicate by construction, never a judgement call. It reports; it never merges, because which id survives and what the merged contract says are decisions with judgement in them. `ARCH-REDUNDANCY-058`.
- **It fires 6 times on this repo, and those 6 are left standing.** All real. One example, whole: "`show` prints the verification level beside a member whose `tested-by:` tag carries one" — authored in both `ARCH-SHOW-015` and `ARCH-VLEVEL-037`, so decomposition minted `REQ-SHOW-683` and `REQ-VLEVEL-819` for one obligation. Shipping a check and silencing its output in the same commit would make it decorative.
- **It ships below ADR-0016's 5% fire-rate floor on purpose.** 6 groups, 12 requirements, 1.7% of the corpus. [ADR-0020](docs/adr/0020-redundancy-signal-below-the-fire-rate-bar.md) records why rather than quietly widening the check until it cleared a number — which is exactly how [ADR-0012](docs/adr/0012-internal-consistency-lint-rejected.md)'s 78.6% false-positive rate happened. The floor rejects checks that are noisy or dead; this one has zero false positives by construction. **Four other candidate signals were measured and NOT shipped**: identical member sets (0 findings), subset member sets (1), and cosine ≥ 0.50/0.70 — the last two are `dupes`, which already exists and is unchanged.
- **In `sync` and `next`, deliberately not in `gate`.** The pre-commit hook runs `gate` on every commit, and corpus shape is not a commit-time concern. `sync` is the moment the corpus was just rewritten — which is when a new duplicate appears.
- **Draft placeholders are excluded**, or every scaffolded `TODO:` line would match every other and bury the six real findings under hundreds.
- **Bug: `next` told you to open a file that does not exist.** It rebuilt `requirements/<id>.md` from the id, which stopped being true in `v2.32.0` when one file began holding many requirements — `REQ-COVERAGE-327` lives inside `ARCH-COVERAGE-029.md`. All three buckets now name the real path from the requirement record. `ARCH-MODULEFILE-056`.
- **Viewer:** the Spec panel's Description eyebrow no longer claims `normative`. The section holds the intent quote *and* the binding clauses since `v2.33.0`, so the label was true of only part of what sits under it.
- `MAP_ENGINE_VERSION` → `2026-09-03.2`. 683 tests.

### One `## Description` section, and `## Cases`

**`## Description` and `## Cases` replace `WHY` + `## WHAT — Contract` and `## HOW — Acceptance`.** Every old spelling still parses, forever.

- **`## Description` merges the intent quote and the Contract section.** A reader met the same capability twice — once as rationale under a `> WHY:` quote, once as obligation under `## WHAT — Contract (normative)` — beneath two headings that both said WHAT. The quote now opens `## Description` and the binding clauses follow it. `## Verify intent` and `## Notes` simply dropped a `WHAT —` prefix that no longer named a section. `ARCH-DESCRIPTION-057`.
- **The intent quote sits inside the normative section but outside the drift hash.** `binding_hash` now skips `>` lines within a normative span, so improving an explanation never reports DRIFT on a confirmed contract, and `_contract_clauses` never treated a blockquote as a clause, so the linter never sees rationale either. The atomic form draws the same line by keeping `rationale:` in the frontmatter. **No requirement carried a blockquote inside a normative section when this was added, so no existing hash changed** — the loosening is free.
- **`## Cases` and `CASE-N` replace `## HOW — Acceptance (= tests)` and `AC-N`.** A criterion is a test case; the old name described a sign-off step rather than the cases a reader can run. 117 `# verifies:` tags in this repo were re-pointed.
- **Both spellings are honoured, and that is not optional.** `AC-N` is an **identifier a `# verifies: <ID>#AC-N` tag points at**, so dropping it would break every consumer tag already written. `CONTRACT_LABELS`/`ACCEPTANCE_LABELS` are the SSOT (current name first) and `_has_any`/`_from_any` are the only way a call site asks for either section — 34 lookups now route through them, instead of each hard-coding a heading. Most `test_reqmap.py` fixtures are deliberately left in the legacy form: that is the back-compat suite, and rewriting it would have deleted the only coverage of the older shape.
- **The legacy `desc` field no longer swallows the new section.** `_build_map_data` emitted `desc: _section(body, "description")` for the old Input/Description/Output triad; with `## Description` now the contract, it would have re-emitted every clause into a second viewer field. It is gated on the triad actually being present.
- **Two stale things the migration surfaced.** `draft`'s scaffold still told authors to keep sentences "under 25 words" — a limit retired with `long-sentence` in `v2.32.0`, so it taught a rule the linter no longer has; it now names the live per-clause limits (3 sentences, 150 words). And `ARCH-MODULEFILE-056` shipped `confirmed` in `v2.32.0` with no test behind it, caught by this repo's own test-link gate.
- **Viewer:** the Spec and Map panels label the sections `Description` and `Cases` (Romanian `Descriere` / `Cazuri`); Problems' per-criterion fix names `#CASE-N`. Vendored viewer rebuilt; the baked `data.js` fixture re-synced.
- `MAP_ENGINE_VERSION` → `2026-09-03.1`. 675 tests.

### The V-model's left arm

**The V-model's left arm, adopted.** 52 requirement files become 689 requirements on three specification levels, held in 68 files. Every engine change is opt-in: a corpus that sets no `level:` behaves exactly as it did in `v2.31.0`.

- **New `level:` frontmatter — `system` | `architecture` | `code`.** It is a **second axis, orthogonal to `layer:`**, and the two must not be merged: `layer` is graph position (fan-in), `level` is abstraction. Aliasing `architecture` onto `aggregate` would have keyed the change into `IMPL_EXEMPT_LAYERS` and silently exempted all 59 architecture requirements from the confirmed-must-have-code gate. The hierarchy edge is `satisfies:`; `depends_on:` stays composition. `ARCH-LEVEL-051`.
- **New V-model rungs joining the two arms.** `LEVEL_TEST_PAIR` maps each level to the verification depth that closes it — `code`→`@unit`, `architecture`→`@integration`, `system`→`@system` — and the gate warns when a level's `tested-by:` links all sit at the wrong depth. Warn-only and opt-in twice over: it cannot fire until the repo both sets `level:` and annotates a test level. `ARCH-VRUNGS-054`.
- **New `fan-out` lint check, band 5–20.** A level whose `satisfies:` children fall outside the band is reported at *both* edges: too few is not a level, too many is a level that has not been split. Warn-only. It fires 7 times on this corpus and those 7 are left standing — the check is only worth having if its findings are real. `ARCH-FANOUT-052`.
- **New atomic requirement form (`form: atomic`).** A story blockquote plus a `Scenario:` block, with no normative headings at all; 632 of 689 requirements now use it. The engine detects the form **from the body, never from the frontmatter**, because every consumer of `binding_hash` gets a body and not always a meta — and a form it cannot recognise hashes the empty string, which would make every requirement's contract identical. The legacy WHY/WHAT/WHERE/HOW form stays fully valid. `ARCH-ATOMICFORM-053`.
- **One `.md` may now hold many requirements.** A block starts at a `---` line *immediately followed by* `id:`, so a bare `---` horizontal rule starts nothing and a single-block file is returned byte-identical. Each architecture requirement keeps its detailed design in its own document instead of scattering it: 689 requirements in 68 files rather than 689. `confirm` flips the status of the named block alone. Only block 0 may fall back to the filename for its id, or every module would mint a duplicate named after itself. `ARCH-MODULEFILE-056`.
- **`statement-size` raised from 75 to 150 words, and `long-sentence` removed.** The 25-word per-sentence ceiling had shipped with `lint` on 2026-06-07 and reported **0** corpus-wide for its whole life — `_lint_prose` yields physical LINES and these files hard-wrap near 95 columns, so no sentence was ever seen whole. Nothing replaces it: a clause may now run three sentences of fifty words each. What remains is the sentence *count* (`statement-too-long`, 3) and the 150-word *clause* ceiling — both per clause, neither per sentence. This is a deliberate loosening, recorded so it reads as a decision and not an oversight. `ARCH-LINTCHECKS-025`, `ARCH-ATOMICITY-049`.
- **`_map.md` gains a fifth Mermaid diagram: the level hierarchy**, drawn from the `satisfies:` edges (`upstream_edges`, which `_build_json_text` previously computed and discarded). The code level is counted, not drawn — 621 nodes is not a diagram. `ARCH-MAPDIAGRAMS-055`.
- **Viewer redesigned as a module explorer** — a requirements-module tree (`app/src/lib/tree.js`), an `ExplorerView`, and a `FindingsView`, so a corpus with 689 requirements on three levels is navigable rather than a flat list. Vendored viewer rebuilt. `ARCH-VIEWER-007`.
- **Ids now carry their level: `SYS-` (9) → `ARCH-` (59) → `REQ-` (621).** One mechanical prefix swap over 681 ids and 415 code tags, every tail (`STEM-NNN`) kept intact. The prefix is a reading convenience for this corpus — `level:` in the frontmatter is the authority, and a consumer repo may name ids anything. **`docs/adr/**` and `CHANGELOG.md` were deliberately not rewritten**: they record what was true on a date, and an ADR citing `REQ-VLEVEL-037` is a correct statement about 2026-08-17. Match the tail to translate one; CLAUDE.md carries the rule.
- **`ARCH-MODULEFILE-056` shipped `confirmed` with no test behind it** — caught by this repo's own test-link gate, not by review. Six tests added.
- `reqmap.py new`'s scaffold now offers `level:` and `satisfies:` as commented optional fields, so a consumer can discover the levels without reading the source.
- `MAP_ENGINE_VERSION` → `2026-09-03`. 668 tests.

## plugin `v2.31.0` — 2026-09-02

**A word-count heuristic for over-long Contract clauses, plus an opt-in scaffold that splits one out — with the atomicity rule they serve kept explicitly separate from the number that approximates it.**

- **New `statement-size` lint check (warn-only).** A Contract clause over `LINT_STATEMENT_WORDS` (75) words is reported for re-reading. `REQ-ATOMICITY-049` states the normative rule — a clause describes a single independently verifiable obligation — and marks the 75 words an explicit *heuristic*: exceeding it never makes a clause invalid, never changes the exit code, and is never a determination of atomicity, which the engine cannot observe. AC-6 asserts that blindness as behaviour rather than leaving it as prose: a 20-word clause holding two obligations passes the check, and that is the correct result.
- **Measured per clause, not per line.** `_lint_prose` yields physical LINES, and these files are hard-wrapped near 95 columns — the longest line it produces for `REQ-CHECK-006` is 15 words. `long-sentence` (25) and `statement-too-long` (22) therefore report **0** across the corpus, not because the prose is short but because no clause is ever seen whole. New `_contract_clauses` joins continuation lines, treats a nested sub-bullet as its own clause, and skips glossary comments; `_clause_words` counts a backticked span as one token. The two per-line checks are deliberately left unchanged — widening their unit would flip the corpus from 0 warnings to many, on confirmed requirements, which is a separate decision. Pre-ship dry run: **0 of 599 clauses** over 75 words (max 62), so the check ships as a line already held rather than as a defect hunt.
- **New opt-in `lint --decompose`.** Scaffolds one draft requirement per `statement-size` finding, seeded with the clause verbatim and depending on its parent. `REQ-DECOMPOSE-050`. The default `lint` run still writes nothing, for a mechanical reason: `.githooks/pre-commit` runs `gate` -> `lint --strict` -> `map --check`, so a file written during the lint step would fail the `map --check` step of the same hook run, and in CI the checkout is ephemeral. The parent is never modified, so no confirmed contract drifts and deleting the created file undoes the whole operation. Re-running is a no-op, keyed off a `<!-- decomposed-from: <parent>#<n> -->` marker rather than the target filename — the id comes from the next free corpus number, so a second run would otherwise pick a fresh name and create a duplicate.
- `MAP_ENGINE_VERSION` -> `2026-09-02.2`.

## plugin `v2.30.0` — 2026-09-02

**A review on "make requirements simpler, more objective, clearer" split into two decisions — one shipped, one rejected.** Two rounds, review of 2026-09-02.

- **New consolidated `## Context (non-binding)` section**, replacing `## WHAT — Notes & known limitations`, `## Example — in practice`, and `## WHERE — Current implementation` as three near-synonymous informative buckets with one, grouped by bold `**Notes**`/`**Example**`/`**Current implementation**` sub-labels (the same clause-group convention the Contract section already uses). `reqmap.py new`'s template scaffolds it for every new requirement. **Purely additive, not a migration**: the review found the originally-reviewed proposal's "no enforcement change" premise false — `_build_map_data` reads the legacy headings by label to populate `_map.json`'s `notes`/`current_impl` fields, so renaming them without a fallback would have silently emptied those fields corpus-wide. The legacy three-heading form stays fully valid forever; new `_context_group` is tried only when the legacy heading is absent, and no existing requirement file (in this repo or any consumer) needs to change. `git diff --stat` on this repo's 51 pre-existing requirement files for this release: zero lines. [ADR-0017](docs/adr/0017-consolidated-context-section.md), `REQ-CONTEXT-048`.
- **Rejected: a Contract-clause-to-Acceptance-criterion traceability marker** (`{#C<n>}` anchors + `covers: C<n>` tags, a new opt-in `uncovered-clause` lint check). This is the third attempt at a mechanism this repo has already rejected twice — [ADR-0012](docs/adr/0012-internal-consistency-lint-rejected.md) (78.6% false-positive rate measured) and [ADR-0016](docs/adr/0016-no-edge-case-marker.md) (decided one day earlier; comparable opt-in in-file markers measured at 2/51 adoption vs. 12/51 for test-file-based `# verifies:` tags) — and the proposed `{#C<n>}` syntax was independently found to leak into `acc`/the viewer, reproducing the `REQ-VIEWER-007` AC-8 regression class already fixed once. [ADR-0018](docs/adr/0018-no-contract-acceptance-traceability-marker-yet.md) records the numeric revisit bar for a future attempt.
- `MAP_ENGINE_VERSION` → `2026-09-02.1`.

## plugin `v2.29.3` — 2026-09-02

**A full-repo code review turned up ten latent bugs and inefficiencies, none yet reported by a consumer.** All ten are fixed here — three correctness bugs in the gate/viewer, two on-disk drift/staleness false positives, two redundant tree walks, and two small maintainability cleanups.

- **`gate`/`sync` exempted `layer: need` from the implements-tag check by hand instead of via the shared `_impl_exempt` predicate**, so a confirmed `layer: aggregate` requirement (exempt everywhere else — `confirm`, `health`, the risk map) still ERRORed on the very next `gate`. All four sites now agree. `REQ-TRACE-020`.
- **`confirm` and `new --from-todo --mark-done` silently converted CRLF requirement/TODO files to LF** on any POSIX host (Linux/macOS/CI): both read with universal-newline translation and wrote back with `os.linesep`, so a one-line frontmatter or checkbox edit turned into a whole-file line-ending diff. Both now read and write with `newline=""`, preserving whatever line ending was already on disk. `REQ-PROMOTE-011`, `REQ-PROMOTE-TODO-001`.
- **The viewer's Problems tab silently dropped every `unverified-intent` signal.** Its local severity map was written against an earlier, since-renamed set of risk signals — it still had a `drift` entry the engine never emits, and was missing `unverified-intent`, a real signal the CLI (`next`, `show`) surfaces. `REQ-VIEWER-007`.
- **The sidebar's orphan count disagreed with the Problems tab** for a `layer: aggregate` requirement: the shared `coverageOf()` helper exempts both `need` and `aggregate`, but the Rail's own inline orphan calculation only excluded `need`. `REQ-VIEWER-007`.
- **A routine `MAP_ENGINE_VERSION` bump could flag a previously-committed site page as stale.** `site`'s STATS region embeds the live engine version, and `map --check`'s freshness diff compared it byte-for-byte with no exclusion — unlike the `repo`/`engine_version` fields already stripped from `_map.md`/`_map.json` for exactly this reason. `map --check` now ignores the STATS region's `engine` cell too. `REQ-SITE-026`.
- **`show <ID>` walked the whole tree twice** — once via `scan_members`, once more via `scan_test_levels` for the same invocation — even though `gate`/`sync` were already consolidated onto one walk (`scan_all`) for this exact cost. `show` now takes the same one-walk path.
- **A full `sync`/`init` run hashed every dedicated member file twice** to compute `_memberlock.json`'s baseline: once inside `member_drift`, once again to save it. `member_drift` now accepts a precomputed hash map so the full-scan case (the common one) pays for the hash pass once. `REQ-MEMBERDRIFT-027`.
- **`AC_VERIFY_RE` hand-wrote the requirement-id grammar** instead of reusing the already-named `_ID_PAT` constant every other tag pattern in the file shares.
- **`MapView`'s `Canvas` and `RoadmapView` each carried their own copy of the same grab-to-pan mouse-handler logic** (drag threshold, document listeners, click-suppression). Extracted to a shared `useDragPan` hook so a future fix to one doesn't silently miss the other. `REQ-VIEWER-007`.
- `MAP_ENGINE_VERSION` → `2026-09-02`; vendored viewer rebuilt.

## plugin `v2.29.2` — 2026-08-31

**A consumer ran two subagents and the gate reported 1,829 members and 43 errors in a repo that has 493 members and none.** Every error came from a worktree copy of their own code.

- **The seeded `.reqmapignore` never excluded agent worktrees.** Claude Code runs an isolated subagent in `.claude/worktrees/<id>/` — a FULL second copy of the repo — and older tooling used `.worktrees/`. Neither was in `_reqmapignore_seed`, so a local scan counted every member a second and third time and read the copies' tags as dangling refs. The errors are invisible to CI, which checks out a clean tree, so the local gate and CI disagree on a repo where nothing is wrong — and the natural reaction is to hunt for the defect in your own code, not in the scanner. This repo's own root `.reqmapignore` had carried `.worktrees/**` by hand since the day it was hit; consumers got nothing. `init` now seeds both globs with the reason, and both `SKILL.md`/`SKILL.universal.md` document them beside the `scripts/reqmap.py` line. `REQ-INIT-012` +AC-7.
- **Every acceptance criterion had collapsed into one run-on line.** The viewer renders the authored Given/When/Then block (`accept`) as a monospace block, one line per line — but `adaptNode` only set it when the folded `acc` list was EMPTY. That was true for every requirement until `v2.29.0` taught the engine to parse the block form, and false for every one after: 51 of 51 nodes here, and the reader now got `AC-1 — Given a repo… When init runs Then it creates…` on a single line, in the Spec view and the map's detail panel. A fix that gave a downstream consumer its criteria back took them away in the same release. `accept` is now preferred whenever it exists; `acc` stays what it was built for — search and counting. `REQ-VIEWER-007` +AC-8, asserted in the SSR smoke; vendored viewer rebuilt.
- **`translate` could rename a criterion and still cache the result.** The structural-fidelity gate compared backticks, numbers and markdown markers — all blind to the two things that are identifiers rather than prose: `AC-1` → `CA-1` keeps the same digit and is neither heading nor bullet, and `Given` → `Dat fiind` touches nothing at all. But `AC-N` is what a test points at (`# verifies: <ID>#AC-N`), and a reader shown "Dat fiind" cannot match the criterion back to the .md file of record — the same argument that already keeps `confirmed` and `draft` untranslated. Both are now part of the signature, and the prompt says so, so a model that translates them is answering a question nobody asked. Deleting a criterion was already caught. `REQ-TRANSLATE-044` +AC-9, and its other eight criteria picked up the `verifies:` tags they had earned.
- `MAP_ENGINE_VERSION` → `2026-08-31.2`.
## plugin `v2.29.1` — 2026-08-31

**A consumer's System Map drew its edges as endless horizontal lines. The cause was a dependency cycle meeting a ranking loop that cannot converge on one.**

- **`depends_on` cycles were invisible.** The gate checked that every `depends_on` target exists and never that the graph is acyclic, so three cycles sat in a 59-requirement corpus (`ACCESSLOG-077 -> CI-UPLOAD-037 -> EMPLOYEES-036 -> TENANT-034 -> ACCESSLOG-077`, and two around `SIGN-APPLY-049`) with nothing reporting them. New `_dependency_cycles` walks the registry in sorted order and the gate names each distinct cycle. **WARN, not ERROR, deliberately**: a dangling `depends_on` is a typo with one fix, a cycle is a modelling call across several requirements, and promoting it would fail a build that was green yesterday with none of the consumer's own lines changed (ADR-0002). It stays a warning under `--strict` too. `REQ-CHECK-006` +AC-14.
- **The viewer's layout could not survive one.** `rankNodes` ranks by longest path through repeated relaxation, which never converges on a cycle: every pass adds one to every node around it, so the loop ran its full budget and returned **maxRank 236 for 59 nodes** — a DAG of 59 cannot exceed 58. That is a **71,362px-wide canvas** with ~230 empty columns, and `buildEdgePath` dutifully stepped each edge through every one of them. Cycle-closing edges (found by an iterative DFS) are now excluded from the ranking and still drawn. Same corpus: **maxRank 236 → 12, width 71,362px → 4,412px**. An acyclic registry is unaffected by construction — no back edges, nothing removed. `REQ-VIEWER-007` +AC-7, asserted in the SSR smoke.
- `MAP_ENGINE_VERSION` → `2026-08-31.1`; vendored viewer rebuilt.

## plugin `v2.29.0` — 2026-08-31

**Ten findings from a consumer session on a 55-requirement corpus, fixed.** The report is one repo's real use of `v2.28.1` (`Management_Dashboard`, ~390 members); every item below was reproduced against this repo's own corpus or its code before being changed.

- **The emitted `acc` list was empty for every requirement written the way the tool prescribes.** `_bullets` collects only `- ` lines; the template's Acceptance section is labelled Gherkin blocks (`AC-1` + indented Given/When/Then). Reproduced here: `acc: []` on **50 of 50** nodes, with the text sitting unread in `accept`. New `_acc_blocks` is now the single parser of that section — `_acc_items` (map emission), `_labeled_acs`, `_automatable_acs` and `_count_ac` all read it, so a criterion cannot be counted by one and missed by another. `REQ-MAP-007`, `REQ-ACVERIFY-019`.
- **The viewer displayed a coverage fraction nobody computed.** `covered`/`clauses`/`gap` were never emitted by the engine, so the viewer fell back to `clauses` = number of CONTRACT lines and `covered` = all-or-nothing: a requirement with three tests named after its criteria read **"untested — 0 / 8 clauses covered"**, and its owner opened an investigation. The engine now emits those three fields from the per-criterion coverage the gate already computes — and only for a requirement that has adopted `# verifies:` tagging. Absent means *not measured*, and the viewer renders the badge with no fraction. `REQ-ACVERIFY-019` +AC-6.
- **The viewer showed fabricated `created` / `updated` dates**, derived from the LENGTH OF THE ID (`2026-${id.length%5+1}-…`) and printed beside the `git log --diff-filter=A` command that would have produced them — two requirements with 16-character ids showed the same date. Removed outright rather than faked more convincingly. A real git date in a *committed* map would be self-invalidating: the commit that regenerates the map is not yet in the history the date is read from.
- **`status: draft` masked test coverage in the viewer.** The draft check preceded the `tested-by` check, so a draft with twenty tests read "untested". All 55 requirements in the consumer corpus were draft; after promoting 54, `health` went **0 → 96** without a single test being written. Review state and test coverage are two axes; the status pill already shows the first.
- **A `layer: need` was labelled "test-exempt — skipped by the gate"** though it has no `test_exempt` and may have real tests. Three exemption reasons (deprecated, `test_exempt:`, covered-by-edge) now render as three labels.
- **New `layer: aggregate`** for a requirement whose implementation IS its dependencies' — the MVP-acceptance shape: 0 fan-in, 12 fan-out, no code of its own, and no way to model it. `layer: bus` was wrong by the tool's own definition (bus = high fan-in), `need` points the wrong way, and `test_exempt` silences the wrong signal. Covered downward by `depends_on`, as a need is covered upward by `satisfies:`. Rejected the cheap version — "any requirement with dependencies and no code is covered" — because an inference disarms the gate's most valuable error for a population nobody enumerated. [ADR-0015](docs/adr/0015-aggregate-layer-instead-of-implicit-dependency-coverage.md), `REQ-TRACE-020` +AC-5.
- **`confirm` refused a `layer: need`** that the gate, `health` and the risk map all exempt. This repo's own `NEED-SSOT-001` is `confirmed` only because the file was hand-edited around the command. All four sites now read one predicate, `_impl_exempt`. `REQ-PROMOTE-011` +AC-5/AC-6.
- **Four real bash suites warned forever**: `_test_link_problem` knew Python, JS, Go and Rust, and no shell idiom. A `test_x()` function, a `function test_x`, a bats `@test`, and the `*.test.sh` naming convention now count. The check also runs at **every status** rather than only `confirmed` — a `tested-by` pointing at a React component instead of its spec is wrong the day it is written, and hiding it until promotion audits the corpus exactly when it is largest. Warn-only below `confirmed`, so a draft-heavy `--strict` CI cannot start failing. `REQ-TESTLINK-018` +AC-6/AC-7.
- **The per-AC warning ignored `<!-- verifiable by: … -->`** and warned about criteria a machine can never verify (13 `inspection` + 1 `manual` in that corpus). It also **punished partial adoption**: one tag turned on a warning for every remaining criterion, so 110 correct new tags moved the count only 171 → 98. Now: manual criteria excluded, and one aggregated line per requirement — `4/5 automatable criteria carry a verifies: tag — missing AC-6`. `REQ-ACVERIFY-019` +AC-5.
- **`gate` said nothing about a stale committed map**, so a consumer following the documented "run `gate` before every commit" learned it from a red CI run — twice. `_map_check` is split: `_stale_artifacts` returns the verdict, `map --check` fails on it, and `gate` warns. `REQ-MAP-007`.
- **New `suggest-verifies`**: proposes `# verifies: <id>#AC-N` for tests already NAMED after the criterion they check (110 of 205 untagged criteria were, in that corpus), with the three guards the reporter paid for one wrong link at a time — a shared `tested-by` file needs a distinctive id token in the test's own name; a class name qualifies nothing; a fixture parameter is not a token. Read-only; `--apply` writes the tags. New `REQ-SUGGESTVERIFIES-047`.
- **New `layer-mismatch` lint**: a `layer: bus` nothing depends on, that itself depends on 3+ requirements, is a roof labelled a foundation. Silent on this corpus (max fan-out 3, no bus with zero fan-in); it fires on the 0-in/12-out shape that prompted it. `REQ-LINTCHECKS-025`.
- `MAP_ENGINE_VERSION` → `2026-08-31`; vendored viewer rebuilt.

## plugin `v2.28.1` — 2026-08-27

**`dupes` reported a requirement and its own test suite as probable duplicates.** On a consumer corpus that keeps one requirement per script *and* one per test module (`SCRIPTS-X` / `SCRIPTS-TEST-X`), 9 of 32 flagged pairs were exactly that — scores 0.42–0.60, near the top of the list — and the reviewer learned to scroll past the report. The two share vocabulary by construction, and the corpus already says so: the test requirement's `implements` file is the other's `tested-by` file.

- `cmd_similar` now takes the member map (`dupes` passes it from the scan) and skips a pair linked by `tested-by`, printing `skipped N pair(s) linked by tested-by` instead. Without a member map (library callers, the existing tests) behaviour is unchanged. `REQ-SIMILAR-016` +AC-7; that corpus 32 → 23 pairs, and every pair still involving a test requirement is a genuine cross-link (e.g. two different test suites), not a suite reported against its own subject.
- `MAP_ENGINE_VERSION` → `2026-08-27`.

## plugin `v2.28.0` — 2026-08-25

**The rest of the scan-evidence matrix, run the same day: five foreign repositories, five language families, ten engine fixes.** Run 6 (`v2.27.0`) was one consumer. These are strangers: `madler/zlib` + `curl/curl` (C/C++, 4,449 files), `excalidraw/excalidraw` (TS/React), `docker/awesome-compose` (Dockerfiles, compose YAML, 11 app languages), `gin-gonic/gin` + `encode/httpx` (Go, Python), `danielmiessler/fabric` (396 Markdown prompt files). Each run: inventory → `coverage` → `plan` → `draft` → `gate` → `next`/`health`/`dupes` → a native-comment-style tag probe per language → edge probes. Zero crashes on the protocol itself; zero false-positive tag hits across all seven repos (`TAG_RE`'s boundary guard held); the C/C++ scanner passed 16/16 probes (block comments, `#define` lines, CRLF, Latin-1 bytes). What broke was everything around the scanner.

- **`plan` produced 0 candidates for zlib, none for gin's 99 Go files, none for awesome-compose's 35 Dockerfiles — and said "wrote plan (0 candidates)", exit 0.** Its file filter was a five-extension private list while `draft` used the full scan set, so the documented "run `plan` before `draft`" preview silently omitted most of what `draft` then wrote (excalidraw: 663 planned vs 687 drafted). Every scannable code file is now a candidate; a language without a parser carries empty facts. zlib: 0 → 101 candidates. Candidates also carry `is_test` (a `tests/` segment, `test_*`, `*_test.go`, `*.spec.ts`) — httpx's plan was 37/60 test files with nothing marking them. `REQ-CANDIDATES-009` +AC-7.
- **`plan`'s Python facts stopped at module level**: `httpx/_client.py` showed 3 helpers and hid its 78 public methods. Public methods of top-level classes are now signatures (`def Client.get(url)`).
- **`draft` wrote the identical TODO stub for every code file** while `plan` had already read the file's signatures — the run-2 agent found `vector.ts` with 15 extracted exports and a draft that used none. A code proposal's WHERE section now lists the observed surface (module docstring + up to 12 signatures) as an explicit non-binding hint; the Contract stays a TODO, by contract. `REQ-EXTRACT-008` +AC-6, and its extension list — stale since the scan widened — now says "every scannable code file".
- **`dupes` right after `draft` was noise at scale**: 6,340 "probable duplicate" pairs for fabric's 638 drafts, 2,055 for curl, 1,748 for excalidraw — all template text. Requirements whose Contract bullets are all still `TODO:` are skipped with a count line; nothing authored, nothing to compare. `REQ-SIMILAR-016` +AC-6.
- **`dupes | head` died with `OSError: [Errno 22]` on Windows** (no SIGPIPE). New `REQ-PIPE-046`: the CLI entry (`_run_cli`) turns a closed reader — `BrokenPipeError`, `EPIPE`, `EINVAL` — into a quiet exit 0; every other `OSError` still propagates.
- **`classify_prose` matched `README` case-sensitively**, so fabric's one `readme.md` was auto-drafted while 37 `README.md` siblings were correctly left alone. Case-insensitive now. `REQ-PROSE-024`.
- **A prompt corpus written with `#` for every section got "(no section headings detected)"** on 204 of 255 drafts — the scaffold only read `##`. With no H2 anywhere, later H1s are the sections. `REQ-PROSE-024`.
- **Scan reach**: excalidraw's only stylesheet format (`.scss`, 82 files) and awesome-compose's `.cs`/`.vue`/`.php` apps were invisible to every command. Added `.scss .sass .less .vue .svelte .mjs .cjs .mts .cts .cs .php .rb .kt .kts .swift .scala .ex .exs .dart .toml`; `ORPHAN_CODE_EXTS` grows by the program languages. `CORE-SCAN-002` notes.
- **`v2.27.0`'s unscanned-tag check skipped every dotfile**, so a tagged `.env` stayed silent — the run-3 agent caught it on the check's first outing. Only `.git*` and `.reqmap*` are exempt now. `REQ-UNSCANNEDTAG-045`.
- Recorded, not fixed (design, documented in each run's TODO entry): `TAG_RE` is context-free by design, so a tag inside a YAML string value, a Dockerfile heredoc, or plain prose counts — three probes showed it; `.rst/.txt/.adoc/.ipynb/.mdx` and curl's 2,066 extensionless `tests/data/test###` fixtures stay outside the scan; `gate --cache` is slower than plain `gate` on its cold run (it builds the cache) and faster warm.

## plugin `v2.27.0` — 2026-08-25

**First scan-evidence run on a real consumer (Management_Dashboard: NestJS + Next.js, 288 tracked files — TS/TSX, SQL, shell, Dockerfiles, Caddyfile, Prisma, YAML, JSON, Markdown). Four engine defects, all fixed here; the corpus-side findings went back to the consumer.**

- **Tags in file types the scan never read were silently not members.** `Caddyfile` and `apps/api/prisma/schema.prisma` both carried `implements:` tags; neither type was scanned, so two requirements lost their members with the gate green. Two fixes, one local and one general: `.prisma`, `.graphql`, `.proto`, `Caddyfile`, `Jenkinsfile`, `Procfile`, `Vagrantfile` and any `Dockerfile.<variant>` (`Dockerfile.converter` was the third invisible tag) are now scanned — and new `REQ-UNSCANNEDTAG-045` makes the next case visible: `gate` warns (warn-only, fail-open outside git) when a tracked, non-scannable, non-binary file under 1 MB carries a tag. Dotfiles, `_`-prefixed files, `.reqmapignore` matches and the SSOT dir are skipped (this repo's own `.reqmapignore` quotes an illustration tag in a comment). Consumer members: 282 → 286.
- **62% of the consumer's gate time was `os.path.realpath`**: `_prune_dirs` resolved every directory on the walk to find the SSOT dir — 34,596 calls across three walks for a 216-file scan, driven by a 4,900-folder upload directory. It now resolves only a directory whose *name* matches the SSOT dir's (same exclusion, contract unchanged), and a `.reqmapignore` pattern ending in `/**` or `/*` prunes the walk instead of filtering every file under it (identical results by construction). Gate on the consumer: 11.2 s → 4.1 s; 0.6 s once `apps/api/storage/**` is ignored.
- **`map --check` failed on the consumer for `_map.json` whose only difference was `engine_version`** — nodes, edges and todos identical. Updating the vendored engine alone no longer makes a committed map stale: `engine_version` joins `repo` and `generated:` in the freshness-diff exclusions (`REQ-MAP-007`). The next `sync` still refreshes it.
- **`next` listed `CLAUDE.md` and `TODO.md` as "Untagged files"** with advice to run `draft` — which never drafts them, because `REQ-PROSE-024` puts meta prose in the *ignore* bucket. The bucket now honours that bucket (`REQ-NEXT-013`); sync-only prose (`README`, `docs/`) is still listed, because it *can* carry a `generated-from:` tag.
- Also seen on the consumer, not engine defects: its committed `_findings.md` was stale (9 vs 10 live) — caught by `v2.26.0`'s new check on first contact; 42/44 requirements are `draft` with 0 confirmed (the skill's triage path); its CI has no reqmap gate step; `package-lock.json`/`tsconfig`-class JSON was the only JSON present, so no JSON tagging convention is needed on this evidence.

## plugin `v2.26.0` — 2026-08-25

**A committed `_findings.md` that said "0 open" for eleven weeks — and two smaller lies the tooling told during the same audit.** `v2.25.1` regenerated the file by hand; this release makes that unnecessary, and closes the two follow-ups the audit left open.

- **`_findings.md` is now a derived view like `_map.*`.** `map` (and therefore `sync`) rewrites it when it already exists, and `map --check` names it stale when the committed copy differs from a fresh render. Neither ever *creates* it: a repo opts in by running `findings` once and committing the result, exactly the file-absent convention `_map.*` and `docs/map.html` already follow. For a consumer who committed one and never re-ran `findings`, `map --check` will newly fail once — the fix is `reqmap.py sync`. `REQ-FINDINGS-010` +AC-6/AC-7; `_render_findings()` is the shared renderer.
- **`next` stops calling a scan-scope problem an orphan.** The narrow default invocation in this repo (no `--code ..`) lists `REQ-SELFGATE-039`, `REQ-REPRO-041` and `REQ-STALEENGINE-043` as "confirmed, no code" — their members are `.github/workflows/ci.yml`, `.githooks/pre-commit` and friends, one directory above the scan root. The committed `_map.json` records those members, so `next` now reads it and adds a note under the Orphans bucket naming one of them and suggesting `--code <dir>`. The item stays in the bucket (it *is* an orphan for that scan); only the puzzle goes away. `REQ-NEXT-013` +AC-10.
- **`new` warns on a same-area number collision.** This corpus already has `REQ-MAP-007`/`REQ-VIEWER-007`, `REQ-SITE-026`/`REQ-DOCBUNDLE-026` and `REQ-DRIFTIMPACT-035`/`REQ-REGISTRYLAG-035`. Ids stay unique by their full text, so nothing was ever broken — but two requirements answering to "007" get confused in conversation. `new` (and `new --from-todo`) now prints a `WARN` naming the existing id when the area and `NNN` both match; different areas (`CORE-PARSE-001` beside `NEED-SSOT-001`) stay silent. Exit code unchanged. The existing pairs are deliberately **not** renumbered: an id is referenced from code tags, the lock, the map, ADRs and every CHANGELOG entry, so a rename costs more than the ambiguity does. `REQ-NEW-004` +AC-5.
- `REQ-TRANSLATE-044` promoted `baseline` → `confirmed`: both verify-intent questions from `v2.25.0` are answered (stopword lists stay small; the language set stays `ro`/`en` until a second consumer language exists) and folded into its Notes. The corpus is now 48/48 confirmed with no open findings, so the committed `_findings.md` reads "0 open" and this time that is true.
- Viewer baked fixture re-synced to the three rewritten contracts; `_map_viewer.html` rebuilt. `MAP_ENGINE_VERSION` → `2026-08-25.2` (the new `check_engine_bump.py` gate saw the engine diff and required it).

## plugin `v2.25.1` — 2026-08-25

**Two engine releases told every consumer they were up to date.** `v2.24.0` (the `redundant-modal` lint check) and `v2.25.0` (`translate`) both changed `reqmap.py` without moving `MAP_ENGINE_VERSION`, which stayed at `2026-08-20.2`. That constant is the only thing a seeded copy — and `check/engine_staleness.py` in the published action — can compare, so a consumer on the 08-20 engine was reported current while missing both features. Nothing checked the rule; it lived in `CLAUDE.md` as a sentence.

- `MAP_ENGINE_VERSION` → `2026-08-25`. New `scripts/check_engine_bump.py` makes the rule mechanical: any diff to `plugin/scripts/reqmap.py` must also change the version line. CI runs it against `HEAD~1` in `gate-and-tests`; the dev pre-commit hook runs it on the staged diff. Own suite (`scripts/test_check_engine_bump.py`) seeds a throwaway git repo for both modes.
- **`SKILL.md` and `SKILL.universal.md` still told consumers to pin `check@v1`** — the gate-only alias frozen at v2.1.0 — three releases after `README.md`/`CLAUDE.md` moved to `@v2`, and right above prose describing `@v2`-only inputs (`lint:`, `freshness:`). `check_versions.py`'s `ACTION_REF_FILES` did not include the skill files, so its alias axis never saw them. Both now say `@v2` and both are in the list (7 references asserted, was 5); a regression test pins a lagging skill file as a failure.
- `translate` now hands the prompt to `claude -p` on stdin instead of as one argv element — a whole requirement in a single argument would hit Windows' ~32 KB command-line ceiling on a large corpus (largest here is ~9.5 KB today; the limit was silent).
- `lint`: the 15 `redundant-modal` warnings left visible-but-unfixed in `v2.24.0` are now fixed (69 `shall`/`must` clauses across 13 Contract sections rewritten in plain present tense — wording only, no contract change; lock advanced with `--accept-drift`). The two `file-spread` warnings (`REQ-REVIEW-022`, `REQ-SELFGATE-039`) are exempted with the reason in each Notes section: spanning those files *is* the capability. `lint --strict` now reports 0 warnings on this corpus.
- The viewer's baked demo fixture (`app/src/lib/data.js`) mirrors `REQ-INIT-012`'s rewritten clause, so `gate`'s viewer-data-sync check is silent again; `_map_viewer.html` rebuilt from it (`npm run build:viewer`).
- `_findings.md` regenerated — the committed copy dated from v1.12.0 and said "0 open" while `REQ-TRANSLATE-044` carries two open verify-intent questions.
- Repo-root `.reqmapignore` now excludes `.pytest_cache/`, `.ruff_cache/`, `.superpowers/` and `diagrams/` (all gitignored): a local `next`/`coverage`/`health` reported 47 "untagged files" CI could never see.
- Five `open(...).read()` sites in the engine use a context manager; four stale "`npm run smoke` is not wired into CI" comments (`.reqmapignore` ×2, `app/CLAUDE.md`, `REQ-VIEWER-007`) corrected — the `artifacts` job has run it since v2.23.0.

## plugin `v2.25.0` — 2026-08-25

**A consumer's viewer speaks Romanian and refuses to translate your requirements — until every requirement is in the reader's second language.** `v2.23.0` drew a hard line: the locale toggle translates UI chrome only, never requirement content, because translating the artifact under review live would put words in the author's mouth. That line was right for a mixed-language reader who mostly understands the source — it fails completely for a reviewer who does not read the corpus's language at all.

`reqmap.py translate [--to ro|en]` adds the one exception, kept manual and opt-in on purpose: it is the ONLY subcommand that shells out to an external LLM (`claude -p`), and this engine's `gate`/`sync`/`lint`/`map`/pre-commit path stays exactly as `claude`-free as before — nothing above calls it.

- Detects the corpus's majority language (Romanian diacritics, else a stopword-frequency vote); a per-file `lang: ro|en` frontmatter value overrides detection for the rare misclassified file.
- Caches results in `requirements/_i18n/<locale>.json`, keyed by a content hash over title + WHY + Contract + Acceptance — deliberately not `binding_hash()` (Contract+Acceptance only), so a title-only edit still invalidates the cache.
- A structural-fidelity check (backticked spans, numbers, heading/bullet markers must match) gates every cache write; a missing `claude` CLI, a timeout, or a failed check skips that entry with a `WARN` instead of aborting the batch. Cache hits skip the CLI call entirely.
- `map`/`export` inline the cache onto each node **read-only** — a file read, never a `claude` call — so `map --check` in CI stays exactly as deterministic as before.
- The viewer never presents cached text as the author's own: every translated field renders behind a visible "machine-translated, unreviewed" badge (`translatedText()` in `i18n.jsx`), and falls back to the source text whenever no cache entry exists.

`REQ-TRANSLATE-044` carries the full contract (8 ACs, `lint_exempt: ac-count-high` — same reasoning as `REQ-LINTCHECKS-025`: each AC pins one module's behavior).

## plugin `v2.24.0` — 2026-08-24

**A Contract section written in Romanian had "shall" in it — nothing caught that.** The style rule already existed ("Audience & writing level" in `SKILL.md`: plain present tense, no `shall`/`must` — the section already opens with "Every line in this section is binding."), but it was documentation only. A consumer repo's requirement corpus carried the anglicism in 29 files and 261 places before anyone noticed, because `lint` had no check for it.

`lint` gains `redundant-modal`: it flags `shall`/`must` on a Contract clause, same shape as the existing `vague-term` check — closed word list, backticked spans stripped first, one finding per distinct term, `warn` severity. Running it against this repo's own corpus surfaced 17 pre-existing hits, left as advisory (not fixed in this release — the check's job is to make them visible, not to silently rewrite prose).

`REQ-LINTCHECKS-025` documents the check with AC-10; `REQ-LINT-014`'s check-list note is updated to match.

## plugin `v2.23.0` — 2026-08-21

**The viewer speaks Romanian, and refuses to translate your requirements.** The self-contained `_map.html` had exactly one language, and the interesting part of adding a second is not the dictionary — it is the line the dictionary must not cross.

A locale control sits beside the theme toggle in the top bar. It translates **UI chrome only**: nav, tab labels, section headers, buttons, empty states.

Two categories are deliberately left alone:

- **Requirement content.** Id, title, intent, contract clauses, acceptance criteria and member paths stay in the language their author wrote them in. They are the artifact under review; translating them would put words in the author's mouth and break the match with the `.md` file on disk.
- **The engine's own vocabulary.** `confirmed`, `in-progress`, `draft`, `orphan`, `deprecated`, `bus`/`feature`/`need`, and the ERROR/WARN/REVIEW severities are literal values in the requirement files and in the gate's output. A reader who sees a translated status here and `status: confirmed` in the file has been handed a puzzle, not a translation.

Implementation notes, because the shape was chosen against a known-bad alternative:

- i18n is authored **into the JSX** (`app/src/lib/i18n.jsx` plus `t()` call sites) — not applied to the built bundle as a DOM overlay. A post-hoc patch of the built file lives outside every diff the build tracks and any rebuild silently wipes it.
- The dictionary is keyed by the **English source string**, so the JSX stays readable in English and a missing entry degrades to English instead of to `nav.map.label`.
- Split-node headers like `What — Contract … normative` are translated as separate strings, which is why the leading-space trap that bites exact-match DOM dictionaries cannot occur here.
- The choice is remembered per reader via `localStorage` (guarded for SSR and for browsers that throw on the accessor) and is **never written into the generated file** — `_map.html` stays byte-identical regardless of what anyone last selected.

Six assertions were added to the SSR smoke, the app's only automated check, and they test both directions: that a section header translates, and that the requirement's title, contract and status do **not**. `REQ-VIEWER-007` gains the contract clauses and AC-6.

## plugin `v2.22.0` — 2026-08-20

**A consumer's engine could rot for a year and CI would never say so.** `warn_if_stale` — the engine's own "your vendored copy is behind" notice — only fires when `CLAUDE_PLUGIN_ROOT` is set, which happens inside a Claude Code session and nowhere else. CI, the one place that runs on every push, was silent by construction. The cost is invisible and specific: checks that shipped after the vendored copy simply do not run, and the build stays green while covering less than the caller thinks.

The fix could not go in the engine. A stale `reqmap.py` does not contain the check that would report it stale, so the detector has to run from something the consumer does not vendor: the action.

`check@v2` now runs `check/engine_staleness.py` as its first step. It reads `MAP_ENGINE_VERSION` from the vendored engine and from the engine in the action's own checkout, and when the vendored one is older emits a `::warning::` annotation naming both versions — on the run, not buried in the log:

```
::warning title=Stale reqmap engine::vendored reqmap.py is stale (2025-01-02 < action 2026-08-20.2) - re-seed it ...
```

- New input `stale-engine`: `warn` (default), `error` (fail the build on it), `off`.
- Compared against the ref the caller pinned, so an exact-SHA pin is measured against that SHA's engine — the engine they asked for.
- Fails open in every mode: an unreadable or absent version, or any unexpected internal error, prints a skipped-probe note and exits 0. The probe is never itself the reason a gate run goes red.

**Why this stayed `@v2`.** The major-bump rule is about a default-on step that can newly FAIL a green build — that is what took `freshness` and `lint` to v2. This step is warn-only and exit-neutral, so no existing pin changes verdict. And a `@v3` would have stranded exactly the consumers this exists to reach: the ones who pinned once and never came back.

The probe never runs in this repo's own CI (this repo *is* the engine), so `scripts/test_engine_staleness.py` — 10 tests, wired into both CI test surfaces — is the only thing exercising it before it ships. Filed as `REQ-STALEENGINE-043`.

## plugin `v2.21.0` — 2026-08-20

**The gate read every file three times.** `scan_members`, `scan_ac_verifies` and `scan_test_levels` each walked the whole tree and opened every file. On a 10,000-file tree that was 3.06s + 2.76s + 2.81s of the gate's 8.49s — the scan was essentially its entire runtime, performed three times. The benchmark added in v2.20.0 was written to publish a number and ended up explaining one.

`scan_all` now reads each file once and runs all three extractions on the same lines:

| | before | after |
|---|---|---|
| one walk, all extractions | — | **2.53s** |
| `scan_members` alone | 2.62s | 2.62s |
| `gate` | 8.49s | **2.46s** |
| scan + gate, end to end | ~11s | **~5s** |

It is not three loops glued together — that would have been the risky version, because the three scanners have genuinely different masking rules (fences and indent blocks for prose, string literals for `.py`, a backtick strip that only the levelled scan applies):

- The walk itself moved into one `_walk_code` generator. Three byte-for-byte copies of that loop is how they drifted apart in the first place.
- `_scan_file_tags` gained an optional `lines` argument, so a caller that already read the file hands the content over instead of re-reading it. Every existing caller is unchanged.
- The two coverage scanners' identical per-line masking became **one** pass feeding both regexes, preserving the asymmetry exactly: only the levelled scan strips backticked spans first, so a documented *example* of a levelled tag still does not register as real coverage.

**The safety argument is a test, not a reading of the diff:** `scan_all`'s three results must equal what the three scanners return separately — asserted against both a mixed fixture (prose fences, a `.py` docstring, a backticked example, a `.ts` file) and against this repo's own corpus, where every masking rule is exercised by files that actually use them.

`cmd_check` takes the coverage maps as optional arguments and computes them itself when absent, so tests and any embedding tool keep working untouched. `--cache` stays on `scan_members` alone: it is off on the CI path this speeds up, and duplicating its invalidation rules would trade a measured win for a correctness risk.

**Bookkeeping:** the `v2.20.0` tag was cut at the merge of the first of that release's three stacked PRs, so it does not contain the `artifacts` job, the standing-warning fixes, or `REQ-TRACKED-042` — all of which its changelog entry describes. They ship here instead. A released tag is not worth moving; the entry above it is the correction.

`MAP_ENGINE_VERSION` → `2026-08-20.2`.

## plugin `v2.20.0` — 2026-08-20

**Two ways hostile-looking text broke the map, and a number for "does this scale".** `</script>` in a requirement body has had a regression test since v2.3.5. The other two characters named on the roadmap had nothing:

- **U+2028 / U+2029 were emitted raw into the inlined `<script>`.** They end a line in JavaScript but are ordinary characters in JSON, so `ensure_ascii=False` passed them straight through and any engine older than ES2019 read the assignment as an unterminated string — one character in one requirement title killing the entire viewer. Now escaped to ` `/` `, which denote the same characters in JSON, so the parsed graph is unchanged (pinned by a round-trip test).
- **A lone surrogate crashed `map` outright.** A lone surrogate has no UTF-8 encoding, so the write raised `UnicodeEncodeError` and took the whole command down — and with it the gate's map-freshness check. Not a theoretical input: `os.walk` hands back a filename whose bytes are not valid UTF-8 surrogate-escaped, and member paths go straight into the map. `_utf8_safe` now degrades it to U+FFFD for both `_map.json` and `_map.md`; the fast path is a C-level encode that touches nothing, and the per-character walk runs only for a string that genuinely cannot be encoded.

Both were written as failing tests first, then fixed. `REQ-VIEWER-007` gains AC-5 and the escape clause; `REQ-MAP-007`'s AC-7 widens to cover the surrogate case rather than growing an eighth criterion it has no room for.

**A published benchmark** (`scripts/benchmark_scan.py`, numbers in the README). On 10,000 source files and 100 requirements: `scan_members` 3.06s, `gate` 8.49s, map render 0.03s. It was written to publish a number and ended up explaining one — the gate performs **three full walks of the tree**, not one (`scan_members` + `scan_ac_verifies` + `scan_test_levels`, 8.63s combined ≈ its entire runtime). Filed as its own roadmap item: the three scanners have different masking rules, so merging them is a real refactor, not three loops glued together. Deliberately not wired into CI — a shared runner's I/O makes timing assertions meaningless, and a flaky perf gate teaches people to ignore red.

**The gate's two standing warnings are gone, and neither was cosmetic.** Every run printed the same pair. Both turned out to be real, and one of them was the check itself being wrong.

**1. The viewer's demo dataset had drifted from the registry it copies.** `app/src/lib/data.js` carries a hand-authored `BAKED` fixture so the viewer has something to show with no engine present, and 13 of its entries claim to mirror real requirements. Their contract text was **written in the `shall` voice that v2.15 removed from the registry** — so the tool's own demo showcased the style its linter now rejects, and a reader with no engine saw a system that no longer existed. All 13 refreshed from the live `_map.json`, and a new test asserts *this repo's* fixture against *this repo's* registry, so the drift cannot come back silently.

**2. Two of the "drifted" ids were never real, and the check should not have flagged them.** The fixture deliberately invents an orphan (`REQ-SYNC-014`) and a deprecated capability (`REQ-CACHE-014`) so the Risk and Problems tabs have signals to display. Those ids cannot exist in any registry, so comparing them against one produced permanent drift — the check crying wolf about data doing exactly its job. Entries now opt out with `demoOnly:true`, and `check_viewer_data_sync` skips them. The marker is deliberately opt-in rather than a loosening of the rule: an **unmarked** id missing from the registry still reports, because that is the real signal (a requirement renamed out from under the fixture), and a test pins that distinction.

**3. `docs/full_architecture.html` now carries its lineage.** The 99KB architecture poster is exactly the case `REQ-DOCBUNDLE-026` exists for — a whole-system doc built from many requirements, with nothing linking the two — and it was the one large bundle in this repo that had no `generated-from:` tag. `make_full_architecture.py` now stamps `<!-- generated-from: CORE-PARSE-001, CORE-SCAN-002, CORE-DRIFT-003, REQ-CHECK-006, REQ-MAP-007, REQ-VIEWER-007 -->` into the page it generates, scoped to what the diagram actually depicts rather than everything it touches. A contract change in any of the six now lists the poster as needing a redraw.

The tag immediately earned itself: the poster's glossary still explained **`@v1`** as "git tag of the published GitHub Action", three releases after that line moved to `@v2`. `check_versions.py`'s alias axis had not caught it, because the glossary names the bare `@v1` rather than the full `requirement-manager/check@vN` path it matches on.

**`gate` now names members git does not track** (`REQ-TRACKED-042`). The rule it enforces is that a committed generated artifact may depend only on tracked files — break it and the map records members a fresh checkout cannot produce, so `map --check` fails in CI over a file the reader cannot find. That happened twice in one day here (a gitignored subagent worktree, and a Consilium report carrying a real `generated-from:` tag), and both times the local scan could see what CI never would.

Built on **untracked** rather than gitignored, deliberately: it is the property that actually matters — a merely-uncommitted file breaks reproducibility identically — one `git ls-files` call answers both, and it avoids either hand-parsing gitignore semantics or spawning a `check-ignore` per path. Fail-open outside a git work tree (nothing at all, not "every member is untracked"), warn-only, exit code untouched: a consumer repo may tag an ignored file on purpose, and this nudges the choice into the open rather than overruling it.

`MAP_ENGINE_VERSION` → `2026-08-20.1`.


`MAP_ENGINE_VERSION` → `2026-08-20.1`.

## plugin `v2.19.0` — 2026-08-20

**The portability claim gets evidence.** The engine's pitch is "one stdlib-only file, runs anywhere with Python" — and the whole proof was a single CI job on ubuntu with `python-version: "3.x"`. The supported floor was therefore accidental (3.7, because nothing in the code needed more), and `-X utf8`, a convention that exists *specifically* for Windows codepages, had never once run on Windows in CI.

- **Declared floor: Python 3.9** (`MIN_PYTHON`, new `REQ-PYFLOOR-040`). Deliberately the oldest version CI actually runs, not the oldest the code happens to tolerate: 3.7 and 3.8 cannot be installed on current GitHub runners, so promising them would be a claim nothing proves — the exact failure mode this project exists to prevent. `reqmap.py` now refuses an older interpreter before any command runs, with one ASCII line naming the required version, the running version and the fix, and exit 2 — instead of an `AttributeError` from deep inside a command. The check is a pure predicate (`_python_floor_error`) so the floor is pinned by tests on any interpreter; it cannot help below 3.6, where f-strings make the module fail at compile time, and that limit is written down in the requirement's Notes.
- **New `tests` matrix job: 3.9 / 3.12 / 3.13 x ubuntu-latest / windows-latest**, `fail-fast: false`, running every suite (engine, version gate, release notes, cross-tool falsification, Excalidraw builder + tests). Kept separate from `gate-and-tests`, which stays a single authoritative verdict on this repo's requirement corpus — running the gate six times would produce six identical answers.
- **A test asserts the two stay equal**: `MIN_PYTHON` against the oldest quoted Python in `ci.yml`, so raising the floor without moving the matrix (or the reverse) fails the build. It skips cleanly in a seeded consumer repo that has no `.github/` of ours.
- `release` now needs the matrix as well as the gate — a version that fails on Windows or on the floor must not become a tag consumers install. `deploy-map` still needs only the gate, since it republishes `docs/`, which the gate already drift-checks.
- Docs corrected where they promised more than was tested: `check/action.yml`'s `python-version` said "any 3.x works", and README / both SKILL files described the engine without naming a version.

**Committed build artifacts are now re-derived and compared** (new `artifacts` job). Two files here are build output that is nonetheless committed, because the point is that a consumer gets them without a toolchain: `plugin/scripts/_map_viewer.html` (217KB, the Vite single-file build the stdlib engine injects data into) and `docs/full_architecture.html` (99KB, the Excalidraw poster). Nothing checked either against its source, so a change to `app/` or to the generator could ship a viewer that no longer matched the code it was built from — with the repo still green. Both were measured before the check was written and are byte-reproducible: the viewer half is a literal `git diff --exit-code` (the build overwrites the committed file in place), the diagram half builds into a temp dir and compares, because the generator drops a sibling `.excalidraw` and `docs/*.excalidraw` is hard-blocked by `.gitignore`. **The check failed on its own first CI run, correctly**: the committed viewer carried CRLF on the 19 lines it inlines verbatim from `app/viewer.html`, because a Windows checkout hands Vite a CRLF template — while the Linux build emits LF, so the two disagreed byte for byte. `core.autocrlf` had hidden it locally by normalizing on the way in, which is why it could only ever surface in CI. Fixed at the source rather than papered over: `.gitattributes` pins the template and both artifacts to LF, and the Excalidraw builder now passes `newline="
"` on every write (Python's default translates `
` to `os.linesep`, so the same scene produced a different file on each platform). `release` needs this job too, and the whole thing is `REQ-REPRO-041` — split out of `REQ-SELFGATE-039` rather than bolted onto it, because the clarity lint flagged the combined requirement at 8 acceptance criteria: artifact reproducibility fails independently of gate wiring, so it is its own capability. `docs/architecture.html` stays out of scope — it is hand-authored, and its engine-owned regions are already covered by `map --check`.

**The matrix paid for itself on its first run** — three defects that a single ubuntu job structurally could not see:

- **`--since` failed OPEN on Windows.** `_since_changed_files` builds its changed-set from `git rev-parse --show-toplevel`, which always returns the long path form, while the caller's `code_root` can carry an 8.3 short component (`C:/Users/RUNNER~1/...`). `abspath` + `normcase` normalize separators and case but not short-vs-long, so the two sets never intersected: every member dropped out of the changed-set and `gate --since` reported a clean tree **with a dangling tag still in it**. Both sides now go through one `_path_key` (`realpath` then `normcase`), which also fixes the POSIX shape of the same defect — a repo reached through a symlinked path — now covered by a symlink regression test.
- **16 tests never ran in the documented invocation.** `if __name__ == "__main__": unittest.main()` sat mid-file, above `RoadmapSignals` and `ViewerDataSync`, so `python test_reqmap.py` executed it before those classes existed: 478 collected instead of 494. CI runs `-m unittest`, which imports the module fully, so CI never saw the gap. The entry point now stays last.
- **A test leaked the process cwd into its own result.** `cmd_check`'s `code_root` defaults to `"."`, and `test_strict_drift_exits_1` counts DRIFT lines without passing one — so run from `plugin/` it scanned the real corpus, saw a second DRIFT line and failed, while passing from `plugin/scripts/`. Both are invocations `CLAUDE.md` documents. Now hermetic.

`MAP_ENGINE_VERSION` → `2026-08-20`.

## plugin `v2.18.1` — 2026-08-20

**The published Action stops rotting.** `alxmax/requirement-manager/check@v1` was tagged on 2026-06-15 at plugin v2.1.0 content and never moved again — 193 commits behind `main` by the time anyone noticed, while the README kept advertising it as the way to run the gate in CI. Moving the alias was a manual step with nothing to remind a maintainer it existed.

- **The action's line is now `@v2`**, and the bump is deliberate rather than cosmetic: since v2.1.0 the action gained `freshness` (`map --check`) and `lint` (`lint --strict`) steps that both default to `'true'`. Re-pointing `@v1` onto current content would have newly FAILED a consumer build that was green — a stale committed map, or a requirement the clarity lint rejects. Adding a default-on check to an existing pin is a breaking change for the caller, so `@v1` is left frozen exactly where it is: existing pins keep working and keep running the gate-only step list they always ran.
- **The alias moves itself from now on.** `ci.yml`'s `release` job force-moves the major-alias tag onto the commit the current `plugin.json` version is tagged at, on every push to `main` — deliberately outside the "already released, exit 0" shortcut, so a half-failed run or a hand-moved tag self-heals on the next push instead of staying silently wrong.
- **The documented `uses:` line is the source of truth for which major that is** — there is no separate version file to fall out of step with the docs. `check_versions.py` gains a third axis (after semver and `MAP_ENGINE_VERSION`) asserting that `check/action.yml`, `README.md` and `CLAUDE.md` all name the same `check@vN`, so the README can no longer advertise a major the repo does not publish. The regex matches the full published path, so `@v1` named in prose as the frozen line is not mistaken for a live reference.
- `scripts/check_versions.py` now carries an `implements: REQ-SELFGATE-039` tag — it is the first step of the `gate-and-tests` job and was the last untagged file in this repo's own pipeline. `REQ-SELFGATE-039` gains AC-6 (alias placement) and AC-7 (alias coherence).
- **`.worktrees/**` added to the repo-root `.reqmapignore`.** A subagent worktree holds a full second copy of the tree, so the widened local scan double-counted every member (527 vs 261) and reported the copies' README/docs illustration ids (`AUTH-LOGIN-001`, `LOGIN-001`, `AC-1`) as dangling-tag **errors**. CI checks out a clean tree and never saw them — so the local gate and CI disagreed, which is precisely the divergence the gate exists to prevent.

No engine change: `MAP_ENGINE_VERSION` stays at `2026-08-19`.

## plugin `v2.18.0` — 2026-08-19

**The engine can finally see its own supply chain.** `docs/`, `.github/`, `.githooks/`, and root-level `scripts/` have always been outside the scan root — this repo nests `reqmap.py` at `plugin/`, so every documented command only ever reached `plugin/`. `REQ-DOCBUNDLE-026` — built to catch a generated `docs/` HTML bundle with no `generated-from:` tag — never saw its own `docs/full_architecture.html` (99KB), and none of `.github/workflows/ci.yml`, `check/action.yml`, `.githooks/*`, or `sync_reqmap.sh` carried a single membership tag. This release closes that gap for THIS repo's own CI and dev hook only, without moving the needle for any other repo vendoring `reqmap.py` unmodified — settled by a 3-personality Trias deliberation (`.consilium/runs/2026-08-18_1640_v29-scan-root-codeexts-viewer-trias.json`) that unanimously rejected auto-widening the shared default as a silent-failure risk to consumer repos scoped to a subdirectory on purpose.

- **`CODE_EXTS` gains `.sh`/`.tf`, plus exact-basename matching** for `Dockerfile`, `Makefile`, and the standard git hook names (`pre-commit`, `pre-push`, `pre-receive`, `post-receive`, `commit-msg`, `prepare-commit-msg`, `post-checkout`, `post-merge`) — behind one new `_is_code_file()` helper replacing 7 duplicated `endswith(CODE_EXTS)` call sites.
- **`--code` reaches the repo root for this repo alone.** `.github/workflows/ci.yml` and `.githooks/pre-commit` now pass `--code ..`/`--code .`; the shared `code_root = a.code or a.root` default is untouched byte-for-byte. A NEW repo-root `.reqmapignore` (kept deliberately separate from `plugin/.reqmapignore`, not a relocation of it — moving the original would have silently broken the narrow invocation's own exclusions) covers the generated-artifact false positives the wider scan surfaces: `docs/map.html` inlines requirement prose containing literal tag-syntax examples, which reads as a phantom dangling tag once reachable.
- **New requirement `REQ-SELFGATE-039`** tags `ci.yml`, `check/action.yml`, `.githooks/pre-commit`, `.githooks/pre-push`, and `sync_reqmap.sh` — this repo's pipeline wiring had zero membership tags until now. A confirmed requirement whose members are entirely outside `plugin/` genuinely ERRORs under the narrow `gate` invocation (not just a coverage miss) — documented in `CLAUDE.md` as an accepted, loud-not-silent consequence, since CI and the hook always run widened.
- **`gate` gains a warn-only check on `app/src/lib/data.js`**, the viewer's hand-authored fallback fixture (13 requirements copied from the registry so the demo works with no `_map.json` present) — flags requirement IDs whose baked contract text has drifted from the live registry. Caught two of its own correctness bugs in review before shipping: a non-greedy bracket regex that truncated any contract bullet containing `[`/`]` (any bullet describing syntax — a 100% false-positive rate on real data), and an uncaught `UnicodeDecodeError` that would have crashed `gate` outright on a non-UTF-8 file instead of degrading to a warning. Both fixed and regression-tested.
- README: lead rewritten around agent drift (an AI session silently diverging from an agreed contract) instead of generic spec rot; a real worked example (`new` → `confirm` → `sync` → drift → `gate`, actual captured terminal output); stale `~3700 lines` claim corrected; `test_reqmap.py` added to the layout tree.

`MAP_ENGINE_VERSION` → `2026-08-19`.

## plugin `v2.17.0` — 2026-08-17

**The engine now notices when its own roadmap drifts.** `TODO.md` is this project's roadmap and decision log, and nothing checked that it still matched reality. It fell behind twice — once by seven milestones — and the earlier fix, recorded in the `v1.35` section, chose manual hygiene over automation because demand was n=1. This is the read-only middle ground after n=2.

`health --json` gains two signals, both absent (not empty) when the repo has no `TODO.md`, so a project that keeps none sees nothing new:

- **`roadmap_behind`** — the newest roadmap milestone against the newest `milestone:` on any requirement, reported only when the roadmap is the older of the two. It compares against requirement metadata rather than a package version, because the engine owns the former in every repo and the latter is project-specific.
- **`roadmap_unversioned_headings`** — every `## ` heading whose first token is not a version. This is the one that actually bit: `_parse_todos_from_text` keeps the *current* milestone when a heading does not parse, so items below it are filed under the section above rather than skipped. A cosmetic rename silently re-filed this repo's only open roadmap item under the wrong version, with no error anywhere.

Versions compare segment by segment as numbers, so `v2.10` ranks above `v2.9` where a string compare reverses them.

Neither signal is a gate: no exit code changes, and the health score is untouched.

Also in this release: `scan_test_levels` masks Python string literals and docstrings alongside its backtick guard, so prose *about* how to tag never counts as coverage. That was real behaviour with no test and no clause — now pinned by both. New requirement `REQ-ROADMAP-038`.

`MAP_ENGINE_VERSION` → `2026-08-17.2`.

## plugin `v2.16.1` — 2026-08-17

**A clause-group label is decided by where it sits, not by the markers around it.** `v2.15.0` taught the voice to group clauses under bold labels, and `_bullets` learned to skip such a line so the next group's title would stop being appended to the previous group's last clause. It skipped them by shape — `re.fullmatch(r"\*\*.+\*\*", s)` — and `.+` is greedy, so it also matched a hanging-indent continuation that merely *opened and closed* on bold spans. Such a line was dropped, silently, from the parsed contract.

A requirement stating a two-part join predicate lost half of it that way: a clause reading *"shall use it ONLY when both hold: **containment** `…`, and **sanity** `…`"* wrapped so that the containment condition began and ended on a bold span. The generated map then read "when both hold:" followed by a single condition. The `.md` source was never touched and `gate` reported `0 errors` throughout — the gate checks that the map agrees with the engine, never that the engine is faithful to the source, so nothing in the toolchain could see it.

The separation that actually holds is positional: a group label is written flush left, a wrapped clause is indented. `_is_label_line` takes the raw line and requires column 0 alongside the bold-only shape. Across a 94-file consumer corpus every one of the 10 bold-only lines sits at column 0 and none is indented, while the line being eaten was indented two spaces.

**Why not simply narrow the pattern.** Excluding an internal `**` — `r"\*\*(?:(?!\*\*).)+\*\*"` — looks like the smaller change and is the wrong one twice over. It cannot decide a continuation whose entire content is one bold span, which stays ambiguous under any shape test and is exactly the case position resolves. And `***bold-italic***` contains `**`, so that pattern stops matching a real label and folds it into the bullet above — reintroducing the defect the label branch exists to prevent.

**Both call sites share the decision now.** The `over-scoped` lint counted clause groups off `_lint_prose`, which strips every line before returning it; on stripped input each bold-bounded wrap counts as its own group and inflates `contract_n`. Since `--strict` promotes `over-scoped` to an error, that miscount could fail CI on a requirement that is not over-scoped. It counts off `_section_raw`, which preserves indentation.

The two existing bullet tests were each green for the whole life of this regression, which lived in the intersection they jointly leave uncovered — so one more example-shaped test would not have been a control. The new cases pin that intersection, add shapes the corpus does not contain at all (bold-italic labels, wholly-bold continuations, tab indentation), and assert a containment invariant: every non-blank, non-comment line inside a section either opens a clause, folds into one, or is a column-0 label. `REQ-MAP-007` stated the rule in shape terms and now states the positional one.

`MAP_ENGINE_VERSION` → `2026-08-17.2`.

## plugin `v2.16.0` — 2026-08-17

**The V-model's right side gets levels, and a reserved role is redefined.** A `tested-by:` link said only *that* something tested a requirement, never at what level — a whole-system run and a single-function check looked identical to the tool. So the engine could report "this has no test", but never "this stakeholder need has never been validated", which is the question the V-model exists to answer. `tested-by:` now takes an optional suffix — `@unit`, `@integration`, `@system` — applying to the whole tag, so a comma-separated id list shares one level.

**Breaking for anyone using `validated-against:` — read this.** The role has sat in `ROLES` since the beginning with nothing consuming it, and both skill contracts described it as *"config/data (re-validated on change)"*. It is now the **validation** link: evidence the right thing was built, as opposed to `tested-by:`, which is evidence it was built correctly. Point a `layer: need` requirement at it. If your repo carries `validated-against:` tags under the old documented meaning, they will now be read as validation evidence and will satisfy the new need rule. Nothing breaks and no build fails — but the tags mean something different than they did, so re-read them before relying on the new warning.

The gate gains two warn-only rules, chosen as the two asymmetric mistakes the V-model actually warns about rather than as a strict layer-to-level table. A pairing table was rejected on evidence: this repo's `feature` requirements are unit-tested by direct function calls, which is a sound choice, and a rule that flags 36 of 40 requirements for practising something sound gets ignored within a fortnight. Instead — a confirmed `need` with no `validated-against:` link warns, and a confirmed `bus` requirement whose levelled links are all `@system` warns, because foundation code covered only end-to-end is slow, fragile, and localises failures poorly. Every other combination stays silent, including a `feature` tested end to end.

**Silent on arrival.** Both rules are opt-in and gated separately: the first holds back until your repo carries at least one `validated-against:` tag anywhere, the second until a given requirement carries at least one levelled link. An unlevelled `tested-by:` link is never judged. Neither rule can fire until you deliberately annotate something, so updating adds no warnings to any repo.

**Compatible in both directions.** `TAG_RE` already ignored a trailing `@level`, so an older vendored engine reads a levelled tag, resolves the id, and ignores the suffix. That property is now a binding acceptance criterion rather than an accident.

`show` prints the level beside a member whose tag carries one. New requirement `REQ-VLEVEL-037`, whose own tests are tagged `@unit` — the engine is the first consumer of its own vocabulary. `REQ-TRACE-020`'s blanket `need` exemption is narrowed to match, and `REQ-CHECK-006`'s severity table gains both warnings.

`MAP_ENGINE_VERSION` → `2026-08-17.1`.

## plugin `v2.15.0` — 2026-08-17

**Requirements are now written in plain present tense, and the linter enforces the reading level.** The corpus passed every clarity check the engine had while still being hard for a newcomer to read. That was not an accident: `LINT_SENTENCE_WORDS` sat at 35 and `LINT_CONTRACT_WORDS` at 30, roughly twice the level being aimed for, so `lint` reported **zero** findings on prose averaging 18.3 words per sentence. Rewriting the prose without moving those numbers would have let it drift straight back.

Contract clauses now name their subject (`` `init` creates the folder ``) instead of opening with an anonymous "It", drop `shall` in favour of a single **"Every line in this section is binding."** at the head of the section, and group under bold labels once past five clauses. `REQ-INIT-012` rewritten this way measures **10.8 words per sentence against 18.3, longest sentence 19 against 32, and no project term left undefined against twelve** — with all ten of its normative clauses intact. All 40 requirements in this repo were converted; no contract changed meaning, and the lock was advanced once with `sync --accept-drift`.

**Consumer-visible — thresholds tighten.** `LINT_SENTENCE_WORDS` drops 35 → 25 and `LINT_CONTRACT_WORDS` 30 → 22, so a repo that updates will see new warnings on prose it has not touched. They are warnings: `--strict` promotes only `ac-count-high` and `over-scoped` to errors, so **no consumer build breaks**. `SKILL.md` rule 3 now teaches the new voice instead of the `shall` convention, and both `REQUIREMENT_TEMPLATE` (what `new` writes) and the `draft`/`init` emission were rewritten to match, so generated files start compliant.

**Three linter changes came out of the migration, and two of them are fixes the old voice was hiding.**

- `stacked-conditions` no longer requires a `shall` or `must` on the line before inspecting it. Keyed on a magic word, it would have gone **silent** under the new voice without a single test failing. Removing the guard cost one additional finding across this corpus — a genuinely stacked clause in `REQ-HEALTH-017` that the keyed check had never been able to see.
- `over-scoped` now counts **scope units** rather than sentences: clause groups when a contract groups its clauses, clauses when it does not. Writing one obligation per bullet multiplies clauses without widening scope — `REQ-NEXT-013` went from 8 dense clauses to 21 atomic ones describing exactly the same command — so counting clauses alone punished the voice it was meant to serve.
- New `anonymous-subject` warning for a Contract clause opening with a bare "It" — 71 across this corpus when it was switched on. It reads physical lines, so a wrapped bullet whose continuation begins with "It " is flagged; rewriting the sentence is the fix, and `REQ-LINTCHECKS-025` records the limitation.

One rendering bug is fixed alongside: `_bullets()` treated a bold-only line as a hanging-indent continuation, so a clause group's label was folded into the previous group's last clause. That leaked into `show`, the map's contract rendering, and the bag of words behind `dupes` and `search` scoring.

`MAP_ENGINE_VERSION` → `2026-08-17`.

## plugin `v2.14.0` — 2026-08-08

**Requirement clarity is now enforced, not just documented.** `lint` mechanised the SKILL.md "Audience & writing level" rules, but nothing ever ran it — not CI, not the pre-commit hook — so 28 readability warnings had accumulated across the corpus unseen. `reqmap.py lint --strict` now runs in this repo's CI (`check_versions.py → gate → lint --strict → map --check → test_reqmap.py`) and in the shipped `hooks/pre-commit`, between the gate and the map-freshness check. **Consumer-visible:** a repo that installs the shipped hook now has commits blocked by error-severity lint findings (a `confirmed` requirement missing its Contract or Acceptance section) plus the `--strict`-promoted structural checks; style warnings stay advisory. The published `check@v1` GitHub Action gains a `lint` input running the same check, **on by default** like `freshness` — a check that must be opted into is documentation, not a check. It runs the consumer's own vendored `reqmap.py`, so it needs plugin v2.3.4 or newer (the release that added the `lint_exempt:` escape hatch); `lint: 'false'` skips it. Re-seed the engine in any repo below that floor before moving the `@v1` tag onto this commit.

The engine is untouched — no new checks, no new flags, `MAP_ENGINE_VERSION` unchanged. What changed is that the existing rules now execute.

The corpus was cleaned to pass: 25 prose findings rewritten across `REQ-SEARCH-036`, `REQ-REGISTRYLAG-035`, `REQ-NEXT-013`, `REQ-TESTLINK-018`, `REQ-INIT-012`, `REQ-FINDINGS-010`, `REQ-SIMILAR-016`, `REQ-REVIEW-022` and `REQ-PROMOTE-011` — long sentences and stacked `and`/`or` clauses split into atomic normative bullets, with rationale moved to each requirement's Notes section where it belongs. No contract changed meaning; the lock was advanced with `sync --accept-drift`. The two structural findings were resolved as documented exemptions rather than splits: `REQ-CHECK-006` (`ac-count-high`, `over-scoped`) is the gate's severity table, and every check it classifies already owns a separate requirement; `REQ-MEMBERDRIFT-027` (`ac-count-high`) has eight criteria that are the branch table of one decision. Both record the reasoning in their Notes, so the exemption is reviewable instead of silent.

## plugin `v2.13.0` — 2026-07-05

**Ranked requirement search — a `search` command and a shared viewer model.** Finding the requirement about a topic meant grepping `requirements/` (exact word, no ranking) or opening the map. The new `reqmap.py search "<query>"` ranks requirements by lexical relevance, most-relevant-first, reusing the same TF-IDF/cosine scoring (`REQ-SIMILAR-016`) that already powers `dupes` — zero new dependencies, gate/lock semantics untouched. Each hit prints its cosine score, and below a calibrated `0.05` floor it prints "No strong match" instead of a spurious top result — the floor sits far below the `0.35` dupes pair-threshold because a short query is a sparse vector, so query-vs-doc cosine runs lower than doc-vs-doc. The map viewer's search box now ranks by the **same** model (`app/src/lib/search.js`, a faithful port), replacing its substring filter, so the CLI (headless/agent/CI) and the viewer (human browsing) agree on what matches; the two runtimes are pinned to one model by a shared golden fixture asserted in both the Python `Search` tests and the viewer's SSR smoke. New requirement `REQ-SEARCH-036`.

`MAP_ENGINE_VERSION` → `2026-07-05`.

## plugin `v2.12.0` — 2026-07-04

**`health` now reports registry lag — commits since the requirements dir was last touched (RM-6, part 2).** `health` told you whether the requirements that exist are coherent, but not whether the registry as a whole had gone stale while code moved on — a consumer's registry sat frozen for 18 days across ~40 code commits while a money value drifted, and nothing surfaced it. `health --json`/print now carry `commits_since_req_touch`, a read-only git-derived count (last commit touching `reqs_dir` → `HEAD`), printed only when non-zero. It is the temporal complement to the untagged-code coverage signal: coverage asks "is this code traced?", lag asks "has the registry moved lately at all?". Advisory only — never a gate, never lowers the score, and absent (not zero) when unmeasurable (no git / no code root / `reqs_dir` untracked). New requirement `REQ-REGISTRYLAG-035`.

## plugin `v2.11.1` — 2026-07-03

**Repos can declare extra scannable extensions (`REQMAP_EXTRA_CODE_EXTS`).** The scanner
looks at a fixed set of source extensions (`CODE_EXTS`). A repo whose source language isn't in
that set had its capability tags go invisible — the file read as un-covered, and a confirmed
requirement whose only implementation lived in such a file failed the gate with "no
`implements:` member" even when correctly tagged. The new `REQMAP_EXTRA_CODE_EXTS` env var
(comma-separated, leading dot optional, e.g. `.foo,bar`) merges extra extensions into
`CODE_EXTS` at load, so any repo can extend the scan set without forking the engine. Additive;
unset = unchanged behaviour.

## plugin `v2.11.0` — 2026-07-03

**`health` can no longer read 100/clean while `gate` has link-sync errors (RM-6).** A
downstream consumer repo's `health` reported 100/100 for 18 days while `gate` sat on 14
unwired link-sync errors — `gate` was never wired into that repo's CI, so nobody saw it, and
`health`'s own score never reflected `gate`'s state at all. `health --json`/`--badge`/print now
carry `gate_errors` (count) and `gate_link_sync_clean` (bool), computed by a new shared
`_link_sync_errors()` helper mirroring `gate`'s own two ERROR-level checks (dangling tags,
enforced-status requirements with no `implements:` member). Purely additive — the `score`
formula is untouched, same idiom as the existing `untagged` signal. The badge can no longer
show `brightgreen` while `gate` would fail; it turns `red` with a `gate:N` suffix instead.

**What this deliberately does NOT fix:** a value changed in a file carrying no membership tag
at all (the actual shape of the incident that motivated this — an unsourced monetary-constant
edit) produces neither a dangling reference nor a missing-`implements` error, so it stays
invisible to this signal; pinned by a dedicated test. Closing that gap needs a sourced /
`validated-against:`-staleness convention, deliberately out of scope here — a review
rejected folding it into this
change, citing a 2026-06-21 precedent against granting `gate` new blocking authority without its own deliberation.

`MAP_ENGINE_VERSION` → `2026-07-03`.

## plugin `v2.8.1` — 2026-06-26

**Fix: member-hash line-ending normalization (CRLF/Windows).** `_file_sha` hashed member
files as raw bytes, so a `_memberlock.json` generated on a CRLF working tree (Windows,
`core.autocrlf=true`) did not match one verified on LF (Linux/CI) — every member showed
spurious drift. Harmless as a warning, but `gate --strict` (added in 2.8.0) escalated it to
a wall of false errors. Now line endings are folded to LF before hashing, matching the
contract hash (already LF-normalized via the text-mode body parse). LF-only repos are
unaffected (their hashes don't change); `REQ-MEMBERDRIFT-027` +AC-8. `MAP_ENGINE_VERSION`
→ `2026-06-26.1`.

## plugin `v2.8.0` — 2026-06-26

**Gate hardening — close the stale-map / uncommitted-lock blind spot.** A consumer repo
hit a recurring member-drift that the gate never caught: CI ran only the link-sync `gate`
(stale map / drift exit 0) and the `_memberlock.json` baseline was generated but never
committed. Three fixes so this can't recur for any consumer:
- The published action (`check/action.yml`) now runs **`map --check`** after the gate by
  default (new `freshness` input, default `true`) — a stale or never-committed map/lock
  fails CI instead of merging unseen. A repo that tracks no map passes silently. New
  `reqmap-repo` input pins `REQMAP_REPO` for a repo whose committed map targets a different
  slug (e.g. a private repo publishing to a public mirror); it is exported only when
  non-empty, since an empty value means "emit no repo" to the engine. The default hook/CI
  examples in `SKILL.md` gain the `map --check` line too.
- **Untracked-lock warning** (`gate`): a `_reqlock.json` / `_memberlock.json` present on disk
  but not git-tracked is now a `WARN` naming the file — the exact gap that silently disables
  drift detection on a fresh checkout. Fail-open (silent when git is unavailable).
- **Test-link detector** now recognizes a Python suite that drives its checks from a
  `run` / `run_tests` / `main` entry point under an `if __name__ == "__main__"` guard, not
  only `def test…`. A stdlib-only harness no longer false-negatives the test-link integrity
  check — that false error was what blocked `gate --strict` on such corpora.

`MAP_ENGINE_VERSION` → `2026-06-26`.

## plugin `v2.3.1` — 2026-06-16

**License correction.** `plugin/.claude-plugin/plugin.json` declared `"MIT"` while
the `LICENSE` file and README are Business Source License 1.1 — corrected to the
SPDX id `"BUSL-1.1"`.

**excalidraw-diagram — adaptive multi-layer posters (one file).**
- The "Diagramming a repo's architecture" recipe is now **adaptive**: a table of
  six layer-types (STRUCTURE / WORKFLOW / INTEGRATION / MODES / MODEL / DATA) each
  with an "include when…" condition. The author picks which layers the repo needs
  and emits them ALL as stacked sections in ONE file, with one legend that decodes
  every layer (colour-per-distinct-role discipline documented).
- **`discover` now scaffolds that poster**: a live STRUCTURE layer (`section()` +
  sized `grid()`, all four `save()` gates at `"error"`) plus commented scaffolds
  for the five optional layers. The generated stub also carries a **portable
  import** (builder next to the stub / on PYTHONPATH, else newest plugin-cache
  build) so it runs from any repo. New regression test locks the stub shape.
- **Richer-by-default, with guardrails.** Multi-tool repos (2+ skills/services
  with distinct flows) now get one labelled `s.lane()` per tool in the WORKFLOW
  layer instead of a single pipeline that hides the others; single-tool repos
  keep one pipeline. A "depth comes from structure, never from cramming" rule
  subordinates elaboration to the existing readability gates (≤20 nodes/region,
  short labels, simplicity-first always win). The `discover` scaffold shows the
  per-tool lane pattern; a ❌→✅ worked example contrasts it with the thin one.

**excalidraw-diagram — C4 removed + docs overhaul.**
- **Removed the C4 helpers** (`Scene.c4()` and `Scene.person()`). They were
  undocumented and pulled the skill toward formal C4 notation; the canonical
  poster (`examples/make_full_architecture.py`) now uses plain role-coloured
  `box()`es. ISO 5807 flowchart shapes are unaffected.
- **SKILL.md restructured for its purpose** — a "The goal" statement up front, a
  "Diagramming a repo's architecture" recipe pointing at
  `make_full_architecture.py`, a "Worked examples — ❌ → ✅ variants" section
  (repo poster, pipeline, parallel agents, decision flow, feedback loop), and the
  box-sizing guidance softened to lean on the `overflow_check` gate.
- **Doc↔code drift closed.** The cheat-sheet and `references/excalidraw_format.md`
  now document the previously-undocumented public API the examples rely on
  (`section()`, `pipeline()`, the ISO shapes, `path()`, `glossary()`), the full
  `Scene()` signature, all four `save()` gates (`crossing_check`, `legend_check`,
  `overflow_check`, `text_overlap_check`), and `check_text_overflow()` /
  `check_text_overlaps()`.

**Audit follow-up (4-lens Consilium audit) — intent-verb propagation + diagram publish.**
- **Stale CLI names swept.** The intent-verb rename (`check→gate`, `promote→confirm`,
  `extract→draft`, `candidates→plan`, `similar→dupes`, `promote-todo→new --from-todo`)
  is now propagated everywhere it had been missed: the published site
  (`docs/architecture.html`), the engine's own module docstring and scaffold
  `SITE_TEMPLATE`, and six requirement files (`REQ-PROMOTE-011`, `REQ-EXTRACT-008`,
  `REQ-CANDIDATES-009`, `REQ-SIMILAR-016`, `REQ-PROMOTE-TODO-001`, plus stale `check`
  references in `REQ-CHECK-006` / `REQ-ACVERIFY-019` / `CORE-DRIFT-003`).
- **Site truth-up.** `docs/architecture.html` showed `v1.16` (now `v2.3.1`) and
  "All 15 commands" (now 18, with the missing `sync` / `site` / `review` cards added).
  README gains the `site` and `review` rows; the `~3200 lines` engine figure is now `~3700`.
- **Diagram published.** The complete-architecture poster is committed at
  `docs/full_architecture.html` and linked from the site nav (`Diagram ↗`), so it
  resolves on GitHub Pages instead of 404-ing (it had pointed at gitignored `diagrams/`).
- **Engine fixes.** `sync --strict` now forwards the flag to the gate (it was silently
  dropped); `REQ-MAP-007`'s contract documents the `todos` key emitted in `_map.json`;
  the narrower file-type scope of `draft` (vs the gate's full scan set) is documented.

reqmap engine touched (the `sync --strict` fix + docstring/template) → `MAP_ENGINE_VERSION`
advances to `2026-06-16`.

---

## plugin `v2.3.0` — 2026-06-15

**excalidraw-diagram — text-overflow gates.** Two silent failure classes the
shape-only overlap check missed — bound text wider than its box (label spills
out) and two free captions/headers colliding — now have `check_text_overflow()`
and `check_text_overlaps()` checks plus a `fit_text()` wrap-and-size helper.
`save()` gains `overflow_check` / `text_overlap_check` (warn by default, error
opt-in); `box()` defaults are unchanged so existing layouts don't re-flow. The
new per-example assertions caught real bugs (widened a box in
`make_full_architecture.py`, fixed caption pitch in `make_explainer.py`, retired
the superseded `make_repo_map.py`). reqmap engine unchanged; `MAP_ENGINE_VERSION`
stays `2026-06-15`.

---

## plugin `v2.2.0` — 2026-06-15

**excalidraw-diagram — ISO 5807 shapes, C4 helpers, poster helpers.** Additive
builder expansion:
- **ISO 5807 flowchart shapes** — `process`, `terminator`, `decision`, `data`
  (parallelogram), `predefined_process`, `preparation` (hexagon), `connector`
  via `box(shape=…)` + convenience methods (polygons drawn as closed lines with
  bbox geometry).
- **C4 model helpers** — `person()` + `c4()` (name / [kind: tech] / description);
  later removed in v2.3.1.
- **Poster helpers** — `section()` (auto-stacked labelled regions) and `pipeline()`
  (auto-spaced, mid-aligned, auto-chained horizontal flowchart).
- **Examples consolidated** to four maintained, test-covered generators
  (`make_full_architecture.py`, `make_explainer.py`, `make_repo_map.py`,
  `make_iso5807_flowchart.py`); retired the overlapping `make_architecture.py`
  and `gen_reqmap_workflow.py`. `diagrams/` output convention documented
  (gitignored, regenerable). reqmap engine unchanged; `MAP_ENGINE_VERSION` stays
  `2026-06-15`.

---

## plugin `v2.1.1` — 2026-06-15

**Audit follow-up (Consilium Trias).** Fixes from a multi-lens audit of the v2.1.0 excalidraw CLI branch:

- **Stale doc references removed.** `README.md` no longer points to the deleted `docs/plugin_architecture.html`; the `SITE_TEMPLATE` comment in `reqmap.py` no longer cites the removed `docs/reqmap_site_prototype.html` (the template is now the canonical source).
- **`render` hardening.** `render_html()` now rejects a scene whose `elements` is a list of non-objects (e.g. `[1, 2, 3]`) instead of writing a viewer that silently fails to render.
- **excalidraw-diagram menu.** The "how to start a diagram" menu gains the missing day-2 path (**re-run / extend your generator**) and a **self-test** entry, each with a when-to-pick-it clause.
- **Tests.** Wrapped three unclosed file handles in the CLI test helpers (no more `ResourceWarning`); added coverage for the `discover` `max_components` truncation path and the non-object-`elements` rejection.

reqmap engine behaviour unchanged (comment-only edit); `MAP_ENGINE_VERSION` stays `2026-06-15`. SRI hashing of the viewer's CDN tags was identified in the audit but deferred — it needs verified per-asset `sha384` hashes (a wrong hash breaks every generated viewer).

---

## plugin `v2.1.0` — 2026-06-15

**excalidraw-diagram CLI.** Two helper verbs on `excalidraw_builder.py` — the authoring path stays Python (no declarative `build <spec>` verb, which would fork a second, divergent format):

- **`render <scene.excalidraw> [out_dir]`** — rebuild the self-contained `.html` viewer from an existing scene file (e.g. one edited on excalidraw.com, where there is no generator script to re-run).
- **`discover <repo> [out.py]`** — scan a repo and emit a runnable Python generator stub (`make_diagram.py`): one box per top-level component on a no-overlap grid, with `TODO`s for the arrows/grouping you fill in, then run it to produce the scene + viewer.
- No-arg `python excalidraw_builder.py` still runs the builder self-test (unchanged — CI relies on it).

reqmap engine unchanged; `MAP_ENGINE_VERSION` stays `2026-06-15`.

---

## plugin `v2.0.0` — 2026-06-15

**Breaking — intent-verb CLI.** Commands renamed to match what the user wants:

| Old | New |
|---|---|
| `check` | `gate` (report-only) — **kept as a deprecation alias**, removed next major |
| `scan` + `check --update-lock` + `map` | `sync` (composite; `--accept-drift` to advance an edited confirmed baseline) |
| `extract` | `draft` |
| `promote` | `confirm` |
| `candidates` | `plan` |
| `similar` | `dupes` |
| `promote-todo "x" --id ID` | `new --from-todo "x" --id ID` |

- **No consumer breakage:** `check` still runs (prints a deprecation notice, forwards to the legacy path), so vendored pre-commit hooks, CI, and the `check@v1` Action keep working. Migrate at leisure: `check`→`gate`, the trio→`sync`.
- **`sync` drift guard:** `sync` refuses to silently re-baseline an edited `confirmed`/`implemented` contract — it prints the changed hashes and exits non-zero unless you pass `--accept-drift`.
- **`gate` is report-only:** it never touches `_reqlock.json`; use `sync` to advance the baseline.
- Requirement IDs are unchanged (`REQ-PROMOTE-011`, `REQ-SIMILAR-016` keep their slugs — only the CLI verb + prose changed).

### Migration
`extract`/`promote`/`candidates`/`similar`/`promote-todo` are removed (no alias) — they do not appear in consumer CI. Update your own scripts: `sed -i 's/reqmap.py check/reqmap.py gate/' <hook>`. `MAP_ENGINE_VERSION` is `2026-06-15`.

---

## plugin `v1.35.0` — 2026-06-14

The `site` command — keep a project presentation page in sync with the registry. Highlights:

- **`site` command** — `reqmap.py site --attach <page.html> [--regions nav,stats]` injects engine-owned, marker-delimited regions into a presentation page and **preserves the authored prose between them**. `nav` = Live Map / Diagram / GitHub links (from `git remote` + artifact paths, each emitted only when its target resolves); `stats` = requirement / confirmed / layer / edge counts + engine version (from `_map.json`). When the `--attach` target does not exist, `site` scaffolds a full self-contained default page with a placeholder hero (`<!-- author me -->`).
- **Two layers** — the engine is deterministic and headless-safe (never prompts); the `requirement-manager` skill is the interactive front door (`site --detect` → ask which target + regions → call the engine). The engine only *links* an Excalidraw diagram — it never generates one (the `excalidraw-diagram` skill stays independent of `reqmap.py`).
- **`init` integration** — `init` runs a best-effort `site` pass (`nav,stats` into `docs/architecture.html`, scaffolding it plus a GitHub Pages signal — `.nojekyll` + an `index.html` redirect — when absent). Opt out with `reqmap.py init --no-site`; a failure in the step never aborts `init`.
- **`map --check` gate** — flags the page stale when its `stats` region drifts from a fresh render; the `nav` region is exempt (it embeds the fork-specific repo URL, like the `repo` field excluded from `_map.json`). A page with no `stats` marker — or one never generated — is not stale. Reuses the `REQ-PAGES-021` Pages-publish path.
- **New requirement `REQ-SITE-026`** + 14 new `Site` tests (idempotency, prose preservation, no-remote degradation, scaffold mode, region-only staleness, HTML-escaping, CLI dispatch, excalidraw independence).

### Upgrade notes
Re-seed consumer repos with `scripts/reqmap.py` only — the scaffold page is an inline template, so no new vendored file is required. `MAP_ENGINE_VERSION` is `2026-06-14`.

---

## plugin `v1.11.0` — 2026-06-04

First feature release since `v1.0.0`. Highlights:

- **Self-contained HTML viewer** — `map` now emits `requirements/_map.html`: a single-file React app with your real requirements inlined, double-click to open, no server or npm needed. Tabs: System Map, Risk, Dependencies, Spec. Main-bus layout ranks nodes by dependency depth (`bus` nodes on the right, consumers on the left); color-coded, selectable edges; grab-to-pan. Fixed: viewer used to render only its bundled demo fixture — all graph tabs now compute layout from the live registry.
- **`init` command** — one-shot bootstrap: scaffolds `requirements/` + `.reqmapignore`, drafts requirements from existing code, builds the lock + map, prints guided next steps. Idempotent; `--wipe` for a hard reset (strips all tags + deletes non-generated files before re-extracting).
- **`next` command** — terminal "what should I do next": a progress header then the Risk tab's actionable buckets most-urgent-first (Orphans · Needs tests · Needs intent review · Drafts to review). Read-only, always exit 0.
- **`promote` command** — human validation step: flips a reviewed requirement's `status` to `confirmed`. Refuses if it has no `implements:` member; warns if no `tested-by:` is linked.
- **`findings` command** — aggregates open `## WHAT — Verify intent` items across all requirements into `requirements/_findings.md`; accepts an AI-triage sidecar (`_findings_triage.json`) for a classified view.
- **`export` command** — emits `requirements/_map.json` (or `--out PATH` / `--out -`) for feeding an external front-end.
- **Intent triage skill action** — 5th menu item in the `requirement-manager` skill for AI-assisted triage of open verify-intent findings.
- **Prose capability discovery** — `extract`/`init` scan `.md`/`.html` by default and classify each prose file into three buckets: ignore (meta/boilerplate), sync-only (`README*`, `docs/`, `*.html`), or capability-source (prompts/specs auto-drafted as `draft` stubs).
- **`candidates --md-glob`** — read-only extraction plan from prose/spec markdown (advisory, writes no `.md`).
- **Risk signals** — `untested` (has `implements` but no `tested-by:`) and `unverified-intent` (open verify-intent item) surfaced on the Risk tab, `_map.md` table, and detail panel. Silence per-requirement with `test_exempt: <reason>` in frontmatter.
- **`map --check`** freshness gate — exits non-zero if committed `_map.*` is stale; wire alongside `check` in pre-commit/CI.
- **`check --update-lock` auto-runs `map`** — lock and map stay in sync in one command.

### Upgrade notes
Re-seed consumer repos with both `scripts/reqmap.py` **and** `scripts/_map_viewer.html` — the viewer template is new and required for `_map.html` emission. Use `sync_reqmap.sh` or the skill's "update engine" action.

---

## engine `1.11.0` — 2026-06-04

- **Fixed — viewer rendered only its demo fixture**: the `_map.html` graph tabs
  positioned nodes through hardcoded coordinate maps keyed to the bundled sample ids,
  so any real repo's requirements were filtered out and the canvas was blank (registry
  counts were correct, masking it). The System Map, Risk and Dependencies tabs now
  **compute their layout from the live registry** — they render any repo's data.
- **Added — layered "main-bus" layout** (`app/src/lib/layout.js`): nodes are ranked by
  dependency depth so `depends_on` flows left→right (consumers left, shared
  foundation/`bus` nodes right), a barycenter pass minimises edge crossings, and
  edge-less nodes are parked in a side grid.
- **Added — colour-coded, selectable edges**: each dependency edge (arrowhead included,
  via `context-stroke`) is drawn in its source requirement's colour, so overlapping
  lines stay traceable; cards are kept neutral. Click a line to isolate it — it goes
  bold, the rest dim, and its two endpoints are ringed, so `x → y` is unambiguous.
- **Changed — card-avoiding orthogonal routing**: edges run their verticals in the
  inter-column gutters and cross any intermediate column only through a gap between its
  cards, so a line never passes through a card it doesn't connect to (no more
  "x → y → z through a node" look). Rounded right-angle turns.
- **Added — grab-to-pan**: drag anywhere on a map canvas to pan it (no need for the
  scrollbars); a plain click (no drag) still selects a node or edge.
- **Fixed — "center & highlight" button**: it set the highlight but never scrolled; it
  now `scrollIntoView`s the highlighted node.
- **Fixed — `_build_json` area**: emits the ID-prefix fallback (`_area_of`) when a
  requirement has no explicit `area:`, matching the Mermaid path's grouping so the
  JSON graph carries a usable `area` for external front-ends.

## engine `1.10.0` — 2026-06-04

- **Added — React front-end (`app/`)**: the four product surfaces (Map · Problems ·
  Console · Spec) as a real Vite + React app, recreated from the design system. Run
  with `cd app && npm run dev` (dev server pinned to port 5173 via `--strictPort`).
- **Added — `export` command**: `reqmap.py export` emits the registry graph as
  `requirements/_map.json` (`{engine_version, nodes, edges}`) — to stdout (`--out -`),
  a path (`--out PATH`), or the default file — for an external front-end to consume.
- **Added — self-contained viewer (`_map.html`)**: `map` injects this repo's graph
  into a pre-built single-file React viewer (`scripts/_map_viewer.html`, carrying a
  `<!--REQMAP_DATA-->` marker) → a double-click-openable `requirements/_map.html`,
  no server, no npm. Emitted only when the template is vendored beside the engine;
  the injected data is escaped (`</` → `<\/`) against script-breakout. `_map.html` is
  regenerable and gitignored.
- **Behavior change — engine no longer hand-generates HTML**: `render_html` and the
  inline HTML template were removed; `map` now writes `_map.md` + `_map.json`
  (+ `_map.html` from the viewer template when present). The freshness gate
  (`map --check`) now covers `_map.md` + `_map.json`. Re-seed consumer repos with both
  `scripts/reqmap.py` and `scripts/_map_viewer.html` (see SKILL setup / `sync_reqmap.sh`).

## engine `1.8.0` — 2026-06-03

- **Added**: `extract`/`init` now discover prose capabilities (`.md`/`.html`) by
  default, classified by `classify_prose` into three buckets — ignore
  (meta/boilerplate), sync-only (`README*`, `docs/`, `*.html`), and
  capability-source (prompts/specs). Capability-source prose is auto-drafted as a
  `draft` stub from its title + `##` headings (`_prose_facts`). An advisory
  doc-sync step is emitted in the skill for sync-only docs tagged `generated-from`.
- **Behavior change**: on first post-upgrade `init`/`extract`, repos with
  prompt/spec markdown will see new `draft` requirements. Drafts are NOT enforced
  by the gate (`draft` is not in `ENFORCED`), so this cannot break an existing
  `check`. Review, edit, and `promote` the real ones; delete the rest.
  README/docs/HTML and meta files (`CLAUDE.md`, `SKILL.md`, `TODO.md`,
  `CHANGELOG.md`, `LICENSE*`) are never auto-drafted.

## engine `1.5.0` — 2026-06-03

- **`reqmap.py promote <ID>`** — one-command human-validation step: flips a reviewed
  requirement's `status` to `confirmed` via a single frontmatter edit (preserves
  indentation + trailing comment, body untouched). Refuses when the requirement has
  no `implements:` member (a confirmed requirement must point to code, else the gate
  errors); warns when no `tested-by:` is linked; idempotent on an already-confirmed
  requirement. Dogfooded as `REQ-PROMOTE-011`.
- **owner standardized** to `Alex` across the repo's own requirements + the scaffold
  default (`extract` still emits `owner: auto` for machine-drafted, unreviewed files).

## engine `1.4.0` — 2026-06-03

Drift gates to prevent the version/map skew that slipped past in 1.3.x.

- **`reqmap.py map --check`** — freshness gate: regenerates the map in memory and
  compares it to the committed `_map.html`/`_map.md` (ignoring the volatile
  `generated:` timestamp), exiting non-zero if stale. A map that was never generated
  passes (consumers who don't track maps are unaffected). Wired into the shared
  pre-commit hook and CI so a code/requirement edit that shifts the map can't be
  committed without regenerating it.
- **`check_versions.py --fix`** — propagates `plugin.json`'s version into every
  `marketplace.json` occurrence, so a bump is one edit + one command instead of three
  hand-edits (the exact drift that failed CI in 1.3.0).
- **dev pre-commit hook** (`.githooks/pre-commit`, enable with
  `git config core.hooksPath .githooks`) — runs version coherence + the drift gate +
  map freshness locally, before CI.

## engine `1.3.0` — 2026-06-03

Non-code capability discovery + corpus-health visibility (`MAP_ENGINE_VERSION` 2026-06-03).

- **`candidates --md-glob`** — discover capabilities in authoritative **non-code** files
  (prompt/spec markdown), advisory-only and allowlist-bounded. Off unless a glob is
  given; writes no `.md`. A new `_md_facts()` extractor pulls the H1 title, the first
  blockquote after it (intent), and `## ` H2 headings (no parser). The plan now carries
  `coverage_summary {total_candidates, with_existing_req}` and a `lineage_note` so an
  unfilled plan can't masquerade as coverage, and so a `generated-from`/`implements`
  tag is understood as authoring lineage — not auto-tracking of later source edits.
- **`.md` added to the scan extensions** so prose capabilities can carry membership
  tags (`<!-- implements: ID -->`). The drift hash still anchors only on the authored
  Contract+Acceptance, so source prose may drift freely.
- **`check` health line** — the summary now reports `(N confirmed, M legacy-schema)`,
  and legacy-schema requirements (no `## WHAT — Verify intent` section, for which
  `findings` is silently inactive) are flagged with a non-blocking WARN. Makes an
  all-baseline corpus (gate enforces nothing yet) and an inactive `findings` visible.
- **`extract`** now annotates the emitted `risk:` field as an author triage hint that
  the engine does not read.
- **map risk signals** — two new signals surface on the Risk tab + `_map.md` table +
  detail panel: `untested` (a requirement with an `implements` member but no
  `tested-by`), suppressible per-requirement with a `test_exempt: <reason>` frontmatter
  field; and `unverified-intent` (a requirement with an open `## WHAT — Verify intent`
  item). Both reuse the existing risk machinery.
- **map zoom-fit fix** — diagrams now fit their container on first open *and* on every
  tab switch. Fit is measured after layout (double `requestAnimationFrame`, zero-size
  guard) and centered, with a capped modest upscale (`FIT_MAX`) so small diagrams fill
  the pane without over/under-zooming.

## check action `v1.0.0` — 2026-06-03

First published release of the `requirement-manager` CI action. Run the drift gate
on every push and PR without copying YAML boilerplate into each repo.

### Usage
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
      - uses: alxmax/requirement-manager/check@v1
```

### Inputs (optional)
| input | default | purpose |
|---|---|---|
| `reqmap-path` | `scripts/reqmap.py` | path to your vendored engine, relative to `working-directory` |
| `working-directory` | `.` | directory the gate runs from (where `requirements/` lives) |
| `python-version` | `3.x` | Python to set up (engine is stdlib-only — any 3.x works) |

### What it enforces
`reqmap.py check` — link sync (every code tag points to a real requirement; every
confirmed requirement has ≥1 member), content drift vs. the lock, and `depends_on`
target existence. Fails the build on any violation.

### Notes
- **Versioning:** pin to `@v1` (moves with backward-compatible fixes) or to `@v1.0.0`
  / a commit SHA for exact reproducibility. The action ref is independent of the
  plugin/PyPI semver.
- **Scope:** the vendored-copy staleness notice (`warn_if_stale`) is gated on
  `CLAUDE_PLUGIN_ROOT`, unset in CI — silent and exit-neutral there by design.
- **Security:** keep `permissions: contents: read` in the caller workflow; the gate
  needs no secrets and no write scope.
