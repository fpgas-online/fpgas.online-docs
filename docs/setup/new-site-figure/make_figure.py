#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Draw the machines and the cables of the smallest site, light and dark.

Run: uv run --no-project docs/setup/new-site-figure/make_figure.py

It is a diagram, not to scale. What it shows is from fpgas.online-infra: the gateway's two network ports (the netif
role), one VLAN for each Pi and all of them on the gateway's cable (ansible/filter_plugins/port_vlans.py), and the
switch managed over the network around the site, in another VLAN than VLAN 1 (docs/network/switches.md).
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))

import board_figure as bf  # noqa: E402

NAME = "smallest-site"
PALETTE = bf.PALETTE | {
    "yours": ("#eef1f4", "#24282e"),
    "machine": ("#dde9f7", "#1d3048"),
    "board": ("#dff1e3", "#17351f"),
    "edge": ("#5d646e", "#9aa1aa"),
    "cable": ("#1f5fa8", "#79b0ee"),
    "manage": ("#8a5a00", "#e6b450"),
    "wire": ("#1e7a38", "#6fce87"),
}
WIDTH, HEIGHT = 540, 640
LEFT, RIGHT = 12, 528
HOSTS = (97, 270, 443)  # the middle of each Raspberry Pi and its board


def box(ink, fill, left, top, right, bottom):
    return (
        f'<rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" rx="8" fill="{ink[fill]}" '
        f'stroke="{ink["edge"]}" stroke-width="1.6"/>'
    )


def cable(ink, colour, x, top, bottom, dashed=False):
    dash = ' stroke-dasharray="9 6"' if dashed else ""
    return f'<path d="M{x} {top}V{bottom}" fill="none" stroke="{ink[colour]}" stroke-width="5"{dash}/>'


def draw(theme):
    ink = bf.colours(PALETTE, theme)

    def title(x, y, text):
        return bf.words(x, y, text, 17, ink["words"])

    def note(x, y, text, anchor="middle", colour="words"):
        return bf.words(x, y, text, 14, ink[colour], anchor, bold=False)

    body = [
        cable(ink, "cable", 130, 80, 150),
        cable(ink, "cable", 130, 232, 300),
        cable(ink, "manage", 400, 80, 300, dashed=True),
        note(144, 106, "uplink:", "start"),
        note(144, 126, "web pages, ssh, downloads", "start"),
        note(144, 258, "one VLAN for each Pi,", "start"),
        note(144, 278, "all on this cable", "start"),
        note(414, 180, "management", "start"),
        note(414, 200, "of the switch,", "start"),
        note(414, 220, "not in VLAN 1", "start"),
        box(ink, "yours", LEFT, 16, RIGHT, 80),
        title(270, 40, "A separate network for the gateway"),
        note(270, 62, "part of yours: router, DNS name, way out to the internet"),
        box(ink, "machine", LEFT, 150, 330, 232),
        title(171, 176, "Gateway"),
        note(171, 198, "a PC with two network ports"),
        note(171, 218, "boot files, web site, firewall"),
        box(ink, "machine", LEFT, 300, RIGHT, 358),
        title(270, 322, "PoE switch"),
        note(270, 343, "managed over SNMP"),
    ]
    for x in HOSTS:
        body += [
            cable(ink, "cable", x, 358, 440),
            cable(ink, "wire", x, 522, 572),
            box(ink, "machine", x - 78, 440, x + 78, 522),
            title(x, 464, "Raspberry Pi"),
            note(x, 486, "PoE HAT, camera"),
            note(x, 506, "no SD card"),
            box(ink, "board", x - 78, 572, x + 78, 620),
            title(x, 597, "FPGA board"),
        ]
    body += [
        note(HOSTS[0] + 14, 390, "one cable each:", "start"),
        note(HOSTS[0] + 14, 410, "network and power", "start"),
        note(HOSTS[0] + 14, 548, "USB, header or M.2", "start"),
    ]
    return bf.svg(WIDTH, HEIGHT, WIDTH, ink, [], body)


def files():
    return bf.files(NAME, draw)


if __name__ == "__main__":
    for path, contents in files().items():
        (HERE / path).write_text(contents)
        print(f"wrote {path}")
