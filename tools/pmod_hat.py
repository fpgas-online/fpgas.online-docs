# SPDX-License-Identifier: Apache-2.0
"""Draw the PMOD HAT on a Raspberry Pi, from above, and the ribbons that go to its three ports.

A figure draws the HAT in a View whose origin is the HAT's lower left corner, with y upwards:

    hat = board_figure.View(65, 4, (136, 318), (0, 56.5), y_up=True)
    body = [*raspberry_pi(hat, ink), *hat_board(hat, ink), *band(turning(points, 0.5, 0.7), front, back, ink)]

A palette needs PALETTE from here beside the one of board_figure. Where the numbers are from:
  The HAT: accessories/parts.py of fpgas-online/fpgas.online-mechanical at 2273d7d. Digilent publishes no drawing of
  the board. The outline and the holes are those of the Raspberry Pi HAT specification, the ports are measured in
  Digilent's photograph from above (0.75 mm), the jack also (1.5 mm). Pin 1 is the pad beside the printed 1.
  The slots and the jumpers: measured in the photograph of Digilent's Pmod HAT Adapter Reference Manual, Rev. B,
  straightened with the four mounting holes. In that photograph the ports are within 1.5 mm of the figures above.
  The Raspberry Pi: raspberry_pi/boards.py of fpgas.online-mechanical, the Raspberry Pi 5.
"""

import math

import board_figure as bf

PALETTE = {
    "HAT": ("#17406f", "#153b66"),  # blue in the photograph
    "HAT edge": ("#0c2542", "#5f86b3"),
    "Pi": ("#2f6b45", "#2b6340"),
    "Pi edge": ("#173a25", "#6fa585"),
    "note": ("#4d545d", "#a9b0b9"),
}
PITCH = 2.54

# port: (which way its socket faces, the middle of its pins along that edge); the rows are 8.13 and 10.67 mm inside
PORTS = {"JA": ("left", 39.29), "JB": ("left", 16.43), "JC": ("bottom", 27.6)}
INNER, OUTER = 9.4 + PITCH / 2, 9.4 - PITCH / 2
OVERHANG = 3  # of a socket over the edge of the HAT (parts.py: roughly)
SOCKET = 8.5  # the depth of a socket, from the opening to its back, as on the demo board
PLUG = 8  # mm of a plug outside its socket: a sign, with room for its name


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


def turning(points, first, last):
    """[(x, y, the way to its pin 1 edge, as a vector on the sheet)] along the middle of a ribbon through the points.

    Pin 1 is on the left hand at the start and on the right hand at the end: the ribbon turns over from `first` to
    `last`, as parts of its length.
    """
    line, out = along(points), []
    for i, (x, y) in enumerate(line):
        (x1, y1), (x2, y2) = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        size = math.hypot(x2 - x1, y2 - y1)
        turn = math.cos(math.pi * min(max((i / (len(line) - 1) - first) / (last - first), 0), 1))
        out.append((x, y, (turn * (y2 - y1) / size, -turn * (x2 - x1) / size)))  # the left hand, then the right
    return out


def band(line, front, back, ink, half=12):
    """A ribbon along the line of turning(), with the colour `back` where its other side is up, and the gold edge that pin 1 is on."""
    out = []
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
        strip(out[:turned], front),
        strip(out[turned:], back),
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


def plug(view, pins, way, depth, colour, port_name, ink):
    """A socket and the plug in it: five holes long, so that the holes of pins 6 and 12 stay free.

    `depth` is from the outer row of pins to the opening of the socket, in mm."""
    (x1, y1), (x5, y5), (x6, y6) = pins[1], pins[5], pins[6]
    dx, dy = way  # out of the socket, in the view's mm
    ax, ay = abs(dy), abs(dx)  # along the socket
    ox, oy = pins[7][0] + dx * depth, pins[7][1] + dy * depth
    face = (mid(x1, x6) if ax else ox, mid(y1, y6) if ay else oy)
    body = (face[0] - dx * SOCKET / 2, face[1] - dy * SOCKET / 2)
    size = (15.24 if ax else SOCKET, 15.24 if ay else SOCKET)
    centre = (mid(x1, x5) if ax else ox + dx * PLUG / 2, mid(y1, y5) if ay else oy + dy * PLUG / 2)
    housing = (12.7 if ax else PLUG, 12.7 if ay else PLUG)
    rim = f' stroke="{ink["metal"]}" stroke-width="1"'
    x, y = view.at((mid(x5, x6) if ax else centre[0], y6 if ay else centre[1]))
    aside = 17 if view.at(pins[6]) > view.at(pins[1]) else -17  # beyond the end of the plug
    free = [(x + aside, y - 6, "3V3"), (x + aside, y + 7, "free")] if ax else [(x, y - 14, "3V3"), (x, y - 1, "free")]
    return [
        view.box(body, size, ink["body"], 1, rim),
        view.box(centre, housing, colour, 3, rim),
        bf.words(*view.at(body), port_name, 17, ink["printing"]) if port_name else "",
        *(bf.words(*at, 12, ink["note"]) for at in free),
    ]


def raspberry_pi(hat, ink):
    """The Raspberry Pi 5 under the HAT: its board, and the connectors at its USB end."""
    out = [hat.box((42.5, 28), (85, 56), ink["Pi"], 12, f' stroke="{ink["Pi edge"]}" stroke-width="1.4"')]
    for y, high in ((10.2, 16), (29.1, 13.5), (47, 13.5)):
        out.append(hat.box((78.5, y), (19, high), ink["metal"], 2, f' stroke="{ink["body"]}" stroke-width="1.2"'))
    return out


def hat_board(hat, ink):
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
