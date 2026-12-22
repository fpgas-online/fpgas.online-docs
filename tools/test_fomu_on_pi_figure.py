#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The figure of the Fomu EVT on its Raspberry Pi is what its make_figure.py writes, the two boards lie on each other
as their headers say, and the page beside it says about the 5 V what the board's layout has.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import importlib.util
import json
import re
import unittest
from pathlib import Path

BOARD = Path(__file__).resolve().parent.parent / "docs" / "boards" / "fomu-evt"
FOLDER = BOARD / "setup" / "on-pi-figure"
GROUNDS_OF_A_PI = {6, 9, 14, 20, 25, 30, 34, 39}
# pin: GPIO, for the pins the Fomu uses
GPIO_OF_A_PI = dict(
    [(3, 2), (5, 3), (7, 4), (8, 14), (10, 15), (11, 17), (12, 18), (13, 27)]
    + [(15, 22), (18, 24), (19, 10), (21, 9), (22, 25), (23, 11), (24, 8), (26, 7)]
)


def load():
    spec = importlib.util.spec_from_file_location("fomu_on_pi_figure", FOLDER / "make_figure.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FomuOnPi(unittest.TestCase):
    def setUp(self):
        self.figure = load()
        self.layout = json.loads((BOARD / "overview" / "board-figure" / "geometry.json").read_text())
        self.header = {int(pin): net for pin, net in self.layout["circuit"]["J1"].items()}
        self.page = (BOARD / "setup" / "put-on-pi.md").read_text()

    def test_the_files_are_what_the_script_writes(self):
        written = self.figure.files()
        self.assertEqual({p.name for p in FOLDER.glob("*.svg")}, set(written))
        for name, contents in written.items():
            self.assertEqual((FOLDER / name).read_text(), contents, f"{name}: run make_figure.py")
            self.assertNotRegex(contents, r"href|<image|<style|@import|url\((?!#)", name)
            self.assertLess(len(contents), 100_000, name)

    def test_every_pin_of_the_fomu_is_over_the_same_pin_of_the_pi(self):
        """On a Raspberry Pi pin 1 is at the SD card end, the even row is at the edge, and the pitch is 2.54 mm."""
        for pin, (x, y) in self.figure.header().items():
            column, even = (pin - 1) // 2, pin % 2 == 0
            at_pi = (32.5 + (column - 9.5) * 2.54, 52.5 + (1.27 if even else -1.27))
            for found, wanted in zip(self.figure.from_pi(*at_pi), (x, y)):
                self.assertAlmostEqual(found, wanted, places=2, msg=f"pin {pin}")

    def test_the_fomu_is_clear_of_the_sockets_and_its_usb_plug_is_past_the_other_end(self):
        f = self.figure
        left = min(x for x, _ in self.layout["outline"])
        for sockets in f.PI_SOCKETS.values():
            for socket in sockets:
                self.assertLess(f.from_pi(socket[0], 0)[0], left)
        self.assertGreater(min(x for x, _ in f.PLUG), f.from_pi(0, 0)[0])
        for corner in f.PLUG:
            self.assertIn(list(corner), self.layout["outline"])

    def test_the_usb_plug_and_the_header_share_one_5_v_with_nothing_between(self):
        five = [pin for pin, net in self.header.items() if net == "+5V"]
        self.assertEqual(sorted(five), [2, 4])
        self.assertEqual(self.layout["circuit"]["U9"]["1"], "+5V")
        # capacitors, the diode to ground that takes up surges, and the regulators: no switch, fuse or series diode
        self.assertEqual({part.rstrip("0123456789") for part in self.layout["on +5V"]}, {"C", "D", "J", "U"})
        self.assertEqual([part for part in self.layout["on +5V"] if part[0] in "DJ"], ["D6", "J1"])
        self.assertIn("joins header pins 2 and 4 to its USB plug's 5 V contact, with no switch, fuse or diode between them", self.page)

    def test_the_grounds_are_those_of_a_pi_and_its_3_3_v_goes_nowhere(self):
        self.assertEqual({pin for pin, net in self.header.items() if net == "GND"}, GROUNDS_OF_A_PI)
        for pin in (1, 17):
            self.assertTrue(self.header[pin].startswith("Net-(J1-Pad"), pin)
        self.assertIn("pins 1 and 17, reach nothing on the Fomu", self.page)

    def test_the_wiring_page_names_every_pin_of_the_header_that_reaches_the_fpga(self):
        page = (BOARD / "setup" / "wiring.md").read_text()
        rows = re.findall(r"^\| (\d+) +\| (\d+) +\| .* \| (\d+) +\|$", page, re.M)
        fpga = {net: pin for pin, net in self.layout["circuit"]["U5"].items()}
        wanted = {pin: fpga[net] for pin, net in self.header.items() if net in fpga and net not in ("GND", "+5V")}
        self.assertEqual({int(pin): ball for pin, _, ball in rows}, wanted)
        self.assertEqual({int(pin): int(gpio) for pin, gpio, _ in rows}, GPIO_OF_A_PI)

    def test_turned_round_the_5_v_of_the_pi_is_on_a_ground_of_the_fomu(self):
        self.assertEqual(self.header[41 - 2], "GND")
        self.assertIn(41 - 2, GROUNDS_OF_A_PI)
        self.assertIn("5 V of the Pi goes to ground", self.page)


if __name__ == "__main__":
    unittest.main()
