#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The figure of the cables of an Arty A7 is what its make_figure.py writes, and its ribbons are wired as the wiring
page says: ports of the same name, pin 1 to pin 1, with pins 6 and 12 free.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import importlib.util
import re
import unittest
from pathlib import Path

SETUP = Path(__file__).resolve().parent.parent / "docs" / "boards" / "arty-a7" / "setup"
FOLDER = SETUP / "cabling-figure"


def load():
    spec = importlib.util.spec_from_file_location("arty_cabling_figure", FOLDER / "make_figure.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ArtyCabling(unittest.TestCase):
    def setUp(self):
        self.figure = load()

    def test_the_files_are_what_the_script_writes(self):
        written = self.figure.files()
        self.assertEqual({p.name for p in FOLDER.glob("*.svg")}, set(written))
        for name, contents in written.items():
            self.assertEqual((FOLDER / name).read_text(), contents, f"{name}: run make_figure.py")
            self.assertNotRegex(contents, r"href|<image|<style|@import|url\(", name)
            self.assertLess(len(contents), 150_000, name)

    def test_the_ribbons_are_those_of_the_wiring_page(self):
        page = (SETUP / "wiring.md").read_text()
        pairs = re.findall(r"^### HAT (J\w) to Arty (J\w)$", page, re.M)
        self.assertEqual(dict(pairs), {name: name for name in self.figure.RIBBONS})
        rows = (SETUP / "connect.md").read_text()
        for name in self.figure.RIBBONS:
            self.assertRegex(rows, rf"\n\| \*\*{name}\*\* +\| \*\*{name}\*\* +\|")

    def test_pin_1_is_marked_at_both_ends_of_each_ribbon_and_nowhere_else_on_a_board(self):
        f = self.figure
        ends = [f.arty.at(f.pins(name)[1]) for name in f.RIBBONS] + [f.hat.at(f.ph.port(p)[1]) for p in f.RIBBONS]
        for name, contents in f.files().items():
            marks = re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="8"', contents)
            marks = [(float(x), float(y)) for x, y in marks]
            self.assertEqual(len(marks), 7, "six ends and the key")
            self.assertLessEqual(set(ends), set(marks), name)

    def test_pin_1_of_the_arty_is_at_the_right_for_somebody_who_looks_into_a_socket(self):
        """As on every PMOD host: pins 1 to 6 are the upper row, which is farther from the edge of the board."""
        for name in self.figure.PMODS:
            pins = self.figure.pins(name)
            self.assertLess(pins[1][0], pins[6][0], name)  # from above, with the edge at the top, it is at the left
            self.assertLess(pins[1][1], pins[7][1], name)

    def test_each_ribbon_turns_over_once(self):
        f = self.figure
        for name in f.RIBBONS:
            line, (dx, dy) = f.ribbon(name), f.way(name)
            # at each end: the way along the ribbon there, the end of its middle line, and pin 1
            for (ax, ay), (x, y, (u, v)), pin, hand in (
                ((0, -1), line[0], f.arty.at(f.pins(name)[1]), "left"),
                ((-dx, dy), line[-1], f.hat.at(f.ph.port(name)[1]), "right"),
            ):
                for point in (pin, (x + 10 * u, y + 10 * v)):
                    right = ax * (point[1] - y) - ay * (point[0] - x) > 0  # the sheet's y grows downwards
                    self.assertEqual("right" if right else "left", hand, f"{name} {point}")

    def test_the_plugs_leave_pins_6_and_12_free(self):
        f = self.figure
        ink = f.bf.colours(f.PALETTE, 0)
        for name in f.RIBBONS:
            ends = zip(f.plugs(name, ink), ((f.arty, f.pins(name), (0, 1)), (f.hat, f.ph.port(name), f.way(name))))
            for drawn, (view, pins, out) in ends:
                x, y, w, h = (float(re.search(rf' {k}="([\d.]+)"', drawn[1])[1]) for k in ("x", "y", "width", "height"))
                inside = {
                    pin
                    for pin, (u, v) in ((pin, view.at(at)) for pin, at in pins.items())
                    if (x < u < x + w if out[1] else y < v < y + h)
                }
                self.assertEqual(inside, {1, 2, 3, 4, 5, 7, 8, 9, 10, 11}, name)
        page = (SETUP / "connect.md").read_text()
        self.assertIn("Pins 6 and 12 stay free", page)


if __name__ == "__main__":
    unittest.main()
