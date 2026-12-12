#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The figure of the smallest site is what its make_figure.py writes.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import importlib.util
import unittest
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent / "docs" / "setup" / "new-site-figure"


def load():
    spec = importlib.util.spec_from_file_location("new_site_figure", FOLDER / "make_figure.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class SmallestSite(unittest.TestCase):
    def test_the_files_are_what_the_script_writes(self):
        written = load().files()
        self.assertEqual({p.name for p in FOLDER.glob("*.svg")}, set(written))
        for name, contents in written.items():
            self.assertEqual((FOLDER / name).read_text(), contents, f"{name}: run make_figure.py")


if __name__ == "__main__":
    unittest.main()
