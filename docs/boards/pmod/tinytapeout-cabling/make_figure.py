#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Draw the three ribbons between a Tiny Tapeout demo board and the Pmod HAT on a Raspberry Pi, light and dark.

Run: uv run --no-project docs/boards/pmod/tinytapeout-cabling/make_figure.py

Both boards are seen from above and to one scale. The path and the width of a ribbon are a sign; which side of it
pin 1 is on is not. Seen from above, every ribbon leaves the demo board with pin 1 on the left of somebody who walks
along it, and arrives at the HAT with pin 1 on the right, because both sockets have pin 1 at the upper right for
somebody who looks into them. So a ribbon that joins pin 1 to pin 1 turns over an odd number of times on its way,
whichever way the boards lie. The figure draws that as one turn.

Where the numbers are from:
  The demo board's sockets: the layout of demo board v3.2, demo-board-v3.2.json of the Tiny Tapeout board figures.
  The HAT and the Raspberry Pi: tools/pmod_hat.py.
  The plugs: ten wires, so that pins 6 and 12 stay free (docs/wiring/tt-fpga in fpgas.online-test-designs PR 387).
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools"))

import board_figure as bf  # noqa: E402
import pmod_hat as ph  # noqa: E402
from pmod_hat import PORTS, port, trace  # noqa: E402

NAME = "tinytapeout-cabling"
LAYOUT = HERE.parents[1] / "tt-asic" / "overview" / "board-figure" / "demo-board-v3.2.json"
PALETTE = bf.PALETTE | ph.PALETTE | {
    "board": ("#4a2352", "#47224f"),  # the demo board, as in its own figures
    "edge": ("#2b1231", "#8a6591"),
    # each ribbon: one side, the other side. The colours are those of the cable picture in fpgas.online-test-designs.
    "INPUT": ("#b3471d", "#c2541f"),
    "INPUT back": ("#d98a68", "#9c4320"),
    "BIDIR": ("#6b4a9e", "#7f5cb8"),
    "BIDIR back": ("#a78fce", "#64498f"),
    "OUTPUT": ("#0f766b", "#15857a"),
    "OUTPUT back": ("#63b0a7", "#0f5c54"),
}
WIDTH, HEIGHT, SHOWN = 520, 656, 607
SCALE = 4

DEMO_LEFT, DEMO_TOP, DEMO_SHOWN = 50, 40, 19  # its top left corner on the sheet, and how many mm of it are drawn
DEMO_CORNER, DEMO_WIDE, DEMO_EDGE = 67, 85, 97.5  # the layout's x of the left edge, the width, the y of the PMOD edge
demo = bf.View(DEMO_WIDE, SCALE, (DEMO_LEFT, DEMO_TOP), (DEMO_CORNER, DEMO_EDGE - DEMO_SHOWN))
hat = bf.View(65, SCALE, (136, 318), (0, 56.5), y_up=True)  # y upwards, from the lower left corner of the HAT

# ribbon: the HAT port it goes to, the demo board's socket in the layout, the points its middle goes through on the
# sheet between the two plugs, the part of its length in which it turns over, and where its name is
RIBBONS = {
    "OUTPUT": (
        "JC",
        "J13",
        [
            (295, 260),
            (293, 420),
            (293, 560),
            (293, 588),
            (293, 606),
            (286, 622),
            (270, 629),
            (254, 622),
            (247, 606),
        ],
        (0.08, 0.16),
        (295, 203),
    ),
    "INPUT": ("JA", "J11", [(112, 226), (72, 262), (54, 310), (62, 354)], (0.52, 0.8), (122, 203)),
    "BIDIR": (
        "JB",
        "J12",
        [(202, 230), (130, 254), (44, 272), (20, 320), (20, 410), (42, 458)],
        (0.5, 0.68),
        (206, 231),
    ),
}


def sockets():
    """{name: {pin: its place in the layout}} of the demo board."""
    parts = json.loads(LAYOUT.read_text())["parts"]
    return {name: {int(p): (x, y) for p, _, x, y in parts[part]["nets"]} for name, (_, part, *_) in RIBBONS.items()}


def ribbon(name):
    """[(x, y, the way to its pin 1 edge, as a vector on the sheet)] along the middle of a ribbon, demo board first."""
    to, _, via, (first, last), _ = RIBBONS[name]
    start, end = ends(name)
    heading = {"left": (1, 0), "bottom": (0, -1)}[PORTS[to][0]]
    after = (end[0] + 20 * heading[0], end[1] + 20 * heading[1])
    return ph.turning([(start[0], start[1] - 60), start, *via, end, after], first, last)


def ends(name):
    """Where a ribbon leaves the plug at the demo board and enters the plug at the HAT, on the sheet."""
    (x1, _), (x2, _) = sockets()[name][1], sockets()[name][5]
    start = demo.at(((x1 + x2) / 2, DEMO_EDGE + 8.5 + ph.PLUG))
    to = RIBBONS[name][0]
    (a, b), (c, d) = port(to)[1], port(to)[5]
    out = -ph.OVERHANG - ph.PLUG
    return start, hat.at((out, (b + d) / 2) if PORTS[to][0] == "left" else ((a + c) / 2, out))


def plug(view, pins, way, name, port_name, ink):
    """A plug of a ribbon: the sockets of the demo board reach 8.5 mm over its edge."""
    depth = ph.OUTER + ph.OVERHANG if view is hat else DEMO_EDGE + 8.5 - pins[7][1]
    return ph.plug(view, pins, way, depth, ink[name], port_name, ink)


def demo_board(ink):
    """The edge of the demo board with the PMOD sockets; the rest of the board is above the broken line."""
    x1, y1 = demo.at((DEMO_CORNER, DEMO_EDGE - DEMO_SHOWN))
    x2, y2 = demo.at((DEMO_CORNER + DEMO_WIDE, DEMO_EDGE))
    teeth = [(x1 + (x2 - x1) * i / 24, y1 + (6 if i % 2 else 0)) for i in range(25)]
    path = f"M{trace(teeth)}V{y2 - 12:g}Q{x2:g} {y2:g} {x2 - 12:g} {y2:g}H{x1 + 12:g}Q{x1:g} {y2:g} {x1:g} {y2 - 12:g}Z"
    return [f'<path d="{path}" fill="{ink["board"]}" stroke="{ink["edge"]}" stroke-width="1.6"/>']


def draw(theme):
    ink = bf.colours(PALETTE, theme)
    body = [bf.words(DEMO_LEFT, 20, "Tiny Tapeout demo board, PMOD edge", 15, ink["words"], "start")]
    body += [*demo_board(ink), *ph.raspberry_pi(hat, ink), *ph.hat_board(hat, ink)]
    for name, (to, *_) in RIBBONS.items():
        here, there = sockets()[name], port(to)
        way = (-1, 0) if PORTS[to][0] == "left" else (0, -1)
        body += [*ph.band(ribbon(name), ink[name], ink[f"{name} back"], ink), *plug(demo, here, (0, 1), name, "", ink)]
        body += plug(hat, there, way, name, to, ink)
        body += [*ph.pads(demo, here, ink), *ph.pads(hat, there, ink)]
        middle = (here[1][0] + here[6][0]) / 2
        body.append(demo.words((middle, DEMO_EDGE - 14.6), name, 15, ink["printing"]))
    return bf.svg(WIDTH, HEIGHT, SHOWN, ink, [], [*body, *labels(ink)])


def labels(ink):
    out = []
    for name, (to, *_, (x, y)) in RIBBONS.items():
        wide = 8.6 * len(f"{name} to {to}") + 14
        place = f'x="{x - wide / 2:.5g}" y="{y - 12}" width="{wide:.4g}" height="24" rx="4"'
        out.append(f'<rect {place} fill="{ink[name]}"/>')
        out.append(bf.words(x, y, f"{name} to {to}", 14, "#ffffff"))
    out.append(hat.words((53.8, 17.2), "power jack", 13, ink["printing"]))
    out.append(hat.words((53.5, 46.2), "40-pin", 13, ink["printing"]))
    out.append(hat.words((53.5, 42.6), "header", 13, ink["printing"]))
    out.append(hat.words((53.5, 32), "PMOD HAT", 14, ink["printing"]))
    x, y = hat.at((90.5, 28))
    out.append(bf.words(x, y, "Raspberry Pi, USB and Ethernet end", 13, ink["words"], angle=90))
    out.append(ph.pin_1(326, 590, ink))
    out.append(f'<path d="M318 617H334" stroke="{ink["hole"]}" stroke-width="7"/>')
    out.append(f'<path d="M318 617H334" stroke="{ink["gold"]}" stroke-width="4.5"/>')
    out.append(bf.words(342, 590, "pin 1", 14, ink["words"], "start"))
    out.append(bf.words(342, 617, "pin 1 side of the ribbon", 12, ink["words"], "start"))
    return out


def files():
    return bf.files(NAME, draw)


if __name__ == "__main__":
    for path, contents in files().items():
        (HERE / path).write_text(contents)
        print(f"wrote {path}")
