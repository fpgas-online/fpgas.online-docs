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

SMALL = re.compile(r"(C|D|F|FB|L|R|U|Y)\d+")  # not a via, a fiducial, a solder bridge or a logo

# source    the layout and its licence
# named     the parts the figure names or draws with their pads; every other fitted part is drawn as its extent
# bodies    (x1, y1, x2, y2) in the part's own frame, where the layout's drawing of the part holds more than its body:
#           the levers of the DIP switches, the pin 1 mark of the display, the pins of a PMOD socket, two sockets in one
#           footprint. The numbers are from that same drawing (the layer F.Fab of the footprint).
# nets      the parts whose nets are kept, so that a test can tell one socket or switch from another
# words     the printing that the figure shows
BOARDS = {
    "demo-board-v3.2": {
        "source": {
            "repository": DEMO,
            "path": "tinytapeout-demo.kicad_pcb",
            "commit": "d830790ca1dc9b7cfdb0bc341b329b2fcda0a943",
            "sha256": "9374f5001465dd7ef4009351f0c3963d2cb3321e313f4bb7033535036c93753f",
            "copyright": "(C) 2025 Pat Deegan, (C) 2025 TinyTapeout",
        },
        "nets": "J11 J12 J13 SW1",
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
            if name == "U2" and "SW1" in named:  # the display: its seven segments
                part["segments"] = kicad.shapes(footprint)
            if f"{name} right" in bodies:
                part["second body"] = kicad.body(footprint, bodies[f"{name} right"])
        elif SMALL.fullmatch(name) and kicad.fitted(footprint) and kicad.on(footprint, "F.Cu"):
            others.append(kicad.body(footprint))
    missing = set(named) - set(parts)
    if missing:
        raise SystemExit(f"the layout has no {sorted(missing)}")
    return {
        "source": spec["source"] | {"licence": "Apache License 2.0", "changed": CHANGED},
        "outline": kicad.outline(board),
        "parts": parts,
        "others": sorted(others),
        "printed lines": [kicad.rounded(p) for p in kicad.drawn(board, "F.SilkS", 0.15, 3)],
        "printed shapes": kicad.filled(board, "F.SilkS"),
        "printed words": printing(board, spec["words"].split("|")),
    }


if __name__ == "__main__":
    for name, spec in BOARDS.items():
        layout = kicad.read(pathlib.Path(sys.argv[1]) / f"{name}.kicad_pcb", spec["source"]["sha256"])
        (HERE / f"{name}.json").write_text(kicad.written(geometry(layout, spec)))
        print(f"wrote {name}.json")
