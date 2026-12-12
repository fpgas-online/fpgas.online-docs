#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The figure of how a NeTV2 is programmed is what its make_figure.py writes, and it shows the wires and the tools that
the pages name.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import importlib.util
import re
import unittest
from pathlib import Path

NETV2 = Path(__file__).resolve().parent.parent / "docs" / "boards" / "netv2"
FOLDER = NETV2 / "overview" / "programming-figure"


def load():
    spec = importlib.util.spec_from_file_location("netv2_programming_figure", FOLDER / "make_figure.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class NeTV2Programming(unittest.TestCase):
    def setUp(self):
        self.figure = load()

    def test_the_files_are_what_the_script_writes(self):
        written = self.figure.files()
        self.assertEqual({p.name for p in FOLDER.glob("*.svg")}, set(written))
        for name, contents in written.items():
            self.assertEqual((FOLDER / name).read_text(), contents, f"{name}: run make_figure.py")
            self.assertNotRegex(contents, r"href|<image|<style|@import|url\(", name)

    def test_the_wires_are_those_of_the_wiring_page(self):
        rows = [(w.signal, w.gpio, w.pin, w.from_pi) for w in self.figure.jtag()]
        self.assertEqual(
            rows,
            [
                ("TCK", "GPIO4", 7, True),
                ("TMS", "GPIO17", 11, True),
                ("TDI", "GPIO27", 13, True),
                ("TDO", "GPIO22", 15, False),
                ("SRST", "GPIO24", 18, True),
            ],
        )

    def test_another_table_on_the_wiring_page_is_an_error_and_not_another_figure(self):
        page = (NETV2 / "setup" / "wiring.md").read_text()
        for broken in (page.replace("| TDO  ", "| TDX  "), page.replace("## JTAG", "## Wires"), ""):
            with self.assertRaises(ValueError):
                self.figure.jtag(broken)

    def test_the_header_is_a_pis_seen_from_above(self):
        """Pin 1 at the lower left, the even pins in the outer row."""
        at = self.figure.pin_at
        self.assertLess(at(1)[0], at(3)[0])
        self.assertEqual(at(1)[0], at(2)[0])
        self.assertGreater(at(1)[1], at(2)[1])

    def test_no_two_wires_cross_or_touch(self):
        paths = [self.figure.path_of(wire, i) for i, wire in enumerate(self.figure.jtag())]
        for i, one in enumerate(paths):
            for other in paths[i + 1 :]:
                for a, b in zip(one, one[1:]):
                    for c, d in zip(other, other[1:]):
                        self.assertFalse(crosses(a, b, c, d), f"{a}{b} and {c}{d}")

    def test_the_tools_are_those_of_the_page(self):
        page = (NETV2 / "overview" / "programming.md").read_text()
        for contents in self.figure.files().values():
            words = " ".join(re.findall(r">([^<]+)</text>", contents))
            for tool in ("openFPGALoader", "OpenOCD", "libgpiod", "rp1pio", "bcm2835gpio", "PCIe"):
                self.assertIn(tool, words)
                self.assertIn(tool, page)

    def test_the_words_stay_inside_the_sheet(self):
        """A letter of the font is about 0.6 of its size wide, a bold one 0.7."""
        for name, contents in self.figure.files().items():
            for x, size, anchor, bold, text in re.findall(
                r'<text x="([\d.]+)"[^>]*font-size="([\d.]+)" text-anchor="(\w+)"( font-weight="700")?[^>]*>([^<]+)<',
                contents,
            ):
                wide = (0.7 if bold else 0.6) * float(size) * len(text)
                left = float(x) - {"start": 0, "middle": wide / 2, "end": wide}[anchor]
                self.assertTrue(0 <= left and left + wide <= self.figure.WIDTH, f"{name}: {text}")


def crosses(a, b, c, d):
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    return side(a, b, c) * side(a, b, d) <= 0 and side(c, d, a) * side(c, d, b) <= 0


if __name__ == "__main__":
    unittest.main()
