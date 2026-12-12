#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The figure of the ribbons of a Tiny Tapeout demo board is what its make_figure.py writes, and it is wired right:
each ribbon goes from the socket that carries its signals to its HAT port, from pin 1 to pin 1, with pins 6 and 12 free.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import importlib.util
import json
import re
import unittest
from pathlib import Path

PMOD = Path(__file__).resolve().parent.parent / "docs" / "boards" / "pmod"
FOLDER = PMOD / "tinytapeout-cabling"
# ribbon: the signals of its socket, and its HAT port (The wiring test, docs/verify/tt-fpga.md)
WIRING = {"INPUT": ("ui_in", "JA"), "BIDIR": ("uio", "JB"), "OUTPUT": ("uo_out", "JC")}


def load():
    spec = importlib.util.spec_from_file_location("tt_cabling_figure", FOLDER / "make_figure.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TinyTapeoutCabling(unittest.TestCase):
    def setUp(self):
        self.figure = load()

    def test_the_files_are_what_the_script_writes(self):
        written = self.figure.files()
        self.assertEqual({p.name for p in FOLDER.glob("*.svg")}, set(written))
        for name, contents in written.items():
            self.assertEqual((FOLDER / name).read_text(), contents, f"{name}: run make_figure.py")
            self.assertNotRegex(contents, r"href|<image|<style|@import|url\(", name)
            self.assertLess(len(contents), 150_000, name)

    def test_each_ribbon_joins_the_socket_of_its_signals_to_its_hat_port(self):
        parts = json.loads(self.figure.LAYOUT.read_text())["parts"]
        self.assertEqual(set(self.figure.RIBBONS), set(WIRING))
        for name, (signal, port) in WIRING.items():
            to, socket, *_ = self.figure.RIBBONS[name]
            self.assertEqual(to, port)
            nets = {int(pin): net for pin, net, *_ in parts[socket]["nets"]}
            self.assertEqual([nets[pin] for pin in (1, 2, 3, 4, 7, 8, 9, 10)], [f"{signal}{bit}" for bit in range(8)])
            self.assertEqual({nets[6], nets[12]}, {"+3V3"})
            page = (FOLDER / "ribbons.inc").read_text()
            self.assertRegex(page, rf"\n\| \*\*{name}\*\* \| `{signal}` \| \*\*{port}\*\* \|")

    def test_pin_1_is_marked_at_both_ends_of_each_ribbon_and_nowhere_else_on_a_board(self):
        f = self.figure
        ends = [f.demo.at(f.sockets()[name][1]) for name in f.RIBBONS] + [f.hat.at(f.port(p)[1]) for p in f.PORTS]
        for name, contents in f.files().items():
            marks = re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="8"', contents)
            marks = [(float(x), float(y)) for x, y in marks]
            self.assertEqual(len(marks), 7, "six ends and the key")
            self.assertLessEqual(set(ends), set(marks), name)

    def test_the_hat_ports_are_numbered_as_the_hat_prints_them(self):
        """Seen from above with the 40-pin header at the top; pins 1 to 6 are the row nearer the middle of the HAT."""
        for name in ("JA", "JB"):
            pins = self.figure.port(name)
            self.assertLess(pins[1][1], pins[6][1], "pin 1 is at the lower end")
            self.assertGreater(pins[1][0], pins[7][0])
        pins = self.figure.port("JC")
        self.assertGreater(pins[1][0], pins[6][0], "pin 1 is at the right end")
        self.assertGreater(pins[1][1], pins[7][1])

    def test_the_gold_edge_is_on_the_side_of_pin_1_at_both_ends_so_each_ribbon_turns_over(self):
        f = self.figure
        for name, (to, *_) in f.RIBBONS.items():
            line = f.ribbon(name)
            out = {"left": (-1, 0), "bottom": (0, 1)}[f.PORTS[to][0]]
            # at each end: the way along the ribbon there, the end of its middle line, and pin 1
            for (dx, dy), (x, y, (u, v)), pin, hand in (
                ((0, 1), line[0], f.demo.at(f.sockets()[name][1]), "left"),
                ((-out[0], -out[1]), line[-1], f.hat.at(f.port(to)[1]), "right"),
            ):
                for point in (pin, (x + 10 * u, y + 10 * v)):
                    right = dx * (point[1] - y) - dy * (point[0] - x) > 0  # the sheet's y grows downwards
                    self.assertEqual("right" if right else "left", hand, f"{name} {point}")

    def test_the_plugs_leave_pins_6_and_12_free(self):
        f = self.figure
        ink = f.bf.colours(f.PALETTE, 0)
        for name, (to, *_) in f.RIBBONS.items():
            way = (-1, 0) if f.PORTS[to][0] == "left" else (0, -1)
            for view, pins, out in ((f.demo, f.sockets()[name], (0, 1)), (f.hat, f.port(to), way)):
                housing = f.plug(view, pins, out, name, "", ink)[1]
                x, y, w, h = (float(re.search(rf' {k}="([\d.]+)"', housing)[1]) for k in ("x", "y", "width", "height"))
                inside = {
                    pin
                    for pin, (u, v) in ((pin, view.at(at)) for pin, at in pins.items())
                    if (x < u < x + w if out[1] else y < v < y + h)
                }
                self.assertEqual(inside, {1, 2, 3, 4, 5, 7, 8, 9, 10, 11}, f"{name} {to}")


if __name__ == "__main__":
    unittest.main()
