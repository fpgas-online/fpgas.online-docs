#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The Fomu EVT board figure is what its make_figure.py writes, and its numbers are those of the key on the page.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import importlib.util
import math
import re
import unittest
from itertools import combinations
from pathlib import Path

OVERVIEW = Path(__file__).resolve().parent.parent / "docs" / "boards" / "fomu-evt" / "overview"
FIGURE = OVERVIEW / "board-figure"


def load():
    spec = importlib.util.spec_from_file_location("fomu_board_figure", FIGURE / "make_figure.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FomuBoardFigure(unittest.TestCase):
    def setUp(self):
        self.figure = load()

    def test_the_files_are_what_the_script_writes(self):
        written = self.figure.files()
        self.assertEqual({p.name for p in FIGURE.glob("*.svg")}, set(written))
        for name, contents in written.items():
            self.assertEqual((FIGURE / name).read_text(), contents, f"{name}: run make_figure.py")

    def test_the_files_load_nothing_and_are_small(self):
        for name, contents in self.figure.files().items():
            self.assertNotRegex(contents, r"href|<image|<style|@import|url\((?!#)", name)
            self.assertLess(len(contents), 100_000, name)

    def test_the_key_has_a_row_for_every_number_and_no_other(self):
        page = (OVERVIEW / "board.md").read_text()
        rows = [int(n) for n in re.findall(r"^\| (\d+) +\|", page, re.M)]
        numbers = set().union(*self.figure.CALLOUTS.values())
        self.assertEqual(rows, sorted(numbers))

    def test_a_number_is_the_same_part_in_both_views(self):
        above, below = self.figure.CALLOUTS["above"], self.figure.CALLOUTS["below"]
        for number in set(above) & set(below) - {12}:  # 12 is the pair of supply pads, one on each side
            self.assertEqual(above[number][0], below[number][0], number)

    def test_the_discs_are_on_the_sheet_and_clear_of_each_other(self):
        f = self.figure
        for side in f.CALLOUTS:
            discs = f.discs(side)
            for number, (x, y) in discs.items():
                self.assertTrue(f.RADIUS < x < f.WIDTH - f.RADIUS and f.RADIUS < y < f.HEIGHT - f.RADIUS, (side, number))
            for (a, at), (b, bt) in combinations(discs.items(), 2):
                self.assertGreater(math.dist(at, bt), 2 * f.RADIUS + 2, (side, a, b))


if __name__ == "__main__":
    unittest.main()
