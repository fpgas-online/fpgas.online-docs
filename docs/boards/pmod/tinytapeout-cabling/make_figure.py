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
  The HAT: accessories/parts.py of fpgas-online/fpgas.online-mechanical at 2273d7d. Digilent publishes no drawing of
  the board. The outline and the holes are those of the Raspberry Pi HAT specification, the ports are measured in
  Digilent's photograph from above (0.75 mm), the jack also (1.5 mm). Pin 1 is the pad beside the printed 1.
  The slots and the jumpers: measured in the photograph of Digilent's Pmod HAT Adapter Reference Manual, Rev. B,
  straightened with the four mounting holes. In that photograph the ports are within 1.5 mm of the figures above.
  The Raspberry Pi: raspberry_pi/boards.py of fpgas.online-mechanical, the Raspberry Pi 5.
  The plugs: ten wires, so that pins 6 and 12 stay free (docs/wiring/tt-fpga in fpgas.online-test-designs PR 387).
"""

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools"))

import board_figure as bf  # noqa: E402

NAME = "tinytapeout-cabling"
LAYOUT = HERE.parents[1] / "tt-asic" / "overview" / "board-figure" / "demo-board-v3.2.json"
PALETTE = bf.PALETTE | {
    "board": ("#4a2352", "#47224f"),  # the demo board, as in its own figures
    "edge": ("#2b1231", "#8a6591"),
    "HAT": ("#17406f", "#153b66"),  # blue in the photograph
    "HAT edge": ("#0c2542", "#5f86b3"),
    "Pi": ("#2f6b45", "#2b6340"),
    "Pi edge": ("#173a25", "#6fa585"),
    "note": ("#4d545d", "#a9b0b9"),
    # each ribbon: one side, the other side. The colours are those of the cable picture in fpgas.online-test-designs.
    "INPUT": ("#b3471d", "#c2541f"),
    "INPUT back": ("#d98a68", "#9c4320"),
    "BIDIR": ("#6b4a9e", "#7f5cb8"),
    "BIDIR back": ("#a78fce", "#64498f"),
    "OUTPUT": ("#0f766b", "#15857a"),
    "OUTPUT back": ("#63b0a7", "#0f5c54"),
}
WIDTH, HEIGHT, SHOWN = 520, 656, 607
SCALE, PITCH = 4, 2.54

DEMO_LEFT, DEMO_TOP, DEMO_SHOWN = 50, 40, 19  # its top left corner on the sheet, and how many mm of it are drawn
DEMO_CORNER, DEMO_WIDE, DEMO_EDGE = 67, 85, 97.5  # the layout's x of the left edge, the width, the y of the PMOD edge
demo = bf.View(DEMO_WIDE, SCALE, (DEMO_LEFT, DEMO_TOP), (DEMO_CORNER, DEMO_EDGE - DEMO_SHOWN))
hat = bf.View(65, SCALE, (136, 318), (0, 56.5), y_up=True)  # y upwards, from the lower left corner of the HAT

# port: (which way its socket faces, the middle of its pins along that edge); the rows are 8.13 and 10.67 mm inside
PORTS = {"JA": ("left", 39.29), "JB": ("left", 16.43), "JC": ("bottom", 27.6)}
INNER, OUTER = 9.4 + PITCH / 2, 9.4 - PITCH / 2
OVERHANG = 3  # of a socket over the edge of the HAT (parts.py: roughly)
SOCKET = 8.5  # the depth of a socket, from the opening to its back, as on the demo board
PLUG = 8  # mm of a plug outside its socket: a sign, with room for its name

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


def port(name):
    """{pin: its place on the HAT, mm from its lower left corner}."""
    side, along = PORTS[name]
    out = {}
    for i in range(6):
        if side == "left":  # pin 1 at the lower end
            out[i + 1], out[i + 7] = ((INNER, along - (2.5 - i) * PITCH), (OUTER, along - (2.5 - i) * PITCH))
        else:  # pin 1 at the right end
            out[i + 1], out[i + 7] = ((along + (2.5 - i) * PITCH, INNER), (along + (2.5 - i) * PITCH, OUTER))
    return out


def along(points, steps=24):
    """A smooth line through the points (Catmull-Rom); the first and the last only give the direction at the ends."""
    out = []
    for a, b, c, d in zip(points, points[1:], points[2:], points[3:]):
        for i in range(steps):
            t = i / steps
            out.append(
                tuple(
                    0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t**3)
                    for p, q, r, s in zip(a, b, c, d)
                )
            )
    return [*out, points[-2]]


def ribbon(name):
    """[(x, y, the way to its pin 1 edge, as a vector on the sheet)] along the middle of a ribbon, demo board first."""
    to, _, via, (first, last), _ = RIBBONS[name]
    start, end = ends(name)
    heading = {"left": (1, 0), "bottom": (0, -1)}[PORTS[to][0]]
    line = along([(start[0], start[1] - 60), start, *via, end, (end[0] + 20 * heading[0], end[1] + 20 * heading[1])])
    out = []
    for i, (x, y) in enumerate(line):
        (x1, y1), (x2, y2) = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        size = math.hypot(x2 - x1, y2 - y1)
        turn = math.cos(math.pi * min(max((i / (len(line) - 1) - first) / (last - first), 0), 1))
        out.append((x, y, (turn * (y2 - y1) / size, -turn * (x2 - x1) / size)))  # the left hand, then the right
    return out


def ends(name):
    """Where a ribbon leaves the plug at the demo board and enters the plug at the HAT, on the sheet."""
    (x1, _), (x2, _) = sockets()[name][1], sockets()[name][5]
    start = demo.at(((x1 + x2) / 2, DEMO_EDGE + 8.5 + PLUG))
    to = RIBBONS[name][0]
    (a, b), (c, d) = port(to)[1], port(to)[5]
    out = -OVERHANG - PLUG
    return start, hat.at((out, (b + d) / 2) if PORTS[to][0] == "left" else ((a + c) / 2, out))


def band(name, ink, half=12):
    """A ribbon, with the other colour where its other side is up, and the gold edge that pin 1 is on."""
    line, out = ribbon(name), []
    for a, b in zip(line, line[1:]):
        corners = [(a[0] + s * half * a[2][0], a[1] + s * half * a[2][1]) for s in (-1, 1)]
        corners += [(b[0] + s * half * b[2][0], b[1] + s * half * b[2][1]) for s in (1, -1)]
        out.append(corners)
    turned = next(i for i, (a, b) in enumerate(zip(line, line[1:])) if not upwards(a, b))
    edge = [(x + (half - 2.5) * u, y + (half - 2.5) * v) for x, y, (u, v) in line]
    other = [(x - half * u, y - half * v) for x, y, (u, v) in line]
    rim = [(x + half * u, y + half * v) for x, y, (u, v) in line]

    def strip(quads, fill):
        left, right = [q[0] for q in quads] + [quads[-1][3]], [q[1] for q in quads] + [quads[-1][2]]
        return f'<path d="M{trace(left + right[::-1])}Z" fill="{fill}" stroke="{fill}" stroke-width="1"/>'

    return [
        *(f'<path d="M{trace(p)}" fill="none" stroke="{ink["paper"]}" stroke-width="5"/>' for p in (rim, other)),
        strip(out[:turned], ink[name]),
        strip(out[turned:], ink[f"{name} back"]),
        f'<path d="M{trace(edge)}" fill="none" stroke="{ink["hole"]}" stroke-width="7"/>',
        f'<path d="M{trace(edge)}" fill="none" stroke="{ink["gold"]}" stroke-width="4.5"/>',
    ]


def upwards(a, b):
    """Is the side up that was up at the demo board: is pin 1 still on the left hand of the way from a to b?"""
    return a[2][0] * (b[1] - a[1]) - a[2][1] * (b[0] - a[0]) > 0


def trace(points):
    return "L".join(f"{x:.4g} {y:.4g}" for x, y in points)


def pads(view, pins, ink):
    """The twelve pads of a socket: pin 1 is gold with its number, the others are small."""
    out = [view.circle(at, 2.9, ink["metal"]) for pin, at in pins.items() if pin != 1]
    return [*out, pin_1(*view.at(pins[1]), ink)]


def pin_1(x, y, ink):
    disc = f'<circle cx="{x:g}" cy="{y:g}" r="8" fill="{ink["gold"]}" stroke="{ink["hole"]}" stroke-width="1.2"/>'
    return disc + bf.words(x, y, "1", 13, ink["hole"])


def mid(a, b):
    return (a + b) / 2


def plug(view, pins, way, name, port_name, ink):
    """A socket and the plug in it: five holes long, so that the holes of pins 6 and 12 stay free."""
    (x1, y1), (x5, y5), (x6, y6) = pins[1], pins[5], pins[6]
    dx, dy = way  # out of the socket, in the view's mm
    ax, ay = abs(dy), abs(dx)  # along the socket
    depth = OUTER + OVERHANG if view is hat else DEMO_EDGE + 8.5 - pins[7][1]  # from the outer row to the opening
    ox, oy = pins[7][0] + dx * depth, pins[7][1] + dy * depth
    face = (mid(x1, x6) if ax else ox, mid(y1, y6) if ay else oy)
    body = (face[0] - dx * SOCKET / 2, face[1] - dy * SOCKET / 2)
    size = (15.24 if ax else SOCKET, 15.24 if ay else SOCKET)
    centre = (mid(x1, x5) if ax else ox + dx * PLUG / 2, mid(y1, y5) if ay else oy + dy * PLUG / 2)
    housing = (12.7 if ax else PLUG, 12.7 if ay else PLUG)
    rim = f' stroke="{ink["metal"]}" stroke-width="1"'
    x, y = view.at((mid(x5, x6) if ax else centre[0], y6 if ay else centre[1]))
    free = [(x - 17, y - 6, "3V3"), (x - 17, y + 7, "free")] if ax else [(x, y - 14, "3V3"), (x, y - 1, "free")]
    return [
        view.box(body, size, ink["body"], 1, rim),
        view.box(centre, housing, ink[name], 3, rim),
        bf.words(*view.at(body), port_name, 17, ink["printing"]) if port_name else "",
        *(bf.words(*at, 12, ink["note"]) for at in free),
    ]


def raspberry_pi(ink):
    """The Raspberry Pi 5 under the HAT: its board, and the connectors at its USB end."""
    out = [hat.box((42.5, 28), (85, 56), ink["Pi"], 12, f' stroke="{ink["Pi edge"]}" stroke-width="1.4"')]
    for y, high in ((10.2, 16), (29.1, 13.5), (47, 13.5)):
        out.append(hat.box((78.5, y), (19, high), ink["metal"], 2, f' stroke="{ink["body"]}" stroke-width="1.2"'))
    return out


def hat_board(ink):
    rim = f' stroke="{ink["HAT edge"]}" stroke-width="1.6"'
    out = [hat.box((32.5, 28.25), (65, 56.5), ink["HAT"], 12, rim)]
    for x in (3.5, 61.5):
        out += [hat.circle((x, y), 11, ink["metal"]) + hat.circle((x, y), 5.5, ink["hole"]) for y in (3.5, 52.5)]
    out.append(hat.box((32.5, 52.5), (51, 5.4), ink["body"], 1, f' stroke="{ink["printing"]}" stroke-width="1"'))
    pins = [(8.37 + PITCH * i, 52.5 + s * PITCH / 2) for i in range(20) for s in (-1, 1)]
    out += [hat.box(at, (1.1, 1.1), ink["gold"], 0) for at in pins]
    for x, y in ((17, 27), (44, 10.5)):  # the two long slots
        out.append(hat.box((x, y), (1.8, 16), ink["hole"], 3))
    for x in (21.6, 25.4):  # the two blue jumpers, beside JC
        out.append(hat.box((x, 20), (2.4, 5), "#2f6fd0", 1, f' stroke="{ink["printing"]}" stroke-width=".8"'))
    out.append(hat.box((53.5, 7.5), (9, 14), ink["body"], 2, f' stroke="{ink["metal"]}" stroke-width="1.2"'))
    out.append(hat.box((53.5, 2), (9, 4.4), ink["hole"], 2, f' stroke="{ink["metal"]}" stroke-width="1.2"'))
    return out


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
    body += [*demo_board(ink), *raspberry_pi(ink), *hat_board(ink)]
    for name, (to, *_) in RIBBONS.items():
        here, there = sockets()[name], port(to)
        way = (-1, 0) if PORTS[to][0] == "left" else (0, -1)
        body += [*band(name, ink), *plug(demo, here, (0, 1), name, "", ink)]
        body += plug(hat, there, way, name, to, ink)
        body += [*pads(demo, here, ink), *pads(hat, there, ink)]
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
    out.append(pin_1(326, 590, ink))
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
