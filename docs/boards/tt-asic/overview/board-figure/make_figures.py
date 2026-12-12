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
    "TT04 breakout": ("#5d3a72", "#59376e"),  # purple as its demo board: the camera at a TT03p5 board
    "TT04 breakout parts": ("#83619a", "#7f5d96"),
    "display": ("#3a3d42", "#34373c"),
    "segment": ("#d9dde2", "#d9dde2"),
    "led": bf.PALETTE["gold"],
}
# The boards of TT07 are dark green with pink printing and silver pads: the camera at one, and the picture in
# tt-demo-pcb, doc/img/tt07-demoboard.jpg. The small round sockets of its breakout are white with a gold pin.
TT07 = {
    "board": ("#23413f", "#22403e"),
    "edge": ("#122523", "#6f9490"),
    "board parts": ("#4f716e", "#4b6d6a"),
    "TT07 breakout": ("#31544f", "#2f514c"),
    "TT07 breakout parts": ("#5f827d", "#5b7e79"),
    "silk": ("#efb7e3", "#efb7e3"),
    "gold": ("#c9ced6", "#c9ced6"),
}
SCALE, MARGIN = 4.7, 40
SHOWN = 560 / 480  # px on the page to a drawing unit, the same in every figure, so that the letters are as large

# A demo board: the parts of its layout that the drawing treats in the same way on every board.
#   corner, size  of the board, in the layout's mm
#   tops          where its top edge is on the sheet: with the breakout and without it (or None), and the sheet's height
#   holes         the headers and the places for one
#   words         the type size of a printed word that would otherwise be too small or too large
DEMOS = {
    "demo-board-v1.2.1": {
        "corner": (56.5, 53.5),
        "size": (104.5, 81),
        "tops": (74, None, 502),
        "holes": "J9 J14 J13 J12 J10 J2 J17 J8 J1 J3 J5 J6",
        "mounts": "MT1 MT2 MT3 MT4",
        "sockets": {"G": "J3", "H": "J5", "J": "J6"},
        "usb": "J15",
        "dip": "SW4",
        "buttons": "SW1 SW2 SW3",
        "display": "U1",
        "leds": "D1 D2 D3 D4",
        "chips": "U6 U5 U7 U4",
        "words": {"v1.2.1": 6, "TinyTapeout 4+": 10},
    },
    "demo-board-v2.1.0": {
        "corner": (59.5, 53.5),
        "size": (99.5, 78),
        "tops": (74, 546, 962),
        "holes": "J9 J14 J13 J12 J10 J2 J17 J8 J1 J3 J5 J6",
        "mounts": "MT1 MT2 MT3 MT4",
        "sockets": {"G": "J3", "H": "J5", "J": "J6"},
        "usb": "J20",
        "dip": "SW4",
        "buttons": "SW1 SW2 SW3",
        "display": "U1",
        "leds": "D1 D2 D3",
        "chips": "U6 U5",
        "words": {"v2.1.0": 10, "ui_in": 7, "uio": 6, "uo_out": 7},
    },
    "demo-board-v3.2": {
        "corner": (67, 17.5),
        "size": (85, 80),
        "tops": (48, 530, 958),
        "holes": "J14 J16 J8 J7 J10 J9 J6 J4 J11 J12 J13",
        "mounts": "MT1 MT2",
        "sockets": {"G": "J11", "H": "J12", "J": "J13"},
        "usb": "J1",
        "dip": "SW1",
        "buttons": "SW2 SW3 SW4",
        "display": "U2",
        "leds": "D3 D4 D5",
        "chips": "U1 U4 U3",
        "words": {"v3.2": 10, "RP2350B": 8, "ui_in": 9, "uio": 9, "uo_out": 9, "RUN": 8, "ADC": 8},
    },
}

# Where a breakout sits: its own layout's mm plus this are the demo board's mm. Both of its plugs (J1 and J2, J1 and
# J3, or CON1 and CON2) then fall on both connectors of the demo board, and its outline on the one printed there.
PLACES = {
    "fpga-breakout-v2.0": (52.225, -6.7),
    "sky130-breakout-v3.2": (-25.775, -24.7),
    "tt07-breakout-v1.1": (46.5, 47.5),
    "tt04-breakout-v3.3": (47.92, 42.6),
}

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
    "N": ("microcontroller", (99.0, 63.5), (106.5, 63.5)),
    "P": ("flash", (101.8, 45.4), (110.4, 45.4)),
    "Q": ("breakout connectors", (108.5, 31.6), None),
}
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
        "connectors": ((93.2, 37.0), (131.2, 53.0)),  # the points that the two lines of Q lead to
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
        "connectors": ((93.2, 37.0), (131.2, 53.0)),
    },
    "tt-asic/overview/board-figure/tt-asic-board-v2.1.0": {
        "demo": "demo-board-v2.1.0",
        "breakout": "tt07-breakout-v1.1",
        "colour": "TT07 breakout",
        "ink": TT07,
        "titles": ("With the TT07 chip in place", "With the breakout lifted off"),
        "marks": {
            "A": ("USB-C", (135.6, 50.4), (129.4, 54.2)),
            "B": ("display", (163.6, 100.0), (156.4, 100.0)),
            "C": ("DIP switches", (84.6, 85.0), None),
            "D": ("CLOCK", (86.6, 114.4), (85.5, 106.2)),
            "E": ("RESET", (76.9, 114.4), (78.0, 106.2)),
            "F": ("BOOT", (54.9, 81.7), (64.0, 81.7)),
            "G": ("INPUT", (84.4, 135.0), None),
            "H": ("BIDIR", (107.2, 135.0), None),
            "J": ("OUTPUT", (130.1, 135.0), None),
            "K": ("breakout", (137.0, 92.0), None),
            "L": ("chip", (116.9, 99.5), (116.9, 91.5)),
            "M": ("analog sockets", (137.3, 69.2), (133.0, 74.0)),
        },
        "ringed": set(),
        "under": {
            "N": ("microcontroller", (107.5, 86.5), (116.6, 86.5)),
            "P": ("flash", (105.2, 76.0), (111.9, 72.8)),
            "Q": ("breakout connectors", (117.0, 108.0), None),
        },
        "connectors": ((98.3, 108.0), (135.7, 108.0)),
    },
    "tt-asic/overview/board-figure/tt-asic-board-v1.2.1": {
        "demo": "demo-board-v1.2.1",
        "breakout": "tt04-breakout-v3.3",
        "colour": "TT04 breakout",
        "titles": ("With the TT04 chip in place", None),
        "marks": {
            "A": ("USB-C", (95.0, 49.0), (87.6, 55.0)),
            "B": ("display", (165.6, 111.5), (149.9, 111.5)),
            "C": ("DIP switches", (78.5, 98.4), (78.5, 92.9)),
            "D": ("CLOCK", (107.2, 118.2), (99.6, 120.4)),
            "E": ("RESET", (129.6, 118.2), (122.0, 120.4)),
            "F": ("BOOT", (51.9, 81.9), (60.8, 81.9)),
            "G": ("INPUT", (81.0, 137.5), None),
            "H": ("BIDIR", (103.9, 137.5), None),
            "J": ("OUTPUT", (126.8, 137.5), None),
            "K": ("breakout", (103.0, 92.0), None),
            "L": ("chip", (128.2, 93.4), (119.9, 86.1)),
            "M": ("flash of the chip", (157.4, 83.0), (149.9, 81.0)),
            "N": ("microcontroller", (92.0, 107.8), (84.0, 112.7)),
            "P": ("flash", (84.6, 101.2), (76.0, 104.0)),
        },
        "ringed": set(),
        "under": {},
    },
}


def read(name):
    return json.loads((HERE / f"{name}.json").read_text())


def view(demo, top, shift=(0, 0)):
    """A view whose board starts at `top`, for a layout that lies `shift` mm away from the demo board's."""
    (left, up), (across, _) = DEMOS[demo]["corner"], DEMOS[demo]["size"]
    return bf.View(across, SCALE, (MARGIN, top), (left - shift[0], up - shift[1]))


def sheet(figure):
    """Width and height of the sheet of a figure, in drawing units."""
    demo = DEMOS[figure["demo"]]
    return round(demo["size"][0] * SCALE + 2 * MARGIN), demo["tops"][2]


def views(figure):
    """[(view, marks)] of a figure: with the breakout, and without it where the demo board has parts under it."""
    tops = DEMOS[figure["demo"]]["tops"]
    out = [(view(figure["demo"], tops[0]), figure["marks"])]
    return out + [(view(figure["demo"], tops[1]), figure["under"])] if figure["under"] else out


class Board:
    """One printed circuit board in one view and one theme."""

    def __init__(self, name, view, ink, mask):
        self.data = read(name)
        self.parts, self.view, self.ink, self.mask = self.data["parts"], view, ink, mask
        self.silk = ink.get("silk", ink["printing"])  # the colour of the printing on the board

    def pads(self, name, colour="metal"):
        return self.view.several(corners(self.parts[name]["pads"]), self.ink[colour])

    def centre(self, name):
        return bf.middle(self.parts[name]["body"])

    def base(self):
        edge = f' stroke="{self.ink["edge"]}" stroke-width="1.5" stroke-linejoin="round"'
        white = f'fill="none" stroke="{self.silk}" stroke-width=".9"'
        lines = "".join("M" + self.view.points(p).replace(" ", "L") for p in self.data["printed lines"])
        return [
            self.view.polygon(self.data["outline"], self.ink[self.mask], edge),
            f'<path d="{lines}" {white}/>',
            self.view.several(self.data["printed shapes"], self.silk),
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
            colour = self.silk
            if cut:  # a word cut out of a filled box
                long, high = max(width + 0.8, 0.72 * size * len(text) / SCALE + 0.8), 1.1 * size / SCALE
                box = [(i * long / 2, j * high / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                out.append(self.view.polygon([place(p, (x, y), angle) for p in box], colour))
                colour = self.ink[self.mask]
            out.append(self.view.words((x, y), text, size, colour, angle=angle))
        return out


def connectors(board):
    """What the breakout plugs into: two fine sockets on v3, two pin headers with two rows of 20 pins on v1 and v2."""
    view, ink, parts = board.view, board.ink, board.parts
    if "J5" in parts and "second body" in parts["J5"]:
        bodies = [view.polygon(parts["J5"][socket], ink["board parts"]) for socket in ("body", "second body")]
        return [*bodies, board.pads("J5", "gold")]
    out = [board.pads("J4")]
    for header in ("J16", "J18"):
        (x, y), pitch = board.centre(header), 2.54
        pins = [(x + i * pitch / 2, y + (n - 9.5) * pitch) for i in (-1, 1) for n in range(20)]
        out.append(view.polygon(parts[header]["body"], ink["body"]))
        out.append("".join(view.box(pin, (0.64, 0.64), ink["metal"]) for pin in pins))
    return out


def levers(part):
    """The middle and the size of the lever of each DIP switch, all of them off.

    v2 and v3: the levers are beside the pads of the left side, with the size and the place that the layout of v3.2
    draws. On is the lever down, towards the board: the arrow at ON in the maker's drawings of both parts that the
    layouts name, the 193-8MSR (CTS, series 193 data sheet) and the DSPV08LSGET (Kangshen, drawing KE-DSPV-008-S-A).
    v1: the levers slide on the top, left for OFF and right for ON, which is printed above them. They are drawn off,
    as in the picture of the board in tt-demo-pcb (doc/img/tt04-demoboard-render.jpg); their size is a sign.
    """
    middle = bf.middle(part["body"])[0]
    left = [at for *_, centres in part["pads"] for at in centres if at[0] < middle]
    slide = max(x for x, _ in part["body"]) - min(x for x, _ in part["body"]) < 7
    return [((middle - 0.8, y), (1.5, 1.3)) if slide else ((x - 0.1, y), (3.0, 1.8)) for x, y in left]


def dip_switches(board, name):
    part, ink, view = board.parts[name], board.ink, board.view
    return [
        board.pads(name),
        view.polygon(part["body"], ink["body"]),
        "".join(view.box(at, size, ink["printing"], 1) for at, size in levers(part)),
    ]


def demo_board(name, view, ink):
    """A demo board without its breakout."""
    board, spec = Board(name, view, ink, "board"), DEMOS[name]
    parts = board.parts
    out = board.base()
    out += board.holes(*spec["holes"].split())
    for hole in spec["mounts"].split():
        (_, across, _, _, (at,)), *_ = parts[hole]["pads"]
        out.append(view.circle(at, across / 2 * SCALE, ink["gold"]) + view.circle(at, 1.6 * SCALE, ink["hole"]))
    for socket in spec["sockets"].values():  # right-angled: the pins bend over the edge of the board into the body
        pins = [at for *_, centres in parts[socket]["pads"] for at in centres]
        (x1, y1), (x2, y2) = min(parts[socket]["body"]), max(parts[socket]["body"])
        y1, y2 = min(y1, y2), max(y1, y2)
        legs = [((x - 0.32, y), (x + 0.32, y), (x + 0.32, y1 + 0.2), (x - 0.32, y1 + 0.2)) for x, y in pins[:6]]
        out.append(view.several(legs, ink["metal"]))
        out.append(view.polygon([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], ink["body"], f' stroke="{ink["edge"]}"'))
        x, y = pins[0]
        out.append(view.circle((x, y), 5.6, "none", f' stroke="{ink["disc"]}" stroke-width="1.8"'))
        out.append(view.words((x2 - 0.4, y1 + 4.4), "pin 1", 11, ink["printing"], anchor="end"))
    usb, display = spec["usb"], spec["display"]
    out += [board.pads(usb), view.polygon(parts[usb]["body"], ink["metal"], f' stroke="{ink["body"]}"')]
    out += dip_switches(board, spec["dip"])
    for button in spec["buttons"].split():
        out += [board.pads(button), view.polygon(parts[button]["body"], ink["metal"])]
        out.append(view.circle(board.centre(button), 1.0 * SCALE, ink["body"]))  # a sign for the button, not its size
    out += [board.pads(display), view.polygon(parts[display]["body"], ink["display"])]
    out.append(view.several(parts[display]["segments"], ink["segment"]))
    x, y = board.centre(display)
    out.append(view.circle((x + 2.6, y + 3.3), 0.3 * SCALE, ink["segment"]))  # the point: a 0.6 mm box in the layout
    out += [board.pads(led) + view.polygon(parts[led]["body"], ink["led"]) for led in spec["leds"].split()]
    for chip in spec["chips"].split():
        out += board.chip(chip)
    out += [board.pads("Y1"), view.polygon(parts["Y1"]["body"], ink["metal"])]
    out += connectors(board)
    out += board.printed(spec["words"])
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


def tt07_breakout(name, view, ink, mask):
    board = Board(name, view, ink, mask)
    out = board.base() + board.holes("J1") + board.chip("U1")
    for socket in (f"J{n}" for n in range(2, 14)):
        centre = board.centre(socket)
        out += [board.pads(socket), view.polygon(board.parts[socket]["body"], ink["printing"])]
        out += [view.circle(centre, 0.95 * SCALE, ink["metal"]), view.circle(centre, 0.4 * SCALE, ink["led"])]
    out += board.printed({"CTRL": 7, "v1.1": 7, "tinytapeout.com": 7.5, "QFN and analog breakout": 8.5})
    return ["".join(out)]


def tt04_breakout(name, view, ink, mask):
    board = Board(name, view, ink, mask)
    return ["".join(board.base() + board.chip("U1") + board.printed({"v3.3": 8, "tinytapeout.com": 8}))]


BREAKOUTS = {
    "fpga-breakout-v2.0": fpga_breakout,
    "sky130-breakout-v3.2": sky130_breakout,
    "tt07-breakout-v1.1": tt07_breakout,
    "tt04-breakout-v3.3": tt04_breakout,
}


def lines_of(figure, view, ink):
    """The two lines of the disc that stands for both connectors; its disc is drawn over them."""
    out, (_, disc, _) = [], figure["under"]["Q"]
    for end in figure["connectors"]:
        out.append(view.line([disc, end], ink["line-rim"], 4))
        out.append(view.line([disc, end], ink["line"], 1.8))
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
    ink = bf.colours(PALETTE | figure.get("ink", {}), theme)
    breakout, (width, height) = figure["breakout"], sheet(figure)
    (above, _), *below = views(figure)
    tops = DEMOS[figure["demo"]]["tops"]
    body = [
        bf.words(MARGIN, 24, figure["titles"][0], bf.TITLE, ink["words"], "start"),
        *demo_board(figure["demo"], above, ink),
        *BREAKOUTS[breakout](breakout, view(figure["demo"], tops[0], PLACES[breakout]), ink, figure["colour"]),
        *bf.callouts(above, ink, figure["marks"], ringed=figure["ringed"]),
    ]
    for lower, marks in below:
        body += [
            bf.words(MARGIN, tops[1] - 24, figure["titles"][1], bf.TITLE, ink["words"], "start"),
            *demo_board(figure["demo"], lower, ink),
            *lines_of(figure, lower, ink),
            *bf.callouts(lower, ink, marks),
        ]
    return bf.svg(width, height, round(SHOWN * width), ink, notices(figure), body)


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
