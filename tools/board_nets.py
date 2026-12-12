# SPDX-License-Identifier: Apache-2.0
"""Follow a part of a board to its signals, for the tests that hold a figure's key to the board's layout.

A circuit is the {part: {pad: net}} that an extract_geometry.py keeps in its geometry file: the parts of the key, and
the resistors and transistors between them and their signals. Both KiCad and Altium name a net that has no name of its
own after a pad on it, with "Net" in front.
"""

import math
import re


def through(circuit, part, pad):
    """The nets that a pad is on: its own, and those behind a resistor or a transistor on a net without a name."""
    found, todo = set(), [circuit[part][pad]]
    while todo:
        net = todo.pop()
        if net in found:
            continue
        found.add(net)
        if net.startswith("Net"):
            for name, pads in circuit.items():
                if re.match(r"[QR]\d", name) and net in pads.values():
                    todo += pads.values()
    return found


def signals(circuit, part):
    """Those of all pads of a part."""
    return set().union(*(through(circuit, part, pad) for pad, net in circuit[part].items() if net))


def nearest(point, places):
    """The name in {name: (x, y)} whose place is nearest to the point."""
    return min(places, key=lambda name: math.dist(point, places[name]))


def rows(page):
    """{letter: the rest of its row} of the key in a page's text."""
    found = re.findall(r"^\| ([A-Z]) +\| (.*?) *\|$", page, re.M)
    if len(found) != len(dict(found)):
        raise ValueError("a letter has two rows: the text has more than one key")
    return dict(found)
