---
id: ARCH-TESTLINK-018
status: confirmed
level: architecture
layer: feature
owner: Alex
milestone: v1.15
depends_on: [ARCH-CHECK-006]
satisfies: [SYS-GATE-102]
---

# Test-link integrity check

## Description
> A requirement can claim it is tested by pointing at a test file — but if that file is gone
> or has no real test in it, the link is a lie and the safety net exists only on paper. This
> makes the gate check those links: it warns when a `tested-by` file is missing or holds no
> test, so a broken link cannot pose as coverage. Without it, a project can look fully tested
> while its tests have quietly disappeared.

Every bullet below is binding.
- The gate checks every `tested-by` link, at every status, as the deterministic half of behavior-sync. [[REQ-TESTLINK-930]]
- The gate recognizes a test function lexically, by language-specific patterns such as Python `def test...(` or a Jest `it(`/`test(` call. [[REQ-TESTLINK-931]]
- The gate also recognizes a Rust `#[test]`, a GoogleTest `TEST(` macro in C++, a shell `test_x()`/bats `@test`, and a stdlib-style Python `run`/`main` entry point under `if __name__ == "__main__"`. [[REQ-TESTLINK-932]]
- The gate also recognizes the test annotations, attributes and calls of Kotlin, Java, C#, Swift and Scala, each only in files of its own language. [[REQ-TESTLINK-1166]]
- The gate also recognizes a test named by a quoted sentence, as Kotest, Spek and ScalaTest write it. [[REQ-TESTLINK-1224]]
- The gate also recognizes the macros by which a C or C++ suite registers its tests. [[REQ-TESTLINK-1223]]
- When a `tested-by` file is missing, unreadable, or holds no test function, the gate adds one warning naming the requirement and the file. [[REQ-TESTLINK-933]]

## Cases
CASE-1
  Given  a confirmed requirement whose `tested-by` file is missing
  When   the gate runs
  Then   it adds a warning that names the requirement and the file

CASE-2
  Given  a confirmed requirement whose `tested-by` file exists and contains a `def test...(`
  When   the gate runs
  Then   it adds no warning for that link

CASE-3
  Given  a confirmed requirement whose `tested-by` file exists but contains no test function
  When   the gate runs
  Then   it adds a warning

CASE-4
  Given  any of the above
  When   the gate runs
  Then   the error count is unchanged (the check is warn-only)

CASE-5
  Given  a confirmed requirement whose `tested-by` is a `.py` file with no `def test...`,
         but which defines a `run()`/`main()` entry point under an
         `if __name__ == "__main__"` guard
  When   the gate runs
  Then   it adds no warning for that link

CASE-6
  Given  a `tested-by` file that is a shell script holding a `test_x()` function
  When   the gate runs
  Then   it adds no warning for that link

CASE-7
  Given  a draft requirement whose `tested-by` file holds no test function
  When   the gate runs with `--strict`
  Then   it adds a warning and the exit code stays 0

## Context
**Terms**
- tested-by      a tag in code naming the file that tests a requirement.
- the gate       the `gate` command, run before every commit.
- lexically      recognised by the shape of the text, without parsing the language.
- behavior-sync  keeping the tests a requirement claims in step with the tests that exist.

**Notes**
- The `run`/`main` entry-point form is accepted because stdlib-only suites commonly take that shape rather than a `def test...` per case, and a `tested-by` tag already declares the file a test.
- This does not prove that each acceptance criterion is tested. It proves only that real tests exist at the link target. Per-criterion mapping needs a per-criterion tag and is deferred.
- Detection is lexical, not a parse. A file that mentions a test-shaped call in a string could pass without real tests. The check targets the common failure: a renamed, deleted, or placeholder file, not a deliberate fake.
- Only confirmed requirements are checked. A draft or baseline requirement is exempt, matching the rest of the gate's enforcement scope.

**Example**
<!-- Plain-language story; the Contract + Acceptance above are the precise version. -->
- Ana renames a test file but forgets to update the requirement that points at it. On her
  next commit the gate warns: `tested-by` target not found for REQ-AUTH-001. She fixes the
  link, and the requirement's claim of test coverage is honest again.

**Current implementation**
- `_test_link_problem` in `reqmap.py`, called from `cmd_check` — `_test_link_problem` returns a short reason a file fails the check or an empty string when it passes; `cmd_check` resolves each distinct `tested-by` file against the scan root and appends one warning per failing link.


--------------------


---
id: REQ-TESTLINK-930
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-TESTLINK-018]
---

# Checking every tested-by link, at every status

## Description
> A `tested-by` link is a claim of coverage, and that claim can go stale the moment a file is
> renamed or emptied out. This check runs at every status, not just `confirmed`, because a link
> pointing at the wrong file is wrong the day it is written — waiting for promotion would only
> audit the corpus once it is largest.

Every bullet below is binding.
- The gate checks every `tested-by` link, at every status. This is the deterministic
  half of behavior-sync.
- For each distinct `tested-by` file, the gate verifies that the file exists.
- For each such file the gate also verifies that it holds at least one test function.

## Cases
CASE-1 — a non-confirmed requirement's test link is still checked
  Given  a `baseline` requirement whose `tested-by:` file exists but holds no test function
  When   `gate` runs
  Then   it reports that link as a warning, because the check is not gated on status

CASE-2 — a missing tested-by target is reported as broken
  Given  a path with no file on disk
  When   `_test_link_problem` runs on that path
  Then   it returns a string containing "does not exist"

CASE-3 — a file with only a helper function fails the check
  Given  a `.py` file whose only function is `def helper(): return 1`
  When   `_test_link_problem` runs on that file
  Then   it returns a string containing "no test function"


--------------------


---
id: REQ-TESTLINK-931
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-TESTLINK-018]
---

# Recognizing a test function by shape, not by parsing

## Description
> The check has no parser for every language a `tested-by` file might be written in, so it
> looks for the textual shape a test function takes instead — `def test_foo(`, `it(...)`,
> `func TestX(`. This is cheap and language-agnostic, at the cost of trusting a string that
> merely looks like a test.

Every bullet below is binding.
- The gate recognizes a test function lexically.
- A Python `def test...(` counts.
- A JavaScript or TypeScript `function test...(` counts.
- An `it(` call or a `test(` call counts.
- A Go `func Test/Benchmark/Example/Fuzz(` counts.

## Cases
CASE-1 — a test-shaped string inside a docstring still passes
  Given  a `.py` file whose only content is a docstring containing the text `def test_foo():`
  When   `_test_link_problem` runs on that file
  Then   it returns "" — the pattern match is textual, with no AST parse behind it

CASE-2 — a file with def test_ passes the check
  Given  a `.py` file containing `def test_something():`
  When   `_test_link_problem` runs on that file
  Then   it returns ""

CASE-3 — a def-style JS test function passes the check
  Given  a `.ts` file containing `function testAdd() { assert(1 + 1 === 2); }`
  When   `_test_link_problem` runs on that file
  Then   it returns ""

CASE-4 — a Jest-style it() call passes the check
  Given  a `.test.js` file containing `it('works', () => { expect(1).toBe(1); });`
  When   `_test_link_problem` runs on that file
  Then   it returns ""

CASE-5 — a Go func TestX passes the check
  Given  a `.go` file containing `func TestScan(t *testing.T) {}`
  When   `_test_link_problem` runs on that file
  Then   it returns ""


--------------------


---
id: REQ-TESTLINK-932
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-TESTLINK-018]
---

# Recognizing Rust, shell, and stdlib-style test entry points

## Description
> Not every suite writes a `def test...` — a stdlib-only Python suite commonly drives its
> checks from a `run()`/`main()` guarded by `if __name__ == "__main__"`, and shell suites
> use `test_x()` functions, bats `@test`, or just a `*.test.sh` filename. Each of these
> recognized shapes exists because a real project in this corpus already used it and would
> otherwise have warned forever.

Every bullet below is binding.
- A Rust `#[test]` counts.
- A `.py` file with no `def test...` also counts when it drives its checks from a
  `run`/`run_tests`/`main` entry point under an `if __name__ == "__main__"` guard.
- A shell `test_x()` function, a `function test_x` definition, or a bats `@test` counts.
- A shell file named by a test convention, such as `x.test.sh`, counts on its name alone.
- A GoogleTest `TEST(`, `TEST_F(`, `TEST_P(`, `TYPED_TEST(` or `TYPED_TEST_P(` macro counts,
  matched case-sensitively as a whole word. A mock that declares only `MOCK_METHOD` does
  not count.

## Cases
CASE-1 — a Rust #[test] attribute passes the check
  Given  a `.rs` file containing `#[test]\n  fn checks() {}`
  When   `_test_link_problem` runs on that file
  Then   it returns ""

CASE-2 — a run()-under-__main__ Python file passes the check
  Given  a `.py` file with `def run(): return 0` and `if __name__ == "__main__": raise SystemExit(run())`
  When   `_test_link_problem` runs on that file
  Then   it returns ""

CASE-3 — a bash test_x() function and a bats @test case both pass
  Given  a `.sh` file with `test_backup_runs() { [ -f x ]; }` and a `.bats` file with `@test "restore drill" { run ./restore }`
  When   `_test_link_problem` runs on each file
  Then   both return ""

CASE-4 — a *.test.sh file with no test-shaped body still passes
  Given  a file named `backup-check.test.sh` whose only content is `./backup-check --dry-run || exit 1`
  When   `_test_link_problem` runs on that file
  Then   it returns "", recognized by filename alone

CASE-5 — a GoogleTest macro in a C++ file passes the check
  Given  a `.cpp` file containing `TEST_F(WidgetFixture, Stops) { ASSERT_EQ(0, stop()); }`
  When   `_test_link_problem` runs on that file
  Then   it returns ""

CASE-6 — a mock-only header or a call merely ending in test( fails the check
  Given  a `.h` file whose only macro is `MOCK_METHOD`, and a `.cpp` file calling `self_test(1)` and `MY_TEST(2)`
  When   `_test_link_problem` runs on each file
  Then   both return a string containing "no test function"


--------------------


---
id: REQ-TESTLINK-933
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v3.2
satisfies: [ARCH-TESTLINK-018]
---

# Reporting a broken link as a warning, never an error

## Description
> A broken `tested-by` link is a documentation problem, not proof the feature itself is
> broken — so it warns rather than blocking a commit. `--strict` promotes it to an error, but
> only for a `confirmed` requirement, so a draft-heavy corpus adopting `--strict` in CI does not
> suddenly start failing on links nobody has finished writing.

Every bullet below is binding.
- When a file is missing, unreadable, or holds no test function, the gate adds one warning.
- That warning names the requirement and the file.
- The check is warn-only. It never adds an error, and never changes whether the gate passes.
- Under `--strict` the warning becomes an error only for a confirmed requirement.
- The check stays silent on a well-formed corpus, so a green gate run gains no noise.

## Cases
CASE-1 — a broken tested-by link produces exactly one gate warning
  Given  a confirmed requirement whose `tested-by` names `tests/missing_test.py`, a path that does not exist
  When   `cmd_check` runs
  Then   its output carries exactly one warning line naming that broken link, adding no
         error — the gate's pass/fail stays unaffected

CASE-2 — the warning text names both the requirement id and the file
  Given  `REQ-A-001` whose `tested-by` names `tests/missing_test.py`, a path that does not exist
  When   `cmd_check` runs
  Then   its output contains both "REQ-A-001" and "tests/missing_test.py" in the same line

CASE-3 — strict promotion applies to confirmed, not to draft
  Given  one `draft` and one `confirmed` requirement, each with a `tested-by` link to a non-test file
  When   `cmd_check` runs with `strict=True` on each
  Then   the draft's gate still exits 0 while the confirmed one exits 1

CASE-4 — a valid tested-by link produces no test-link warning
  Given  a confirmed requirement whose `tested-by` file exists and contains `def test_it(): pass`
  When   `cmd_check` runs
  Then   its output contains no "tested-by" warning line for that requirement

--------------------


---
id: REQ-TESTLINK-1166
status: confirmed
level: code
layer: feature
owner: Alex
milestone: v8.36
satisfies: [ARCH-TESTLINK-018]
---

# Recognizing Kotlin, Java, C#, Swift and Scala tests

## Description
> The scan reads tags in these languages, so a `tested-by:` tag there becomes a link. While the
> check did not know how they declare a test, every such link warned on every gate, and a warning
> that is always there hides the next real one. Each marker is tied to its own file extension,
> because `test(` or `@Test` in prose or in another language says nothing.

Every bullet below is binding.
- In a `.kt`, `.kts` or `.java` file, a `@Test`, `@ParameterizedTest`, `@RepeatedTest`,
  `@TestFactory` or `@TestTemplate` annotation counts.
- In a `.cs` file, a `[Fact]`, `[Theory]`, `[Test]`, `[TestCase]`, `[TestCaseSource]`,
  `[TestMethod]` or `[DataTestMethod]` attribute counts.
- In a `.swift` file, a `func test...()` with no parameters or a `@Test` attribute counts.
- In a `.scala` file, a `test(`, `it(` or `property(` call or a `@Test` annotation counts.
- A marker counts only where it opens a line, after nothing but other annotations, attributes or
  Swift modifiers.
- A marker in a comment, or in a string that spans several lines, does not count.
- A marker in a file with any other extension does not count.

## Cases
CASE-1 — a JUnit annotation in Kotlin or Java passes the check
  Given  a `.kt` file with `@Test` above a function and a `.java` file with `@ParameterizedTest`
  When   `_test_link_problem` runs on each file
  Then   both return ""

CASE-2 — an xUnit, NUnit or MSTest attribute passes the check
  Given  three `.cs` files, one with `[Fact]`, one with `[TestCase(1)]` and one with `[TestMethod]`
  When   `_test_link_problem` runs on each file
  Then   all three return ""

CASE-3 — a Swift test function passes, a helper with parameters does not
  Given  a `.swift` file with `func testEmptyCart()` and another with only `func testCart(items: Int)`
  When   `_test_link_problem` runs on each file
  Then   the first returns "" and the second a string containing "no test function"

CASE-4 — a Scala test call passes the check
  Given  a `.scala` file containing `test("empty") { assert(true) }`
  When   `_test_link_problem` runs on that file
  Then   it returns ""

CASE-5 — an import, a comment or a similar name is not a test
  Given  a `.kt` file that imports `org.junit.Test`, holds a test between `/*` and `*/` and uses
         `@TestOnly`
  When   `_test_link_problem` runs on that file
  Then   it returns a string containing "no test function"

CASE-6 — a marker in another kind of file is not a test
  Given  a `.md` file with a line `@Test`
  When   `_test_link_problem` runs on that file
  Then   it returns a string containing "no test function"

CASE-7 — the gate is silent on a tagged JUnit file
  Given  a confirmed requirement whose `tested-by` file is a `.kt` file with a `@Test` function
  When   the gate runs
  Then   its output has no "contains no test function" warning

---
id: REQ-TESTLINK-1224
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-TESTLINK-018]
---

# Recognizing a test named by a sentence

## Description
> Kotest, Spek and ScalaTest name a test with a quoted sentence, not with an annotation. The
> sentence alone says nothing, because any code may open a block after a string, so each form
> asks for what stands around it.

Every bullet below is binding.
- In a `.kt` or `.kts` file, a Kotest or Spek spec class counts when a block opened by a quoted
  name follows it.
- In a `.scala` file, a quoted sentence followed by `in` counts, with or without a subject and
  `should`, `must` or `can` before it.

## Cases
CASE-1 — a Kotest or Spek spec passes the check, an empty one does not
  Given  a `.kt` file whose `StringSpec` class holds `"an empty cart is free" { }`, and another
         whose `StringSpec` class holds nothing
  When   `_test_link_problem` runs on each file
  Then   the first returns "" and the second a string containing "no test function"

CASE-2 — a ScalaTest sentence passes the check
  Given  a `.scala` file containing `"A cart" should "be empty" in { }`
  When   `_test_link_problem` runs on that file
  Then   it returns ""

--------------------


---
id: REQ-TESTLINK-1223
status: confirmed
level: code
layer: feature
owner: Alex
satisfies: [ARCH-TESTLINK-018]
---

# Recognizing a C test by the macro that registers it

## Description
> A C test is a plain function that a macro hands to the framework. The check knew only GoogleTest,
> so on a C program with 6 working test programs it gave 38 false warnings.

Every bullet below is binding.
- In a C or C++ file, a call to `RUN_TEST` (Unity), `START_TEST` (Check), `TEST_CASE` (Catch2,
  doctest), `cmocka_unit_test` or a longer name that starts so (cmocka), `UtTest_Add` or
  `UtTest_Setup` (NASA UtAssert) counts as a test.
- The same text in a comment, in a string or on a preprocessor line does not count.
- A call in a file with any other extension does not count.

## Cases
CASE-1 — each framework passes the check
  Given  a `.c` file for each of the six macros, and one that calls `cmocka_unit_test_setup`
  When   `_test_link_problem` runs on each file
  Then   all return ""

CASE-2 — the macro in another kind of file is not a test
  Given  the same texts in a `.md` file
  When   `_test_link_problem` runs on each file
  Then   each result contains "no test function"

CASE-3 — C code with no test still warns
  Given  a `.c` file calling `MY_RUN_TEST(1)`, two that name a macro only in a comment, and one that
         only defines `RUN_TEST`
  When   `_test_link_problem` runs on each file
  Then   each result contains "no test function"
