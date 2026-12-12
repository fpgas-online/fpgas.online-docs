#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The figures of the Tiny Tapeout demo boards are what their make_figures.py writes, each has the key of its page, and
a breakout lies where its plugs are over the sockets of the demo board.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import importlib.util
import re
import unittest
from pathlib import Path

import board_figure as bf

BOARDS = Path(__file__).resolve().parent.parent / "docs" / "boards"
FOLDER = BOARDS / "tt-asic" / "overview" / "board-figure"


def load():
    spec = importlib.util.spec_from_file_location("tt_board_figures", FOLDER / "make_figures.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TinyTapeoutBoardFigures(unittest.TestCase):
    def setUp(self):
        self.figures = load()

    def test_the_files_are_what_the_script_writes(self):
        written = self.figures.files()
        found = {str(p.relative_to(BOARDS)) for p in BOARDS.glob("tt-*/overview/board-figure/*.svg")}
        self.assertEqual(found, set(written))
        for path, contents in written.items():
            self.assertEqual((BOARDS / path).read_text(), contents, f"{path}: run make_figures.py")

    def test_the_files_load_nothing_and_are_small(self):
        for path, contents in self.figures.files().items():
            self.assertNotRegex(contents, r"href|<image|<style|@import|url\(", path)
            self.assertLess(len(contents), 150_000, path)

    def test_the_key_under_a_figure_has_a_row_for_every_letter_and_no_other(self):
        for name, figure in self.figures.FIGURES.items():
            page = (BOARDS / name).parent.parent / "board.md"
            after = page.read_text().split(f"board-figure/{Path(name).name}-dark.svg", 1)[1]
            table = re.search(r"^\| Letter .*?\n\n", after, re.M | re.S).group()
            letters = re.findall(r"^\| ([A-Z]) +\|", table, re.M)
            self.assertEqual(letters, sorted(figure["marks"] | figure["under"]), name)

    def test_a_letter_is_the_same_part_of_the_demo_board_in_every_figure(self):
        for name, figure in self.figures.FIGURES.items():
            for letter, mark in self.figures.DEMO.items():
                self.assertEqual(figure["marks"][letter][0], mark[0], name)

    def test_the_discs_are_on_the_sheet_and_clear_of_each_other(self):
        f = self.figures
        for name, figure in f.FIGURES.items():
            views = [(f.view(f.WITH), figure["marks"]), (f.view(f.WITHOUT), figure["under"])]
            self.assertEqual(bf.misplaced(f.WIDTH, f.HEIGHT, views), [], name)

    def test_a_breakout_lies_inside_the_place_printed_for_it(self):
        place = [(87, 24), (137, 74.5)]  # BREAKOUT on demo board v3.2; the breakouts are up to 0.2 mm wider
        for name, (dx, dy) in self.figures.PLACES.items():
            xs, ys = zip(*self.figures.read(name)["outline"])
            self.assertGreaterEqual(min(xs) + dx, place[0][0] - 0.2, name)
            self.assertLessEqual(max(xs) + dx, place[1][0] + 0.25, name)
            self.assertGreaterEqual(min(ys) + dy, place[0][1] - 0.2, name)
            self.assertLessEqual(max(ys) + dy, place[1][1] + 0.2, name)


if __name__ == "__main__":
    unittest.main()
