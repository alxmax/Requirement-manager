"""Adoption: the verb freeze, an outside repo.

Part of the `test_reqmap` suite — run it through the aggregator
(`python scripts/test_reqmap.py`), or on its own with
`python -m unittest test_reqmap_adopt`.
"""
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reqmap as R


def _root():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.dirname(os.path.dirname(here))


def _engine():
    return os.path.join(_root(), "plugin-full", "scripts", "reqmap.py")


def _run(cwd, *args):
    return subprocess.run(
        [sys.executable, "-X", "utf8", _engine(), *args],
        cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        universal_newlines=True, encoding="utf-8", timeout=60)


def _git(cwd, *args):
    subprocess.run(["git", "-C", cwd, *args], check=True,
                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def _init_repo(path):
    _git(path, "init")
    _git(path, "config", "user.email", "test@test.com")
    _git(path, "config", "user.name", "Test")


def _commit(path, message):
    _git(path, "add", "-A")
    _git(path, "commit", "-m", message)


class OutsideRepo(unittest.TestCase):  # tested-by: REQ-EXTREPO-1094 @unit
    # tested-by: ARCH-ADOPT-075 @integration
    def _copy(self):
        src = os.path.join(_root(), "examples", "hello-drift")
        path = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, path, True)
        dest = os.path.join(path, "hello-drift")
        shutil.copytree(src, dest)
        return path, dest

    def test_a_copied_hello_drift_still_shows_drift(self):
        # verifies: REQ-EXTREPO-1094#CASE-1
        # verifies: ARCH-ADOPT-075#CASE-1
        _, dest = self._copy()
        done = _run(dest, "gate")
        self.assertEqual(0, done.returncode, done.stderr)
        self.assertIn("RM018", done.stdout)
        self.assertIn("HELLO-GREET-001", done.stdout)

    def test_strict_fails_the_copy_on_its_drift(self):
        # verifies: REQ-EXTREPO-1094#CASE-2
        _, dest = self._copy()
        done = _run(dest, "gate", "--strict")
        self.assertEqual(1, done.returncode, done.stdout)
        self.assertIn("HELLO-GREET-001", done.stdout)

    def test_root_reaches_the_copy_from_another_directory(self):
        # verifies: REQ-EXTREPO-1094#CASE-3
        parent, dest = self._copy()
        done = _run(parent, "gate", "--root", dest)
        self.assertEqual(0, done.returncode, done.stderr)
        self.assertIn("RM018", done.stdout)
        self.assertIn("HELLO-GREET-001", done.stdout)


class Surface(unittest.TestCase):  # tested-by: REQ-SURFACE-1095 @unit
    def test_the_verbs_are_the_six(self):
        # verifies: REQ-SURFACE-1095#CASE-1
        # verifies: ARCH-ADOPT-075#CASE-2
        self.assertEqual(
            {"init", "gate", "sync", "clarify", "ask", "mcp"},
            set(R.COMMANDS))

    def _pyproject(self):
        with open(os.path.join(_root(), "pyproject.toml"),
                  encoding="utf-8") as handle:
            return handle.read()

    def test_the_package_metadata_names_requirement_manager(self):
        # verifies: REQ-SURFACE-1095#CASE-2
        # verifies: ARCH-ADOPT-075#CASE-2
        text = self._pyproject()
        self.assertIn('name = "requirement-manager"', text)
        self.assertIn('requires-python = ">=3.9"', text)
        self.assertIn("reqmap:_run_cli", text)
        self.assertTrue(callable(R._run_cli))

    def test_the_package_licence_is_apache(self):
        # verifies: REQ-SURFACE-1095#CASE-3
        self.assertIn('license = "Apache-2.0"', self._pyproject())

    def test_the_wheel_carries_the_viewer(self):
        # verifies: REQ-SURFACE-1095#CASE-4
        # setuptools is not in every Python CI runs, so a stand-in plays its part.
        class FakeBuildPy:
            editable_mode = False

            def run(self):
                pass

        given = {}
        fakes = {name: types.ModuleType(name) for name in (
            "setuptools", "setuptools.command", "setuptools.command.build_py")}
        fakes["setuptools"].setup = given.update
        fakes["setuptools.command.build_py"].build_py = FakeBuildPy
        before = os.getcwd()
        with tempfile.TemporaryDirectory() as out:
            os.chdir(_root())
            try:
                with mock.patch.dict(sys.modules, fakes):
                    runpy.run_path("setup.py")
                command = given["cmdclass"]["build_py"]()
                command.build_lib = out
                command.run()
            finally:
                os.chdir(before)
            self.assertEqual(["_map_viewer.html"], os.listdir(out))
