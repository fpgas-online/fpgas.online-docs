#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The NeTV2 board figure is what its make_figure.py writes, and its letters are those of the key on the page.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import importlib.util
import re
import unittest
from pathlib import Path

import board_figure

OVERVIEW = Path(__file__).resolve().parent.parent / "docs" / "boards" / "netv2" / "overview"
FIGURE = OVERVIEW / "board-figure"


def load():
    spec = importlib.util.spec_from_file_location("netv2_board_figure", FIGURE / "make_figure.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Netv2BoardFigure(unittest.TestCase):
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

    def test_the_key_has_a_row_for_every_letter_and_no_other(self):
        rows = re.findall(r"^\| ([A-Z]) +\|", (OVERVIEW / "board.md").read_text(), re.M)
        self.assertEqual(rows, sorted(self.figure.ABOVE | self.figure.BELOW))

    def test_a_letter_is_the_same_part_in_both_views(self):
        for letter, (part, *_) in self.figure.BELOW.items():
            self.assertEqual(self.figure.ABOVE[letter][0], part, letter)

    def test_the_wiring_page_gives_the_pi_pins_that_the_layout_gives(self):
        nets = self.figure.BOARD["nets of P11C"]
        pins = {}
        for label, net in nets.items():
            pins.setdefault(net, []).append(self.figure.pi_pin(label))
        self.assertEqual(sorted(sum(pins.values(), [])), list(range(1, 21)))
        page = (OVERVIEW.parent / "setup" / "wiring.md").read_text()
        rows = {"TCK": "FPGA_TCK", "TMS": "FPGA_TMS", "TDI": "FPGA_TDI", "TDO": "FPGA_TDO", "SRST": "FPGA_PROGRAM_B"}
        rows |= {"DONE": "FPGA_DONE", "INIT_B": "FPGA_INIT", "INT0": "MCU_INT0", "INT1": "MCU_INT1"}
        rows |= {"5 V": "P5.0V", "Ground": "GND", "NeTV2 | FPGA TX": "UART0_TX", "NeTV2 | FPGA RX": "UART0_RX"}
        for signal, net in rows.items():
            row = re.search(rf"^\| {re.escape(signal)} +\|.*\| Pins? ([^|]+?) +\|", page, re.M)
            self.assertIsNotNone(row, signal)
            self.assertEqual([int(n) for n in re.findall(r"\d+", row[1])], sorted(pins[net]), signal)
        self.assertEqual(sorted(pins[None]), [1, 17, 19])
        self.assertIn("Pins 1, 17 and 19 have no connection", page)

    def test_the_board_has_the_holes_of_a_raspberry_pi_around_the_socket(self):
        f = self.figure
        (x1, y1), (x2, y2) = f.PI_HOLES
        self.assertEqual((x2 - x1, y2 - y1), (58, 49))
        holes = {(x, y) for x, y, _ in f.BOARD["holes"]}
        self.assertLessEqual({(x1, y1), (x1, y2), (x2, y1), (x2, y2)}, holes)
        # the middle of the Pi's 40-pin header is the middle between the two holes beside it
        pins = {f.pi_pin(label): (x, y) for label, x, y, *_ in f.PARTS["P11C"]}
        self.assertAlmostEqual(pins[1][0] - 9.5 * 2.54, (x1 + x2) / 2, delta=0.05)
        self.assertAlmostEqual((pins[1][1] + pins[2][1]) / 2, y1, delta=0.05)

    def test_the_discs_are_on_the_sheet_and_clear_of_each_other(self):
        f = self.figure
        views = [(f.view("above"), f.ABOVE), (f.view("below"), f.BELOW)]
        self.assertEqual(board_figure.misplaced(f.WIDTH, f.HEIGHT, views), [])


if __name__ == "__main__":
    unittest.main()
