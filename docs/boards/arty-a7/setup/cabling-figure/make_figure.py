#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Draw the cables between an Arty A7 and a Raspberry Pi with a PMOD HAT, light and dark.

Run: uv run --no-project docs/boards/arty-a7/setup/cabling-figure/make_figure.py

Both boards are seen from above and to one scale. The path and the width of a ribbon are a sign; which side of it
pin 1 is on is not. Both ends of a ribbon have pin 1 at the upper right for somebody who looks into the socket, so a
ribbon that joins pin 1 to pin 1 turns over an odd number of times on its way. The figure draws that as one turn.

Where the numbers are from:
  The Arty A7: fpga/boards.py of fpgas-online/fpgas.online-mechanical at 2273d7d, from Digilent's drawing of 2 September
  2020: the outline, the pins and the sockets of JA to JD, the micro-USB connector J10 and the Ethernet jack J9.
  The power socket, J13 or on older boards J12: measured in the photograph of the Arty A7 Reference Manual (within 2 mm), to the board's edges.
  Pin 1 of each PMOD connector is at the left: that rests on the PMOD numbering, pins 1 to 6 in one row with GND and
  VCC at 5 and 6. The manual's photograph is too small to confirm the silkscreen.
  The HAT and the Raspberry Pi: tools/pmod_hat.py.
  The plugs: ten wires, so that pins 6 and 12, the 3.3 V of each board, stay free (docs/boards/arty-a7/setup/connect.md).
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools"))

import board_figure as bf  # noqa: E402
import pmod_hat as ph  # noqa: E402

NAME = "arty-a7-cabling"
PALETTE = bf.PALETTE | ph.PALETTE | {
    "board": ("#e8eaed", "#c8ccd2"),  # the Arty is white
    "edge": ("#5d646e", "#f1f3f5"),
    "on board": ("#15181d", "#15181d"),
    "cable": ("#4d545d", "#a9b0b9"),
    "JA": ("#b3471d", "#c2541f"),
    "JA back": ("#d98a68", "#9c4320"),
    "JB": ("#6b4a9e", "#7f5cb8"),
    "JB back": ("#a78fce", "#64498f"),
    "JC": ("#0f766b", "#15857a"),
    "JC back": ("#63b0a7", "#0f5c54"),
}
WIDTH, HEIGHT, SHOWN = 540, 766, 607
SCALE = 4
ARTY_WIDE, ARTY_HIGH, ARTY_LOWEST = 109, 87, 12  # mm; below ARTY_LOWEST the board is not drawn
hat = bf.View(65, SCALE, (176, 34), (0, 56.5), y_up=True)  # from the lower left corner of the HAT
arty = bf.View(ARTY_WIDE, SCALE, (72, 452), (0, ARTY_HIGH), y_up=True)  # from the lower left corner of the Arty

PMODS = {"JA": 13.85, "JB": 36.65, "JC": 59.45, "JD": 82.25}  # the x of pin 1
ROW_1, ROW_7 = 74.0, 76.5  # the y of pins 1 to 6, and of pins 7 to 12
# name: left, bottom, right, top
PARTS = {"J10": (-0.65, 61.32, 4.56, 68.76), "J9": (-0.24, 34.56, 26.06, 53.4), "J13": (-2.8, 16.7, 13.3, 26.2)}

# port, the same on both boards: the points its ribbon goes through on the sheet between its two plugs, from the Arty,
# the part of its length in which it turns over, and where its name is
RIBBONS = {
    "JC": ([(318, 385), (296, 345)], (0.3, 0.75), (372, 372)),
    "JB": ([(232, 382), (196, 348), (138, 318), (100, 278), (88, 236), (106, 204)], (0.06, 0.34), (182, 374)),
    "JA": ([(146, 384), (106, 344), (64, 290), (46, 224), (54, 160), (80, 120), (106, 107)], (0.1, 0.36), (48, 374)),
}


def pins(name):
    """{pin: its place on the Arty, mm from its lower left corner}."""
    x = PMODS[name]
    return {row + i: (x + ph.PITCH * i, y) for row, y in ((1, ROW_1), (7, ROW_7)) for i in range(6)}


def way(name):
    """Out of a port of the HAT."""
    return (-1, 0) if ph.PORTS[name][0] == "left" else (0, -1)


def ribbon(name):
    here, there, (dx, dy) = pins(name), ph.port(name), way(name)
    start = arty.at((ph.mid(here[1][0], here[5][0]), ARTY_HIGH + ph.PLUG))
    out = -ph.OVERHANG - ph.PLUG
    end = hat.at((out, ph.mid(there[1][1], there[5][1])) if dx else (ph.mid(there[1][0], there[5][0]), out))
    via, turns, _ = RIBBONS[name]
    before, after = (start[0], start[1] + 60), (end[0] - 20 * dx, end[1] + 20 * dy)
    return ph.turning([before, start, *via, end, after], *turns)


def arty_board(ink):
    x1, y1 = arty.at((0, ARTY_HIGH))
    x2, y2 = arty.at((ARTY_WIDE, ARTY_LOWEST))
    teeth = [(x2 + (x1 - x2) * i / 24, y2 + (6 if i % 2 else 0)) for i in range(25)]
    edge = f'stroke="{ink["edge"]}" stroke-width="1.6"'
    out = [f'<path d="M{x1:g} {y1:g}H{x2:g}V{y2:g}L{ph.trace(teeth)}Z" fill="{ink["board"]}" {edge}/>']
    for name, colour in (("J10", "metal"), ("J9", "metal"), ("J13", "body")):
        left, bottom, right, top = PARTS[name]
        rim = f' stroke="{ink["metal" if name == "J13" else "hole"]}" stroke-width="1.2"'
        out.append(arty.box(((left + right) / 2, (bottom + top) / 2), (right - left, top - bottom), ink[colour], 3, rim))
    for name in PMODS:
        places = pins(name)
        out.append(arty.box((ph.mid(places[1][0], places[6][0]), 75.25), (16, 5.6), ink["body"], 2))
        out.append(arty.words((places[6][0] + 4.6, 75.2), name, 15, ink["on board"]))
    return out


def cables(ink):
    """The USB and the Ethernet cable, as far as the edge of the sheet."""
    out = []
    for name in ("J10", "J9"):
        left, bottom, _, top = PARTS[name]
        x, y = arty.at((left, (bottom + top) / 2))
        rim = f' stroke="{ink["paper"]}" stroke-width="1"'
        out.append(f'<path d="M{x - 24:g} {y:g}H6" fill="none" stroke="{ink["cable"]}" stroke-width="7"/>')
        out.append(f'<path d="M14 {y - 10:g}L3 {y:g}L14 {y + 10:g}Z" fill="{ink["cable"]}"/>')
        out.append(f'<rect x="{x - 30:g}" y="{y - 11:g}" width="30" height="22" rx="3" fill="{ink["cable"]}"{rim}/>')
    return out


def labels(ink):
    dark = ink["on board"]
    out = [
        arty.words((7, 65), "J10, micro-USB:", 14, dark, anchor="start"),
        arty.words((7, 61), "to a USB port of the Raspberry Pi", 13, dark, anchor="start"),
        arty.words((29, 46), "J9, Ethernet:", 14, dark, anchor="start"),
        arty.words((29, 42), "to a USB Ethernet adapter", 13, dark, anchor="start"),
        arty.words((29, 38), "in another USB port", 13, dark, anchor="start"),
        arty.words((16, 23.5), "power socket, 7 to 15 V:", 14, dark, anchor="start"),
        arty.words((16, 19.5), "stays empty, see Power", 13, dark, anchor="start"),
        arty.words((86, 57), "ARTY A7", 17, dark),
        hat.words((53.8, 17.2), "power jack", 13, ink["printing"]),
        hat.words((53.5, 46.2), "40-pin", 13, ink["printing"]),
        hat.words((53.5, 42.6), "header", 13, ink["printing"]),
        hat.words((53.5, 32), "PMOD HAT", 14, ink["printing"]),
        hat.words((78.5, 10.2), "Ethernet", 13, dark),
        hat.words((78.5, 29.1), "USB", 13, dark),
        hat.words((78.5, 47), "USB", 13, dark),
    ]
    for name, (_, _, (x, y)) in RIBBONS.items():
        out.append(f'<rect x="{x - 37:g}" y="{y - 12}" width="74" height="24" rx="4" fill="{ink[name]}"/>')
        out.append(bf.words(x, y, f"{name} to {name}", 14, "#ffffff"))
    x, y = 424, 300
    out.append(ph.pin_1(x, y, ink))
    out.append(f'<path d="M{x - 8} {y + 26}H{x + 8}" stroke="{ink["hole"]}" stroke-width="7"/>')
    out.append(f'<path d="M{x - 8} {y + 26}H{x + 8}" stroke="{ink["gold"]}" stroke-width="4.5"/>')
    out.append(bf.words(x + 16, y, "pin 1", 14, ink["words"], "start"))
    out.append(bf.words(x + 16, y + 26, "pin 1 side", 12, ink["words"], "start"))
    out.append(bf.words(x + 16, y + 41, "of the ribbon", 12, ink["words"], "start"))
    return out


def plugs(name, ink):
    """The two ends of a ribbon: [socket, plug and words at the Arty], [the same at the HAT]."""
    at_arty = ph.plug(arty, pins(name), (0, 1), ARTY_HIGH - ROW_7, ink[name], "", ink)
    return at_arty, ph.plug(hat, ph.port(name), way(name), ph.OUTER + ph.OVERHANG, ink[name], name, ink)


def draw(theme):
    ink = bf.colours(PALETTE, theme)
    body = [bf.words(176, 16, "Raspberry Pi with the PMOD HAT", 15, ink["words"], "start")]
    body += [*ph.raspberry_pi(hat, ink), *ph.hat_board(hat, ink), *cables(ink), *arty_board(ink)]
    x = ph.mid(pins("JD")[1][0], pins("JD")[6][0])
    body.append(arty.box((x, ARTY_HIGH - ph.SOCKET / 2), (15.24, ph.SOCKET), ink["body"], 1))
    body.append(arty.words((x + 1, ARTY_HIGH + 4), "JD empty", 13, ink["words"]))
    body += [arty.circle(at, 2.9, ink["metal"]) for at in pins("JD").values()]
    for name in RIBBONS:
        at_arty, at_hat = plugs(name, ink)
        body += [*ph.band(ribbon(name), ink[name], ink[f"{name} back"], ink), *at_arty, *at_hat]
        body += [*ph.pads(arty, pins(name), ink), *ph.pads(hat, ph.port(name), ink)]
    return bf.svg(WIDTH, HEIGHT, SHOWN, ink, [], [*body, *labels(ink)])


def files():
    return bf.files(NAME, draw)


if __name__ == "__main__":
    for path, contents in files().items():
        (HERE / path).write_text(contents)
        print(f"wrote {path}")
