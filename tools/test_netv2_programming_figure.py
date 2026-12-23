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

    def test_each_pi_has_the_tool_of_its_page(self):
        """By hand: the command of the load page. The check: the prose of the figure's page."""
        hand, check = {}, {}
        for title, cards in self.figure.TOOLS:
            for who, first, tool, how in cards:
                (hand if who.startswith("by hand") else check)[title] = (tool, how.split()[1], first)
        for title, name in (("Raspberry Pi 3 or 4", "load-pi-3b-plus.md"), ("Raspberry Pi 5", "load-pi-5.md")):
            page = (NETV2 / "setup" / name).read_text()
            tool, cable, first = hand[title]
            self.assertRegex(page, rf"\n\d\. [^\n]*`sudo {tool} --cable {cable} ", name)
            self.assertEqual(bool(first), bool(re.search(r"\n\d\. [^\n]*detach", page)), name)
        page = " ".join((NETV2 / "overview" / "programming.md").read_text().split())
        # The check detaches nothing itself, so on a Pi 5 the person does it first, as the page says.
        self.assertIn("detach it before you run the check", page)
        self.assertEqual(check["Raspberry Pi 5"][2], hand["Raspberry Pi 5"][2])
        self.assertIsNone(check["Raspberry Pi 3 or 4"][2], "no PCIe on a Pi 3 or 4")
        for title, tool, how in (
            ("a Raspberry Pi 3 or 4", "OpenOCD", "bcm2835gpio"),
            ("a Raspberry Pi 5 the check", "openFPGALoader", "rp1pio"),
        ):
            self.assertRegex(page, rf"{title}[^#]{{0,60}}{tool} with the `{how}`")
            self.assertEqual(check[title.split(" ", 1)[1].removesuffix(" the check")][:2], (tool, how))

    def test_the_alt_text_names_the_wires_and_is_the_same_in_both_themes(self):
        one, other = re.findall(r"^:alt: (.+)$", (NETV2 / "overview" / "programming.md").read_text(), re.M)
        self.assertEqual(one, other)
        self.assertLessEqual(len(one), 150)
        wires = self.figure.jtag()
        self.assertEqual(re.findall(r"\b\d+\b", one), [str(w.pin) for w in wires])
        self.assertEqual(re.findall(r"TCK|TMS|TDI|TDO|SRST", one), [w.signal for w in wires])

    def test_the_words_of_a_card_stay_inside_it(self):
        for _, cards in self.figure.TOOLS:
            for who, first, tool, how in cards:
                for text, size, room in ((who, 13, 20), (first or "", 13, 26), (tool, 16, 20), (how, 13, 20)):
                    self.assertLess(0.68 * size * len(text), self.figure.COLUMN - room - 8, text)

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
