#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""What a board's extract_geometry.py relies on in kicad_layout.py, on a board of 20 mm by 10 mm.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import json
import math
import tempfile
import unittest
from pathlib import Path

import kicad_layout as kicad

BOARD = r"""(kicad_pcb
  (gr_line (start 2 0) (end 20 0) (layer "Edge.Cuts")) (gr_line (start 20 10) (end 20 0) (layer "Edge.Cuts"))
  (gr_line (start 20 10) (end 0 10) (layer "Edge.Cuts")) (gr_line (start 0 10) (end 0 2) (layer "Edge.Cuts"))
  (gr_arc (start 0 2) (mid 0.585786 0.585786) (end 2 0) (layer "Edge.Cuts"))
  (gr_rect (start 3 3) (end 5 4) (fill yes) (layer "F.SilkS"))
  (gr_rect (start 3 3) (end 5 4) (fill no) (layer "F.SilkS"))
  (gr_text "RE\"SET\nboard" (at 10 8 90) (layer "F.SilkS" knockout)
    (effects (font (size 2 1)) (justify left bottom)))
  (footprint "chip" (layer "F.Cu") (at 10 5 90) (property "Reference" "U1") (attr smd)
    (fp_line (start -2 -1) (end 2 -1) (layer "F.Fab")) (fp_line (start 2 -1) (end 2 1) (layer "F.Fab"))
    (pad "1" smd rect (at -2 0 90) (size 1 0.5) (layers "F.Cu" "F.Mask") (net 1 "/ui_in0"))
    (pad "2" smd oval (at 2 0 90) (size 1 0.5) (layers "F.Cu" "F.Mask"))
    (pad "" thru_hole circle (at 0 0) (size 0.2 0.2) (layers "*.Cu")))
  (footprint "bare" (layer "F.Cu") (at 4 8) (property "Reference" "R1") (attr smd dnp)
    (pad "1" smd rect (at 1 0) (size 1 1) (layers "F.Cu"))))
"""


class KicadLayout(unittest.TestCase):
    def setUp(self):
        self.board = kicad.parse(BOARD)
        self.chip, self.bare = kicad.every(self.board, "footprint")

    def test_the_edge_is_one_closed_line_with_its_corner_round(self):
        edge = kicad.outline(self.board)
        self.assertEqual(kicad.extent(edge), [(0, 0), (20, 0), (20, 10), (0, 10)])
        self.assertEqual(len(edge), 10)
        self.assertTrue(any(abs(math.dist(p, (2, 2)) - 2) < 0.01 and p[0] < 1 and p[1] < 1 for p in edge))

    def test_a_part_cuts_its_notch_into_the_edge(self):
        open_edge = BOARD.replace("(start 20 10) (end 0 10)", "(start 20 10) (end 12 10)").rstrip().removesuffix(")")
        notch = """(gr_line (start 8 10) (end 0 10) (layer "Edge.Cuts"))
          (footprint "usb" (layer "F.Cu") (at 10 9 180) (property "Reference" "J1")
            (fp_line (start -2 -1) (end -2 1) (layer "Edge.Cuts")) (fp_line (start -2 1) (end 2 1) (layer "Edge.Cuts"))
            (fp_line (start 2 1) (end 2 -1) (layer "Edge.Cuts"))))"""
        edge = kicad.outline(kicad.parse(open_edge + notch))
        self.assertEqual(len(edge), 14)
        self.assertTrue({(12, 8), (8, 8), (12, 10), (8, 10)} <= {tuple(p) for p in edge})

    def test_an_edge_with_a_gap_is_refused(self):
        with self.assertRaises(SystemExit):
            kicad.outline(kicad.parse(BOARD.replace("(start 20 10) (end 0 10)", "(start 19 10) (end 0 10)")))

    def test_a_turned_part_has_its_first_pad_below_it(self):
        pads = kicad.pads(self.chip)  # turned counter-clockwise by 90 degrees, its left end points down
        self.assertEqual(pads, [[1, 1.0, 0.5, 90.0, [[10.0, 7.0]]], [0, 1.0, 0.5, 90.0, [[10.0, 3.0]]]])
        corners = [p for pad in kicad.corners(pads) for p in pad]
        self.assertEqual(kicad.rounded(kicad.extent(corners))[0], [9.75, 2.5])

    def test_a_pad_is_known_by_its_net(self):
        self.assertEqual(kicad.nets(self.chip), [["1", "ui_in0", 10.0, 7.0]])

    def test_a_circuit_has_what_stands_between_a_part_and_the_nets_with_a_name(self):
        pads = {
            "D1": ("GND", "Net-(D1-A)"),
            "Q1": ("Net-(D1-A)", "Net-(Q1-G)"),
            "R1": ("/lit", "Net-(Q1-G)"),
            "R2": ("/lit", "GND"),  # on the signal, not before it
            "C1": ("Net-(D1-A)", "GND"),
        }
        parts = []
        for name, (one, two) in pads.items():
            nets = f'(pad "1" smd rect (at 0 0) (net 1 "{one}")) (pad "2" smd rect (at 1 0) (net 2 "{two}"))'
            parts.append(f'(footprint "x" (at 0 0) (property "Reference" "{name}") {nets})')
        found = kicad.circuit(kicad.parse(f"(kicad_pcb {' '.join(parts)})"), ["D1"])
        self.assertEqual(set(found), {"D1", "Q1", "R1"})
        self.assertEqual(found["R1"], {"1": "lit", "2": "Net-(Q1-G)"})

    def test_a_body_is_what_the_layout_draws_or_the_box_around_the_pads(self):
        self.assertEqual(kicad.extent(kicad.body(self.chip)), [(9, 3), (11, 3), (11, 7), (9, 7)])
        self.assertEqual(kicad.extent(kicad.body(self.chip, (0, -1, 2, 1))), [(9, 3), (11, 3), (11, 5), (9, 5)])
        self.assertEqual(kicad.extent(kicad.body(self.bare)), [(4.5, 7.5), (5.5, 7.5), (5.5, 8.5), (4.5, 8.5)])

    def test_a_part_that_is_not_placed_is_known(self):
        self.assertTrue(kicad.fitted(self.chip))
        self.assertFalse(kicad.fitted(self.bare))

    def test_only_filled_boxes_are_filled(self):
        self.assertEqual(kicad.filled(self.board, "F.SilkS"), [[[3, 3], [5, 3], [5, 4], [3, 4]]])

    def test_a_word_is_placed_by_the_middle_of_its_first_line(self):
        ((text, x, y, width, tall, angle, cut),) = kicad.printed(self.board)
        self.assertEqual((text, width, tall, angle, cut), ('RE"SET', 5.1, 2.0, 90.0, True))
        self.assertEqual((x, y), (5.56, 5.45))  # read upwards: the second line is to the right of the first

    def test_a_geometry_file_reads_back_as_it_was_written(self):
        data = {"a": {"b": [["two words", 1.5, True]] * 40}, "c": [1, 2]}
        self.assertEqual(json.loads(kicad.written(data)), data)

    def test_another_layout_than_the_figure_was_written_for_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "a.kicad_pcb"
            path.write_text(BOARD)
            with self.assertRaises(SystemExit):
                kicad.read(path, "0" * 64)


if __name__ == "__main__":
    unittest.main()
