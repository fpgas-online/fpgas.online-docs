#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The Fomu EVT board figure is what its make_figure.py writes, its letters are those of the key on the page, and each
part has the name that is printed at it and the signals and FPGA pins that the pages give it.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import importlib.util
import re
import unittest
from pathlib import Path

import board_figure
from board_nets import nearest, rows, signals, through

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
        self.circuit = self.figure.BOARD["circuit"]
        self.places = {name: part["at"] for name, part in self.figure.PARTS.items()}
        self.key = rows((OVERVIEW / "board.md").read_text())
        self.specifications = (OVERVIEW / "specifications.md").read_text()

    def fpga_pin(self, net):
        (pin,) = [pin for pin, found in self.circuit["U5"].items() if found == net]
        return pin

    def pad(self, part, number):
        """The middle of a pad of a part."""
        (corners,) = [corners for name, _, corners in self.figure.PARTS[part]["pads"] if name == number]
        return board_figure.middle(corners)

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
        page = (OVERVIEW / "board.md").read_text()
        rows = re.findall(r"^\| ([A-Z]) +\|", page, re.M)
        letters = set().union(*self.figure.CALLOUTS.values())
        self.assertEqual(rows, sorted(letters))

    def test_a_letter_is_the_same_part_in_both_views(self):
        above, below = self.figure.CALLOUTS["above"], self.figure.CALLOUTS["below"]
        for letter in set(above) & set(below) - {"L"}:  # L is the pair of supply pads, one on each side
            self.assertEqual(above[letter][0], below[letter][0], letter)

    def test_the_buttons_have_the_names_that_are_printed_at_them(self):
        words = {text: (x, y) for text, x, y, *_ in self.figure.BOARD["printing"]}
        buttons = {name: self.places[name] for name in ("SW1", "SW3", "SW4")}
        for printed, name in (("5", "BTN0"), ("6", "BTN1"), ("Reset", "Reset")):
            button = nearest(words[printed], buttons)
            self.assertEqual(self.figure.PARTS[button]["value"], printed)
            self.assertEqual(self.circuit[button]["3"], "GND")
            pin = self.fpga_pin(self.circuit[button]["1"])
            self.assertRegex(self.specifications, rf"\n\| {name} +\| \*\*{printed}\*\* +\| {pin} ")
            if name == "Reset":
                self.assertEqual(self.circuit[button]["1"], "CRESET")
                self.assertEqual(nearest(self.figure.CALLOUTS["above"]["G"][2], buttons), button)
            else:
                first, last, *_ = self.figure.BRACKETS["above"]["F"]
                self.assertTrue(first < buttons[button][0] < last)
                self.assertIn(f"{name} is **{printed}**", self.key["F"])
                self.assertRegex(self.specifications, rf"\n\| user_btn_n\[{name[-1]}\] +\| {pin} .* \*\*{printed}\*\* ")
        self.assertTrue(self.key["F"].startswith("Buttons **5** and **6** |"))
        self.assertTrue(self.key["G"].startswith("Button **Reset** |"))

    def test_the_touch_pads_have_the_numbers_that_are_printed_under_them(self):
        words = {text: (x, y) for text, x, y, *_ in self.figure.BOARD["printing"] if text in ("1", "2", "3", "4")}
        self.assertTrue(self.key["E"].startswith("Touch pads **1** to **4** |"))
        first, last, *_ = self.figure.BRACKETS["above"]["E"]
        for number in words:
            places = {pad: self.pad("SW2", pad) for pad, net in self.circuit["SW2"].items()}
            self.assertEqual(nearest(words[number], places), number)
            self.assertTrue(first < places[number][0] < last)
            pin = self.fpga_pin(self.circuit["SW2"][number])
            self.assertRegex(self.specifications, rf"\n\| \*\*{number}\*\* +\| {pin} +\| `touch_pins:{int(number) - 1}`")

    def test_the_leds_are_on_the_signals_that_the_pages_give_them(self):
        self.assertEqual(nearest(self.figure.CALLOUTS["above"]["D"][2], self.places), "U10")
        self.assertTrue(self.key["D"].startswith("RGB LED |"))
        for colour in ("red", "green", "blue"):
            net = f"LED_{colour[0].upper()}"
            self.assertIn(net, signals(self.circuit, "U10"))
            found = re.findall(rf"^\| rgb_led\.\w +\| (\d+) .*RGB LED {colour} ", self.specifications, re.M)
            self.assertEqual(found, [self.fpga_pin(net)], colour)

        self.assertEqual(nearest(self.figure.CALLOUTS["above"]["K"][2], self.places), "D1")
        self.assertEqual(self.circuit["D1"]["2"], "+2V5")  # made from the 5 V of USB or of the Pi
        self.assertIn("GND", through(self.circuit, "D1", "1"))
        (place,) = [at for text, *at in self.figure.BOARD["names"] if text == "Pwr"]
        self.assertEqual(nearest(place, self.places), "D1")
        self.assertTrue(self.key["K"].startswith("Power LED **Pwr** | Lit while the board has power."))

    def test_the_pmod_holes_have_the_names_that_are_printed_at_them(self):
        names = {i: (text, at) for i, (text, *at) in enumerate(self.figure.BOARD["names"])}
        holes = {"1": "PMOD_1", "2": "PMOD_2", "3": "PMOD_3", "4": "PMOD_4", "G": "GND", "3V": "+3V3"}
        self.assertEqual(sorted(self.circuit["J3"].values()), sorted(holes.values()))
        for number, net in self.circuit["J3"].items():
            near = nearest(self.pad("J3", number), {i: at for i, (_, at) in names.items()})
            printed = names[near][0]
            self.assertEqual(holes[printed], net, f"hole {number} has {printed} at it")
            if net.startswith("PMOD"):
                pin = self.fpga_pin(net)
                self.assertRegex(self.specifications, rf"\n\| \*\*{printed}\*\* +\| {pin} +\| `")
        shapes = {number: shape for number, shape, _ in self.figure.PARTS["J3"]["pads"]}
        self.assertEqual([number for number, shape in shapes.items() if shape == "rect"], ["1"])
        self.assertIn("ground (**G**) and 3.3 V (**3V**). Pin 1 is the square one.", self.key["H"])

    def test_the_header_carries_what_its_row_says(self):
        nets = set(self.circuit["J1"].values())
        self.assertLessEqual({"+5V", "GND", "CRESET", "CDONE", "UART_RX", "UART_TX"}, nets)
        self.assertLessEqual({f"DBG_{n}" for n in range(1, 7)}, nets)
        self.assertLessEqual({net for net in self.circuit["U5"].values() if net.startswith("SPI_")}, nets)
        row = "It carries power, reset, CDONE, the SPI flash, the UART and the six debug signals."
        self.assertIn(row, self.key["J"])

    def test_the_bare_pads_are_at_their_printed_names(self):
        pads = {name: board_figure.middle(c) for name, c in self.figure.BOARD["bare pads"].items()}
        for text, x, y, *_ in self.figure.BOARD["printing"]:
            if text in ("3.3V", "GND"):
                self.assertTrue(nearest((x, y), pads).startswith(text), text)
        self.assertTrue(self.key["L"].startswith("**3.3V** and **GND** pads |"))
        self.assertIn("3.3 V on the upper face, ground on the lower one", self.key["L"])

    def test_the_discs_are_on_the_sheet_and_clear_of_each_other(self):
        f = self.figure
        views = [(f.view(side), marks) for side, marks in f.CALLOUTS.items()]
        self.assertEqual(board_figure.misplaced(f.WIDTH, f.HEIGHT, views), [])


if __name__ == "__main__":
    unittest.main()
