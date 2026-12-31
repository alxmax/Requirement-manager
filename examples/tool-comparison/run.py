"""Runs every planted edit through each tool, from a clean committed baseline.

    python examples/tool-comparison/run.py            # needs git, Node (npx), pytest and network
    python examples/tool-comparison/run.py --table    # only prints the table from results.json

Each tool works in its own temporary copy of the sample project. Nothing in this
repository is changed except results.json.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fixture  # noqa: E402
import mutations  # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
SCRIPTS = os.path.join(REPO, "plugin-full", "scripts")
CHECKWRIGHT = "0.115.0"
ENGINE = (sys.executable, "-X", "utf8", "scripts/reqmap.py")
# Checkwright's own rule that ties ids in code to ids in a spec, off by default.
ID_RULE = "".join(
    "CANON_KIT_RULE_ID_DECLARES[{0}] = {1}: (REQ-[A-Z]+-[0-9]+)\n"
    "CANON_KIT_RULE_ID_CITES[{0}] = ^- \\*\\*(REQ-[A-Z]+-[0-9]+)\\*\\*\n"
    "CANON_KIT_RULE_ID_FAMILY_DECLARE_GLOBS[{0}] = {2}/*.py\n"
    "CANON_KIT_RULE_ID_FAMILY_SPEC_GLOBS[{0}] = specs/*/spec.md\n".format(*row)
    for row in (("code", "implements", "src"), ("test", "verifies", "tests")))


def sh(d, *cmd, check=False):
    r = subprocess.run(cmd, cwd=d, capture_output=True, text=True, encoding="utf-8",
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    if check and r.returncode:
        raise SystemExit("{} failed:\n{}{}".format(" ".join(cmd), r.stdout, r.stderr))
    return r.returncode, r.stdout + r.stderr


def commit(d):
    sh(d, "git", "add", "-A")
    sh(d, "git", "commit", "-qm", "edit", "--no-verify")


def project(root, name):
    d = os.path.join(root, name)
    fixture.write(d)
    mutations.new(".gitignore", "__pycache__/\n.pytest_cache/\nrequirements/_map.*\n")(d)
    sh(d, "git", "init", "-q", "-b", "main", check=True)
    sh(d, "git", "config", "user.email", "t@example.com")
    sh(d, "git", "config", "user.name", "t")
    commit(d)
    return d


def with_engine(root, name, ref=None):
    """The sample with this checkout's engine, or with the one at tag `ref`."""
    d = project(root, name)
    if ref:
        tar = subprocess.run(["git", "archive", ref, "plugin-full/scripts/reqmap.py",
                              "plugin-full/scripts/reqmap_engine"], cwd=REPO,
                             capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "--strip-components=1", "-C", d], input=tar, check=True)
    else:
        shutil.copy(os.path.join(SCRIPTS, "reqmap.py"), os.path.join(d, "scripts"))
        shutil.copytree(os.path.join(SCRIPTS, "reqmap_engine"),
                        os.path.join(d, "scripts", "reqmap_engine"),
                        ignore=shutil.ignore_patterns("__pycache__"))
    mutations.new(".reqmapignore", "scripts/**\nspecs/**\n.specify/**\n")(d)
    sh(d, *ENGINE, "sync", check=True)
    commit(d)
    return d


def with_checkwright(root, name, profile, ids=False):
    d = project(root, name)
    sh(d, "npx", "-y", "checkwright@" + CHECKWRIGHT, "init", "--profile", profile,
       "--recipe", "speckit", check=True)
    if ids:
        with open(os.path.join(d, "scripts", "canon-config.knobs"), "a", encoding="utf-8") as f:
            f.write(ID_RULE)
        graph = sh(d, "./scripts/checkwright-gates", "--emit", "graph", check=True)[1]
        mutations.new("scripts/CHECK-GRAPH.html", graph)(d)
        commit(d)
    return d


def reqmap(d):
    """What `gate` prints and `gate --strict` blocks, before and after a `sync`."""
    def rules(out):
        return sorted(set(re.findall(r"^(?:WARN |ERROR) (RM\d+)", out, re.M)))
    rc, out = sh(d, *ENGINE, "gate")
    row = {"gate_blocks": rc != 0, "gate_prints": rules(out),
           "strict": sh(d, *ENGINE, "gate", "--strict")[0] != 0}
    sh(d, *ENGINE, "sync")
    commit(d)
    row["strict_after_sync"] = sh(d, *ENGINE, "gate", "--strict")[0] != 0
    return row


def checkwright(d):
    rc, out = sh(d, "./scripts/checkwright-gates", "--run")
    return {"blocks": rc != 0, "gates": sorted(set(re.findall(r"FAIL: (\S+)", out)))}


def trace(d):
    """spec-kit-trace is instructions for an AI agent. Its written rule is applied
    here as code: a literal REQ- token, in the spec and in the test files."""
    token, tests = re.compile(r"REQ-[A-Z0-9]+(?:-[A-Z0-9]+)*"), set()
    spec = set(token.findall(mutations.rd(d, ".specify/spec.md")))
    for name in os.listdir(os.path.join(d, "tests")):
        if name.endswith(".py"):
            tests |= set(token.findall(mutations.rd(d, "tests/" + name)))
    return {"gaps": sorted(spec - tests), "orphans": sorted(tests - spec)}


def pytest(d):
    return {"fails": sh(d, sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                        "tests")[0] != 0}


def measure():
    with tempfile.TemporaryDirectory() as root:
        now = with_engine(root, "now")
        tools = {"this checkout": (now, reqmap),
                 "v12.0.0": (with_engine(root, "v12", "v12.0.0"), reqmap),
                 "v11.2.2": (with_engine(root, "v11", "v11.2.2"), reqmap),
                 "checkwright recipe": (with_checkwright(root, "cwp", "prose"), checkwright),
                 "checkwright full, id rule": (with_checkwright(root, "cwf", "full", True),
                                               checkwright),
                 "spec-kit-trace": (now, trace), "pytest": (now, pytest)}

        def one(job):
            key, edit, tool = job
            base, judge = tools[tool]
            with tempfile.TemporaryDirectory() as tmp:
                d = os.path.join(tmp, "r")
                shutil.copytree(base, d, symlinks=True)
                if edit:
                    edit(d)
                    commit(d)
                return key, tool, judge(d)
        edits = [("BASE", None)] + [(m[0], m[3]) for m in mutations.M + mutations.H]
        out = {}
        with ThreadPoolExecutor(6) as pool:
            for key, tool, row in pool.map(one, [(k, e, t) for k, e in edits for t in tools]):
                out.setdefault(key, {})[tool] = row
    return out


COLUMNS = (
    ("this checkout, `--strict`", lambda r: r["this checkout"]["strict"]),
    ("this checkout, after `sync`", lambda r: r["this checkout"]["strict_after_sync"]),
    ("v12.0.0, `--strict`", lambda r: r["v12.0.0"]["strict"]),
    ("v12.0.0, after `sync`", lambda r: r["v12.0.0"]["strict_after_sync"]),
    ("v11.2.2, after `sync`", lambda r: r["v11.2.2"]["strict_after_sync"]),
    ("Checkwright, Spec Kit recipe", lambda r: r["checkwright recipe"]["blocks"]),
    ("Checkwright, full with id rule", lambda r: r["checkwright full, id rule"]["blocks"]),
    ("spec-kit-trace", lambda r: bool(r["spec-kit-trace"]["gaps"] + r["spec-kit-trace"]["orphans"])),
    ("the tests alone", lambda r: r["pytest"]["fails"]))
KINDS = (("code", "Code changed, requirement not"), ("spec", "Requirement changed, code not"),
         ("link", "Requirement, code and test no longer linked"),
         ("test", "Test no longer proves anything"), ("doc", "Documents contradict the project"),
         ("harmless", "Harmless edits (a report is a false alarm)"))


def table(results):
    kind = {m[0]: m[1] for m in mutations.M + mutations.H}
    total = Counter(kind.values())
    if any(seen(results["BASE"]) for _n, seen in COLUMNS):
        raise SystemExit("a tool reports the clean project: the numbers mean nothing")
    lines = ["| | " + " | ".join(label for _k, label in KINDS) + " |",
             "|---|" + "---:|" * len(KINDS)]
    for name, seen in COLUMNS:
        hits = Counter(kind[k] for k, r in results.items() if k != "BASE" and seen(r))
        lines.append("| {} | {} |".format(name, " | ".join(
            "{}/{}".format(hits[k], total[k]) for k, _label in KINDS)))
    return "\n".join(lines)


if __name__ == "__main__":
    path = os.path.join(HERE, "results.json")
    if "--table" not in sys.argv:
        found = measure()
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(found, f, indent=1, sort_keys=True)
            f.write("\n")
    with open(path, encoding="utf-8") as f:
        print(table(json.load(f)))
