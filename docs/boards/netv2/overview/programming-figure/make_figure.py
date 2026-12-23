#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Draw the three layers of programming a NeTV2: the tools, the Raspberry Pi's header, and JTAG.

Run: uv run --no-project docs/boards/netv2/overview/programming-figure/make_figure.py

Writes netv2-programming.svg (the light theme) and netv2-programming-dark.svg (the dark one). The wires are read from the
JTAG table of ../../setup/wiring.md. The tools are those of ../programming.md: change the page and TOOLS together
(tools/test_netv2_programming_figure.py).
"""

import re
import sys
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools"))

import board_figure as bf  # noqa: E402

NAME = "netv2-programming"
WIRING = HERE.parents[1] / "setup" / "wiring.md"
SIGNALS = ("TCK", "TMS", "TDI", "TDO", "SRST")
PALETTE = bf.PALETTE | {
    "board": ("#2f456b", "#2a3f63"),
    "edge": ("#16233b", "#6f88b5"),
    "Pi": ("#2f6b45", "#2b6340"),
    "Pi edge": ("#173a25", "#6fa585"),
    "card": ("#eef1f5", "#23262b"),
    "card edge": ("#8b95a3", "#6b7480"),
    "note": ("#4d545d", "#a9b0b9"),
    "warning": ("#fff0d6", "#43300f"),
    "warning edge": ("#b86e00", "#d99a3a"),
    "TCK": ("#b3471d", "#e07a4a"),
    "TMS": ("#6b4a9e", "#a585d8"),
    "TDI": ("#0f766b", "#35a596"),
    "TDO": ("#1f62b5", "#5d9be6"),
    "SRST": ("#6a6f76", "#9aa1aa"),
    "on signal": ("#ffffff", "#131416"),
}
# column: (title, [(who loads, what has to be done first or None, the tool, how it drives the pins)])
TOOLS = [
    (
        "Raspberry Pi 3 or 4",
        [
            ("by hand, on a Pi 3B+", None, "openFPGALoader", "cable libgpiod"),
            ("the check, to load", None, "OpenOCD", "adapter bcm2835gpio"),
        ],
    ),
    (
        "Raspberry Pi 5",
        [
            ("by hand", "first detach it from PCIe", "openFPGALoader", "cable libgpiod"),
            ("the check, to load", "first detach it from PCIe", "openFPGALoader", "cable rp1pio"),
        ],
    ),
]
WIDTH, HEIGHT = 560, 694
COLUMN, GAP = 262, 12  # the width of a column of tools, and between the two
HEADER_TOP, PITCH, LEFT = 362, 50, 55  # the Pi's header: the y of its outer row, pin to pin, the x of pin 1
TILES_TOP, TILE = 522, (76, 40)  # the JTAG signals
BOARD_TOP = 610


class Wire(NamedTuple):
    signal: str
    gpio: str
    pin: int
    from_pi: bool


def jtag(page=None):
    """[Wire] of the JTAG table on the wiring page."""
    page = WIRING.read_text() if page is None else page
    part = re.search(r"^## JTAG$(.*?)^## ", page, re.M | re.S)
    rows = re.findall(r"^\| (\w+) +\| (GPIO\d+) +\| Pin (\d+) +\| (Output|Input) +\|$", part[1] if part else "", re.M)
    if tuple(row[0] for row in rows) != SIGNALS:
        raise ValueError(f"the JTAG table of {WIRING.name} has {[row[0] for row in rows]}, not {SIGNALS}")
    return [Wire(signal, gpio, int(pin), way == "Output") for signal, gpio, pin, way in rows]


def pin_at(pin):
    """A pin of the header on the sheet: the Pi from above, its header at the top, pin 1 at the lower left."""
    return LEFT + PITCH * ((pin - 1) // 2), HEADER_TOP + (34 if pin % 2 else 0)


def tile_at(index):
    """The middle of the top of a signal's tile."""
    return 158 + 88 * index, TILES_TOP


def path_of(wire, index):
    """The corners of a wire, from its pin to its tile."""
    x, y = pin_at(wire.pin)
    to, end = tile_at(index)
    if wire.pin % 2:
        return [(x, y), (x, 436), (to, 476), (to, end)]
    return [(x, y), (x + PITCH / 2, y + 17), (x + PITCH / 2, 436), (to, 476), (to, end)]  # between two lower pins


def box(x, y, wide, high, fill, edge, round_=6):
    return (
        f'<rect x="{x:g}" y="{y:g}" width="{wide:g}" height="{high:g}" rx="{round_}" fill="{fill}" '
        f'stroke="{edge}" stroke-width="1.4"/>'
    )


def arrow(x, y1, y2, colour):
    """A line from y1 with its head at y2."""
    back = -9 if y2 > y1 else 9
    return (
        f'<path d="M{x:g} {y1:g}V{y2 + back:g}" stroke="{colour}" stroke-width="4"/>'
        f'<path d="M{x - 7:g} {y2 + back:g}H{x + 7:g}L{x:g} {y2:g}Z" fill="{colour}"/>'
    )


def layer(y, name, what, ink):
    """The heading of a layer."""
    return [
        bf.words(12, y, name, 16, ink["words"], "start"),
        bf.words(12 + 10.4 * len(name) + 14, y, what, 13, ink["note"], "start", bold=False),
    ]


def tools(ink):
    out = layer(16, "Tool", "what you or the check runs on the Pi", ink)
    for i, (title, cards) in enumerate(TOOLS):
        x, middle = 12 + i * (COLUMN + GAP), 12 + i * (COLUMN + GAP) + COLUMN / 2
        out += [
            box(x, 34, COLUMN, 244, ink["paper"], ink["card edge"], 10),
            bf.words(middle, 54, title, 15, ink["words"]),
        ]
        y = 72
        firsts = {card[1] for card in cards}
        shared = firsts.pop() if len(firsts) == 1 else None  # one step before every card: drawn once, above them
        if shared:
            out.append(box(x + 10, 64, COLUMN - 20, 28, ink["warning"], ink["warning edge"]))
            out.append(bf.words(middle, 78, shared, 13, ink["words"]))
            y = 102
        for who, first, tool, how in cards:
            first = None if shared else first
            high = 112 if first else 76
            out.append(box(x + 10, y, COLUMN - 20, high, ink["card"], ink["card edge"]))
            out.append(bf.words(middle, y + 15, who, 13, ink["note"]))
            if first:
                out.append(box(x + 17, y + 28, COLUMN - 34, 28, ink["warning"], ink["warning edge"]))
                out.append(bf.words(middle, y + 42, first, 13, ink["words"]))
            out.append(bf.words(middle, y + high - 38, tool, 16, ink["words"]))
            out.append(bf.words(middle, y + high - 16, how, 13, ink["words"], bold=False))
            y += high + 10
        out.append(arrow(middle, 279, 302, ink["card edge"]))
    return out


def header(ink, wires):
    out = layer(318, "Connection", "pins 1 to 20 of the Pi's 40-pin header, from above", ink)
    out.append(box(12, HEADER_TOP - 26, WIDTH - 24, 86, ink["Pi"], ink["Pi edge"], 10))
    out.append(box(LEFT - 22, HEADER_TOP - 18, PITCH * 9 + 44, 70, ink["body"], ink["metal"], 4))
    for i, wire in enumerate(wires):
        line = "L".join(f"{x:g} {y:g}" for x, y in path_of(wire, i))
        for colour, size in ((ink["paper"], 8), (ink[wire.signal], 4)):
            out.append(
                f'<path d="M{line}" fill="none" stroke="{colour}" stroke-width="{size}" stroke-linejoin="round"/>'
            )
    used = {wire.pin: wire for wire in wires}
    for pin in range(1, 21):
        x, y = pin_at(pin)
        fill = ink[used[pin].signal] if pin in used else ink["body"]
        edge = ink["printing"] if pin in used else ink["metal"]
        out.append(f'<circle cx="{x:g}" cy="{y:g}" r="13" fill="{fill}" stroke="{edge}" stroke-width="1.4"/>')
        out.append(bf.words(x, y, str(pin), 12, ink["on signal"] if pin in used else ink["metal"]))
    for i, wire in enumerate(wires):
        x, _ = tile_at(i)
        out.append(box(x - 33, 480, 66, 22, ink["paper"], ink["paper"], 3))
        out.append(bf.words(x, 491, wire.gpio, 13, ink["words"]))
    return out


def protocol(ink, wires):
    wide, high = TILE
    out = [
        bf.words(12, TILES_TOP + 11, "Protocol", 16, ink["words"], "start"),
        bf.words(12, TILES_TOP + 32, "JTAG", 13, ink["note"], "start", bold=False),
    ]
    for i, wire in enumerate(wires):
        x, y = tile_at(i)
        out.append(box(x - wide / 2, y, wide, high, ink[wire.signal], ink["words"]))
        out.append(bf.words(x, y + high / 2, wire.signal, 16, ink["on signal"]))
        ends = (y + high + 1, BOARD_TOP - 2) if wire.from_pi else (BOARD_TOP - 2, y + high + 1)
        out.append(arrow(x, *ends, ink[wire.signal]))
    return out


def board(ink):
    return [
        box(12, BOARD_TOP, WIDTH - 24, 56, ink["board"], ink["edge"], 10),
        bf.words(WIDTH / 2, BOARD_TOP + 18, "NeTV2: the FPGA's JTAG port", 15, ink["printing"]),
        bf.words(WIDTH / 2, BOARD_TOP + 39, "the design goes into the FPGA's SRAM", 13, ink["printing"], bold=False),
        bf.words(
            12,
            BOARD_TOP + 72,
            "Four signals go to the FPGA. TDO is its answer.",
            13,
            ink["note"],
            "start",
            bold=False,
        ),  # fmt: skip
    ]


def draw(theme):
    ink = bf.colours(PALETTE, theme)
    wires = jtag()
    return bf.svg(WIDTH, HEIGHT, WIDTH, ink, [], [*tools(ink), *header(ink, wires), *protocol(ink, wires), *board(ink)])


def files():
    return bf.files(NAME, draw)


if __name__ == "__main__":
    for path, contents in files().items():
        (HERE / path).write_text(contents)
        print(f"wrote {path}")
