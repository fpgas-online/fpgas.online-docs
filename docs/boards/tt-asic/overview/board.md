---
type: explanation
owner: documentation maintainers
reader: someone with a Tiny Tapeout chip demo board
review: 2026-11-10
---

# The Tiny Tapeout chip demo boards

You have a Tiny Tapeout demo board with a manufactured chip on it and want to know what the board is.
The shuttles are on [Tiny Tapeout shuttles and their demo boards](shuttles.md).
The wires are on [Tiny Tapeout chip demo board wiring to a Raspberry Pi](../setup/wiring.md).
This page does not cover loading a design.

## The board

A Tiny Tapeout chip demo board is a fabricated Tiny Tapeout shuttle chip on a Tiny Tapeout demo PCB.
The chip is made in the sky130 process of SkyWater or, for the TTGF shuttles, the gf180mcu process of GlobalFoundries; the TTIHP shuttles are made in IHP's SG13G2 process, and TTIHP 0.4 in its SG13CMOS5L process.
The PCB carries an RP2 microcontroller running the Tiny Tapeout MicroPython SDK.
The SDK selects the project inside the chip, drives its clock and reset, and bridges the board to USB.

## Which demo board you have

Read the revision printed on the demo board, the larger of the two boards. Its first number is the generation.
If you cannot see it, hold the board with the PMOD sockets at the bottom edge and use the last column.

| Demo board | Printed on it | Shuttles | Controller | What to look for |
| ---------- | ------------- | -------- | ---------- | ---------------- |
| [v3](#demo-board-v3) | **Tiny Tapeout**, a revision that starts with **v3** | TT09 and later | RP2350 | Two large corner holes, at the upper left and the lower right. **BOOT** is at the right edge of the board. |
| [v2](board-v1-v2.md#demo-board-v2) | **TinyTapeout 06+**, a revision that starts with **v2** | TT06 to TT08 | RP2040 | Four large corner holes. The USB-C connector is right of the middle, and **CLOCK** and **RESET** are below the DIP switches. |
| [v1](board-v1-v2.md#demo-board-v1) | **TinyTapeout 4+**, a revision that starts with **v1** | TT03p5 to TT05 | RP2040 | Four large corner holes. The USB-C connector is at the left, and **CLOCK** and **RESET** are between the breakout and the PMOD sockets. |

## Demo board v3

```{image} board-figure/tt-asic-board-v3.2.svg
:alt: Demo board v3.2 from above, with a sky130 chip and without it, to scale. The table below names each part that has a letter
:class: only-light
```

```{image} board-figure/tt-asic-board-v3.2-dark.svg
:alt: Demo board v3.2 from above, with a sky130 chip and without it, to scale. The table below names each part that has a letter
:class: only-dark
```

The drawing is demo board revision **v3.2**, seen from above, with revision **v3.2** of the breakout that carries a sky130 chip.
A demo board with another **v3** revision can differ from it in details.
To match the drawing, turn the board until the USB-C connector is at the upper right and the PMOD sockets are at the bottom edge.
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
| K      | Chip breakout **QFN breakout** | The board with the chip, plugged into the demo PCB. |
| L      | Chip **ASIC** | The Tiny Tapeout chip with all the designs of its shuttle. |
| M      | Holes **GND**, **VCCD**, **VDDIO** and **VDDA** | Tiny Tapeout's layout marks their header not fitted. They carry the supplies of the chip. |
| N      | Microcontroller **RP2350B** | Selects the design in the chip, drives its clock and reset and connects the board to USB. |
| P      | SPI flash | Stores the firmware and the files of the controller, and keeps them without power. |
| Q      | Breakout sockets | The two sockets that the breakout plugs into. |

The three yellow LEDs of the demo board have their names printed beside them.
**USB** is lit while the USB-C connector supplies 5 V, and **3v3** while the 3.3 V supply is on.
The firmware of the controller switches **RP2**, which is on its GPIO 11.

The breakout is blue on some boards and yellow-green on others.
Its revision v3.1 has the same parts in the same places, and **TT Sky25A** printed on it.
The breakout of a GlobalFoundries chip (a TTGF shuttle) is green and has its parts in other places; the demo board under it is the same.

The drawing is adapted from two board layouts of Tiny Tapeout: the [demo board v3.2](https://github.com/TinyTapeout/tt-demo-pcb/blob/d830790ca1dc9b7cfdb0bc341b329b2fcda0a943/tinytapeout-demo.kicad_pcb), © 2025 Pat Deegan and © 2025 TinyTapeout, and the [sky130 breakout v3.2](https://github.com/TinyTapeout/breakout-pcb/blob/6e3725f7fc5707d0cbe7632c39b867da740d10d7/breakout-sky-qfn/breakout-sky-qfn.kicad_pcb), © 2025 Pat Deegan and © 2025 Tiny Tapeout.
Both are under the Apache License 2.0: [licence of the demo board](https://github.com/TinyTapeout/tt-demo-pcb/blob/d830790ca1dc9b7cfdb0bc341b329b2fcda0a943/LICENSE), [licence of the breakout](https://github.com/TinyTapeout/breakout-pcb/blob/6e3725f7fc5707d0cbe7632c39b867da740d10d7/LICENSE).
They were changed on 12 December 2026: redrawn in flat colours with the tracks left out, some printing left out and some enlarged.

## The chip's connectors

The chip has three 8-bit signal groups: `ui_in`, `uo_out` and `uio`.
They come out on three 12-pin PMOD connectors along the bottom edge of the demo board, one group per connector.
The connectors, the standard PMOD layouts built on them and the controller GPIO maps behind them are on [Tiny Tapeout PMOD layouts](../../pmod/tinytapeout.md).

## How the board reaches its Raspberry Pi

Each board reaches its Raspberry Pi by USB to the controller, and some also by three ribbons to a Digilent Pmod HAT for GPIO-level access.
The USB link carries the controller's serial console, the MicroPython REPL.
A daemon on the Raspberry Pi, `fpgas-tt`, holds that serial port open and republishes it as a WebSocket for the web Commander.
Anything else that needs the port must stop the daemon first.
It must start it again, or the board stays listed with no Commander: [How to free a Tiny Tapeout board's serial port from fpgas-tt](../setup/free-the-serial-port.md).

The daemon is installed as described in [The Tiny Tapeout stack](../../../setup/tinytapeout.md).

On 27 December 2026 all ten connected chip boards' hosts reported an ov5647 camera.
Four of them showed a [Raspberry Pi PMOD HAT](../../pmod/rpi-hat.md) through its wiring check.
Where the ribbons are in place, the chip's I/O pins can be driven and sampled from Linux rather than through the MicroPython REPL.

## Beside the FPGA board

The same demo PCB with a Lattice iCE40UP5K breakout in place of the chip is the [Tiny Tapeout FPGA demo board](../../tt-fpga/index.md).
The USB bridge and the MicroPython SDK are shared between the two boards, and the FPGA page carries the deeper detail.
The public site for these boards is <https://tinytapeout.fpgas.online>.

## Checks

The check that runs on the host for the Tiny Tapeout demo boards is [fpgas-verify: the Tiny Tapeout demo boards](../../../verify/tt-fpga.md). On a chip board it runs the `sdk` test and then the `wiring` test of the three Pmod ribbons, and it loads nothing.

The package is the FPGA board's, `fpgas-online-tt-fpga`: install it as in [How to install the Tiny Tapeout FPGA packages](../../tt-fpga/setup/packages.md).
Connect the ribbons and set the DIP switches off first, as on [Tiny Tapeout chip demo board wiring to a Raspberry Pi](../setup/wiring.md).
Then run `sudo fpgas-tt-fpga-verify --no-publish`; `--no-publish` sends no result to the site.
The check asks the board what it carries, and a board with a chip gets the two tests above.
