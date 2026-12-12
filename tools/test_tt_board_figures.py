#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The figures of the Tiny Tapeout demo boards are what their make_figures.py writes, each has the key of its page,
its sockets and switches are the ones that the nets of the layout say, and a breakout lies where its plugs are over the
sockets of the demo board.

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

    def test_each_pmod_disc_is_at_the_socket_that_carries_its_signals(self):
        f = self.figures
        for name, figure in f.FIGURES.items():
            page = ((BOARDS / name).parent.parent / "board.md").read_text()
            board = f.read(figure["demo"])
            sockets = {p: part for p, part in board["parts"].items() if p in ("J11", "J12", "J13")}
            words = {row[0]: row[1:3] for row in board["printed words"] if row[2] > 80}  # printed above the sockets
            for letter, printed, signal in (("G", "INPUT", "ui_in"), ("H", "BIDIR", "uio"), ("J", "OUTPUT", "uo_out")):
                part, (x, _), _ = figure["marks"][letter]
                nearest = min(sockets.values(), key=lambda s: abs(bf.middle(s["body"])[0] - x))
                nets = {net for _, net, _, _ in nearest["nets"]} - {"GND", "+3V3"}
                self.assertEqual(nets, {f"{signal}{n}" for n in range(8)}, f"{name} {letter}")
                self.assertEqual(part, printed)
                self.assertRegex(page, rf"\n\| {letter} +\| PMOD socket \*\*{printed}\*\* \| Carries `{signal}`")
                for word in (printed, signal):
                    closest = min(sockets.values(), key=lambda s: abs(bf.middle(s["body"])[0] - words[word][0]))
                    self.assertIs(closest, nearest, f"{name}: {word} is printed at another socket")

    def test_the_ring_is_on_pin_1_at_the_right_end_of_the_upper_row(self):
        f = self.figures
        written = f.files()
        for name, figure in f.FIGURES.items():
            parts = f.read(figure["demo"])["parts"]
            for socket in ("J11", "J12", "J13"):
                ((x, y),) = [(x, y) for pad, _, x, y in parts[socket]["nets"] if pad == "1"]
                self.assertEqual(y, min(row[3] for row in parts[socket]["nets"]), "pin 1 is in the upper row")
                self.assertEqual(x, max(row[2] for row in parts[socket]["nets"]), "pin 1 is at the right end")
                for top in (f.WITH, f.WITHOUT):
                    ring = f.view(top).circle((x, y), 5.6, "none").removesuffix("/>")
                    self.assertIn(ring, written[f"{name}.svg"], f"{name} {socket}")

    def test_the_number_at_a_dip_switch_is_that_of_its_input(self):
        f = self.figures
        for demo in {figure["demo"] for figure in f.FIGURES.values()}:
            board = f.read(demo)
            left = min(x for x, _ in board["parts"]["SW1"]["body"])
            digits = {text: y for text, x, y, *_ in board["printed words"] if text.isdigit() and x < left}
            inputs = {net[-1]: y for _, net, _, y in board["parts"]["SW1"]["nets"] if net.startswith("ui_in")}
            self.assertEqual(set(digits), set("01234567"))
            for digit, y in digits.items():
                self.assertLess(abs(inputs[digit] - y), 0.5, f"{demo}: switch {digit}")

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
