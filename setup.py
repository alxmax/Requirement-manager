# implements: REQ-SURFACE-1095
"""Puts the viewer template beside reqmap.py in the wheel, where the engine looks for it.

Everything else is in pyproject.toml, which cannot place a data file next to a
top-level module.
"""
import os
import shutil

from setuptools import setup
from setuptools.command.build_py import build_py


class BuildWithViewer(build_py):
    def run(self):
        super().run()
        if not self.editable_mode:
            shutil.copy(os.path.join("plugin-full", "scripts", "_map_viewer.html"),
                        self.build_lib)


setup(cmdclass={"build_py": BuildWithViewer})
