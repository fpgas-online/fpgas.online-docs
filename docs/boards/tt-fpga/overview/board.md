---
type: explanation
owner: documentation maintainers
reader: someone with a Tiny Tapeout FPGA demo board
review: 2026-11-10
---

# The Tiny Tapeout FPGA demo board

**You have a Tiny Tapeout FPGA demo board and want to know what it is and how it sits on its Raspberry Pi.**

Its figures are on [Tiny Tapeout FPGA demo board specifications](specifications.md), and its pins are on [Tiny Tapeout FPGA demo board pin mapping](pin-mapping.md). The board with a manufactured chip instead of an FPGA is on [Tiny Tapeout chip demo boards](../../tt-asic/index.md).

The Tiny Tapeout (TT) FPGA demo board is a Lattice iCE40UP5K "FabricFox" FPGA breakout. It plugs into a Tiny Tapeout demo PCB, in place of the Tiny Tapeout ASIC the demo PCB was designed for. The FPGA presents the same `ui_in` / `uo_out` / `uio` interface as a real Tiny Tapeout chip. A design can therefore be emulated on real hardware before, or instead of, silicon. The demo PCB is the demo board v3 (TTDBv3), with an RP2350B controller.

```{image} board-figure/tt-fpga-board.svg
:alt: The FPGA demo board from above, with its breakout and without it, to scale. The table below names each part that has a letter
:class: only-light
```

```{image} board-figure/tt-fpga-board-dark.svg
:alt: The FPGA demo board from above, with its breakout and without it, to scale. The table below names each part that has a letter
:class: only-dark
```

The drawing is demo board revision **v3.2** with revision **v2.0** of the breakout, seen from above. The upper view is the board as it is used. The lower view is the same demo board without the breakout, which covers the microcontroller. Pin 1 of each PMOD socket is the ringed one, at the right end of the upper row.

Each row gives a letter of the drawing, the part it marks and what the part is for. The words in bold are printed on the board.

| Letter | Part | What it is for |
| ------ | ---- | -------------- |
| A      | USB-C connector | Powers the board and connects the controller to the Pi. |
| B      | 7-segment display | Shows `uo_out`: one output for each segment and one for the point. |
| C      | DIP switches **INPUT**, **0** to **7** | Each one drives the input of its number, `ui_in[0]` to `ui_in[7]`, high while it is on. |
| D      | Button **CLOCK** | Gives the design a clock edge by hand, when the controller is not driving the clock. |
| E      | Button **RESET** | Pulls the reset of the design low while it is pressed. |
| F      | Button **BOOT** | Held while the board gets power, it starts the controller in its USB boot loader. |
| G      | PMOD socket **INPUT** | Carries `ui_in`. |
| H      | PMOD socket **BIDIR** | Carries `uio`. |
| J      | PMOD socket **OUTPUT** | Carries `uo_out`. |
| K      | FPGA breakout **FabricFox FPGASIC** | The board with the FPGA, plugged into the demo PCB. |
| L      | FPGA **iCE40UP5K** | The Lattice iCE40UP5K that runs the design. |
| M      | RGB LED | One red, green and blue light, driven by the design. |
| N      | Microcontroller **RP2350B** | Loads the design into the FPGA, makes its clock and connects the board to USB. |
| P      | SPI flash | Stores the firmware and the files of the controller, and keeps them without power. |
| Q      | Breakout sockets | The two sockets that the breakout plugs into. |

The drawing is adapted from two board layouts of Tiny Tapeout, copyright 2025 Pat Deegan: the [demo board v3.2](https://github.com/TinyTapeout/tt-demo-pcb/blob/d830790ca1dc9b7cfdb0bc341b329b2fcda0a943/tinytapeout-demo.kicad_pcb) and the [FPGA breakout v2.0](https://github.com/TinyTapeout/breakout-pcb/blob/6e564bd96f34484271e52cbf11c8657a527b4db9/ASIC-simulator/ttdbv3-fpga-ICE40UP5k/ttdbv3-fpga-ICE40UP5k.kicad_pcb). Both are under the [Apache License 2.0](https://github.com/TinyTapeout/tt-demo-pcb/blob/d830790ca1dc9b7cfdb0bc341b329b2fcda0a943/LICENSE). They were changed: redrawn in flat colours with the tracks left out, some printing left out and some enlarged.

## The two boards

The demo board consists of two PCBs.

1. **The Tiny Tapeout demo PCB** carries the RP2350B microcontroller, the USB-C connector, the 7-segment display, the DIP switches and the PMOD headers. It is designed to interface with Tiny Tapeout ASICs and also accepts the FPGA breakout board.
2. **The FPGA breakout board** carries the iCE40UP5K FPGA. It has no SPI flash, and the place for a clock oscillator on it is empty. It plugs into the chip socket of the demo PCB and presents the same interface as a Tiny Tapeout ASIC.

The 7-segment display shares the PMOD traces, so it reflects the test patterns while the Raspberry Pi drives GPIO tests.

The microcontroller programs the iCE40 over SPI and makes its 50 MHz clock, on GPIO 16. After programming it releases its GPIO pins to high impedance. The Raspberry Pi can then talk to the FPGA directly through the PMOD HAT. The controller and the PMOD headers share the same physical traces. The order of those steps is on [Programming a Tiny Tapeout FPGA demo board](programming.md).

## How it sits on its Raspberry Pi

Each Raspberry Pi connects to the board with a USB-C cable. It has a Digilent [PMOD HAT](../../pmod/rpi-hat.md) for GPIO-level control of the Tiny Tapeout I/O pins. An ov5647 camera publishes a live feed of the board. The Raspberry Pis are powered and networked through PoE switches.

A daemon on the Raspberry Pi owns the board's serial port and shares it. [Serial port ownership on a Tiny Tapeout FPGA demo board](serial-port.md) explains it.

The board is on the public [Tiny Tapeout site](https://tinytapeout.fpgas.online). The site's software is on [The Tiny Tapeout stack](../../../setup/tinytapeout.md), and what it offers is on [The welland site](../../../sites/welland.md). Each board's `status.json` on the site reports the Pi daemon's `/health` plus `reachable`. It is the quickest liveness check.
