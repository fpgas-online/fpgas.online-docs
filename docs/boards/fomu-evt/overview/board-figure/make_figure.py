# SPDX-License-Identifier: Apache-2.0
"""Draw the Fomu EVT from above and from below, with the letters of the key on the board's page.

    uv run --no-project docs/boards/fomu-evt/overview/board-figure/make_figure.py

Writes fomu-evt-board.svg (the light theme) and fomu-evt-board-dark.svg (the dark one). Every position comes from
geometry.json, which extract_geometry.py took out of the board's KiCad layout; the sizes of the bodies that a layout
does not hold are in BODIES. Both views are at one scale. The key is the table under the figure on
docs/boards/fomu-evt/overview/board.md: change CALLOUTS and the table together (tools/test_fomu_board_figure.py).
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools"))
import board_figure as bf  # noqa: E402

BOARD = json.loads((HERE / "geometry.json").read_text())
PARTS = BOARD["parts"]

PALETTE = bf.PALETTE | {
    "board": ("#2f456b", "#2a3f63"),  # the layout's own note: "Soldermask: Dark Blue"
    "edge": ("#1b2a45", "#5f7499"),
    "small": ("#465c84", "#41567d"),
}
SCALE = 4.7  # drawing units to a millimetre, in both views
WIDTH, MARGIN = 480, 28.5
LEFT, TOP = 25.0, 30.0  # the layout's corner of the board, mm
ABOVE, BELOW = 68, 394  # where the top edge of the board is in each view
HEIGHT = 676
SHOWN = 560  # how wide a page shows it where there is room, in px
# mm, from each part's own data sheet or drawing in the layout: the FPGA 7 x 7 (QFN-48), the flash 5.3 x 5.3 (SOIC-8,
# wide), a button 5.2 x 5.2 (PTS525), the RGB LED 1 x 1 (UHD1110), the header's socket 50.8 x 5.08 (J1's outline).
BODIES = {"U5": (7, 7), "U4": (5.3, 5.3), "SW1": (5.2, 5.2), "SW3": (5.2, 5.2), "SW4": (5.2, 5.2), "U10": (1, 1)}

# letter: (what it points at, where its disc is, the point it leads to), in the layout's mm. Each view has a disc for
# every one of these parts that shows on that side; a part without a point has its disc on it, beside it or on a bracket.
# Letters, because the board has the digits 1 to 6 printed on it; no I, which reads as a 1.
CALLOUTS = {
    "above": {
        "A": ("USB contacts", (118.2, 33.0), (110.0, 37.3)),
        "B": ("FPGA", (74.0, 60.0), None),
        "C": ("SPI flash", (52.5, 67.0), (45.6, 67.0)),
        "D": ("RGB LED", (81.6, 57.0), (76.6, 53.0)),
        "E": ("touch pads", (49.0, 24.4), None),
        "F": ("user buttons", (83.0, 24.4), None),
        "G": ("Reset button", (38.2, 60.0), (34.0, 60.0)),
        "H": ("PMOD", (112.0, 77.0), None),
        "J": ("Raspberry Pi header", (50.87, 85.6), None),
        "K": ("power LED", (83.0, 85.6), (83.0, 78.0)),
        "L": ("3.3 V pad", (21.8, 70.0), (26.6, 70.0)),
    },
    "below": {
        "H": ("PMOD", (112.0, 77.0), None),
        "J": ("Raspberry Pi header", (50.87, 85.6), None),
        "L": ("GND pad", (21.8, 50.5), (26.6, 50.5)),
    },
}
# a bracket along several parts: letter: (first mm, last mm, the height of its line, which way its ends and disc go)
BRACKETS = {
    "above": {"E": (26.0, 72.0, 28.3, -1), "F": (75.4, 90.6, 28.3, -1), "J": (25.9, 75.9, 81.7, 1)},
    "below": {"J": (25.9, 75.9, 81.7, 1)},
}
RINGED = {"D"}  # too small to point into: its line ends at a ring around it


def view(side):
    return bf.View(90, SCALE, (MARGIN, ABOVE if side == "above" else BELOW), (LEFT, TOP), side)


def pads(view, name, fill):
    """A part's pads; the thin edge closes the seams of a contact that the layout builds from several."""
    edge = f' stroke="{fill}" stroke-width=".4"'
    return [view.polygon(corners, fill, edge) for _, _, corners in PARTS[name]["pads"]]


def holes(view, name, colour):
    return bf.holes(view, [(shape == "rect", bf.middle(corners)) for _, shape, corners in PARTS[name]["pads"]], colour)


def from_above(view, colour):
    edge = f' stroke="{colour["edge"]}" stroke-width="1.5" stroke-linejoin="round"'
    clip = f'<clipPath id="above"><polygon points="{view.points(BOARD["outline"])}"/></clipPath>'
    out = [clip, view.polygon(BOARD["outline"], colour["board"], edge)]
    out += [view.polygon(corners, colour["small"]) for _, corners in BOARD["others"]]
    out += pads(view, "SW2", colour["gold"]) + pads(view, "U9", colour["gold"])
    out.append(view.polygon(BOARD["bare pads"]["3.3V, above"], colour["gold"], ' clip-path="url(#above)"'))
    for name in ("J1", "J3"):
        out += holes(view, name, colour)
    for name in ("SW1", "SW3", "SW4"):
        out += pads(view, name, colour["metal"])
        out.append(view.box(PARTS[name]["at"], BODIES[name], colour["metal"], 3))
        out.append(view.circle(PARTS[name]["at"], 1.5 * SCALE, colour["body"]))
    for name in ("U4", "U5"):
        out += pads(view, name, colour["metal"])
        out.append(view.box(PARTS[name]["at"], BODIES[name], colour["body"], 1.5))
        pin = bf.middle(next(corners for number, _, corners in PARTS[name]["pads"] if number == "1"))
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
        size, anchor = bf.WORDS - 1 if angle else bf.WORDS, "middle"
        if text.isdigit():
            size = 15
        elif text == "Raspberry Pi":
            x, anchor = 33.5, "start"
        elif text.startswith("Tomu"):  # the first of five lines, 2.2 mm apart, set from the right
            y, size, anchor = y - 2 * 2.2, 11.5, "end"
        x, y = view.at((x, y))
        out.append(bf.words(x, y, text, size, colour["printing"], anchor, angle and 90, bold=not text.isdigit()))
    return out


def from_below(view, colour):
    edge = f' stroke="{colour["edge"]}" stroke-width="1.5" stroke-linejoin="round"'
    clip = f'<clipPath id="below"><polygon points="{view.points(BOARD["outline"])}"/></clipPath>'
    inside = ' clip-path="url(#below)"'
    out = [clip, view.polygon(BOARD["outline"], colour["board"])]
    out.append(view.polygon(BOARD["bare pads"]["GND, below"], colour["gold"], inside))
    out.append(view.polygon(BOARD["outline"], "none", edge))
    out += holes(view, "J3", colour)
    pins = [bf.middle(corners) for _, _, corners in PARTS["J1"]["pads"]]
    out.append(view.box(bf.middle(pins), (50.8, 5.08), colour["body"], 1, f' stroke="{colour["metal"]}"'))
    out += [view.box(pin, (1, 1), colour["metal"], 0.5) for pin in pins]
    return out


def draw(theme):
    colour = bf.colours(PALETTE, theme)
    licence = (HERE / "LICENSE.fomu-hardware").read_text()  # its notice has to go with every copy of the drawing
    above, below = view("above"), view("below")
    body = [
        bf.words(MARGIN, 14, "From above", bf.TITLE, colour["words"], "start"),
        *from_above(above, colour),
        *bf.callouts(above, colour, CALLOUTS["above"], BRACKETS["above"], RINGED),
        bf.words(MARGIN, BELOW - 18, "From below", bf.TITLE, colour["words"], "start"),
        *from_below(below, colour),
        *bf.callouts(below, colour, CALLOUTS["below"], BRACKETS["below"], RINGED),
    ]
    return bf.svg(WIDTH, HEIGHT, SHOWN, colour, [bf.notice(BOARD["source"], licence)], body)


def files():
    """{file name: contents} of the figure in both themes."""
    return bf.files("fomu-evt-board", draw)


if __name__ == "__main__":
    for name, contents in files().items():
        (HERE / name).write_text(contents)
        print(f"wrote {name}")
