# SPDX-License-Identifier: Apache-2.0
"""Take what the figures of the Tiny Tapeout demo boards need out of the boards' KiCad layouts.

    uv run --no-project docs/boards/tt-asic/overview/board-figure/extract_geometry.py FOLDER

writes one geometry file for each board of BOARDS, beside this script. FOLDER holds the layouts, each under the name
its board has here: demo-board-v3.2.kicad_pcb is the "path" of its "repository" at its "commit".

The site's build never runs this: make_figures.py reads the geometry files. Each is in its own layout's millimetres.
"""

import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "tools"))
import kicad_layout as kicad  # noqa: E402

DEMO = "https://github.com/TinyTapeout/tt-demo-pcb"
BREAKOUT = "https://github.com/TinyTapeout/breakout-pcb"
CHANGED = "12 December 2026: only the outline, some parts and some of the printing are taken from it, redrawn in flat colours"
ALSO = "this file also keeps the nets of some parts, for the tests"

SMALL = re.compile(r"(C|D|F|FB|L|R|U|Y)\d+")  # not a via, a fiducial, a solder bridge or a logo

# source    the layout and its licence
# display   the part with the seven segments
# named     the parts the figure names or draws with their pads; every other fitted part is drawn as its extent
# bodies    (x1, y1, x2, y2) in the part's own frame, where the layout's drawing of the part holds more than its body:
#           the levers of the DIP switches, the pin 1 mark of the display, the pins of a PMOD socket, two sockets in one
#           footprint. The numbers are from that same drawing (the layer F.Fab of the footprint).
# nets      the parts whose nets are kept, so that a test can tell one socket or switch from another
# circuit   the parts that a test follows to their signals: the DIP switches, the buttons and the LEDs
# words     the printing that the figure shows
BOARDS = {
    "demo-board-v1.2.1": {
        "source": {
            "repository": DEMO,
            "path": "tinytapeout-demo.kicad_pcb",
            "commit": "8aad3f8bb6765c99c4cf347453e7250df3942ced",
            "sha256": "1f0280291cfb1c56936780e859494e26e61870a930f0387baf1f94139c9ee413",
            "copyright": "(C) 2023, 2024 Pat Deegan, Copyright (C) 2024 Tiny Tapeout",
        },
        "nets": "J3 J5 J6 SW4",
        "circuit": "SW1 SW2 SW3 SW4 D1 D2 D3 D4",
        "display": "U1",
        "named": "J15 U1 U4 U5 U6 U7 SW1 SW2 SW3 SW4 J3 J5 J6 J1 J2 J8 J17 J9 J10 J12 J13 J14 J16 J18 J4 "
        "MT1 MT2 MT3 MT4 D1 D2 D3 D4 Y1",
        "bodies": {
            "J15": (-4.47, -4.4, 4.47, 2.1),
            "U1": (-6, -4, 6, 4),
            "J3": (-12.57, -1.27, -4.06, 13.97),
            "J5": (-12.57, -1.27, -4.06, 13.97),
            "J6": (-12.57, -1.27, -4.06, 13.97),
            "J16": (-2.54, -25.4, 2.54, 25.4),  # two rows of 20 pins, 2.54 mm apart: the layout draws only their pads
            "J18": (-2.54, -25.4, 2.54, 25.4),
        },
        "words": "TinyTapeout 4+|v1.2.1|INPUT|Input |CLOCK|RESET|BOOT|BIDIR|OUTPUT|SPI BI/UART|SPI PER|SPI CTRL|"
        "OFF|ON|1V8|3V3|5V|POWER GOOD|0|1|2|3|4|5|6|7",
    },
    "demo-board-v2.1.0": {
        "source": {
            "repository": DEMO,
            "path": "tinytapeout-demo.kicad_pcb",
            "commit": "a799acb3886b682b0f86c2f4d6155c08b5c505de",
            "sha256": "59edfa33efa08d156b114d842a46d1f1941aadc5d1bbe121e6800c1f8f007fea",
            "copyright": "(C) 2024 Pat Deegan, Copyright (C) 2024 Tiny Tapeout",
        },
        "nets": "J3 J5 J6 SW4",
        "circuit": "SW1 SW2 SW3 SW4 D1 D2 D3",
        "display": "U1",
        "named": "J20 U1 U5 U6 SW1 SW2 SW3 SW4 J3 J5 J6 J1 J2 J8 J17 J9 J10 J12 J13 J14 J16 J18 J4 "
        "MT1 MT2 MT3 MT4 D1 D2 D3 Y1",
        "bodies": {
            "SW4": (-4.8, -11.6, 4.6, 11.6),  # the same part as SW1 of demo board v3.2, whose layout draws its body
            "U1": (-6, -4, 6, 4),
            "J3": (-12.57, -1.27, -4.06, 13.97),
            "J5": (-12.57, -1.27, -4.06, 13.97),
            "J6": (-12.57, -1.27, -4.06, 13.97),
            "J16": (-2.54, -25.4, 2.54, 25.4),  # two rows of 20 pins, 2.54 mm apart: the layout draws only their pads
            "J18": (-2.54, -25.4, 2.54, 25.4),
        },
        "words": "TinyTapeout 06+|v2.1.0|INPUT|CLOCK|RESET|BOOT|BIDIR|OUTPUT|ui_in|uio|uo_out|CARRIER BOARD|"
        "SPI BI/UART|SPI PER|SPI CTRL|1V8|3V3|5V|POWER GOOD|0|1|2|3|4|5|6|7",
    },
    "demo-board-v3.2": {
        "source": {
            "repository": DEMO,
            "path": "tinytapeout-demo.kicad_pcb",
            "commit": "d830790ca1dc9b7cfdb0bc341b329b2fcda0a943",
            "sha256": "9374f5001465dd7ef4009351f0c3963d2cb3321e313f4bb7033535036c93753f",
            "copyright": "(C) 2025 Pat Deegan, (C) 2025 TinyTapeout",
        },
        "nets": "J11 J12 J13 SW1",
        "circuit": "SW1 SW2 SW3 SW4 D3 D4 D5",
        "display": "U2",
        "named": "J1 U2 U3 U4 SW1 SW2 SW3 SW4 J5 J11 J12 J13 J14 J16 J7 J8 J10 J9 J6 J4 MT1 MT2 D3 D4 D5 Y1 U1",
        "bodies": {
            "SW1": (-4.8, -11.6, 4.6, 11.6),
            "U2": (-6, -4, 6, 4),
            "J11": (-12.57, -13.97, -4.06, 1.27),
            "J12": (-12.57, -13.97, -4.06, 1.27),
            "J13": (-12.57, -13.97, -4.06, 1.27),
            "J5": (-1.9, -8.65, 1.9, 8.55),
            "J5 right": (36.1, 7.6, 39.9, 22.3),
        },
        "words": "Tiny Tapeout|v3.2|INPUT|CLOCK|RESET|BOOT|BIDIR|OUTPUT|ui_in|uio|uo_out|RP2350B|ANALOG|ADC|"
        "RUN|BREAKOUT|USB|3v3|RP2|0|1|2|3|4|5|6|7",
    },
    "fpga-breakout-v2.0": {
        "source": {
            "repository": BREAKOUT,
            "path": "ASIC-simulator/ttdbv3-fpga-ICE40UP5k/ttdbv3-fpga-ICE40UP5k.kicad_pcb",
            "commit": "6e564bd96f34484271e52cbf11c8657a527b4db9",
            "sha256": "8c83e4384137ed3aabdeda593b81c3b09d0b2a2ea77872eb6328e6221df82992",
            "copyright": "(C) 2025 Pat Deegan",
        },
        "circuit": "D1 D3",
        "named": "U1 U2 D1 D3 J3 X1 TP5 TP6",
        "bodies": {},
        "words": "FabricFox FPGASIC|v2.0|iCE40UP5K|FPGA ASIC simulator|tinytapeout.com",
    },
    "sky130-breakout-v3.2": {
        "source": {
            "repository": BREAKOUT,
            "path": "breakout-sky-qfn/breakout-sky-qfn.kicad_pcb",
            "commit": "6e3725f7fc5707d0cbe7632c39b867da740d10d7",
            "sha256": "b09c6a8afe251970f1b41ca8de2dcba66f3878dbfdb068be966390588a30a32c",
            "copyright": "(C) 2025 Pat Deegan, Copyright (C) 2025 Tiny Tapeout",
        },
        "named": "U4 U1 J2 TP1 TP2",
        "bodies": {},
        "words": "ASIC|QFN breakout|for Sky130|v3.2|tinytapeout.com|GND|VCCD|VDDIO|VDDA",
    },
    "tt04-breakout-v3.3": {
        "source": {
            "repository": BREAKOUT,
            "path": "breakout-tt04-qfn/breakout-tt04-qfn.kicad_pcb",
            "commit": "2034d73da277f79a68a5e45b69daf372aac5cb3b",
            "sha256": "16610328cfc66d25240b63107aa98fa8f3cab360ca7907353623ef7cc1f32fbf",
            "copyright": "(C) 2023, 2024 Pat Deegan, Copyright (C) 2024 Tiny Tapeout",
        },
        "named": "U1",
        "bodies": {},
        "words": "TT RUN 04|QFN breakout|for TT04+|v3.3|tinytapeout.com",
    },
    "tt07-breakout-v1.1": {
        "source": {
            "repository": BREAKOUT,
            "path": "breakout-tt07-qfn/breakout-tt07-qfn.kicad_pcb",
            "commit": "01742d023b850aa0f886a89bf1da5e0c47255bb0",
            "sha256": "eb9a49a98c68352b3d7a5da0e4dca83bbb4aeb04d123dc573a3912e8e70b6850",
            "copyright": "(C) 2024 Pat Deegan, Copyright (C) 2024 Tiny Tapeout",
        },
        "nets": "J2 J3 J4 J5 J6 J7 J8 J9 J10 J11 J12 J13",
        "named": "U1 J1 J2 J3 J4 J5 J6 J7 J8 J9 J10 J11 J12 J13",
        "bodies": {},
        "words": "TT RUN 07|QFN and analog breakout|for TT06+|v1.1|tinytapeout.com|CTRL|"
        "A0|A1|A2|A3|A4|A5|B0|B1|B2|B3|B4|B5",
    },
}


def printing(board, wanted):
    """The wanted words on the upper side, with the revision that the layout prints filled in."""
    revision = kicad.every(kicad.every(board, "title_block")[0], "rev")[0][1]
    out = [[row[0].replace("${REVISION}", revision), *row[1:]] for row in kicad.printed(board)]
    missing = set(wanted) - {row[0] for row in out}
    if missing:
        raise SystemExit(f"the layout does not print {sorted(missing)}")
    return sorted(row for row in out if row[0] in wanted)


def geometry(board, spec):
    named, bodies, parts, others = spec["named"].split(), dict(spec["bodies"]), {}, []
    for footprint in kicad.every(board, "footprint"):
        name = kicad.name(footprint)
        if name in named:
            parts[name] = part = {"body": kicad.body(footprint, bodies.get(name)), "pads": kicad.pads(footprint)}
            if name in spec.get("nets", "").split():
                part["nets"] = kicad.nets(footprint)
            if not kicad.fitted(footprint):
                part["not fitted"] = True
            if name == spec.get("display"):  # its seven segments
                part["segments"] = kicad.shapes(footprint)
            if f"{name} right" in bodies:
                part["second body"] = kicad.body(footprint, bodies[f"{name} right"])
        elif SMALL.fullmatch(name) and kicad.fitted(footprint) and kicad.on(footprint, "F.Cu"):
            others.append(kicad.body(footprint))
    missing = set(named) - set(parts)
    if missing:
        raise SystemExit(f"the layout has no {sorted(missing)}")
    edge = kicad.outline(board)
    (left, top), _, (right, bottom), _ = kicad.extent(edge)
    lines = kicad.drawn(board, "F.SilkS", 0.15, 3)  # a layout can have some beside the board: they are left out
    lines = [line for line in lines if any(left < x < right and top < y < bottom for x, y in line)]
    out = {
        "source": spec["source"] | {"licence": "Apache License 2.0", "changed": CHANGED},
        "outline": edge,
        "parts": parts,
        "others": sorted(others),
        "printed lines": [kicad.rounded(p) for p in lines],
        "printed shapes": kicad.filled(board, "F.SilkS"),
        "printed words": printing(board, spec["words"].split("|")),
    }
    if "circuit" in spec:
        out["source"]["also"] = ALSO
        out["circuit"] = kicad.circuit(board, spec["circuit"].split())
    return out


if __name__ == "__main__":
    for name, spec in BOARDS.items():
        layout = kicad.read(pathlib.Path(sys.argv[1]) / f"{name}.kicad_pcb", spec["source"]["sha256"])
        (HERE / f"{name}.json").write_text(kicad.written(geometry(layout, spec)))
        print(f"wrote {name}.json")
