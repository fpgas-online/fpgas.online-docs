#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Draw the Fomu EVT on a Raspberry Pi 3B+, from above, with the cable from its USB contacts to the Pi, light and dark.

Run: uv run --no-project docs/boards/fomu-evt/setup/on-pi-figure/make_figure.py

Where the numbers are from:
  The Fomu EVT: the figure of the board, overview/board-figure, which is drawn from its layout.
  The Raspberry Pi 3B+: raspberry_pi/boards.py of fpgas-online/fpgas.online-mechanical at 2273d7d, from Raspberry Pi's
  mechanical drawing: the board is 85 x 56 mm, the middle of its header 32.5 and 52.5 mm from its corner.
  How they lie on each other: the socket of the Fomu has all 40 pins of the Pi's header, so pin 1 is on pin 1 and
  pin 40 on pin 40. With the socket on the lower face that puts the Fomu face up. The board has no mounting hole.
The way of the cable is a sign.
"""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools"))

import board_figure as bf  # noqa: E402


def board():
    """The script of the board's own figure: its parts, its colours and how its upper face is drawn."""
    path = HERE.parents[1] / "overview" / "board-figure" / "make_figure.py"
    spec = importlib.util.spec_from_file_location("fomu_board_figure_for_the_pi", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


NAME = "fomu-evt-on-pi"
fomu = board()
PALETTE = fomu.PALETTE | {
    "Pi": ("#2f6b45", "#2b6340"),
    "Pi edge": ("#173a25", "#6fa585"),
    "cable": ("#4d545d", "#a9b0b9"),
}
WIDTH, HEIGHT, SHOWN = 540, 302, 620
view = bf.View(90, 3.85, (21, 26), (-13.6, 20))  # in the mm of the Fomu's layout, whose y grows downwards

PI_SIZE, PI_HEADER, PI_HOLE, PI_PITCH = (85, 56), (32.5, 52.5), 3.5, (58, 49)
# left, bottom, right, top on the Raspberry Pi, seen from above with its header at the upper edge
PI_SOCKETS = {
    "USB": ((69.3, 39.65, 87.0, 53.57), (69.3, 21.65, 87.0, 35.57)),
    "Ethernet": ((65.65, 2.495, 87.0, 18.005),),
}
PLUG = ((106.0, 30.6), (114.4, 39.0))  # the two corners at the end of the Fomu's USB tongue


def header():
    """{pin: its place in the layout} of the socket for the Raspberry Pi."""
    return {int(pin): bf.middle(corners) for pin, _, corners in fomu.PARTS["J1"]["pads"]}


def from_pi(x, y):
    """A point of the Raspberry Pi in the layout of the Fomu: turned half a turn, around the middle of the header."""
    middle = bf.middle(list(header().values()))
    return middle[0] - (x - PI_HEADER[0]), middle[1] + (y - PI_HEADER[1])


def pi_box(left, bottom, right, top, fill, radius, more=""):
    return view.box(from_pi((left + right) / 2, (bottom + top) / 2), (right - left, top - bottom), fill, radius, more)


def raspberry_pi(ink):
    out = [pi_box(0, 0, *PI_SIZE, ink["Pi"], 11, f' stroke="{ink["Pi edge"]}" stroke-width="1.4"')]
    rim = f' stroke="{ink["body"]}" stroke-width="1.2"'
    for name, sockets in PI_SOCKETS.items():
        for left, bottom, right, top in sockets:
            out.append(pi_box(left, bottom, right, top, ink["metal"], 2, rim))
            middle = from_pi((left + right) / 2, (bottom + top) / 2)
            out.append(view.words(middle, name, 11.5, ink["disc-ink"], angle=90))
    return out


def cable(ink):
    """The extension cable: its socket is on the tongue of the Fomu, its plug in a USB port of the Pi."""
    (x1, y1), (x2, y2) = PLUG
    x, y = view.at(((x1 + x2) / 2, (y1 + y2) / 2))
    left, bottom, _, top = PI_SOCKETS["USB"][1]
    port = view.at(from_pi(87, (bottom + top) / 2))
    rim = f' stroke="{ink["paper"]}" stroke-width="1"'
    way = f"M{x + 20:g} {y - 20:g}C{x + 34:g} {y - 34:g} {x + 10:g} 12 {x - 40:g} 12H36Q10 12 10 38V{port[1] - 24:g}"
    way += f"Q10 {port[1]:g} {port[0] - 6:g} {port[1]:g}"
    return [
        f'<path d="{way}" fill="none" stroke="{ink["cable"]}" stroke-width="7"/>',
        f'<rect x="{port[0] - 14:g}" y="{port[1] - 13:g}" width="18" height="26" rx="3" fill="{ink["cable"]}"{rim}/>',
        f'<rect x="-13" y="-23" width="27" height="46" rx="4" fill="{ink["cable"]}"{rim} '
        f'transform="translate({x + 4:g} {y - 4:g}) rotate(-45)"/>',
    ]


def covered(ink):
    """The edge of the Pi and its two holes where the Fomu covers them, and the pins at the corners of the header."""
    dashes = ' stroke-dasharray="7 5"'
    right, top = from_pi(0, PI_SIZE[1])
    left, bottom = min(x for x, _ in fomu.BOARD["outline"]), from_pi(0, 0)[1]
    low = min(y for _, y in fomu.BOARD["outline"])
    out = [view.line([(left, top), (right, top), (right, low)], ink["printing"], 2.2, dashes)]
    assert bottom < low < top, "the Pi sticks out beyond the Fomu along one edge"
    pins = header()
    for pin in (1, 2, 39, 40):
        x, y = view.at(pins[pin])
        beside = 15 if pin in (1, 2) else -15
        out.append(bf.words(x + beside, y, str(pin), 12, ink["printing"]))
    return out


def labels(ink):
    x, y = view.at((from_pi(*PI_HEADER)[0], 87.4))
    end, low = view.at(from_pi(0, PI_SIZE[1]))
    return [
        bf.words(x, y, "40-pin header, underneath", 13, ink["words"]),
        f'<path d="M{end:g} {low + 5:g}V{y + 7:g}" stroke="{ink["words"]}" stroke-width="2.2" stroke-dasharray="7 5"/>',
        bf.words(end + 6, y, "Pi's SD card end", 13, ink["words"], "start"),
        bf.words(*view.at(from_pi(30, 3.1)), "Raspberry Pi 3B+", 13, ink["printing"]),
        bf.words(250, 28, "USB extension cable", 13, ink["words"]),
    ]


def draw(theme):
    ink = bf.colours(PALETTE, theme)
    licence = (HERE.parents[1] / "overview" / "board-figure" / "LICENSE.fomu-hardware").read_text()
    body = [*raspberry_pi(ink), *cable(ink)[:2], *fomu.from_above(view, ink), *covered(ink), cable(ink)[2], *labels(ink)]
    return bf.svg(WIDTH, HEIGHT, SHOWN, ink, [bf.notice(fomu.BOARD["source"], licence)], body)


def files():
    return bf.files(NAME, draw)


if __name__ == "__main__":
    for path, contents in files().items():
        (HERE / path).write_text(contents)
        print(f"wrote {path}")
