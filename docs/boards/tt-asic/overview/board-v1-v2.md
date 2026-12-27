---
type: reference
owner: documentation maintainers
reader: someone with a Tiny Tapeout demo board of shuttle TT03p5 to TT08
review: 2026-11-10
---

# Tiny Tapeout demo boards v1 and v2

You have a Tiny Tapeout demo board of shuttle TT03p5 to TT08 in your hand and want to know its parts.
The table that tells the generations apart is on [The Tiny Tapeout chip demo boards](board.md#which-demo-board-you-have), with the drawing of demo board v3.
A letter marks the same part in all these drawings, except for M, which each board uses for a part of its own.

## Demo board v2

```{image} board-figure/tt-asic-board-v2.1.0.svg
:alt: Demo board v2.1.0 from above, with the TT07 chip and without it, to scale. The table below names each part that has a letter
:class: only-light
```

```{image} board-figure/tt-asic-board-v2.1.0-dark.svg
:alt: Demo board v2.1.0 from above, with the TT07 chip and without it, to scale. The table below names each part that has a letter
:class: only-dark
```

The drawing is demo board revision **v2.1.0**, seen from above, with revision **v1.1** of the breakout that carries the TT07 chip.
To match the drawing, turn the board until the USB-C connector is at the top edge and the PMOD sockets are at the bottom edge.
The upper view is the board as it is used.
The lower view is the same demo board without the breakout, which covers the microcontroller.

In the drawing, pin 1 of each PMOD socket is ringed: the right end of the upper row.
The ring is on pad 1 of Tiny Tapeout's layout; the board itself prints no 1 there.

Each row gives a letter of the drawing, the part it marks and what the part is for. The words in bold are printed on the board.

| Letter | Part | What it is for |
| ------ | ---- | -------------- |
| A      | USB-C connector | Powers the board and connects the controller to the Pi. |
| B      | 7-segment display | Shows `uo_out`: one output for each segment and one for the point. |
| C      | DIP switches **INPUT**, **0** to **7** | Each one drives the input of its number, `ui_in[0]` to `ui_in[7]`, high while it is on. On is the lever pushed down, towards the board, by the maker's drawing of the switch. The board prints no ON, and we have not checked it on a board. |
| D      | Button **CLOCK** | Gives the design a clock edge by hand, when the controller is not driving the clock. |
| E      | Button **RESET** | Pulls the reset of the design low while it is pressed. |
| F      | Button **BOOT** | Held while the board gets power, it starts the controller in its USB boot loader. |
| G      | PMOD socket **INPUT** | Carries `ui_in`. |
| H      | PMOD socket **BIDIR** | Carries `uio`. |
| J      | PMOD socket **OUTPUT** | Carries `uo_out`. |
| K      | Chip breakout **TT RUN 07** | The board with the chip, plugged into the demo PCB. The number is that of the shuttle. |
| L      | Chip | The Tiny Tapeout chip with all the designs of its shuttle. |
| M      | Sockets **A0** to **A5** and **B0** to **B5** | Small coaxial sockets for the analog pins of the chip. |
| N      | Microcontroller RP2040 | Selects the design in the chip, drives its clock and reset and connects the board to USB. |
| P      | SPI flash | Stores the firmware and the files of the controller, and keeps them without power. |
| Q      | Breakout connectors | The two pin headers that the breakout plugs onto. |

The three yellow LEDs at **POWER GOOD** are each lit while the supply printed below them is on: **1V8**, **3V3** and **5V**.

Revisions v2.0.1 (TT06) and v2.1.2 (TT08) have the same parts in the same places, to about 1 mm.
v2.0.1 has no **ui_in**, **uio** and **uo_out** printed at the PMOD sockets.
The TT08 breakout has rows of holes for the analog pins in place of the sockets M.
Boards of this generation are dark green or purple.

The drawing is adapted from two board layouts of Tiny Tapeout: the [demo board v2.1.0](https://github.com/TinyTapeout/tt-demo-pcb/blob/a799acb3886b682b0f86c2f4d6155c08b5c505de/tinytapeout-demo.kicad_pcb), © 2024 Pat Deegan and © 2024 Tiny Tapeout, and the [TT07 breakout v1.1](https://github.com/TinyTapeout/breakout-pcb/blob/01742d023b850aa0f886a89bf1da5e0c47255bb0/breakout-tt07-qfn/breakout-tt07-qfn.kicad_pcb), © 2024 Pat Deegan and © 2024 Tiny Tapeout.
Both are under the Apache License 2.0: [licence of the demo board v2.1.0](https://github.com/TinyTapeout/tt-demo-pcb/blob/a799acb3886b682b0f86c2f4d6155c08b5c505de/LICENSE), [licence of the TT07 breakout v1.1](https://github.com/TinyTapeout/breakout-pcb/blob/01742d023b850aa0f886a89bf1da5e0c47255bb0/LICENSE).
They were changed on 12 December 2026: redrawn in flat colours with the tracks left out, some printing left out and some enlarged.

## Demo board v1

```{image} board-figure/tt-asic-board-v1.2.1.svg
:alt: Demo board v1.2.1 from above, with the TT04 chip, to scale. The table below names each part that has a letter
:class: only-light
```

```{image} board-figure/tt-asic-board-v1.2.1-dark.svg
:alt: Demo board v1.2.1 from above, with the TT04 chip, to scale. The table below names each part that has a letter
:class: only-dark
```

The drawing is demo board revision **v1.2.1**, seen from above, with revision **v3.3** of the breakout that carries the TT04 chip.
To match the drawing, turn the board until the USB-C connector is at the upper left and the PMOD sockets are at the bottom edge.
The breakout covers no part that you need to find, so there is one view.

In the drawing, pin 1 of each PMOD socket is ringed: the right end of the upper row.
The ring is on pad 1 of Tiny Tapeout's layout; the board itself prints no 1 there.

Each row gives a letter of the drawing, the part it marks and what the part is for. The words in bold are printed on the board.

| Letter | Part | What it is for |
| ------ | ---- | -------------- |
| A      | USB-C connector | Powers the board and connects the controller to the Pi. |
| B      | 7-segment display | Shows `uo_out`: one output for each segment and one for the point. |
| C      | DIP switches **Input**, **0** to **7** | Each one drives the input of its number, `ui_in[0]` to `ui_in[7]`, high while it is on. On is the lever slid to the right, towards **ON**: Tiny Tapeout's v1.2.1 layout prints OFF and ON above the switches. |
| D      | Button **CLOCK** | Gives the design a clock edge by hand, when the controller is not driving the clock. |
| E      | Button **RESET** | Pulls the reset of the design low while it is pressed. |
| F      | Button **BOOT** | Held while the board gets power, it starts the controller in its USB boot loader. |
| G      | PMOD socket **INPUT** | Carries `ui_in`. |
| H      | PMOD socket **BIDIR** | Carries `uio`. |
| J      | PMOD socket **OUTPUT** | Carries `uo_out`. |
| K      | Chip breakout **TT RUN 04** | The board with the chip, plugged into the demo PCB. The number is that of the shuttle. |
| L      | Chip | The Tiny Tapeout chip with all the designs of its shuttle. |
| M      | SPI flash of the chip | Wired to the chip, not to the controller. Revisions v1.2.2 and v1.2.3 have its place empty. |
| N      | Microcontroller RP2040 | Selects the design in the chip, drives its clock and reset and connects the board to USB. |
| P      | SPI flash of the controller | Stores the firmware and the files of the controller, and keeps them without power. |

The three yellow LEDs at **POWER GOOD** are each lit while the supply printed below them is on: **1V8**, **3V3** and **5V**.
The LED under them is on the `gpio` pin of the chip and is lit while that pin is low.

TT04 shipped on revision v1.2.2 and TT05 on v1.2.3. On both, the other parts in the table are in the same places.
Earlier v1 boards can differ from the drawing in details.

The drawing is adapted from two board layouts of Tiny Tapeout: the [demo board v1.2.1](https://github.com/TinyTapeout/tt-demo-pcb/blob/8aad3f8bb6765c99c4cf347453e7250df3942ced/tinytapeout-demo.kicad_pcb), © 2023, 2024 Pat Deegan and © 2024 Tiny Tapeout, and the [TT04 breakout v3.3](https://github.com/TinyTapeout/breakout-pcb/blob/2034d73da277f79a68a5e45b69daf372aac5cb3b/breakout-tt04-qfn/breakout-tt04-qfn.kicad_pcb), © 2023, 2024 Pat Deegan and © 2024 Tiny Tapeout.
Both are under the Apache License 2.0: [licence of the demo board v1.2.1](https://github.com/TinyTapeout/tt-demo-pcb/blob/8aad3f8bb6765c99c4cf347453e7250df3942ced/LICENSE), [licence of the TT04 breakout v3.3](https://github.com/TinyTapeout/breakout-pcb/blob/2034d73da277f79a68a5e45b69daf372aac5cb3b/LICENSE).
They were changed on 12 December 2026: redrawn in flat colours with the tracks left out, some printing left out and some enlarged.
