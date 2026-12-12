# SPDX-License-Identifier: Apache-2.0
"""Draw a board to scale, with lettered discs that a table under the figure explains, as one SVG for each theme.

A board's own make_figure.py holds what is drawn; this module holds how. A typical script:

    above = View(width=90, scale=4.7, sheet=(28.5, 68), corner=(25, 30))
    ink = colours(PALETTE | {"board": ("#2f456b", "#2a3f63")}, theme)
    body = [above.polygon(outline, ink["board"]), *callouts(above, ink, MARKS)]
    svg(480, 676, 560, ink, [notice(SOURCE, licence)], body)

Positions are in millimetres, in the coordinates of the board's layout. Sizes on the sheet (a disc, a letter, the
width of a line) are in drawing units, so they are the same on every board.
"""

from xml.sax.saxutils import escape

# (light, dark). The gold, the discs and the printing on the board are the same in both. A board adds its own colours:
# "board" (the solder mask), "edge" (its rim) and "small" (the parts that the figure does not name).
PALETTE = {
    "paper": ("#ffffff", "#131416"),
    "words": ("#1b1f24", "#e3e6ea"),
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
RADIUS, RING = 12, 6  # of a disc, and of the ring around a part that is too small to point into
LETTER, WORDS, TITLE = 15, 13, 16  # type sizes
FONT = "DejaVu Sans, Verdana, Arial, sans-serif"


def colours(palette, theme):
    """{name: colour} of one theme: 0 is the light one, 1 the dark one."""
    return {name: pair[theme] for name, pair in palette.items()}


class View:
    """One side of a board on the sheet: from above, or from below turned over like a page.

    width   of the board, mm; a view from below needs it
    scale   drawing units to a millimetre
    sheet   where the top left corner of the view is on the sheet, in drawing units
    corner  the same corner of the board seen from above, in the layout's mm
    y_up    True where the layout's y grows upwards (Altium), False where it grows downwards (KiCad)
    """

    def __init__(self, width, scale, sheet, corner, side="above", y_up=False):
        if side not in ("above", "below"):
            raise ValueError(f"a view is from above or from below, not from {side!r}")
        self.width, self.scale, self.sheet, self.corner = width, scale, sheet, corner
        self.side, self.y_up = side, y_up

    def at(self, point):
        """A point of the layout on the sheet."""
        x = (point[0] - self.corner[0]) * self.scale
        y = (point[1] - self.corner[1]) * self.scale
        if self.side == "below":
            x = self.width * self.scale - x
        if self.y_up:
            y = -y
        return round(self.sheet[0] + x, 2), round(self.sheet[1] + y, 2)

    def points(self, points):
        return " ".join(f"{x:g},{y:g}" for x, y in map(self.at, points))

    def polygon(self, points, fill, more=""):
        return f'<polygon points="{self.points(points)}" fill="{fill}"{more}/>'

    def several(self, polygons, fill, more=""):
        """Polygons of one colour as one element, such as the pads of a chip."""
        path = "".join("M" + self.points(points).replace(" ", "L") + "Z" for points in polygons)
        return f'<path d="{path}" fill="{fill}"{more}/>'

    def line(self, points, stroke, width, more=""):
        """An open line through the points; `width` is in drawing units."""
        path = self.points(points)
        return f'<polyline points="{path}" fill="none" stroke="{stroke}" stroke-width="{width:g}"{more}/>'

    def box(self, centre, size, fill, radius=0.0, more=""):
        """An upright box: `size` is (width, height) in mm, the `radius` of its corners in drawing units."""
        x, y = self.at(centre)
        w, h = size[0] * self.scale, size[1] * self.scale
        return (
            f'<rect x="{x - w / 2:.5g}" y="{y - h / 2:.5g}" width="{w:.4g}" height="{h:.4g}" rx="{radius:g}" '
            f'fill="{fill}"{more}/>'
        )

    def circle(self, centre, radius, fill, more=""):
        """`radius` is in drawing units: multiply a size of the board by the view's scale."""
        x, y = self.at(centre)
        return f'<circle cx="{x:g}" cy="{y:g}" r="{radius:g}" fill="{fill}"{more}/>'

    def words(self, point, text, size, fill, **how):
        return words(*self.at(point), text, size, fill, **how)


def words(x, y, text, size, fill, anchor="middle", angle=0, bold=True):
    """Text around a point of the sheet; `angle` turns it counter-clockwise."""
    turn = f' transform="rotate({-angle:g} {x:g} {y:g})"' if angle else ""
    weight = ' font-weight="700"' if bold else ""
    return (
        f'<text x="{x:g}" y="{y:g}" dy=".36em" font-size="{size}" text-anchor="{anchor}"{weight}{turn} '
        f'fill="{fill}">{escape(text)}</text>'
    )


def middle(corners):
    return [sum(v) / len(corners) for v in zip(*corners)]


def holes(view, pads, ink, pad=1.7, hole=1.0):
    """The plated holes of a header, from its [(is it the square one, centre)]: pin 1 is the square one."""
    out = []
    for square, centre in pads:
        out.append(view.box(centre, (pad, pad), ink["gold"], 0 if square else pad / 2 * view.scale))
        out.append(view.circle(centre, hole / 2 * view.scale, ink["hole"]))
    return out


def callouts(view, ink, marks, brackets=None, ringed=()):
    """The lettered discs of a view, over everything else.

    marks     {letter: (part, where its disc is, the point its line leads to, or None for a disc without a line)}
    brackets  {letter: (first x, last x, the y of its line, 1 or -1)}: a bracket along several parts, joined to the
              disc of that letter. Its ends point up the sheet with 1 and down the sheet with -1.
    ringed    the letters whose line ends at a ring around the part
    """
    lines, rings = [], []
    edge = f' stroke="{ink["disc-ink"]}"'
    for letter, (first, last, height, way) in (brackets or {}).items():
        (x1, y), (x2, _), (x, end) = map(view.at, ((first, height), (last, height), marks[letter][1]))
        lines.append(f"M{x1:g} {y - 5 * way:g}V{y:g}H{x2:g}V{y - 5 * way:g}M{x:g} {y:g}V{end:g}")
    for letter, (_, disc, target) in marks.items():
        x, y = view.at(disc)
        if letter in ringed:
            tx, ty = view.at(target)
            away = RING / ((x - tx) ** 2 + (y - ty) ** 2) ** 0.5
            lines.append(f"M{x:g} {y:g}L{tx + (x - tx) * away:.5g} {ty + (y - ty) * away:.5g}")
            rings.append(view.circle(target, RING, "none", f' stroke="{ink["disc"]}" stroke-width="2"'))
        elif target:
            lines.append("M{:g} {:g}L{:g} {:g}".format(x, y, *view.at(target)))
            rings.append(view.circle(target, 2.6, ink["disc"], edge + ' stroke-width="1.2"'))
        rings.append(view.circle(disc, RADIUS, ink["disc"], edge + ' stroke-width="1.5"'))
        rings.append(words(x, y, letter, LETTER, ink["disc-ink"]))
    path = "".join(lines)
    # with its rim, a line shows on the paper, on the board and on the gold
    return [
        f'<path d="{path}" fill="none" stroke="{ink["line-rim"]}" stroke-width="4"/>',
        f'<path d="{path}" fill="none" stroke="{ink["line"]}" stroke-width="1.8"/>',
        *rings,
    ]


def misplaced(width, height, views):
    """What is wrong with the discs of [(view, marks)] on a sheet of that size: [] when nothing is."""
    discs = [(f"{view.side} {letter}", view.at(mark[1])) for view, marks in views for letter, mark in marks.items()]
    wrong = [
        f"{name} is over the edge of the sheet"
        for name, (x, y) in discs
        if not (RADIUS < x < width - RADIUS and RADIUS < y < height - RADIUS)
    ]
    for i, (name, (x, y)) in enumerate(discs):
        for other, (u, v) in discs[:i]:
            if (x - u) ** 2 + (y - v) ** 2 <= (2 * RADIUS + 2) ** 2:
                wrong.append(f"{other} and {name} touch")
    return wrong


def notice(source, licence):
    """The comment that names the layout a drawing is adapted from and carries its licence into every copy.

    source   {"path", "repository", "commit", "changed"}: `changed` says what was done to the layout
    licence  the text of the layout's licence, or the notice that licence asks for
    """
    text = (
        f'Adapted from {source["path"]} of {source["repository"]} at {source["commit"]}. '
        f'Changed: {source["changed"]}. The licence of that layout:\n\n{licence}'
    )
    if "--" in text or text.endswith("-"):
        raise ValueError("an XML comment cannot hold two hyphens in a row: write the notice without them")
    return f"<!-- {text}-->"


def svg(width, height, shown, ink, notices, body):
    """The whole file: a sheet of width x height drawing units, which a page shows `shown` px wide where it has room."""
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{shown}" '
        f'height="{shown * height / width:.0f}" '
        f'font-family="{FONT}">',
        *notices,
        f'<rect width="{width}" height="{height}" fill="{ink["paper"]}"/>',
        *body,
    ]
    return "\n".join(out) + "\n</svg>\n"


def files(name, draw):
    """{file name: contents} of a figure in both themes; `draw` takes the theme, 0 or 1, and returns the SVG."""
    return {f"{name}{end}.svg": draw(theme) for theme, end in enumerate(("", "-dark"))}
