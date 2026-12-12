# SPDX-License-Identifier: CERN-OHL-1.2
"""Draw the NeTV2 from above and from below, with the letters of the key on the board's page.

    uv run --no-project docs/boards/netv2/overview/board-figure/make_figure.py

Writes netv2-board.svg (the light theme) and netv2-board-dark.svg (the dark one). Every position and every size comes
from geometry.json, which extract_geometry.py took out of the board's layout. Both views are at one scale. The key is
the table under the figure on docs/boards/netv2/overview/board.md: change ABOVE and BELOW and the table together
(tools/test_netv2_board_figure.py).
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools"))
import board_figure as bf  # noqa: E402

BOARD = json.loads((HERE / "geometry.json").read_text())
PARTS, OUTLINES = BOARD["parts"], BOARD["printed outlines"]
PALETTE = bf.PALETTE | {
    "board": ("#2d5a45", "#264d3b"),
    "edge": ("#17342a", "#4f8069"),
    "small": ("#44745d", "#3c6a54"),
    "opening": ("#6d7480", "#5d6470"),
}
WIDTH, HEIGHT, SHOWN = 520, 1026, 560  # the sheet in drawing units, and how wide a page shows it, px
SIZE, SCALE = 100, 4.4  # the board is 100 mm square; drawing units to a millimetre
MARGIN, HIGH, LOW = 40, 40, 548  # where the corner of the board is in the view from above and in the one from below
WORDS = 12  # the size of the printing: drawn larger than it is printed, so that it can be read

# letter: (what it points at, where its disc is, the point it leads to), in the layout's mm. Each view has a disc for
# every one of these parts that shows on that side; a part without a point has its disc on it.
# Letters, because the board has digits printed on it; no I and no O, which read as a 1 and a 0.
ABOVE = {
    "A": ("FPGA", (136.0, 139.0), None),
    "B": ("DDR3 memory", (159.47, 153.1), None),
    "C": ("SPI flash", (124.5, 158.6), (124.5, 164.0)),
    "D": ("PCIe card edge", (162.0, 95.0), (162.0, 101.6)),
    "E": ("Raspberry Pi socket", (147.8, 120.6), (153.0, 125.0)),
    "F": ("HDMI output 0", (106.0, 148.0), None),
    "G": ("HDMI output 1", (133.6, 184.0), (133.6, 177.0)),
    "H": ("HDMI input 0", (106.0, 124.0), None),
    "J": ("HDMI input 1", (153.0, 173.5), None),
    "K": ("Ethernet jack", (191.7, 140.4), None),
    "L": ("micro-SD slot", (193.0, 121.0), None),
    "M": ("power socket", (104.1, 181.2), None),
    "N": ("micro USB socket", (174.4, 184.0), (174.4, 177.0)),
    "P": ("PROG button", (184.75, 163.3), (184.75, 156.6)),
    "Q": ("LEDs 0 and 1", (96.0, 161.8), (101.5, 159.4)),
    "R": ("LEDs 2 and 3", (96.0, 135.8), (101.5, 135.2)),
    "S": ("LEDs 4 and 5", (164.1, 184.0), (164.1, 177.0)),
    "T": ("serial port pins", (187.0, 150.0), (191.6, 153.4)),
    "U": ("hax pins", (133.5, 108.3), (133.5, 115.2)),
    "V": ("display data jumpers", (118.0, 109.3), (124.0, 115.2)),
    "W": ("JTAG MODE jumper", (203.8, 155.1), (197.1, 155.1)),
    "X": ("fan plug", (198.2, 184.0), (197.0, 168.4)),
    "Y": ("power LED", (96.0, 170.6), (101.5, 171.7)),
}
BELOW = {
    "B": ("DDR3 memory", (159.47, 153.1), None),
    "D": ("PCIe card edge", (162.0, 95.0), (162.0, 101.6)),
    "E": ("Raspberry Pi socket", (165.2, 126.5), None),
}
# A Raspberry Pi with a 40-pin header, from its mechanical drawing, in mm: its size, and how far a mounting hole is from
# the two edges of its corner. The board has the same four holes, 58 x 49 mm apart, so they say where the Pi lies.
PI_SIZE, PI_HOLE = (85, 56), 3.5
PI_HOLES = ((123.5, 126.5), (181.5, 175.5))  # two opposite ones: at the USB end, and at the end with the SD card
BODIES = {"U10F": (23, 23), "U11D": (9, 14), "U10D": (9, 14)}  # mm, along the first two corner balls and across
# word of the printing: (where its middle is drawn, mm, and its turn), near the printed one and clear of the parts
PLACES = {
    "NeTV2 MVP": (140.5, 160.6, 0),
    "PVT1B - 07/18": (140.5, 157.2, 0),
    "TX0": (115.8, 148.0, -90),
    "RX0": (115.8, 124.0, -90),
    "TX1": (133.6, 167.4, 0),
    "OVERLAY": (153.0, 163.6, 0),
}


def pi_pin(label):
    """The Pi's number of a hole of the socket. The layout numbers the socket from the other side: pairs change places."""
    number = int(label)
    return number + 1 if number % 2 else number - 1


def pi_outline():
    """left, bottom, right and top of the Pi under the board: its header's edge is at the bottom, the SD card right."""
    (_, low), (right, _) = PI_HOLES
    right, bottom = right + PI_HOLE, low - PI_HOLE
    return right - PI_SIZE[0], bottom, right, bottom + PI_SIZE[1]


def view(side):
    top = HIGH if side == "above" else LOW
    return bf.View(SIZE, SCALE, (MARGIN, top), (100, 200), side, y_up=True)


def middle_and_size(corners):
    left, bottom, right, top = corners
    return ((left + right) / 2, (bottom + top) / 2), (right - left, top - bottom)


def pad_boxes(name):
    """[(centre, size)] of a part's pads; the parts this is used for stand square to the board."""
    return [((x, y), (h, w) if turn % 180 == 90 else (w, h)) for _, x, y, w, h, _, _, turn in PARTS[name]]


def extent(name):
    boxes = [(x - w / 2, y - h / 2, x + w / 2, y + h / 2) for (x, y), (w, h) in pad_boxes(name)]
    return [f(v) for f, v in zip((min, min, max, max), zip(*boxes))]


def many(side, boxes, fill):
    """Many boxes of one colour as a single path, which keeps the file small."""
    path = ""
    for (x, y), (w, h) in boxes:
        (x1, y1), (x2, y2) = sorted((side.at((x - w / 2, y - h / 2)), side.at((x + w / 2, y + h / 2))))
        path += f"M{x1:g} {y1:g}H{x2:g}V{y2:g}H{x1:g}Z"
    return f'<path d="{path}" fill="{fill}"/>'


def holes(side, name, ink):
    return bf.holes(side, [(label == "1", (x, y)) for label, x, y, *_ in PARTS[name]], ink, 1.8)


def socket(side, corners, ink, way):
    """The metal shell of a socket; `way` is the edge its opening is on."""
    left, bottom, right, top = corners
    opening = {
        "left": (left, bottom + 1.2, left + 3, top - 1.2),
        "right": (right - 3, bottom + 1.2, right, top - 1.2),
        "up": (left + 1.2, top - 3, right - 1.2, top),
    }[way]
    rim = f' stroke="{ink["hole"]}" stroke-width=".8"'
    return [
        side.box(*middle_and_size(corners), ink["metal"], 2, rim),
        side.box(*middle_and_size(opening), ink["opening"], 1),
    ]


def chip(side, name, ink):
    """A chip that stands at 45 degrees, around its four corner balls; the dot is at ball A1."""
    balls = [(x, y) for _, x, y, *_ in PARTS[name]]
    centre = bf.middle(balls)
    along, across = (
        [(q - p) / sum((v - u) ** 2 for u, v in zip(balls[0], ball)) ** 0.5 for p, q in zip(balls[0], ball)]
        for ball in (balls[1], balls[3])
    )
    (w, h), corners = BODIES[name], []
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        corners.append([c + a * w / 2 * u + b * h / 2 * v for c, u, v in zip(centre, along, across)])
    dot = [c + 0.88 * (ball - c) for c, ball in zip(centre, balls[0])]
    return [side.polygon(corners, ink["body"]), side.circle(dot, 2.2, ink["metal"])]


def base(side, ink):
    """The board and the gold fingers of its card edge: row B is on the upper face, row A on the lower one."""
    row = "B" if side.side == "above" else "A"
    fingers = [box for box, pad in zip(pad_boxes("P13H"), PARTS["P13H"]) if pad[0].startswith(row)]
    return [
        side.polygon(BOARD["outline"], ink["board"], f' stroke="{ink["edge"]}" stroke-width="1.5"'),
        many(side, fingers, ink["gold"]),
        *[side.circle((x, y), hole / 2 * SCALE, ink["paper"], f' stroke="{ink["gold"]}" stroke-width="2"') for x, y, hole in BOARD["holes"]],
    ]


def from_above(side, ink):
    rim = f' stroke="{ink["hole"]}" stroke-width=".8"'
    out = base(side, ink) + [many(side, map(middle_and_size, BOARD["others"]), ink["small"])]
    for name in ("P11C", "P10C", "P10F", "P11H", "P14H", "P15H"):
        out += holes(side, name, ink)
    for name in ("U10C", "U10E", "SW10C", "P10H", "P12H", "JP10P"):
        out.append(many(side, pad_boxes(name), ink["metal"]))
    for name, colour in (("U10C", "body"), ("U10E", "body"), ("SW10C", "metal"), ("JP10P", "body"), ("P10P", "printing")):
        out.append(side.box(*middle_and_size(OUTLINES[name]), ink[colour], 1.5, rim))
    out.append(side.circle(middle_and_size(OUTLINES["SW10C"])[0], 1.5 * SCALE, ink["body"]))
    out += chip(side, "U10F", ink) + chip(side, "U11D", ink)
    for name, way in (("J10H", "left"), ("J11H", "left"), ("J12H", "up"), ("J10E", "right"), ("J11E", "right")):
        out += socket(side, OUTLINES[name], ink, way)
    for name in ("P10H", "P12H"):  # the layout prints only the front line of these two: their depth is their pads'
        left, _, right, top = OUTLINES[name]
        out += socket(side, (left, extent(name)[1] + 1, right, top), ink, "up")
    for name in ("D10F", "D11F", "D12F", "D11P"):
        out.append(side.box(*middle_and_size(extent(name)), ink["printing"], 1.5))
    for text, *_ in BOARD["printing"]:
        if text in PLACES:
            x, y, turn = PLACES[text]
            out.append(side.words((x, y), text, WORDS, ink["printing"], angle=turn))
    return out


def from_below(side, ink):
    out = base(side, ink)
    for name in ("P10C", "P10F", "P11H", "P14H", "P15H"):
        out += holes(side, name, ink)
    out += chip(side, "U10D", ink)
    out.append(side.box(*middle_and_size(OUTLINES["P11C"]), ink["body"], 1, f' stroke="{ink["metal"]}"'))
    pins = {label: (x, y) for label, x, y, *_ in PARTS["P11C"]}
    out += [side.box(pin, (1, 1), ink["metal"], 0.5) for pin in pins.values()]
    for label in ("1", "2", "19", "20"):
        up = 3.6 if label in ("2", "20") else -3.6
        out.append(side.words((pins[label][0], pins[label][1] + up), str(pi_pin(label)), WORDS, ink["printing"]))
    left, bottom, right, top = pi_outline()
    out.append(
        side.box(
            *middle_and_size((left, bottom, right, top)), "none", 3 * SCALE,
            f' stroke="{ink["printing"]}" stroke-width="1.5" stroke-dasharray="7 5"',
        )
    )
    for point, text, turn in (
        ((151.5, 171.5), "The Raspberry Pi lies here", 0),
        ((right - 3, 150), "its SD card end", 90),
        ((left + 3, 150), "its USB end", 90),
    ):
        out.append(side.words(point, text, WORDS, ink["printing"], angle=turn))
    return out


def notices():
    """What the CERN OHL v1.2 wants with every copy; its text is in LICENSE.netv2-mainboard."""
    return bf.notice(
        BOARD["source"],
        "Copyright 2018 Alphamax LLC. Copyrights: CERN OHL v1.2. Patents: Apache 2.0. (both printed on the board) You may redistribute and modify this drawing "
        "under the terms of the CERN OHL v.1.2 (https://cern.ch/cernohl). It is distributed WITHOUT ANY EXPRESS OR "
        "IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. "
        "Documentation Location of this drawing: https://github.com/fpgas-online/fpgas.online-docs, "
        "docs/boards/netv2/overview/board-figure. ",
    )


def draw(theme):
    ink = bf.colours(PALETTE, theme)
    above, below = view("above"), view("below")
    body = [
        bf.words(MARGIN, 12, "From above", bf.TITLE, ink["words"], "start"),
        *from_above(above, ink),
        *bf.callouts(above, ink, ABOVE),
        bf.words(MARGIN, LOW - 20, "From below", bf.TITLE, ink["words"], "start"),
        *from_below(below, ink),
        *bf.callouts(below, ink, BELOW),
    ]
    return bf.svg(WIDTH, HEIGHT, SHOWN, ink, [notices()], body)


def files():
    return bf.files("netv2-board", draw)


if __name__ == "__main__":
    print(bf.misplaced(WIDTH, HEIGHT, [(view("above"), ABOVE), (view("below"), BELOW)]))
    for name, contents in files().items():
        (HERE / name).write_text(contents)
        print(f"wrote {name}, {len(contents)} bytes")
