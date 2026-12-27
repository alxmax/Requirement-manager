"""Behaviour tests for the shell the repo ships: hooks, cache sync, release steps.

Stdlib unittest, run from the repo root:
    python -X utf8 scripts/test_hooks_release.py
Each test runs the real script (or the real `run:` block out of ci.yml) in a
temporary directory, with HOME redirected and only local git repositories.
The shell tests are skipped on Windows, where `bash` on PATH may be WSL's.
"""
# tested-by: ARCH-SELFGATE-039 @integration  # tested-by: ARCH-CHECK-006 @integration
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHIPPED_HOOK = ROOT / "plugin-full" / "hooks" / "pre-commit"
DEV_HOOK = ROOT / ".githooks" / "pre-commit"


def _write(path, text, mode=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    if mode:
        path.chmod(mode)


def _run_block(step_name):
    """(run script, shell name or None) of one named step in ci.yml."""
    text = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    step = text.split("- name: " + step_name + "\n", 1)[1]
    step = re.split(r"^      - |^  [\w-]+:$", step, maxsplit=1, flags=re.M)[0]
    shell = re.search(r"^        shell: (\w+)$", step, flags=re.M)
    body = step.split("run: |\n", 1)[1]
    return textwrap.dedent(body), shell.group(1) if shell else None


def _actions_bash(shell):
    """The command line GitHub runs a Linux step with."""
    if shell == "bash":
        return ["bash", "--noprofile", "--norc", "-eo", "pipefail"]
    return ["bash", "-e"]


@unittest.skipIf(os.name == "nt", "POSIX shell behaviour")
class Shell(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, str(self.tmp), ignore_errors=True)
        self.bin = self.tmp / "bin"
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith("GIT_") and k != "CLAUDE_CONFIG_DIR"}
        self.env.update(HOME=str(self.tmp / "home"), GIT_CONFIG_NOSYSTEM="1",
                        PATH=str(self.bin) + os.pathsep + os.environ["PATH"])
        (self.tmp / "home").mkdir()
        self._tool("python", 'exec "{}" "$@"'.format(sys.executable))
        self._tool("python3", 'exec "{}" "$@"'.format(sys.executable))

    def _tool(self, name, body):
        _write(self.bin / name, "#!/bin/sh\n" + body + "\n", 0o755)

    def _store_alias(self):
        """The Microsoft Store alias: on PATH, but not a Python."""
        self._tool("python3", "echo 'Python was not found' >&2\nexit 49")

    def _sh(self, args, cwd):
        return subprocess.run(args, cwd=str(cwd), env=self.env, capture_output=True,
                              text=True, encoding="utf-8")

    def _git(self, cwd, *args):
        out = self._sh(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                        "-c", "init.defaultBranch=main"] + list(args), cwd)
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout.strip()

    def _repo(self, files, name="repo"):
        repo = self.tmp / name
        repo.mkdir()
        self._git(repo, "init", "-q")
        for rel, text in files.items():
            _write(repo / rel, text)
        self._git(repo, "add", ".")
        self._git(repo, "commit", "-qm", "base")
        return repo


class ShippedHook(Shell):
    FILES = {"scripts/reqmap.py": "print('gate ran')\n", "src/a.py": "x = 1\n",
             "requirements/_map.json": "{}\n"}

    def test_store_alias_does_not_block(self):  # verifies: ARCH-CHECK-006#CASE-7
        repo = self._repo(self.FILES)
        self._store_alias()
        out = self._sh(["sh", str(SHIPPED_HOOK)], repo)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("gate ran", out.stdout)

    def test_unstaged_changes_are_named(self):  # verifies: ARCH-CHECK-006#CASE-7
        repo = self._repo(self.FILES)
        _write(repo / "src/a.py", "x = 2\n")
        _write(repo / "requirements/_map.json", '{"n": 1}\n')
        before = self._git(repo, "diff", "--cached")
        out = self._sh(["sh", str(SHIPPED_HOOK)], repo)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("gate read the working tree", out.stderr)
        self.assertLess(out.stderr.index("requirements/_map.json"),
                        out.stderr.index("src/a.py"))
        self.assertEqual(self._git(repo, "diff", "--cached"), before)
        self.assertEqual((repo / "src/a.py").read_text(), "x = 2\n")
        self.assertEqual(self._git(repo, "stash", "list"), "")

    def test_clean_tree_is_silent(self):  # verifies: ARCH-CHECK-006#CASE-7
        repo = self._repo(self.FILES)
        _write(repo / "src/a.py", "x = 2\n")
        self._git(repo, "add", "src/a.py")
        out = self._sh(["sh", str(SHIPPED_HOOK)], repo)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stderr, "")


class DevHook(Shell):
    def test_store_alias_does_not_block(self):  # verifies: REQ-SELFGATE-1070#CASE-4
        names = re.findall(r"(?:scripts|plugin-full/scripts)/\w+\.py",
                           DEV_HOOK.read_text(encoding="utf-8"))
        repo = self._repo({n: "pass\n" for n in names})
        self._store_alias()
        out = self._sh(["sh", str(DEV_HOOK)], repo)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)

    def test_each_failing_check_refuses_the_commit(self):  # verifies: REQ-SELFGATE-1070#CASE-2
        names = re.findall(r"(?:scripts|plugin-full/scripts)/\w+\.py",
                           DEV_HOOK.read_text(encoding="utf-8"))
        ran = "open('ran.txt', 'a').write(__file__ + '\\n')\n"
        repo = self._repo({n: ran for n in names})
        for i, name in enumerate(dict.fromkeys(names)):
            _write(repo / name, ran + "raise SystemExit(3)\n")
            _write(repo / "ran.txt", "")
            out = self._sh(["sh", str(DEV_HOOK)], repo)
            self.assertEqual(out.returncode, 1, name)
            self.assertEqual(len((repo / "ran.txt").read_text().splitlines()), i + 1, name)
            _write(repo / name, ran)

    def test_only_a_push_to_main_is_refused(self):  # verifies: REQ-SELFGATE-1070#CASE-3
        for refs, code in (("main",), 1), (("master",), 1), (("feat/x", "main"), 1), \
                (("feat/x", "maintenance", "feat/main"), 0), ((), 0):
            text = "".join("refs/heads/a 1 refs/heads/{} 0\n".format(r) for r in refs)
            out = subprocess.run(["bash", str(ROOT / ".githooks" / "pre-push"), "origin", "url"],
                                 input=text, env=self.env, capture_output=True, text=True,
                                 encoding="utf-8")
            self.assertEqual(out.returncode, code, refs)


class CacheSync(Shell):
    NEW = 'MAP_ENGINE_VERSION = "2999-01-01"\n'

    def _run(self, *args):
        out = self._sh(["bash", str(ROOT / "sync_reqmap.sh")] + [str(a) for a in args], self.tmp)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        return out.stdout

    def _consumer(self, name, engine):
        repo = self.tmp / name
        _write(repo / "scripts/reqmap.py", engine)
        return repo

    def test_no_engine_and_no_viewer_are_not_seeded(self):  # verifies: REQ-SELFGATE-1072#CASE-2
        # verifies: REQ-SELFGATE-1072#CASE-3
        bare = self.tmp / "bare"
        bare.mkdir()
        has = self._consumer("has", "print('{\"findings\": []}')\n")
        out = self._run(bare, has)
        self.assertIn("plugin cache not found at " + str(self.tmp / "home"), out)
        self.assertIn("no vendored reqmap.py under " + str(bare), out)
        self.assertEqual(list(bare.iterdir()), [])
        self.assertTrue((has / "scripts/reqmap_engine").is_dir())
        self.assertFalse((has / "scripts/_map_viewer.html").exists())

    def test_a_newer_engine_is_left_alone(self):  # verifies: REQ-SELFGATE-1072#CASE-5
        repo = self._consumer("newer", self.NEW)
        cache = (self.tmp / "home/.claude/plugins/cache/requirement-manager"
                 / "requirement-manager-full/99.0.0/scripts/reqmap.py")
        _write(cache, self.NEW)
        self.assertEqual(self._run(repo).count("2999-01-01, newer than"), 2)
        for engine in (cache, repo / "scripts/reqmap.py"):
            self.assertEqual(engine.read_text(), self.NEW)
            self.assertFalse((engine.parent / "reqmap_engine").exists())
        self._run("--force", repo)
        for engine in (cache, repo / "scripts/reqmap.py"):
            self.assertNotEqual(engine.read_text(), self.NEW)

    def test_drift_is_named_and_not_synced(self):  # verifies: REQ-SELFGATE-1072#CASE-6
        found = '{"findings": [{"rule": "RM018", "rid": "AB-CD-001"}]}'
        for engine, why in ("print('{}')\n".format(found), "drift on: AB-CD-001"), \
                ("raise SystemExit(2)\n", "could not be read"):
            repo = self._consumer("drifted", engine)
            out = self._run(repo)
            self.assertIn(why, out)
            self.assertIn("sync NOT run", out)
            self.assertNotEqual((repo / "scripts/reqmap.py").read_text(), engine)
            self.assertFalse((repo / "requirements").exists())

    def _sync(self, rel, suffix=""):
        consumer = self.tmp / "consumer"
        _write(consumer / rel, "import sys\nprint('{\"findings\": []}')\n")
        out = self._sh(["bash", str(ROOT / "sync_reqmap.sh"), str(consumer) + suffix],
                       self.tmp)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertTrue(out.stdout.rstrip().endswith("done."), out.stdout)
        self.assertTrue((consumer / rel).parent.joinpath("reqmap_engine").is_dir())

    def test_store_alias(self):  # verifies: REQ-SELFGATE-1072#CASE-7
        self._store_alias()
        self._sync("scripts/reqmap.py")

    def test_trailing_slash_off_path(self):  # verifies: REQ-SELFGATE-1072#CASE-4
        self._sync("tools/reqmap.py", "/")


class ReleaseSteps(Shell):
    RELEASE = "Release plugin.json version if untagged"
    ALIAS = "Move the action's major-alias tag onto the released commit"

    def test_over_budget_cuts_no_release(self):  # verifies: REQ-SELFGATE-916#CASE-5
        repo = self._repo({
            "plugin-full/.claude-plugin/plugin.json": '{"version": "8.0.0"}\n',
            "scripts/check_engine_budget.py": "raise SystemExit(1)\n",
            "scripts/changelog_notes.py": "print('notes')\n"})
        self._tool("gh", '[ "$2" = view ] && exit 1\ntouch "{}"'.format(self.tmp / "cut"))
        script, shell = _run_block(self.RELEASE)
        _write(self.tmp / "step.sh", script)
        self.env.update(GITHUB_STEP_SUMMARY=str(self.tmp / "summary"), GITHUB_SHA="HEAD")
        out = self._sh(_actions_bash(shell) + [str(self.tmp / "step.sh")], repo)
        self.assertNotEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertFalse((self.tmp / "cut").exists())

    def _remote(self):
        """A bare origin with v8.0.0 and v8.1.0 on two commits."""
        def manifest(v):
            return '{{"version": "{}"}}\n'.format(v)
        work = self._repo({"plugin-full/.claude-plugin/plugin.json": manifest("8.0.0"),
                           "check/action.yml": "# uses: x/requirement-manager/check@v8\n"})
        self._git(work, "tag", "v8.0.0")
        _write(work / "plugin-full/.claude-plugin/plugin.json", manifest("8.1.0"))
        self._git(work, "commit", "-qam", "next")
        self._git(work, "tag", "-a", "v8.1.0", "-m", "v8.1.0")
        self._git(self.tmp, "clone", "-q", "--bare", str(work), "origin.git")
        return self.tmp / "origin.git"

    def _move(self, origin, ref):
        """Run the alias step in a fresh clone checked out at `ref`."""
        clone = self.tmp / ("run-" + ref)
        self._git(self.tmp, "clone", "-q", str(origin), str(clone))
        self._git(clone, "checkout", "-q", ref)
        script, shell = _run_block(self.ALIAS)
        _write(self.tmp / "step.sh", script)
        self.env["GITHUB_STEP_SUMMARY"] = str(self.tmp / "summary")
        out = self._sh(_actions_bash(shell) + [str(self.tmp / "step.sh")], clone)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        return self._git(origin, "rev-list", "-n", "1", "v8")

    def test_alias_is_created_and_moves_forward(self):  # verifies: REQ-SELFGATE-916#CASE-3
        origin = self._remote()
        old = self._git(origin, "rev-list", "-n", "1", "v8.0.0")
        new = self._git(origin, "rev-list", "-n", "1", "v8.1.0")
        self.assertEqual(self._move(origin, "v8.0.0"), old)
        self.assertEqual(self._move(origin, "v8.1.0"), new)

    def test_alias_never_moves_back(self):  # verifies: REQ-SELFGATE-916#CASE-6
        origin = self._remote()
        self._git(origin, "tag", "v8", "v8.1.0")
        new = self._git(origin, "rev-list", "-n", "1", "v8.1.0")
        self.assertEqual(self._move(origin, "v8.0.0"), new)


class PlainCli(Shell):
    def test_documented_copy_runs(self):  # verifies: REQ-SELFGATE-990#CASE-7
        text = (ROOT / "docs" / "integrations.md").read_text(encoding="utf-8")
        block = text.split("### Plain CLI", 1)[1].split("```bash\n", 1)[1].split("```", 1)[0]
        copy = block.split("# then", 1)[0]
        copy = copy.replace("/path/to/plugin-full", str(ROOT / "plugin-full"))
        target = self.tmp / "target"
        target.mkdir()
        out = self._sh(["sh", "-ec", copy], target)
        self.assertEqual(out.returncode, 0, out.stderr)
        out = self._sh([sys.executable, "scripts/reqmap.py", "--help"], target)
        self.assertEqual(out.returncode, 0, out.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
