#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The figures of the Tiny Tapeout demo boards are what their make_figures.py writes, each has the key of its page,
its sockets, switches, buttons and LEDs are the ones that the nets of the layout say, and a breakout lies where its plugs are over the
sockets of the demo board.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import importlib.util
import math
import re
import unittest
from pathlib import Path

import board_figure as bf
from board_nets import nearest, rows, signals, through

BOARDS = Path(__file__).resolve().parent.parent / "docs" / "boards"
FOLDER = BOARDS / "tt-asic" / "overview" / "board-figure"
# letter: what is printed at the button, the net it moves (v1 and v2, v3), and the one it ties that to while pressed
BUTTONS = {
    "D": ("CLOCK", {"project_clk", "man_clk"}, "+3V3"),
    "E": ("RESET", {"~{project_rst}"}, "GND"),
    "F": ("BOOT", {"boot_mode", "BOOT"}, "GND"),
}
# demo board: {what is printed at the LED: the net that lights it}
LEDS = {
    "demo-board-v1.2.1": {"1V8": "+1V8", "3V3": "+3V3", "5V": "+5V"},
    "demo-board-v2.1.0": {"1V8": "+1V8", "3V3": "+3V3", "5V": "+5V"},
    "demo-board-v3.2": {"USB": "VBUS", "3v3": "+3V3", "RP2": "RPLED"},
}
# mm between a printed number and its DIP switch. v1 and v2 space the numbers by eye: 7 is 0.61 off on v1 and 2 is 0.48 off on v2.
OFF = {"demo-board-v1.2.1": 0.65, "demo-board-v2.1.0": 0.5, "demo-board-v3.2": 0.05}


def load():
    spec = importlib.util.spec_from_file_location("tt_board_figures", FOLDER / "make_figures.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def signal_of(net):
    """The name of a net of any demo board as the chip has it: v1 shortens ui_in0 and uo_out0 to in0 and out0."""
    return re.sub(r"^(?=in\d$)", "ui_", re.sub(r"^(?=out\d$)", "uo_", net))


def page_of(name):
    """The text under the figure `name`, up to the next figure of its page."""
    (text,) = [p.read_text() for p in (BOARDS / name).parent.parent.glob("*.md") if Path(name).name in p.read_text()]
    return text.split(f"board-figure/{Path(name).name}-dark.svg", 1)[1].split("board-figure/", 1)[0]


def low(*points):
    return [min(v) for v in zip(*points)]


def high(*points):
    return [max(v) for v in zip(*points)]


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
            table = re.search(r"^\| Letter .*?\n\n", page_of(name), re.M | re.S).group()
            letters = re.findall(r"^\| ([A-Z]) +\|", table, re.M)
            self.assertEqual(letters, sorted(figure["marks"] | figure["under"]), name)

    def test_a_letter_is_the_same_part_of_the_demo_board_in_every_figure(self):
        for name, figure in self.figures.FIGURES.items():
            found = figure["marks"] | figure["under"]
            for letter, mark in (self.figures.DEMO | self.figures.UNDER).items():
                if letter == "Q" and not figure["under"]:  # the connectors are under the breakout, which stays on
                    continue
                self.assertEqual(found[letter][0], mark[0], f"{name} {letter}")

    def test_each_pmod_disc_is_at_the_socket_that_carries_its_signals(self):
        f = self.figures
        for name, figure in f.FIGURES.items():
            page = page_of(name)
            board = f.read(figure["demo"])
            sockets = {p: board["parts"][p] for p in f.DEMOS[figure["demo"]]["sockets"].values()}
            above = min(y for part in sockets.values() for *_, y in part["nets"]) - 10
            words = {row[0]: row[1:3] for row in board["printed words"] if row[2] > above}  # printed at the sockets
            for letter, printed, signal in (("G", "INPUT", "ui_in"), ("H", "BIDIR", "uio"), ("J", "OUTPUT", "uo_out")):
                self.assertIn(printed, words)
                part, (x, _), _ = figure["marks"][letter]
                nearest = min(sockets.values(), key=lambda s: abs(bf.middle(s["body"])[0] - x))
                self.assertIs(nearest, sockets[f.DEMOS[figure["demo"]]["sockets"][letter]])
                nets = {signal_of(net) for _, net, _, _ in nearest["nets"]} - {"GND", "+3V3"}
                self.assertEqual(nets, {f"{signal}{n}" for n in range(8)}, f"{name} {letter}")
                self.assertEqual(part, printed)
                self.assertRegex(page, rf"\n\| {letter} +\| PMOD socket \*\*{printed}\*\* \| Carries `{signal}`")
                for word in {printed, signal} & set(words):  # v1 has no signal names there
                    closest = min(sockets.values(), key=lambda s: abs(bf.middle(s["body"])[0] - words[word][0]))
                    self.assertIs(closest, nearest, f"{name}: {word} is printed at another socket")

    def test_the_ring_is_on_pin_1_at_the_right_end_of_the_upper_row(self):
        f = self.figures
        written = f.files()
        for name, figure in f.FIGURES.items():
            parts = f.read(figure["demo"])["parts"]
            for socket in f.DEMOS[figure["demo"]]["sockets"].values():
                ((x, y),) = [(x, y) for pad, _, x, y in parts[socket]["nets"] if pad == "1"]
                self.assertEqual(y, min(row[3] for row in parts[socket]["nets"]), "pin 1 is in the upper row")
                self.assertEqual(x, max(row[2] for row in parts[socket]["nets"]), "pin 1 is at the right end")
                for view, _ in f.views(figure):
                    ring = view.circle((x, y), 5.6, "none").removesuffix("/>")
                    self.assertIn(ring, written[f"{name}.svg"], f"{name} {socket}")

    def test_the_number_at_a_dip_switch_is_that_of_its_input(self):
        f = self.figures
        for demo in {figure["demo"] for figure in f.FIGURES.values()}:
            board = f.read(demo)
            switches = board["parts"][f.DEMOS[demo]["dip"]]
            middle = bf.middle(switches["body"])[0]
            digits = {text: y for text, x, y, *_ in board["printed words"] if text.isdigit() and abs(x - middle) < 9}
            inputs = {net[-1]: y for _, net, _, y in switches["nets"] if signal_of(net).startswith("ui_in")}
            self.assertEqual(set(digits), set("01234567"))
            for digit, y in digits.items():
                self.assertLess(abs(inputs[digit] - y), OFF[demo], f"{demo}: switch {digit}")

    def test_each_button_disc_is_at_the_button_with_its_name_and_its_signal(self):
        f = self.figures
        for name, figure in f.FIGURES.items():
            board, key = f.read(figure["demo"]), rows(page_of(name))
            places = {b: bf.middle(board["parts"][b]["body"]) for b in f.DEMOS[figure["demo"]]["buttons"].split()}
            words = {row[0]: row[1:3] for row in board["printed words"] if row[0] in ("CLOCK", "RESET", "BOOT")}
            for letter, (printed, moved, level) in BUTTONS.items():
                part, _, target = figure["marks"][letter]
                button = nearest(target, places)
                (left, top), (right, bottom) = (corner(*board["parts"][button]["body"]) for corner in (low, high))
                self.assertTrue(left < target[0] < right and top < target[1] < bottom, f"{name} {letter}: beside it")
                one, other = (through(board["circuit"], button, pad) for pad in ("1", "2"))
                if not one & moved:
                    one, other = other, one
                self.assertTrue(one & moved, f"{name} {letter}: {button} is not on {moved}")
                self.assertIn(level, other, f"{name} {letter}")
                self.assertEqual(nearest(places[button], words), printed, f"{name} {letter}")
                self.assertEqual(part, printed)
                self.assertTrue(key[letter].startswith(f"Button **{printed}** |"), f"{name} {letter}: {key[letter]}")

    def test_a_dip_switch_that_is_on_puts_3v3_on_its_input_and_the_page_says_which_way_on_is(self):
        f = self.figures
        for name, figure in f.FIGURES.items():
            board, dip = f.read(figure["demo"]), f.DEMOS[figure["demo"]]["dip"]
            row = rows(page_of(name))["C"]
            self.assertIn("high while it is on", row)
            for pad, net in board["circuit"][dip].items():
                if signal_of(net).startswith("ui_in"):
                    self.assertIn("+3V3", through(board["circuit"], dip, str(17 - int(pad))), f"{name} {net}")
            words = {text: (x, y) for text, x, y, *_ in board["printed words"] if text in ("ON", "OFF")}
            if not words:
                self.assertIn("On is the lever pushed down, towards the board", row, name)
                continue
            (left, top), (right, _) = low(*board["parts"][dip]["body"]), high(*board["parts"][dip]["body"])
            for x, y in words.values():  # printed above the switches
                self.assertTrue(left - 1 < x < right + 1 and top - 2 < y < top, name)
            way = "right" if words["ON"][0] > words["OFF"][0] else "left"
            self.assertIn(f"On is the lever slid to the {way}, towards **ON**", row, name)
            for (x, _), _ in f.levers(board["parts"][dip]):
                self.assertLess(abs(x - words["OFF"][0]), abs(x - words["ON"][0]), f"{name}: drawn on, not off")

    def test_each_word_at_an_led_names_what_lights_it(self):
        f = self.figures
        for name, figure in f.FIGURES.items():
            board, page = f.read(figure["demo"]), page_of(name)
            places = {led: bf.middle(board["parts"][led]["body"]) for led in f.DEMOS[figure["demo"]]["leds"].split()}
            at = {}
            for word, net in LEDS[figure["demo"]].items():
                spots = {i: row[1:3] for i, row in enumerate(board["printed words"]) if row[0] == word}
                led, spot = min(
                    ((led, spot) for led in places for spot in spots.values()),
                    key=lambda pair: math.dist(places[pair[0]], pair[1]),
                )
                self.assertLess(math.dist(places[led], spot), 3, f"{name}: {word} is not at an LED")
                self.assertIn(net, signals(board["circuit"], led), f"{name}: {word} is printed at {led}")
                at[led] = spot
            self.assertEqual(len(at), 3, name)
            if figure["demo"] == "demo-board-v3.2":
                self.assertRegex(page, r"\*\*USB\*\* is lit while the USB-C connector supplies 5 V")
                self.assertRegex(page, r"\*\*3v3\*\* while the 3\.3 V supply is on")
                self.assertRegex(page, r"The firmware of the controller switches \*\*RP2\*\*")
                continue
            self.assertIn("the supply printed below them is on: **1V8**, **3V3** and **5V**.", page)
            self.assertTrue(all(y > places[led][1] for led, (_, y) in at.items()), f"{name}: printed below the LEDs")

    def test_the_fourth_led_of_v1_is_lit_while_gpio_is_low(self):
        board = self.figures.read("demo-board-v1.2.1")
        circuit, places = board["circuit"], {d: bf.middle(board["parts"][d]["body"]) for d in ("D1", "D2", "D3", "D4")}
        self.assertEqual(circuit["D4"]["1"], "gpio")  # pad 1 of an LED is its cathode
        self.assertIn("+3V3", through(circuit, "D4", "2"))
        self.assertGreater(places["D4"][1], max(places[led][1] for led in ("D1", "D2", "D3")))
        page = page_of("tt-asic/overview/board-figure/tt-asic-board-v1.2.1")
        self.assertIn("The LED under them is on the `gpio` pin of the chip and is lit while that pin is low.", page)

    def test_the_leds_of_the_fpga_breakout_are_what_the_page_says(self):
        f, name = self.figures, "tt-fpga/overview/board-figure/tt-fpga-board"
        board, page, figure = f.read("fpga-breakout-v2.0"), page_of(name), f.FIGURES[name]
        places = {part: bf.middle(board["parts"][part]["body"]) for part in ("D1", "D3", "U1")}
        (x, y), (dx, dy) = figure["marks"]["M"][2], f.PLACES["fpga-breakout-v2.0"]
        self.assertEqual(nearest((x - dx, y - dy), places), "D3")
        self.assertLessEqual({f"FPGA/RGB_{c}" for c in "RGB"}, signals(board["circuit"], "D3"))
        self.assertTrue(rows(page)["M"].startswith("RGB LED |"))
        self.assertEqual(board["circuit"]["D1"]["1"], "FPGA/CDONE")  # the cathode: lit while CDONE is low
        self.assertIn("+3V3", through(board["circuit"], "D1", "2"))
        self.assertTrue(places["D1"][0] > places["U1"][0] and places["D1"][1] < places["U1"][1])
        self.assertRegex(page, r"one more LED, at the upper right of the FPGA.* lit while the FPGA holds no design")

    def test_the_discs_are_on_the_sheet_and_clear_of_each_other(self):
        f = self.figures
        for name, figure in f.FIGURES.items():
            self.assertEqual(bf.misplaced(*f.sheet(figure), f.views(figure)), [], name)

    def test_a_breakout_lies_inside_the_place_printed_for_it(self):
        # the edge printed around it (v3.2: BREAKOUT); the last number is how much larger, in mm, a breakout may be
        places = {
            "demo-board-v3.2": ((87, 24), (137, 74.5), 0.25),
            "demo-board-v2.1.0": ((92, 65.5), (142, 117.5), 0.05),
        }
        for figure in self.figures.FIGURES.values():
            name = figure["breakout"]
            dx, dy = self.figures.PLACES[name]
            if figure["demo"] not in places:
                continue
            *place, over = places[figure["demo"]]
            xs, ys = zip(*self.figures.read(name)["outline"])
            self.assertGreaterEqual(min(xs) + dx, place[0][0] - over, name)
            self.assertLessEqual(max(xs) + dx, place[1][0] + over, name)
            self.assertGreaterEqual(min(ys) + dy, place[0][1] - over, name)
            self.assertLessEqual(max(ys) + dy, place[1][1] + over, name)

    def test_a_breakout_of_v1_and_v2_covers_both_pin_headers_and_is_centred_on_them(self):
        f = self.figures
        for figure in f.FIGURES.values():
            parts = f.read(figure["demo"])["parts"]
            if "second body" in parts.get("J5", {}):  # v3 has two fine sockets instead
                continue
            (dx, dy), outline = f.PLACES[figure["breakout"]], f.read(figure["breakout"])["outline"]
            xs, ys = zip(*((x + dx, y + dy) for x, y in outline))
            across, along = zip(*(at for *_, centres in parts["J4"]["pads"] for at in centres))
            self.assertAlmostEqual(min(xs) + max(xs), min(across) + max(across), delta=0.1)
            self.assertLess(min(ys), min(along))
            self.assertGreater(max(ys), max(along))


if __name__ == "__main__":
    unittest.main()
