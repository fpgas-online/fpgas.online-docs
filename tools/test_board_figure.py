#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""What the drawings of the boards rely on in board_figure.py: the places, the discs and the notice.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import unittest
from xml.etree import ElementTree

import board_figure as bf

INK = bf.colours(bf.PALETTE | {"board": ("#2f456b", "#2a3f63")}, 0)
SOURCE = {"path": "a.kicad_pcb", "repository": "https://example.org/a", "commit": "abc", "changed": "redrawn"}


def view(**how):
    return bf.View(**{"width": 90, "scale": 4, "sheet": (30, 50), "corner": (25, 20)} | how)


class Places(unittest.TestCase):
    def test_from_above_the_corner_of_the_board_is_the_corner_of_the_view(self):
        self.assertEqual(view().at((25, 20)), (30, 50))
        self.assertEqual(view().at((35, 23)), (70, 62))

    def test_from_below_left_and_right_change_places_and_up_stays_up(self):
        self.assertEqual(view(side="below").at((25, 20)), (390, 50))
        self.assertEqual(view(side="below").at((115, 23)), (30, 62))

    def test_a_layout_whose_y_grows_upwards_is_drawn_the_right_way_up(self):
        for side in ("above", "below"):
            down, up = view(side=side), view(side=side, corner=(25, 70), y_up=True)
            for x, y in ((25, 0), (40, 12), (115, 50)):  # y mm below the board's upper edge
                self.assertEqual(down.at((x, 20 + y)), up.at((x, 70 - y)))

    def test_a_side_is_above_or_below(self):
        with self.assertRaises(ValueError):
            view(side="top")

    def test_sizes_of_the_board_are_scaled_and_a_box_is_around_its_centre(self):
        box = ElementTree.fromstring(view().box((35, 23), (5, 2), "red"))
        self.assertEqual([box.get(k) for k in ("x", "y", "width", "height")], ["60", "58", "20", "8"])

    def test_several_polygons_are_one_element(self):
        square = [(25, 20), (26, 20), (26, 21)]
        self.assertEqual(view().several([square, square], "red").count("M30,50L34,50L34,54Z"), 2)


class Callouts(unittest.TestCase):
    MARKS = {"A": ("USB", (30, 25), None), "B": ("LED", (50, 25), (60, 25)), "C": ("pads", (80, 25), None)}

    def draw(self, **how):
        return "\n".join(bf.callouts(view(), INK, self.MARKS, **how))

    def test_every_part_has_its_letter(self):
        for letter in self.MARKS:
            self.assertIn(f">{letter}</text>", self.draw())

    def test_a_line_leads_to_the_part_and_a_ring_stays_around_it(self):
        self.assertIn("M130 70L170 70", self.draw())
        self.assertIn("M130 70L164 70", self.draw(ringed={"B"}))

    def test_a_bracket_is_joined_to_its_disc(self):
        self.assertIn("M210 85V90H290V85M250 90V70", self.draw(brackets={"C": (70, 90, 30, 1)}))

    def test_discs_that_touch_or_leave_the_sheet_are_named(self):
        self.assertEqual(bf.misplaced(400, 200, [(view(), self.MARKS)]), [])
        self.assertEqual(bf.misplaced(255, 200, [(view(), self.MARKS)]), ["above C is over the edge of the sheet"])
        near = {"D": ("FPGA", (81, 26), None)}
        self.assertEqual(bf.misplaced(400, 200, [(view(), self.MARKS), (view(), near)]), ["above C and above D touch"])


class Files(unittest.TestCase):
    def draw(self, theme):
        ink = bf.colours(bf.PALETTE, theme)
        body = [view().words((30, 25), "3V3 & GND", bf.WORDS, ink["words"], angle=90)]
        body += bf.holes(view(), [(True, (40, 25)), (False, (42.54, 25))], ink)
        return bf.svg(480, 300, 560, ink, [bf.notice(SOURCE, "Apache-2.0\n")], body)

    def test_both_themes_are_whole_drawings_that_differ_and_load_nothing(self):
        written = bf.files("board", self.draw)
        self.assertEqual(list(written), ["board.svg", "board-dark.svg"])
        self.assertNotEqual(*written.values())
        for contents in written.values():
            self.assertEqual(ElementTree.fromstring(contents).get("viewBox"), "0 0 480 300")
            self.assertNotRegex(contents, r"href|<image|<style|@import|url\(")

    def test_every_copy_names_its_source_and_its_licence(self):
        for contents in bf.files("board", self.draw).values():
            for part in (*SOURCE.values(), "Apache-2.0"):
                self.assertIn(part, contents)

    def test_a_notice_that_would_break_the_file_is_refused(self):
        with self.assertRaises(ValueError):
            bf.notice(SOURCE, "a -- b")

    def test_every_colour_has_a_light_and_a_dark_one(self):
        self.assertTrue(all(len(pair) == 2 for pair in bf.PALETTE.values()))


if __name__ == "__main__":
    unittest.main()
