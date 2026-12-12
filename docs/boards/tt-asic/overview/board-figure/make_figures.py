# SPDX-License-Identifier: Apache-2.0
"""Draw the Tiny Tapeout demo boards from above: with the breakout in place, and with it lifted off.

    uv run --no-project docs/boards/tt-asic/overview/board-figure/make_figures.py

Writes each figure of FIGURES for the light and for the dark theme, beside the page that shows it. Positions and sizes
come from the geometry files, which extract_geometry.py took out of the boards' KiCad layouts. What a layout does not
hold is in the constants below, each with its source. The key of a figure is the table under it on its page: change
the marks and the table together (tools/test_tt_board_figures.py).
"""

import functools
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
BOARDS = HERE.parents[2]  # docs/boards
sys.path.insert(0, str(HERE.parents[4] / "tools"))
import board_figure as bf  # noqa: E402
from kicad_layout import corners, place  # noqa: E402

# The colours are those that the cameras of the boards show: demo boards and FPGA breakouts are purple, the breakout of
# a sky130 chip is blue or yellow-green, the PMOD sockets and the chips are black, the display is grey and a button has
# a light frame with a dark middle. No camera sees the DIP switches: black with white levers is the picture in the data
# sheet of their maker (CTS, series 193). A part whose colour is not known has the colour of the small parts.
PALETTE = bf.PALETTE | {
    "board": ("#4a2352", "#47224f"),
    "edge": ("#2b1231", "#8a6591"),
    "board parts": ("#75507c", "#714c78"),  # the small parts, which the figures do not name
    "FPGA breakout": ("#5d3a72", "#59376e"),
    "FPGA breakout parts": ("#83619a", "#7f5d96"),
    "sky130 breakout": ("#27476b", "#254467"),
    "sky130 breakout parts": ("#56779c", "#527398"),
    "display": ("#3a3d42", "#34373c"),
    "segment": ("#d9dde2", "#d9dde2"),
}
WIDTH, SHOWN, SCALE, MARGIN = 480, 560, 4.7, 40
LEFT, TOP, ACROSS, DOWN = 67, 17.5, 85, 80  # the demo board: the corner of its layout and its size, mm
WITH, WITHOUT = 48, 530  # where the top edge of the board is in each view
HEIGHT = 958

# Where a breakout sits: its own layout's mm plus this are the demo board's mm. Both of its plugs (J1 and J2, or J1 and
# J3) then fall on both sockets of the demo board, and its outline on the one printed there (BREAKOUT).
PLACES = {"fpga-breakout-v2.0": (52.225, -6.7), "sky130-breakout-v3.2": (-25.775, -24.7)}

# letter: (what it marks, where its disc is, the point its line leads to), in the demo board's mm. A letter stands for
# the same part in the figures of all demo boards. No I and no O, which read as digits.
DEMO = {
    "A": ("USB-C", (156.6, 20.0), (146.4, 20.0)),
    "B": ("display", (156.6, 74.0), (146.0, 74.0)),
    "C": ("DIP switches", (62.4, 42.5), (79.0, 42.5)),
    "D": ("CLOCK", (82.3, 69.4), (74.0, 69.4)),
    "E": ("RESET", (81.8, 75.3), (73.9, 81.4)),
    "F": ("BOOT", (156.6, 35.5), (147.0, 35.5)),
    "G": ("INPUT", (83.2, 101.5), None),
    "H": ("BIDIR", (106.06, 101.5), None),
    "J": ("OUTPUT", (128.92, 101.5), None),
}
UNDER = {
    "N": ("RP2350B", (99.0, 63.5), (106.5, 63.5)),
    "P": ("flash", (101.8, 45.4), (110.4, 45.4)),
    "Q": ("breakout sockets", (108.5, 31.6), None),
}
SOCKETS = {"Q": ((93.2, 37.0), (131.2, 53.0))}  # the points on the two sockets that the lines of Q lead to
FIGURES = {
    "tt-fpga/overview/board-figure/tt-fpga-board": {
        "demo": "demo-board-v3.2",
        "breakout": "fpga-breakout-v2.0",
        "colour": "FPGA breakout",
        "titles": ("With the FPGA breakout in place", "With the breakout lifted off"),
        "marks": DEMO
        | {
            "K": ("breakout", (92.5, 31.6), None),
            "L": ("FPGA", (126.0, 58.3), (115.2, 58.3)),
            "M": ("RGB LED", (109.5, 70.3), (116.63, 66.1)),
        },
        "ringed": {"M"},
        "under": UNDER,
    },
    "tt-asic/overview/board-figure/tt-asic-board-v3.2": {
        "demo": "demo-board-v3.2",
        "breakout": "sky130-breakout-v3.2",
        "colour": "sky130 breakout",
        "titles": ("With a sky130 chip in place", "With the breakout lifted off"),
        "marks": DEMO
        | {
            "K": ("breakout", (92.5, 69.0), None),
            "L": ("chip", (126.0, 56.5), (114.5, 50.5)),
            "M": ("supply holes", (133.0, 34.0), (127.665, 28.3)),
        },
        "ringed": set(),
        "under": UNDER,
    },
}


def read(name):
    return json.loads((HERE / f"{name}.json").read_text())


def view(top, shift=(0, 0)):
    """A view whose board starts at `top`, for a layout that lies `shift` mm away from the demo board's."""
    return bf.View(ACROSS, SCALE, (MARGIN, top), (LEFT - shift[0], TOP - shift[1]))


class Board:
    """One printed circuit board in one view and one theme."""

    def __init__(self, name, view, ink, mask):
        self.data = read(name)
        self.parts, self.view, self.ink, self.mask = self.data["parts"], view, ink, mask

    def pads(self, name, colour="metal"):
        return self.view.several(corners(self.parts[name]["pads"]), self.ink[colour])

    def centre(self, name):
        return bf.middle(self.parts[name]["body"])

    def base(self):
        edge = f' stroke="{self.ink["edge"]}" stroke-width="1.5" stroke-linejoin="round"'
        white = f'fill="none" stroke="{self.ink["printing"]}" stroke-width=".9"'
        lines = "".join("M" + self.view.points(p).replace(" ", "L") for p in self.data["printed lines"])
        return [
            self.view.polygon(self.data["outline"], self.ink[self.mask], edge),
            f'<path d="{lines}" {white}/>',
            self.view.several(self.data["printed shapes"], self.ink["printing"]),
            self.view.several(self.data["others"], self.ink[f"{self.mask} parts"]),
        ]

    def holes(self, *names):
        out = []
        for name in names:
            rows = [(bool(square), at) for square, _, _, _, centres in self.parts[name]["pads"] for at in centres]
            out.append("".join(bf.holes(self.view, rows, self.ink)))
        return out

    def chip(self, name, words="", angle=0):
        """A black body over its pads, with a dot at its first pad."""
        at = self.centre(name)
        first = self.parts[name]["pads"][0][4][0]
        dot = [a + 0.62 * (b - a) for a, b in zip(at, first)]
        out = [self.pads(name), self.view.polygon(self.parts[name]["body"], self.ink["body"])]
        if words:
            out.append(self.view.words(at, words, 9, self.ink["printing"], angle=angle))
        return ["".join([*out, self.view.circle(dot, 1.6, self.ink["metal"])])]

    def printed(self, sizes):
        """The words of the geometry file, as large as they are printed or in the type size given for them."""
        out = []
        for text, x, y, width, tall, angle, cut in self.data["printed words"]:
            size = sizes.get(text) or round(min(width / len(text) / 0.72, tall * 1.3) * SCALE, 1)
            colour = self.ink["printing"]
            if cut:  # a word cut out of a filled box
                long, high = max(width + 0.8, 0.72 * size * len(text) / SCALE + 0.8), 1.1 * size / SCALE
                box = [(i * long / 2, j * high / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                out.append(self.view.polygon([place(p, (x, y), angle) for p in box], colour))
                colour = self.ink[self.mask]
            out.append(self.view.words((x, y), text, size, colour, angle=angle))
        return out


def demo_board(name, view, ink):
    """A demo board without its breakout."""
    board = Board(name, view, ink, "board")
    parts = board.parts
    out = board.base()
    out += board.holes("J14", "J16", "J8", "J7", "J10", "J9", "J6", "J4", "J11", "J12", "J13")
    for hole in ("MT1", "MT2"):
        (_, across, _, _, (at,)), *_ = parts[hole]["pads"]
        out.append(view.circle(at, across / 2 * SCALE, ink["gold"]) + view.circle(at, 1.6 * SCALE, ink["hole"]))
    for socket in ("J11", "J12", "J13"):  # right-angled: the pins bend over the edge of the board into the body
        pins = [at for *_, centres in parts[socket]["pads"] for at in centres]
        (x1, y1), (x2, y2) = min(parts[socket]["body"]), max(parts[socket]["body"])
        y1, y2 = min(y1, y2), max(y1, y2)
        legs = [((x - 0.32, y), (x + 0.32, y), (x + 0.32, y1 + 0.2), (x - 0.32, y1 + 0.2)) for x, y in pins[:6]]
        out.append(view.several(legs, ink["metal"]))
        out.append(view.polygon([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], ink["body"], f' stroke="{ink["edge"]}"'))
        x, y = pins[0]
        out.append(view.circle((x, y), 5.6, "none", f' stroke="{ink["disc"]}" stroke-width="1.8"'))
        out.append(view.words((x2 - 0.4, y1 + 4.4), "pin 1", 11, ink["printing"], anchor="end"))
    out += [board.pads("J1"), view.polygon(parts["J1"]["body"], ink["metal"], f' stroke="{ink["body"]}"')]
    # the DIP switches: a lever beside each pad of the left side, with the size and the place the layout draws. On is the
    # lever down, towards the board: the arrow at ON in the maker's drawings of both parts that the layout names, the
    # 193-8MSR (CTS, series 193 data sheet) and the DSPV08LSGET (Kangshen, drawing KE-DSPV-008-S-A)
    out += [board.pads("SW1"), view.polygon(parts["SW1"]["body"], ink["body"])]
    levers = [at for *_, centres in parts["SW1"]["pads"] for at in centres if at[0] < board.centre("SW1")[0]]
    out.append("".join(view.box((x - 0.1, y), (3.0, 1.8), ink["printing"], 1) for x, y in levers))
    for button in ("SW2", "SW3", "SW4"):
        out += [board.pads(button), view.polygon(parts[button]["body"], ink["metal"])]
        out.append(view.circle(board.centre(button), 1.0 * SCALE, ink["body"]))  # a sign for the button, not its size
    out += [board.pads("U2"), view.polygon(parts["U2"]["body"], ink["display"])]
    out.append(view.several(parts["U2"]["segments"], ink["segment"]))
    out.append(view.circle((145.1, 77.3), 0.3 * SCALE, ink["segment"]))  # the point: a 0.6 mm box in the layout
    out += [board.pads(led) + view.polygon(parts[led]["body"], ink["gold"]) for led in ("D3", "D4", "D5")]
    out += board.chip("U1") + board.chip("U4") + board.chip("U3")
    out += [board.pads("Y1"), view.polygon(parts["Y1"]["body"], ink["metal"])]
    for socket in ("body", "second body"):
        out.append(view.polygon(parts["J5"][socket], ink["board parts"]))
    out.append(board.pads("J5", "gold"))
    out += board.printed({"v3.2": 10, "RP2350B": 8, "ui_in": 9, "uio": 9, "uo_out": 9, "RUN": 8, "ADC": 8})
    return ["".join(out)]


def fpga_breakout(name, view, ink, mask):
    board = Board(name, view, ink, mask)
    out = board.base() + board.holes("J3")
    out.append(board.pads("X1", "gold"))  # bare: the oscillator is not fitted
    out += [view.circle(board.centre(point), 0.75 * SCALE, ink["gold"]) for point in ("TP5", "TP6")]
    out += board.chip("U1") + board.chip("U2")
    out += [board.pads(led) + view.polygon(board.parts[led]["body"], ink["printing"]) for led in ("D1", "D3")]
    out += board.printed(
        {"FabricFox FPGASIC": 8.5, "v2.0": 8, "iCE40UP5K": 7, "FPGA ASIC simulator": 7.2, "tinytapeout.com": 7.2}
    )
    return ["".join(out)]


def sky130_breakout(name, view, ink, mask):
    board = Board(name, view, ink, mask)
    out = board.base() + board.holes("J2")
    out += [view.circle(board.centre(point), 0.5 * SCALE, ink["gold"]) for point in ("TP1", "TP2")]
    out += board.chip("U4") + board.chip("U1")
    out += board.printed(
        {"v3.2": 7, "GND": 8, "VCCD": 8, "VDDIO": 8, "VDDA": 8, "tinytapeout.com": 8, "QFN breakout": 8}
    )
    return ["".join(out)]


BREAKOUTS = {"fpga-breakout-v2.0": fpga_breakout, "sky130-breakout-v3.2": sky130_breakout}


def lines_of(marks, view, ink):
    """The two lines of the disc that stands for both sockets; its disc is drawn over them."""
    out = []
    for letter, ends in marks.items():
        for end in ends:
            out.append(view.line([UNDER[letter][1], end], ink["line-rim"], 4))
            out.append(view.line([UNDER[letter][1], end], ink["line"], 1.8))
            out.append(view.circle(end, 2.6, ink["disc"], f' stroke="{ink["disc-ink"]}" stroke-width="1.2"'))
    return out


def notices(figure):
    out = []
    for board in ("demo", "breakout"):
        source = read(figure[board])["source"]
        licence = f'{source["licence"]}, {source["copyright"]}\nhttps://www.apache.org/licenses/LICENSE-2.0\n'
        out.append(bf.notice(source, licence))
    return out


def draw(figure, theme):
    ink = bf.colours(PALETTE, theme)
    above, below = view(WITH), view(WITHOUT)
    breakout = figure["breakout"]
    body = [
        bf.words(MARGIN, WITH - 24, figure["titles"][0], bf.TITLE, ink["words"], "start"),
        *demo_board(figure["demo"], above, ink),
        *BREAKOUTS[breakout](breakout, view(WITH, PLACES[breakout]), ink, figure["colour"]),
        *bf.callouts(above, ink, figure["marks"], ringed=figure["ringed"]),
        bf.words(MARGIN, WITHOUT - 24, figure["titles"][1], bf.TITLE, ink["words"], "start"),
        *demo_board(figure["demo"], below, ink),
        *lines_of(SOCKETS, below, ink),
        *bf.callouts(below, ink, figure["under"]),
    ]
    return bf.svg(WIDTH, HEIGHT, SHOWN, ink, notices(figure), body)


def files():
    """{path under docs/boards: contents} of every figure in both themes."""
    out = {}
    for name, figure in FIGURES.items():
        out |= bf.files(name, functools.partial(draw, figure))
    return out


if __name__ == "__main__":
    for path, contents in files().items():
        (BOARDS / path).write_text(contents)
        print(f"wrote docs/boards/{path}")
