# SPDX-License-Identifier: Apache-2.0
"""Draw the "how a design reaches this board" figure of each board's programming page.

    uv run --no-project docs/boards/programming-figures/make_figures.py

The figure is read from the top: the tool on the Raspberry Pi, the connection it goes over, the protocol spoken
there, and where the design lands. Each is one row, so the same thing is at the same height for every board. Every
figure is written twice, <board>.svg for the light theme and <board>-dark.svg for the dark one.
tools/test_programming_figures.py checks that the files are what this writes and that no text leaves its box.

The words come from each board's docs/boards/<board>/overview/programming.md: change both together.
"""
import pathlib
from xml.sax.saxutils import escape

HERE = pathlib.Path(__file__).parent
ROWS = ("TOOL", "CONNECTION", "PROTOCOL", "LANDS IN")
KEPT, LOST = "kept without power", "lost without power"

# board: (the headings of its two columns, or None; the four rows). A row is one box over the whole width, or one
# box for each column. A box is its lines, the first in bold.
BOARDS = {
    "acorn": (
        ("On any card", "With our design running"),
        (
            (("openFPGALoader", "or OpenOCD"), ("spi_flash.py",)),
            (("GPIO pins to P1", "a cable from the Pi"), ("M.2 slot", "of the Raspberry Pi")),
            (("JTAG", "PCIe endpoint", "detached first"), ("PCIe", "reads and writes", "of BAR0")),
            (("FPGA SRAM", LOST), ("SPI flash", KEPT)),
        ),
    ),
    "arty-a7": (
        None,
        (
            (("openFPGALoader -b arty",),),
            (("One USB cable", "to channel A of the FTDI chip on the board"),),
            (("JTAG",),),
            (("FPGA SRAM", "a plain load", LOST), ("SPI flash", "with --write-flash", KEPT)),
        ),
    ),
    "fomu-evt": (
        ("Load a design", "Then talk to it"),
        (
            (("openFPGALoader", "-b fomu"), ("A serial program", "on /dev/serial0")),
            (("The USB plug", "in a USB port of the Pi"), ("Two GPIO pins", "on the Pi's header")),
            (("USB DFU", "to the bootloader"), ("UART", "to the loaded design")),
            (("SPI flash", "the user image", KEPT), ("Nothing is loaded", "USB is gone by now")),
        ),
    ),
    "netv2": (
        None,
        (
            (("openFPGALoader", "on any Raspberry Pi"), ("OpenOCD", "the boot check", "on a Pi 3 or 4")),
            (("GPIO pins", "on the Pi's 40-pin header"),),
            (("JTAG", "on a Pi 5 the PCIe endpoint is detached first"),),
            (("FPGA SRAM", "a plain load", LOST), ("SPI flash", "with --write-flash", KEPT)),
        ),
    ),
    "tt-fpga": (
        None,
        (
            (("openFPGALoader -b tt_fpga", "or the fpgas-tt daemon, for the public site"),),
            (("USB-C to the RP2350", "then four of the RP2350's GPIO pins to the FPGA"),),
            (("iCE40 SPI configuration", "sent by the RP2350"),),
            (("FPGA SRAM", LOST),),
        ),
    ),
}

# (light, dark)
PALETTE = {
    "paper": ("#ffffff", "#131416"),
    "words": ("#1b1f24", "#e3e6ea"),
    "quiet": ("#57606a", "#a5adb8"),
    "line": ("#57606a", "#a5adb8"),
    "TOOL": ("#dbeafe", "#1e3a5f"),
    "CONNECTION": ("#fde8d4", "#573418"),
    "PROTOCOL": ("#e6dff7", "#3d3163"),
    "LANDS IN": ("#d8f0de", "#1d4a2c"),
}
WIDTH, MARGIN, GAP = 480, 14, 16
BIG, SMALL, LABEL, STEP = 19, 16, 13, 22
PAD = 13
# The widest character of the fonts below is under this share of the size, for the mixed text used here.
BOLD_SHARE, PLAIN_SHARE = 0.62, 0.56


def box_height(row):
    return 2 * PAD + STEP * max(len(box) for box in row)


def columns(row):
    """(x, width) of each box of a row."""
    width = (WIDTH - 2 * MARGIN - GAP * (len(row) - 1)) / len(row)
    return [(MARGIN + i * (width + GAP), width) for i in range(len(row))]


def text(x, y, words, size, colour, bold=False):
    weight = ' font-weight="700"' if bold else ""
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" text-anchor="middle"{weight} fill="{colour}">{escape(words)}</text>'


def svg(board, theme):
    colour = {name: pair[theme] for name, pair in PALETTE.items()}
    headings, rows = BOARDS[board]
    out, y = [], MARGIN
    if headings:
        for (x, w), words in zip(columns(headings), headings):
            out.append(text(x + w / 2, y + 15, words, SMALL - 1, colour["words"], bold=True))
        y += 30
    previous = None
    for name, row in zip(ROWS, rows):
        places, height = columns(row), box_height(row)
        top = y + LABEL + 9
        if previous:
            # One line from each box above to each box below; a box over the whole width feeds both.
            (above, bottom) = previous
            centres = [x + w / 2 for x, w in (places if len(places) >= len(above) else above)]
            for centre in centres:
                out.append(f'<path d="M{centre:g} {bottom:g}V{top - 7:g}" stroke="{colour["line"]}" stroke-width="2.5"/>')
                out.append(f'<path d="M{centre - 6:g} {top - 9:g}h12l-6 9z" fill="{colour["line"]}"/>')
        out.append(
            f'<text x="{MARGIN}" y="{y + LABEL:g}" font-size="{LABEL}" letter-spacing="1" fill="{colour["quiet"]}">{name}</text>'
        )
        for (x, w), box in zip(places, row):
            out.append(f'<rect x="{x:g}" y="{top:g}" width="{w:g}" height="{height}" rx="8" fill="{colour[name]}"/>')
            first = top + (height - STEP * len(box)) / 2 + 16
            for i, words in enumerate(box):
                size = BIG if i == 0 else SMALL
                out.append(text(x + w / 2, first + i * STEP, words, size, colour["words"], bold=i == 0))
        previous = (places, top + height)
        y = top + height + 12
    height = y - 12 + MARGIN
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height:g}" width="{WIDTH}" height="{height:g}" '
        f'font-family="DejaVu Sans, Verdana, Arial, sans-serif">\n'
        f'<rect width="{WIDTH}" height="{height:g}" fill="{colour["paper"]}"/>\n' + "\n".join(out) + "\n</svg>\n"
    )


def files():
    """{file name: contents} of every figure."""
    return {f"{board}{end}.svg": svg(board, theme) for board in BOARDS for theme, end in enumerate(("", "-dark"))}


if __name__ == "__main__":
    for name, contents in files().items():
        (HERE / name).write_text(contents)
        print(f"wrote {name}")
