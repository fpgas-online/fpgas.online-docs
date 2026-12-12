# SPDX-License-Identifier: Apache-2.0
"""Read what a drawing of a board needs out of its KiCad layout (the files of KiCad 7 and later).

Every position is in millimetres, in the layout's own coordinates: y grows downwards, seen from the side the parts
are on. The site's build never reads a layout: a board's extract_geometry.py writes a small geometry file once.
"""

import hashlib
import json
import math
import re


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
            stack[-1].append(token[1:-1].replace('\\"', '"') if token[0] == '"' else token)
    return stack[0][0]


def read(path, sha256):
    """The layout in `path`, which has to be the very file the figure was written for."""
    contents = path.read_bytes()
    digest = hashlib.sha256(contents).hexdigest()
    if digest != sha256:
        raise SystemExit(f"{path} is not the layout of this figure: its sha256 is {digest}, not {sha256}")
    return parse(contents.decode())


def every(node, name):
    return [x for x in node if isinstance(x, list) and x and x[0] == name]


def numbers(node, name):
    return [float(x) for x in every(node, name)[0][1:]]


def on(node, layer):
    return any(layer in found[1:] for kind in ("layer", "layers") for found in every(node, kind))


def place(point, origin, degrees):
    """`point` of a part's own frame on the board: KiCad turns counter-clockwise with y downwards."""
    a = math.radians(degrees)
    x, y = point
    return (origin[0] + x * math.cos(a) + y * math.sin(a), origin[1] - x * math.sin(a) + y * math.cos(a))


def position(node):
    at = [float(x) for x in every(node, "at")[0][1:4] if re.fullmatch(r"-?[\d.]+", x)]
    return at[:2], (at[2] if len(at) > 2 else 0.0)


def rounded(points):
    return [[round(v, 2) + 0.0 for v in p] for p in points]


def extent(points):
    """The corners of the upright box around some points."""
    xs, ys = zip(*points)
    return [(min(xs), min(ys)), (max(xs), min(ys)), (max(xs), max(ys)), (min(xs), max(ys))]


def arc(start, mid, end, steps=6):
    """Points along the arc through three points."""
    (ax, ay), (bx, by), (cx, cy) = start, mid, end
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    a, b, c = ax * ax + ay * ay, bx * bx + by * by, cx * cx + cy * cy
    x = (a * (by - cy) + b * (cy - ay) + c * (ay - by)) / d
    y = (a * (cx - bx) + b * (ax - cx) + c * (bx - ax)) / d
    first, middle, last = (math.atan2(q - y, p - x) for p, q in (start, mid, end))
    turn = (last - first) % math.tau
    if (middle - first) % math.tau > turn:
        turn -= math.tau
    r = math.hypot(ax - x, ay - y)
    angles = [first + turn * i / steps for i in range(steps + 1)]
    return [(x + r * math.cos(a), y + r * math.sin(a)) for a in angles]


def joined(pieces, gap=0.01):
    """Lines and arcs put end to end: [points], closed where the last point is the first one."""
    pieces, paths = [list(p) for p in pieces], []
    while pieces:
        path = pieces.pop(0)
        grown = True
        while grown:
            grown = False
            for piece in pieces:
                for way in (piece, piece[::-1]):
                    if math.dist(path[-1], way[0]) <= gap:
                        path += way[1:]
                    elif math.dist(path[0], way[-1]) <= gap:
                        path = way[:-1] + path
                    else:
                        continue
                    pieces.remove(piece)
                    grown = True
                    break
                if grown:
                    break
        paths.append(path)
    return paths


def drawn(board, layer, gap=0.01, steps=6):
    """The lines and arcs that the board has on a layer, put end to end; an arc becomes so many straight steps."""
    pieces = [[numbers(x, "start"), numbers(x, "end")] for x in every(board, "gr_line") if on(x, layer)]
    for x in every(board, "gr_arc"):
        if on(x, layer):
            pieces.append(arc(*(numbers(x, k) for k in ("start", "mid", "end")), steps))
    return joined(pieces, gap)


def outline(board):
    """The board's edge as one closed polygon, with the cut-out that a part draws, such as the one for a connector."""
    paths = drawn(board, "Edge.Cuts")
    for footprint in every(board, "footprint"):
        origin, turn = position(footprint)
        cut = ["footprint", *([f"gr_{x[0][3:]}", *x[1:]] for x in footprint if x[0] in ("fp_line", "fp_arc"))]
        paths += [[place(p, origin, turn) for p in path] for path in drawn(cut, "Edge.Cuts")]
    paths = joined(paths)
    if len(paths) != 1 or math.dist(paths[0][0], paths[0][-1]) > 0.01:
        raise SystemExit(f"the board's edge is not one closed line: it has {len(paths)} pieces")
    return rounded(paths[0][:-1])


def filled(board, layer):
    """The filled boxes and polygons that the board has on a layer."""
    boxes = [x for x in every(board, "gr_rect") if on(x, layer) and "yes" in every(x, "fill")[0]]
    out = [extent([numbers(x, "start"), numbers(x, "end")]) for x in boxes]
    for x in every(board, "gr_poly"):
        if on(x, layer):
            out.append([[float(v) for v in p[1:]] for p in every(x, "pts")[0][1:]])
    return [rounded(p) for p in out]


def name(footprint):
    return {p[1]: p[2] for p in every(footprint, "property")}["Reference"]


def fitted(footprint):
    return not any("dnp" in x[1:] for x in every(footprint, "attr"))


def pads(footprint, layer="F.Cu"):
    """The pads of a part on a side, those of one size together: [[is it square, width, height, angle, [centres]]].

    The first centre of the first size is that of the part's first pad. A pad with no number (a hole of the cooling pad
    under a chip) is left out.
    """
    origin, turn = position(footprint)
    sizes = {}
    for pad in every(footprint, "pad"):
        if pad[1] and (on(pad, layer) or on(pad, "*.Cu")):
            at, angle = position(pad)
            size = (int(pad[3] == "rect"), *rounded([[*numbers(pad, "size"), angle % 180]])[0])
            sizes.setdefault(size, []).extend(rounded([place(at, origin, turn)]))
    return [[*size, centres] for size, centres in sizes.items()]


def nets(footprint):
    """What each numbered pad of a part is connected to: [[pad, net, x, y]], without the "/" of the sheet."""
    origin, turn = position(footprint)
    out = []
    for pad in every(footprint, "pad"):
        if pad[1] and every(pad, "net"):
            at = place(position(pad)[0], origin, turn)
            out.append([pad[1], every(pad, "net")[0][-1].lstrip("/"), *rounded([at])[0]])
    return out


def circuit(board, names):
    """{part: {pad: net}} of the named parts, and of what stands between them and the nets that have a name.

    A button or a LED is seldom on its signal itself: a resistor or a transistor is between them, on a net that KiCad
    names "Net-(...)". So every resistor and transistor on such a net is added, until none is left.
    """
    every_part = {name(f): {pad: net for pad, net, *_ in nets(f)} for f in every(board, "footprint")}
    found = {part: every_part[part] for part in names}
    todo = list(names)
    while todo:
        for net in every_part[todo.pop()].values():
            if net.startswith("Net-("):
                new = [p for p in every_part if re.fullmatch(r"[QR]\d+", p) and net in every_part[p].values()]
                new = [p for p in new if p not in found]
                found |= {part: every_part[part] for part in new}
                todo += new
    return found


def corners(pads):
    """The corners of every pad of pads()."""
    return [
        [place((w / 2 * i, h / 2 * j), at, angle) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for _, w, h, angle, centres in pads
        for at in centres
    ]


def body(footprint, box=None, layer="F.Fab"):
    """The corners of a part's body on the board: what the layout draws of it, or a `box` (x1, y1, x2, y2) of it.

    For a part that the layout draws nothing of, they are those of the box around its pads.
    """
    origin, turn = position(footprint)
    if box:
        ends = [box[:2], box[2:]]
    else:
        lines = [x for kind in ("fp_line", "fp_rect") for x in every(footprint, kind) if on(x, layer)]
        ends = [numbers(x, end) for x in lines for end in ("start", "end")]
        if not ends:
            around = [(x - origin[0], y - origin[1]) for pad in corners(pads(footprint)) for x, y in pad]
            ends = [place(c, (0, 0), -turn) for c in around]
    return rounded([place(c, origin, turn) for c in extent(ends)])


def shapes(footprint, layer="F.Fab"):
    """The polygons of a part's own drawing, on the board."""
    origin, turn = position(footprint)
    return [
        rounded([place([float(v) for v in p[1:]], origin, turn) for p in every(x, "pts")[0][1:]])
        for x in every(footprint, "fp_poly")
        if on(x, layer)
    ]


def printed(board, layer="F.SilkS"):
    """The words that the board has on a layer: [text, x, y, width, height, angle, is it cut out of a filled box].

    x and y are the middle of the first line. KiCad's letters are about 0.85 of their size wide and stand about a
    tenth of it above the place of a text that is set from its bottom, as a board's printing is.
    """
    out = []
    for text in every(board, "gr_text"):
        if not on(text, layer):
            continue
        at, angle = position(text)
        effects = every(text, "effects")[0]
        tall, wide = numbers(every(effects, "font")[0], "size")
        sides = every(effects, "justify")[0][1:] if every(effects, "justify") else []
        lines = text[1].split("\\n")
        width = 0.85 * wide * len(lines[0])
        x = width / 2 * (("left" in sides) - ("right" in sides))
        y = -0.6 * tall - 1.62 * tall * (len(lines) - 1) if "bottom" in sides else 0
        row = [*place((x, y), at, angle), width, tall, angle]
        out.append([lines[0], *rounded([row])[0], "knockout" in every(text, "layer")[0]])
    return out


def written(data, depth=0):
    """JSON with a line of its own for each entry of the two outer levels, wrapped, so that a change can be read."""
    if isinstance(data, dict) and depth < 2:
        rows = [f"{' ' * (depth + 1)}{json.dumps(k)}: {written(v, depth + 1).strip()}" for k, v in data.items()]
        return "{\n" + ",\n".join(rows) + "\n" + " " * depth + "}" + "\n" * (depth == 0)
    lines = [""]
    for value in json.dumps(data, separators=(",\n", ": ")).split("\n"):  # a string has no bare line end in JSON
        if len(lines[-1]) + len(value) > 100:  # the first line follows its key
            lines.append("  ")
        lines[-1] += f" {value}"
    return "\n".join(lines).strip()
