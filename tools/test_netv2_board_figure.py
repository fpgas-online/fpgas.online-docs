#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The NeTV2 board figure is what its make_figure.py writes, its letters are those of the key on the page, and each
part has the name that is printed at it and the signals that the key gives it.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import importlib.util
import math
import re
import unittest
from pathlib import Path

import board_figure
from board_nets import nearest, rows, signals, through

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
        self.circuit = self.figure.BOARD["circuit"]
        pads = {name: [(x, y) for _, x, y, *_ in self.figure.PARTS[name]] for name in self.figure.PARTS}
        self.places = {name: board_figure.middle([min(at), max(at)]) for name, at in pads.items()}
        self.key = rows(self.page("board.md"))

    def page(self, name):
        return (OVERVIEW / name).read_text()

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
        nets = self.figure.BOARD["circuit"]["P11C"]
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

    def part(self, letter):
        """The part that the disc of a letter points at."""
        _, disc, target = self.figure.ABOVE[letter]
        return nearest(target or disc, self.places)

    def words(self, *wanted):
        """{word: where it is} of the board's printing; a place is the middle of the word, about 0.8 of a letter wide."""
        out = {}
        for text, x, y, tall, turn in self.figure.BOARD["printing"]:
            if text in wanted:
                half = 0.4 * tall * len(text)
                along = {0: (half, tall / 2), 90: (-tall / 2, half), 270: (tall / 2, -half)}[turn % 360]
                out.setdefault(text, []).append((x + along[0], y + along[1]))
        return out

    def test_the_button_is_prog(self):
        self.assertEqual(self.part("P"), "SW10C")
        self.assertEqual(signals(self.circuit, "SW10C"), {"GND", "FPGA_PROGRAM_B"})
        self.assertTrue(self.key["P"].startswith("Button **PROG** |"))
        self.assertLess(min(math.dist(self.places["SW10C"], at) for at in self.words("PROG")["PROG"]), 6)

    def test_the_led_pairs_have_the_numbers_of_their_signals_and_balls(self):
        balls = dict(re.findall(r"^\| ([0-5]) +\| ([A-Z]+\d+) +\| LVCMOS33", self.page("specifications.md"), re.M))
        self.assertEqual(len(balls), 6)
        for number, ball in balls.items():
            self.assertEqual(self.circuit["U10F"][ball], f"FPGA_LED{number}")
        seen = set()
        for letter in "QRS":
            pair = re.match(r"LEDs (\d) and (\d) \|", self.key[letter]).groups()
            self.assertEqual(self.figure.ABOVE[letter][0], "LEDs {} and {}".format(*pair))
            wanted = {f"FPGA_LED{number}" for number in pair}
            found = {net for net in signals(self.circuit, self.part(letter)) if net.startswith("FPGA_LED")}
            self.assertEqual(found, wanted, letter)
            seen |= wanted
        self.assertEqual(len(seen), 6)

    def test_the_led_pwr_is_on_the_5_v_supply(self):
        self.assertEqual(self.part("Y"), "D11P")
        self.assertLessEqual({"P5.0V", "GND"}, signals(self.circuit, "D11P"))
        self.assertTrue(self.key["Y"].startswith("LED **PWR** | Lit while the board has its 5 V supply."))
        self.assertEqual(nearest(self.words("PWR")["PWR"][0], self.places), "D11P")

    def test_each_hdmi_socket_has_the_name_that_is_printed_at_it(self):
        words = {text: at for text, (at,) in self.words("TX0", "TX1", "RX0", "OVERLAY").items()}
        for letter, printed, net, name in (
            ("F", "TX0", "TX0_", "HDMI output 0"),
            ("G", "TX1", "TX1_", "HDMI output 1"),
            ("H", "RX0", "RX0_", "HDMI input 0"),
            ("J", "OVERLAY", "OV0_", "HDMI input 1"),
        ):
            part = self.part(letter)
            lanes = {signal for signal in signals(self.circuit, part) if re.search(r"_TMDS\d_[NP]$", signal)}
            self.assertTrue(lanes and all(lane.startswith(net) for lane in lanes), f"{letter}: {lanes}")
            self.assertEqual(nearest(self.places[part], words), printed)
            self.assertTrue(self.key[letter].startswith(f"{name}, **{printed}** |"), self.key[letter])
            self.assertEqual(self.figure.ABOVE[letter][0], name)

    def test_each_header_pin_has_the_word_that_is_printed_at_it(self):
        headers = {
            "T": ("P10C", {"3V": "P3.3V", "RX": "UART0_RX", "TX": "UART0_TX", "GND": "GND"}),
            "U": ("P15H", {"GND": "GND", "HAX7": "HAX_7", "HAX8": "HAX_8"}),
        }
        for letter, (part, nets) in headers.items():
            self.assertEqual(self.part(letter), part)
            for label, x, y, *_ in self.figure.PARTS[part]:
                words = {f"{text} {i}": at for text, spots in self.words(*nets).items() for i, at in enumerate(spots)}
                text = nearest((x, y), words).split()[0]
                self.assertEqual(self.circuit[part][label], nets[text], f"{part} pin {label} is at {text}")
                self.assertIn(f"**{text}**", self.key[letter])
        socket = {self.figure.pi_pin(label): net for label, net in self.circuit["P11C"].items()}
        self.assertEqual((socket[8], socket[10]), ("UART0_RX", "UART0_TX"))
        self.assertIn("the same wires as the Pi's pins 8 and 10", self.key["T"])

    def test_the_display_data_jumpers_join_output_0_to_input_0_or_to_the_fpga(self):
        words = {text: at for text, (at,) in self.words("SNOOP", "SOURCE").items()}
        output, source = (set(self.circuit[name].values()) for name in ("J10H", "J11H"))
        for part, line in (("P11H", "SCL"), ("P14H", "SDA")):
            nets = self.circuit[part]
            self.assertEqual([nets[pin] for pin in "123"], [f"DDC_{line}", f"DDC_{line}_SRC", f"TX0_{line}"])
            self.assertIn(nets["1"], source)
            self.assertIn(nets["2"], output)
            pins = {label: (x, y) for label, x, y, *_ in self.figure.PARTS[part]}
            across = {"1": words["SNOOP"][0], "2": words["SOURCE"][0]}  # each word is above the two pins of its jumper
            for pin, x in across.items():
                self.assertTrue(pins[pin][0] < x < pins[str(int(pin) + 1)][0], f"{part} {pin}")
            (square,) = [label for label, *_, shape, _ in self.figure.PARTS[part] if shape == 2]
            self.assertEqual(square, "1")
        self.assertIn(self.part("V"), ("P11H", "P14H"))
        self.assertIn("on the two pins next to the printed word **SNOOP** joins output 0 to input 0", self.key["V"])
        self.assertIn("on the two pins next to **SOURCE** joins it to the FPGA", self.key["V"])

    def test_the_jumper_jtag_mode_sets_the_mode_of_the_fpga(self):
        self.assertEqual(self.part("W"), "P10F")
        self.assertEqual(set(self.circuit["P10F"].values()), {"FPGA_MODE", "P3.3V"})
        self.assertTrue(self.key["W"].startswith("Jumper **JTAG MODE** |"))
        words = {text: at for text, (at,) in self.words("JTAG", "MODE").items()}  # two lines, the second at the jumper
        self.assertEqual(nearest(words["MODE"], self.places), "P10F")
        self.assertLess(math.dist(*words.values()), 1.5)

    def test_the_fan_plug_has_the_voltage_of_the_power_socket_and_is_switched_by_the_ball_of_its_row(self):
        self.assertEqual(self.part("X"), "P10P")
        self.assertEqual(self.circuit["P10P"]["2"], self.circuit["JP10P"]["1"])  # the plus of the power socket
        self.assertIn("FAN_PWM", through(self.circuit, "P10P", "1"))
        (ball,) = [ball for ball, net in self.circuit["U10F"].items() if net == "FAN_PWM"]
        self.assertIn(f"the FPGA switches from pin {ball}.", self.key["X"])
        self.assertTrue(self.key["X"].startswith("Fan plug, **FAN (12V)** |"))

    def test_the_usb_socket_goes_to_the_balls_of_its_row(self):
        self.assertEqual(self.part("N"), "P12H")
        self.assertIn("**FUSB**", self.key["N"])
        sockets = {name: at for name, at in self.places.items() if name[0] in "JP"}
        self.assertEqual(nearest(self.words("FUSB")["FUSB"][0], sockets), "P12H")
        data = {self.circuit["P12H"]["2"], self.circuit["P12H"]["3"]}
        wires = set().union(*(self.circuit[r].values() for r in ("R28H", "R30H")))
        self.assertLessEqual(data, wires)
        balls = {ball for ball, net in self.circuit["U10F"].items() if net in wires}
        self.assertEqual(balls, set(re.findall(r"\b[A-Z]\d+\b", self.key["N"])))

    def test_the_discs_are_on_the_sheet_and_clear_of_each_other(self):
        f = self.figure
        views = [(f.view("above"), f.ABOVE), (f.view("below"), f.BELOW)]
        self.assertEqual(board_figure.misplaced(f.WIDTH, f.HEIGHT, views), [])


if __name__ == "__main__":
    unittest.main()
