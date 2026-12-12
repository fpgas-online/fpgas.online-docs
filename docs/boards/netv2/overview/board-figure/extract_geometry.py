# SPDX-License-Identifier: Apache-2.0
"""Take what the NeTV2 drawing needs out of the board's Altium layout and write it to geometry.json.

    uv run --no-project --with olefile docs/boards/netv2/overview/board-figure/extract_geometry.py netv2mvp-pvt1b.PCBDOC

The layout is SOURCE["path"] of https://github.com/AlphamaxMedia/netv2-mainboard at SOURCE["commit"]. The site's
build never runs this: make_figure.py reads geometry.json. Every position is in millimetres, in the layout's own
coordinates (y grows upwards), seen from above; the layout puts the board's lower left corner at (100, 100).

The layout comes under the CERN Open Hardware Licence. Its repository's README says "CERN OHL 2.1", a version that
does not exist; the board's own printing says v1.2, so geometry.json and the drawings come under v1.2 too.
"""
import hashlib
import json
import math
import pathlib
import struct
import sys

import olefile

HERE = pathlib.Path(__file__).parent
SOURCE = {
    "repository": "https://github.com/AlphamaxMedia/netv2-mainboard",
    "path": "netv2mvp-pvt1b.PCBDOC",
    "commit": "3ec104df3c818e4047db3680e910a49be251559d",
    "sha256": "0686deeb21c6898c94db566b3d7eceb00920978a3815ad75431cf65fbd9d45bf",
    "revision": "PVT1B",
    "licence": "CERN OHL v1.2, Copyright 2018 Alphamax LLC: LICENSE.netv2-mainboard beside this file",
    "notices": "Copyrights: CERN OHL v1.2. Patents: Apache 2.0. (printed on the board) The layout and geometry.json are "
    "provided as is, without any express or implied warranty: section 5 of the licence",
    "changed": "12 December 2026: only the outline, the pads of some parts and some of the printing are taken from it",
    "also": "this file also keeps the nets of some parts (circuit), for the tests",
}
# The parts the figure names or draws whole; every other part on the upper face is drawn as its pads' extent.
NAMED = (
    "U10F U11D U10D U10C U10E J10E J11E J10H J11H J12H P10H P12H JP10P P10P P10C P11C P11H P14H P15H P10F P13H "
    "D10F D11F D12F D11P SW10C"
).split()
PRINTED = ("NeTV2 MVP", "PVT1B - 07/18", "TX0", "RX0", "TX1", "OVERLAY", "FAN (12V)", "PROG") + (
    "FUSB", "PWR", "SNOOP", "SOURCE", "HAX7", "HAX8", "GND", "3V", "RX", "TX", "JTAG", "MODE"
)
# The parts that a test follows to their signals: those of the key, and what stands between them and those signals.
CIRCUIT = (
    "SW10C D10F D11F D12F D11P P10C P10F P10P P11C P11H P14H P15H JP10P J10H J11H J12H P10H P12H U10F "
    "Q10P R15F R16F R17F R18F R19E R20E R21E R28H R30H R32P"
).split()
SIGNALS = ("FPGA_LED", "FUSB_", "FAN_PWM")  # of the FPGA's balls, only those on these nets are kept
# Of a ball grid only the corner balls are kept: they give the place and the turn of the chip.
CORNERS = {"U10F": ("A1", "A22", "AB22", "AB1"), "U11D": ("A1", "A9", "T9", "T1"), "U10D": ("A1", "A9", "T9", "T1")}
NO_PART = 0xFFFF
UPPER, UPPER_PRINTING, LOWER_PRINTING, EVERY_LAYER = 1, 33, 34, 74


def mm(units):
    return round(units / 10000 * 0.0254, 3)


def mil(text):
    return round(float(text.removesuffix("mil")) * 0.0254, 3)


def blocks(data, start, count):
    """The next length-prefixed blocks of a binary record, and where they end."""
    out = []
    for _ in range(count):
        (size,) = struct.unpack_from("<I", data, start)
        out.append(data[start + 4 : start + 4 + size])
        start += 4 + size
    return out, start


def fields(text):
    """The KEY=value pairs of a text record; the first of a repeated key counts."""
    out = {}
    for item in text.decode("latin-1").rstrip("\0").split("|"):
        key, equals, value = item.partition("=")
        if equals:
            out.setdefault(key, value)
    return out


def outline(board):
    """The board's edge as straight steps; an arc becomes a step for every 15 degrees."""
    corners, number = [], 0
    while f"VX{number}" in board:
        here = (mil(board[f"VX{number}"]), mil(board[f"VY{number}"]))
        corners.append(here)
        if board[f"KIND{number}"] == "1":
            x, y, r = (mil(board[f"{key}{number}"]) for key in ("CX", "CY", "R"))
            first, last = (float(board[f"{key}{number}"]) for key in ("SA", "EA"))
            steps = max(2, round((last - first) / 15))
            angles = [math.radians(first + (last - first) * n / steps) for n in range(steps + 1)]
            arc = [(round(x + r * math.cos(a), 3), round(y + r * math.sin(a), 3)) for a in angles]
            if math.dist(here, arc[0]) > math.dist(here, arc[-1]):
                arc.reverse()
            assert math.dist(here, arc[0]) < 0.02, f"the arc at vertex {number} does not start there"
            corners += arc[1:]
        number += 1
    return [c for n, c in enumerate(corners) if n == 0 or math.dist(c, corners[n - 1]) > 0.01]


def pads(data):
    """(part's and net's number, pad's name, layer, x, y, width, height, hole, shape, angle) of every pad."""
    out, at = [], 0
    while at < len(data):
        assert data[at] == 2, f"no pad record at {at}"
        (name, _, _, _, main, _), at = blocks(data, at + 1, 6)
        (net,), (part,) = struct.unpack_from("<H", main, 3), struct.unpack_from("<H", main, 7)
        x, y, w, h = struct.unpack_from("<4i", main, 13)
        (hole,) = struct.unpack_from("<i", main, 45)
        (angle,) = struct.unpack_from("<d", main, 52)
        label = name[1 : 1 + name[0]].decode("latin-1")
        out.append((part, net, label, main[0], *map(mm, (x, y, w, h, hole)), main[49], round(angle % 360, 1)))
    return out


def printed_outlines(tracks, names):
    """{part: [left, bottom, right, top]} of the lines that the layout prints around each named part."""
    corners, at = {}, 0
    while at < len(tracks):
        assert tracks[at] == 4, f"no track record at {at}"
        (line,), at = blocks(tracks, at + 1, 1)
        (part,) = struct.unpack_from("<H", line, 7)
        if part != NO_PART and names[part] in NAMED and line[0] in (UPPER_PRINTING, LOWER_PRINTING):
            x1, y1, x2, y2 = map(mm, struct.unpack_from("<4i", line, 13))
            corners.setdefault(names[part], []).extend([(x1, y1), (x2, y2)])
    return {
        name: [round(f(v), 2) for f, v in zip((min, min, max, max), (*zip(*found), *zip(*found)))]
        for name, found in corners.items()
    }


def printing(data):
    out, at = [], 0
    while at < len(data):
        assert data[at] == 5, f"no text record at {at}"
        (main, text), at = blocks(data, at + 1, 2)
        (part,) = struct.unpack_from("<H", main, 7)
        x, y, height = struct.unpack_from("<3i", main, 13)
        (angle,) = struct.unpack_from("<d", main, 27)
        if main[0] == UPPER_PRINTING and part == NO_PART:
            for line in text[1:].decode("latin-1").split("\r\n"):
                if line in PRINTED:
                    out.append((line, mm(x), mm(y), mm(height), round(angle % 360, 1)))
    return out


def main(path):
    raw = pathlib.Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SOURCE["sha256"], "not the layout that SOURCE names"
    file = olefile.OleFileIO(raw)

    def data(stream):
        return file.openstream([stream, "Data"]).read()

    parts, at, components = {}, 0, data("Components6")
    names = []
    while at + 4 <= len(components):
        (text,), at = blocks(components, at, 1)
        names.append(fields(text)["SOURCEDESIGNATOR"])
    nets, at, records = [], 0, data("Nets6")
    while at + 4 <= len(records):
        (text,), at = blocks(records, at, 1)
        nets.append(fields(text)["NAME"])
    others, mounting, circuit = {}, [], {name: {} for name in CIRCUIT}
    for part, net, label, layer, x, y, w, h, hole, shape, angle in pads(data("Pads6")):
        name = names[part] if part != NO_PART else None
        if name is None and hole >= 2.4:
            mounting.append([x, y, hole])
        signal = nets[net] if net != NO_PART else None
        if name in CIRCUIT and label != "0" and (name != "U10F" or (signal or "").startswith(SIGNALS)):
            circuit[name][label] = signal
        if name in CORNERS and label not in CORNERS[name]:
            continue
        if name in NAMED:
            parts.setdefault(name, []).append([label, x, y, w, h, hole, shape, angle])
        elif name and layer in (UPPER, EVERY_LAYER):
            if angle % 180 == 90:
                w, h = h, w
            others.setdefault(part, []).append((x - w / 2, y - h / 2, x + w / 2, y + h / 2))
    assert set(parts) == set(NAMED), f"missing: {set(NAMED) - set(parts)}"
    for name, balls in CORNERS.items():
        parts[name].sort(key=lambda pad: balls.index(pad[0]))
        assert len(parts[name]) == 4, name
    boxes = [
        [round(f(values), 2) for f, values in zip((min, min, max, max), zip(*corners))] for corners in others.values()
    ]
    return {
        "source": SOURCE,
        "outline": outline(fields(data("Board6"))),
        "parts": parts,
        "holes": sorted(mounting),
        "printed outlines": printed_outlines(data("Tracks6"), names),
        "others": sorted(boxes),
        "printing": sorted(printing(data("Texts6"))),
        "circuit": circuit,
    }


def lines(value, name):
    """One item to a line, so that a change of the layout can be read in a diff."""
    if isinstance(value, dict):
        inner = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in value.items())
        return f"{json.dumps(name)}: {{\n{inner}\n}}"
    return f"{json.dumps(name)}: {json.dumps(value)}"


if __name__ == "__main__":
    board = main(sys.argv[1])
    (HERE / "geometry.json").write_text("{\n" + ",\n".join(lines(v, k) for k, v in board.items()) + "\n}\n")
    print(len(board["outline"]), "corners", len(board["others"]), "other parts", len(board["printing"]), "words")
