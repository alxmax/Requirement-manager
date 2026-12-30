"""Which files the design review reads: the program files of a folder, without
tests, ignored paths and copied requirement engines."""
# implements: REQ-DESIGN-1225
import fnmatch
import os
import re
import subprocess

EXTS = (".py", ".js", ".ts", ".tsx", ".jsx", ".c", ".cc", ".cpp", ".h", ".hpp",
        ".java", ".go", ".rs", ".mjs", ".cjs", ".mts", ".cts", ".vue", ".svelte",
        ".cs", ".php", ".rb", ".kt", ".kts", ".swift", ".scala", ".ex", ".exs",
        ".dart")
_SKIP_DIRS = {".git", "node_modules", "__pycache__"}
_TEST_DIRS = {"test", "tests", "spec", "specs", "__tests__", "testing", "smoke",
              "e2e", "unittest", "unittests", "unit_test", "unit_tests"}
_TEST_NAME_RE = re.compile(
    r"^test_|_(?:test|spec)\.\w+$|_(?:tests|unittest)\.\w+$|\.(?:test|spec|e2e)\.\w+$")
_C_TEST_RE = re.compile(
    r'^\s*#\s*include\s*[<"](?:gtest/|gmock/|CppUTest/|CppUTestExt/|catch2/|'
    r'catch\.hpp|boost/test/|unity\.h|unity_fixture\.h|cmocka\.h|doctest/|doctest\.h)',
    re.M)


def _ignored(root):
    """The `.reqmapignore` patterns: under `requirements/` first, then at the root."""
    for base in (os.path.join(root, "requirements"), root):
        try:
            with open(os.path.join(base, ".reqmapignore"), encoding="utf-8-sig") as f:
                lines = [line.strip() for line in f]
        except (OSError, UnicodeDecodeError):
            continue
        return [p for p in lines if p and not p.startswith("#")]
    return []


def _listed(root):
    """Paths under `root`: git's list, so `.gitignore` counts, or a plain walk."""
    try:
        out = subprocess.run(
            ["git", "-c", "core.quotepath=off", "ls-files", "-co",
             "--exclude-standard", "-z"],
            cwd=root, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=60)
        if out.returncode == 0:
            return sorted(set(out.stdout.decode("utf-8", "replace").split("\0")) - {""})
    except (OSError, subprocess.SubprocessError):
        pass
    found = []
    for here, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in _SKIP_DIRS]
        found += [os.path.relpath(os.path.join(here, f), root).replace(os.sep, "/")
                  for f in files]
    return sorted(found)


def is_test(rel, src):
    """Test code by folder, by name, or for C and C++ by the framework it includes."""
    parts = rel.split("/")
    return (any(p.lower() in _TEST_DIRS for p in parts[:-1])
            or bool(_TEST_NAME_RE.search(parts[-1]))
            or (rel.lower().endswith((".c", ".h", ".cc", ".cpp", ".hpp"))
                and bool(_C_TEST_RE.search(src[:16384]))))


def program_files(root):
    """Yield (path from `root`, text) for each program file to review."""
    patterns = _ignored(root)
    paths = [p for p in _listed(root) if p.lower().endswith(EXTS)
             and not _SKIP_DIRS & set(p.split("/"))]
    # a copied engine is not this repository's code; its own source is
    own = os.path.isfile(os.path.join(root, "plugin-full", ".claude-plugin", "plugin.json"))
    copies = () if own else tuple(
        p[:-len("reqmap.py")] for p in paths if p.split("/")[-1] == "reqmap.py")
    for rel in paths:
        if any(fnmatch.fnmatchcase(rel, p) for p in patterns):
            continue
        if any(rel == c + "reqmap.py" or rel.startswith(c + "reqmap_engine/") for c in copies):
            continue
        try:
            with open(os.path.join(root, rel), encoding="utf-8-sig", errors="ignore") as f:
                src = f.read()
        except OSError:
            continue
        if not is_test(rel, src):
            yield rel, src
