# SPDX-License-Identifier: Apache-2.0
"""Draw the Fomu EVT from above and from below, with the numbers of the key on the board's page.

    uv run --no-project docs/boards/fomu-evt/overview/board-figure/make_figure.py

Writes fomu-evt-board.svg (the light theme) and fomu-evt-board-dark.svg (the dark one). Every position comes from
geometry.json, which extract_geometry.py took out of the board's KiCad layout; the sizes of the bodies that a layout
does not hold are in BODIES. Both views are at one scale. The key is the table under the figure on
docs/boards/fomu-evt/overview/board.md: change CALLOUTS and the table together (tools/test_fomu_board_figure.py).
"""
import json
import pathlib
from xml.sax.saxutils import escape

HERE = pathlib.Path(__file__).parent
BOARD = json.loads((HERE / "geometry.json").read_text())
PARTS = BOARD["parts"]
NAME = "fomu-evt-board"

# (light, dark); the gold, the discs and the words on the board are the same in both
PALETTE = {
    "paper": ("#ffffff", "#131416"),
    "words": ("#1b1f24", "#e3e6ea"),
    "board": ("#2f456b", "#2a3f63"),  # the layout's own note: "Soldermask: Dark Blue"
    "edge": ("#1b2a45", "#5f7499"),
    "bare-board": ("#8496b5", "#6d7f9e"),
    "small": ("#465c84", "#41567d"),
    "printing": ("#f1f3f5", "#f1f3f5"),
    "gold": ("#e2b33c", "#e2b33c"),
    "hole": ("#1d1f23", "#131416"),
    "body": ("#1d1f23", "#15171a"),
    "metal": ("#c9ced6", "#b4bac3"),
    "disc": ("#ffffff", "#ffffff"),
    "disc-ink": ("#15181d", "#15181d"),
    "line": ("#15181d", "#ffffff"),
    "line-rim": ("#ffffff", "#131416"),
}
SCALE = 4.7  # drawing units to a millimetre, in both views
WIDTH, MARGIN = 480, 28.5
LEFT, TOP = 25.0, 30.0  # the layout's corner of the board, mm
RADIUS, NUMBER, WORDS, TITLE = 12, 15, 13, 16
ABOVE, BELOW = 68, 394  # where the top edge of the board is in each view
HEIGHT = 676
SHOWN = 560  # how wide a page shows it where there is room, in px
# mm, from each part's own data sheet or drawing in the layout: the FPGA 7 x 7 (QFN-48), the flash 5.3 x 5.3 (SOIC-8,
# wide), a button 5.2 x 5.2 (PTS525), the RGB LED 1 x 1 (UHD1110), the header's socket 50.8 x 5.08 (J1's outline).
BODIES = {"U5": (7, 7), "U4": (5.3, 5.3), "SW1": (5.2, 5.2), "SW3": (5.2, 5.2), "SW4": (5.2, 5.2), "U10": (1, 1)}

# number: (what it points at, where its disc is, the point it leads to), in the layout's mm. Each view has a disc for
# every one of these parts that shows on that side; a part without a point has its disc on it, beside it or on a bracket.
CALLOUTS = {
    "above": {
        1: ("USB contacts", (118.2, 33.0), (110.0, 37.3)),
        2: ("FPGA", (74.0, 60.0), None),
        3: ("SPI flash", (52.5, 67.0), (45.6, 67.0)),
        4: ("RGB LED", (81.6, 57.0), (76.6, 53.0)),
        5: ("touch pads", (49.0, 24.4), None),
        6: ("user buttons", (83.0, 24.4), None),
        7: ("Reset button", (38.2, 60.0), (34.0, 60.0)),
        8: ("PMODa", (112.2, 75.4), None),
        9: ("PMODb", (52.7, 48.2), (49.7, 44.5)),
        10: ("Raspberry Pi header", (50.87, 85.6), None),
        11: ("power LED", (83.0, 85.6), (83.0, 78.0)),
        12: ("3.3 V pad", (21.8, 70.0), (26.6, 70.0)),
    },
    "below": {
        8: ("PMODa", (112.2, 75.4), None),
        9: ("PMODb", (52.7, 48.2), (49.7, 44.5)),
        10: ("Raspberry Pi header", (50.87, 85.6), None),
        12: ("GND pad", (21.8, 50.5), (26.6, 50.5)),
    },
}
# a bracket along several parts: number: (first mm, last mm, the height of its line, which way its ends and disc go)
BRACKETS = {
    "above": {5: (26.0, 72.0, 28.3, -1), 6: (75.4, 90.6, 28.3, -1), 10: (25.9, 75.9, 81.7, 1)},
    "below": {10: (25.9, 75.9, 81.7, 1)},
}
RINGED = {4}  # too small to point into: its line ends at a ring around it


class View:
    """One side of the board: from above as the layout is drawn, from below turned over like a page."""

    def __init__(self, side):
        self.side = side
        self.top = ABOVE if side == "above" else BELOW

    def at(self, point):
        x, y = point
        x = (x - LEFT) * SCALE
        if self.side == "below":
            x = 90 * SCALE - x
        return round(MARGIN + x, 2), round(self.top + (y - TOP) * SCALE, 2)

    def polygon(self, points, fill, more=""):
        path = " ".join(f"{x:g},{y:g}" for x, y in map(self.at, points))
        return f'<polygon points="{path}" fill="{fill}"{more}/>'

    def box(self, centre, size, fill, radius=0.0, more=""):
        x, y = self.at(centre)
        w, h = size[0] * SCALE, size[1] * SCALE
        return (
            f'<rect x="{x - w / 2:.5g}" y="{y - h / 2:.5g}" width="{w:.4g}" height="{h:.4g}" rx="{radius:g}" '
            f'fill="{fill}"{more}/>'
        )

    def circle(self, centre, radius, fill, more=""):
        x, y = self.at(centre)
        return f'<circle cx="{x:g}" cy="{y:g}" r="{radius:g}" fill="{fill}"{more}/>'


def middle(corners):
    return [sum(v) / len(corners) for v in zip(*corners)]


def pads(view, name, fill):
    """A part's pads; the thin edge closes the seams of a contact that the layout builds from several."""
    edge = f' stroke="{fill}" stroke-width=".4"'
    return [view.polygon(corners, fill, edge) for _, _, corners in PARTS[name]["pads"]]


def holes(view, name, colour):
    """The plated holes of a header: pin 1 is the square one."""
    out = []
    for _, shape, corners in PARTS[name]["pads"]:
        centre = middle(corners)
        out.append(view.box(centre, (1.7, 1.7), colour["gold"], 0 if shape == "rect" else 0.85 * SCALE))
        out.append(view.circle(centre, 0.5 * SCALE, colour["hole"]))
    return out


def words(x, y, text, size, fill, anchor="middle", turned=False, bold=True):
    turn = f' transform="rotate(-90 {x:g} {y:g})"' if turned else ""
    weight = ' font-weight="700"' if bold else ""
    return (
        f'<text x="{x:g}" y="{y:g}" dy=".36em" font-size="{size}" text-anchor="{anchor}"{weight}{turn} '
        f'fill="{fill}">{escape(text)}</text>'
    )


def from_above(view, colour):
    edge = f' stroke="{colour["edge"]}" stroke-width="1.5" stroke-linejoin="round"'
    clip = f'<clipPath id="above"><polygon points="{points(view, BOARD["outline"])}"/></clipPath>'
    out = [clip, view.polygon(BOARD["outline"], colour["board"], edge)]
    out += [view.polygon(corners, colour["small"]) for _, corners in BOARD["others"]]
    out += pads(view, "SW2", colour["gold"]) + pads(view, "U9", colour["gold"])
    out.append(view.polygon(BOARD["bare pads"]["3.3V, above"], colour["gold"], ' clip-path="url(#above)"'))
    for name in ("J1", "J2", "J3"):
        out += holes(view, name, colour)
    for name in ("SW1", "SW3", "SW4"):
        out += pads(view, name, colour["metal"])
        out.append(view.box(PARTS[name]["at"], BODIES[name], colour["metal"], 3))
        out.append(view.circle(PARTS[name]["at"], 1.5 * SCALE, colour["body"]))
    for name in ("U4", "U5"):
        out += pads(view, name, colour["metal"])
        out.append(view.box(PARTS[name]["at"], BODIES[name], colour["body"], 1.5))
        pin = middle(next(corners for number, _, corners in PARTS[name]["pads"] if number == "1"))
        corner = [c + (0.36 if p > c else -0.36) * BODIES[name][0] for c, p in zip(PARTS[name]["at"], pin)]
        out.append(view.circle(corner, 1.8, colour["metal"]))
    out += pads(view, "D1", colour["metal"])
    out.append(view.box(PARTS["D1"]["at"], (1.6, 1.25), colour["printing"]))
    out.append(view.box(PARTS["U10"]["at"], BODIES["U10"], colour["printing"]))
    (x1, y1), (x2, y2) = map(view.at, ((24.0, 48.0), (29.5, 53.0)))  # printed around the place of the GND pad below
    out.append(
        f'<path d="M{x1 + 5:g} {y1:g}H{x2:g}V{y2:g}H{x1 + 5:g}" fill="none" stroke="{colour["printing"]}"/>'
    )
    # The words are drawn larger than they are printed, so that they can be read: some move a little to stay clear.
    for text, x, y, angle in BOARD["printing"]:
        size, anchor = WORDS - 1 if angle else WORDS, "middle"
        if text.isdigit():
            size = 15
        elif text == "PMODb":
            x, anchor = 39.0, "end"
        elif text == "Raspberry Pi":
            x, anchor = 33.5, "start"
        elif text == "GND":
            y += 1.8
        elif text.startswith("Tomu"):  # the first of five lines, 2.2 mm apart, set from the right
            y, size, anchor = y - 2 * 2.2, 11.5, "end"
        x, y = view.at((x, y))
        out.append(words(x, y, text, size, colour["printing"], anchor, bool(angle), bold=not text.isdigit()))
    return out


def from_below(view, colour):
    edge = f' stroke="{colour["edge"]}" stroke-width="1.5" stroke-linejoin="round"'
    clip = f'<clipPath id="below"><polygon points="{points(view, BOARD["outline"])}"/></clipPath>'
    inside = ' clip-path="url(#below)"'
    out = [clip, view.polygon(BOARD["outline"], colour["board"])]
    out.append(view.polygon(BOARD["bare tongue, below"], colour["bare-board"], inside))
    out.append(view.polygon(BOARD["bare pads"]["GND, below"], colour["gold"], inside))
    out.append(view.polygon(BOARD["outline"], "none", edge))
    for name in ("J2", "J3"):
        out += holes(view, name, colour)
    pins = [middle(corners) for _, _, corners in PARTS["J1"]["pads"]]
    out.append(view.box(middle(pins), (50.8, 5.08), colour["body"], 1, f' stroke="{colour["metal"]}"'))
    out += [view.box(pin, (1, 1), colour["metal"], 0.5) for pin in pins]
    return out


def points(view, corners):
    return " ".join(f"{x:g},{y:g}" for x, y in map(view.at, corners))


def discs(side):
    """{number: (x, y)} of the middle of each disc of a view, in drawing units."""
    return {number: View(side).at(disc) for number, (_, disc, _) in CALLOUTS[side].items()}


def callouts(view, colour):
    lines, rings = [], []
    for number, (first, last, height, way) in BRACKETS[view.side].items():
        (x1, y), (x2, _), (x, end) = map(view.at, ((first, height), (last, height), CALLOUTS[view.side][number][1]))
        lines.append(f"M{x1:g} {y - 5 * way:g}V{y:g}H{x2:g}V{y - 5 * way:g}M{x:g} {y:g}V{end:g}")
    for number, (_, disc, target) in CALLOUTS[view.side].items():
        (x, y) = view.at(disc)
        ink = f' stroke="{colour["disc-ink"]}"'
        if number in RINGED:
            tx, ty = view.at(target)
            away = 6 / ((x - tx) ** 2 + (y - ty) ** 2) ** 0.5
            lines.append(f"M{x:g} {y:g}L{tx + (x - tx) * away:.5g} {ty + (y - ty) * away:.5g}")
            rings.append(view.circle(target, 6, "none", f' stroke="{colour["disc"]}" stroke-width="2"'))
        elif target:
            lines.append("M{:g} {:g}L{:g} {:g}".format(x, y, *view.at(target)))
            rings.append(view.circle(target, 2.6, colour["disc"], ink + ' stroke-width="1.2"'))
        rings.append(view.circle(disc, RADIUS, colour["disc"], ink + ' stroke-width="1.5"'))
        rings.append(words(x, y, str(number), NUMBER if number < 10 else NUMBER - 1.5, colour["disc-ink"]))
    path = "".join(lines)
    # with its rim, a line shows on the paper, on the board and on the gold
    return [
        f'<path d="{path}" fill="none" stroke="{colour["line-rim"]}" stroke-width="4"/>',
        f'<path d="{path}" fill="none" stroke="{colour["line"]}" stroke-width="1.8"/>',
        *rings,
    ]


def svg(theme):
    colour = {name: pair[theme] for name, pair in PALETTE.items()}
    source = BOARD["source"]
    above, below = View("above"), View("below")
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{SHOWN}" '
        f'height="{SHOWN * HEIGHT / WIDTH:.0f}" '
        f'font-family="DejaVu Sans, Verdana, Arial, sans-serif">',
        f'<!-- Adapted from {source["path"]} of {source["repository"]} at {source["commit"]}, by the Fomu project. '
        f'Changed: {source["changed"]}. Licence: {source["licence"]}. -->',
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{colour["paper"]}"/>',
        words(MARGIN, 14, "From above", TITLE, colour["words"], "start"),
        *from_above(above, colour),
        *callouts(above, colour),
        words(MARGIN, BELOW - 18, "From below", TITLE, colour["words"], "start"),
        *from_below(below, colour),
        *callouts(below, colour),
    ]
    return "\n".join(out) + "\n</svg>\n"


def files():
    """{file name: contents} of the figure in both themes."""
    return {f"{NAME}{end}.svg": svg(theme) for theme, end in enumerate(("", "-dark"))}


if __name__ == "__main__":
    for name, contents in files().items():
        (HERE / name).write_text(contents)
        print(f"wrote {name}")
