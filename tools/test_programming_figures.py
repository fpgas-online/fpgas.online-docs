#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The programming figures are what docs/boards/programming-figures/make_figures.py writes, and their text fits.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import importlib.util
import unittest
from pathlib import Path

FIGURES = Path(__file__).resolve().parent.parent / "docs" / "boards" / "programming-figures"


def load():
    spec = importlib.util.spec_from_file_location("programming_figures", FIGURES / "make_figures.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ProgrammingFigures(unittest.TestCase):
    def setUp(self):
        self.figures = load()

    def test_the_files_are_what_the_script_writes(self):
        written = self.figures.files()
        self.assertEqual({p.name for p in FIGURES.glob("*.svg")}, set(written))
        for name, contents in written.items():
            self.assertEqual((FIGURES / name).read_text(), contents, f"{name}: run make_figures.py")

    def test_every_line_fits_its_box(self):
        f = self.figures
        for board, (headings, rows) in f.BOARDS.items():
            for row in rows:
                for (_, width), box in zip(f.columns(row), row):
                    for i, words in enumerate(box):
                        size, share = (f.BIG, f.BOLD_SHARE) if i == 0 else (f.SMALL, f.PLAIN_SHARE)
                        self.assertLess(len(words) * size * share, width - 10, f"{board}: {words!r} is too long")
            if headings:
                for (_, width), words in zip(f.columns(headings), headings):
                    self.assertLess(len(words) * (f.SMALL - 1) * f.BOLD_SHARE, width + f.GAP, f"{board}: {words!r} is too long")

    def test_every_board_has_the_four_rows(self):
        for board, (_, rows) in self.figures.BOARDS.items():
            self.assertEqual(len(rows), len(self.figures.ROWS), board)


if __name__ == "__main__":
    unittest.main()
