# SPDX-License-Identifier: Apache-2.0
"""Take what the Fomu EVT drawing needs out of the board's KiCad layout and write it to geometry.json.

    uv run --no-project docs/boards/fomu-evt/overview/board-figure/extract_geometry.py tomu-fpga.kicad_pcb

The layout is SOURCE["path"] of https://github.com/im-tomu/fomu-hardware at SOURCE["commit"], which is its tag evt2.
The site's build never runs this: make_figure.py reads geometry.json. Every position is in millimetres, in the
layout's own coordinates (y grows downwards), seen from the side the parts are on.

The layout comes under the licence file of its repository, BSD 3-Clause. The board's printing names Apache 2.0.
"""
import hashlib
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
SOURCE = {
    "repository": "https://github.com/im-tomu/fomu-hardware",
    "path": "hardware/pcb/tomu-fpga.kicad_pcb",
    "commit": "eb55fbad839508fc041374c11f132946465fbc1f",
    "tag": "evt2",
    "sha256": "c7e5e2731d16206e390c0930d0be8578ca7e906ea07cddcbf3c3afef617e57a7",
    "revision": "EVT2",
    "licence": "BSD 3-Clause, Copyright 2018 Sean Cross: LICENSE.fomu-hardware beside this file",
    "changed": "only the outline, the pads of some parts and some of the printing are taken from it",
    "also": "this file also keeps the nets of some parts (circuit) and more of the printing, for the tests",
}
# The parts the figure names or draws whole; every other fitted part is drawn as its footprint's extent.
NAMED = ("U9", "U5", "U4", "U10", "SW2", "SW4", "SW3", "SW1", "J3", "J1", "D1")
PRINTED = ("PMOD", "Raspberry Pi", "GND", "3.3V")  # gr_text of the top printing that the figure shows
NAMES = ("Pwr", "1", "2", "3", "4", "G", "3V")  # more of it, which only the tests read
# The parts that a test follows to their signals: those of the key, the FPGA, and the resistor of the power LED.
CIRCUIT = ("SW1", "SW2", "SW3", "SW4", "D1", "R2", "U10", "J1", "J3", "U5", "U9")


def parse(text):
    """The S-expression of a KiCad file as nested lists."""
    stack = [[]]
    for token in re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+', text):
        if token == "(":
            stack.append([])
        elif token == ")":
            done = stack.pop()
            stack[-1].append(done)
        else:
            stack[-1].append(token.strip('"'))
    return stack[0][0]


def every(node, name):
    return [x for x in node if isinstance(x, list) and x and x[0] == name]


def numbers(node, name):
    return [float(x) for x in every(node, name)[0][1:]]


def place(point, origin, degrees):
    """`point` of a part's own frame on the board: KiCad turns counter-clockwise with y downwards."""
    a = math.radians(degrees)
    x, y = point
    return (origin[0] + x * math.cos(a) + y * math.sin(a), origin[1] - x * math.sin(a) + y * math.cos(a))


def rounded(points):
    return [[round(v, 3) + 0.0 for v in p] for p in points]


def position(node):
    at = numbers(node, "at")
    return at[:2], (at[2] if len(at) > 2 else 0.0)


def pad_corners(pad, origin, turn):
    """The corners of a pad on the board; a trapezoid's sides lean by its rect_delta."""
    centre, angle = position(pad)
    w, h = numbers(pad, "size")
    dx, dy = numbers(pad, "rect_delta") if every(pad, "rect_delta") else (0.0, 0.0)
    x, y, dx, dy = w / 2, h / 2, dx / 2, dy / 2
    corners = [(-x - dy, y - dx), (-x + dy, -y + dx), (x - dy, -y - dx), (x + dy, y + dx)]
    centre = place(centre, origin, turn)
    return [place(c, centre, angle) for c in corners]


def outline(board):
    """The board's edge as one closed polygon, its lines put end to end."""
    lines = [
        (tuple(numbers(line, "start")), tuple(numbers(line, "end")))
        for line in every(board, "gr_line")
        if every(line, "layer")[0][1] == "Edge.Cuts"
    ]
    path = list(lines.pop())
    while lines:
        for line in lines:
            if path[-1] in line:
                path.append(line[1] if line[0] == path[-1] else line[0])
                lines.remove(line)
                break
        else:
            raise SystemExit(f"the board's edge has a gap at {path[-1]}")
    if path.pop() != path[0]:
        raise SystemExit("the board's edge is not closed")
    return rounded(path)


def geometry(board):
    parts, others, printing, names, circuit, supply = {}, [], [], [], {}, {}
    for module in every(board, "module"):
        texts = {t[1]: t for t in every(module, "fp_text") if t[1] != "user"}
        name, value = texts["reference"][2], texts["value"][2]
        origin, turn = position(module)
        pads = every(module, "pad")
        corners = [pad_corners(p, origin, turn) for p in pads]
        for text in every(module, "fp_text"):
            shown = every(text, "layer")[0][1] == "F.SilkS" and "hide" not in text
            if name in ("SW1", "SW2", "SW3", "SW4") and shown and text[1] != "reference":
                at, angle = position(text)
                printing.append([text[2], *rounded([place(at, origin, turn)])[0], angle % 180])
        if name in CIRCUIT:
            circuit[name] = {p[1]: every(p, "net")[0][-1].lstrip("/") for p in pads if p[1] and every(p, "net")}
        if any(every(p, "net") and every(p, "net")[0][-1] == "+5V" for p in pads):
            supply[name] = value
        if name in NAMED:
            parts[name] = {
                "value": value,
                "at": rounded([origin])[0],
                "pads": [[p[1], p[3], rounded(c)] for p, c in zip(pads, corners) if p[1]],
            }
        elif "(DNP)" not in value:  # a part that is not placed leaves bare pads, which the figure leaves out
            xs, ys = zip(*(place(c, (0, 0), -turn) for pad in corners for c in pad))  # back in the part's own frame
            box = [(min(xs), min(ys)), (max(xs), min(ys)), (max(xs), max(ys)), (min(xs), max(ys))]
            others.append([name, rounded([place(c, (0, 0), turn) for c in box])])
    for text in every(board, "gr_text"):
        words = text[1].split("\\n")[0]
        if words in PRINTED or words.startswith("Tomu FPGA"):
            at, angle = position(text)
            printing.append([words, *at, angle % 180])
        elif words in NAMES and every(text, "layer")[0][1] == "F.SilkS":
            names.append([words, *position(text)[0]])
    bare = {every(p, "layer")[0][1]: rounded([map(float, c[1:]) for c in every(p, "pts")[0][1:]]) for p in every(board, "gr_poly")}
    missing = set(NAMED) - set(parts)
    if missing or set(bare) != {"F.Mask", "B.Mask"}:
        raise SystemExit(f"not the layout this was written for: missing {missing}, bare copper on {set(bare)}")
    return {
        "source": SOURCE,
        "outline": outline(board),
        "parts": parts,
        "others": sorted(others),
        "printing": printing,
        "bare pads": {"3.3V, above": bare["F.Mask"], "GND, below": bare["B.Mask"]},
        "names": sorted(names),
        "circuit": circuit,
        "on +5V": supply,
    }


def written(data, depth=0):
    """JSON with one pad, one part's box or nets or one line of printing to a line, so that a change can be read."""
    inner, outer = " " * (depth + 1), " " * depth
    if isinstance(data, dict) and (depth < 2 or not all(isinstance(value, str) for value in data.values())):
        rows = [f"{inner}{json.dumps(key)}: {written(value, depth + 1)}" for key, value in data.items()]
        return "{\n" + ",\n".join(rows) + f"\n{outer}}}"
    if isinstance(data, list) and any(isinstance(x, list) and isinstance(x[0], str) for x in data):
        return "[\n" + ",\n".join(inner + json.dumps(x) for x in data) + f"\n{outer}]"
    return json.dumps(data)


if __name__ == "__main__":
    layout = pathlib.Path(sys.argv[1]).read_bytes()
    digest = hashlib.sha256(layout).hexdigest()
    if digest != SOURCE["sha256"]:
        raise SystemExit(f"{sys.argv[1]} is not the layout of SOURCE: its sha256 is {digest}")
    (HERE / "geometry.json").write_text(written(geometry(parse(layout.decode()))) + "\n")
    print("wrote geometry.json")
