---
type: explanation
owner: documentation maintainers
reader: someone with a Fomu EVT who wants to know what it is
review: 2026-11-10
---

# The Fomu EVT board

**You have a Fomu EVT and want to know what the board is.** Its pins are on [Fomu EVT specifications](specifications.md). How a design reaches it is on [Programming a Fomu EVT](programming.md). Its wires to the Pi are on [Fomu EVT wiring to a Raspberry Pi](../setup/wiring.md).

The Fomu is a tiny FPGA board that fits inside a USB Type-A port, designed by the Fomu project. The EVT (Engineering Validation Test) revision is the one used in the fpgas.online test infrastructure. It is built around a Lattice iCE40UP5K with native USB. The FPGA has dedicated USB I/O pins, so there is no external PHY and no FTDI. The board therefore enumerates as a USB device by itself, and it is programmed over USB DFU rather than over JTAG.

The EVT itself is a larger board than the Fomu it was made to test, 90 mm by 50 mm. Its USB plug is a tongue cut into one corner.

```{image} board-figure/fomu-evt-board.svg
:alt: The Fomu EVT from above and from below, its USB contacts, chips, lights, pads, buttons and headers numbered 1 to 12
:class: only-light
```

```{image} board-figure/fomu-evt-board-dark.svg
:alt: The Fomu EVT from above and from below, its USB contacts, chips, lights, pads, buttons and headers numbered 1 to 12
:class: only-dark
```

The drawing is revision EVT3b, which has **Tomu FPGA EVT3** printed on it. Each row gives a number of the drawing, the part it marks and what the part is for. The words in bold are printed on the board.

| Number | Part | What it is for |
| ------ | ---- | -------------- |
| 1      | USB contacts | Plug into a USB port of the Pi. The contacts are on the upper face only. |
| 2      | FPGA | The Lattice iCE40UP5K that runs the design. |
| 3      | SPI flash | Stores the bitstream, and keeps it without power. |
| 4      | RGB LED | One red, green and blue light, 1 mm square, driven by the design. |
| 5      | Touch pads **1**, **3**, **4** | Four inputs that sense a finger. The second pad has no number printed. |
| 6      | Buttons **5** and **6** | Two push buttons for the design to read: BTN0 is **5** and BTN1 is **6**. |
| 7      | Button **Reset** | Holds the FPGA in reset while it is pressed. |
| 8      | **PMODa** | Holes for a half-PMOD: four signals, ground (**G**) and 3.3 V (**3V**). Pin 1 is the square one. |
| 9      | **PMODb** | Holes for a second half-PMOD. Its four signals are the touch pads' own. |
| 10     | **Raspberry Pi** header | The socket underneath goes on the Pi's 40-pin header. It carries power, reset, CDONE, the SPI flash, the UART and the six debug signals. Pin 1 is the square one. |
| 11     | Power LED **Pwr** | Lit while the board has power. |
| 12     | **3.3V** and **GND** pads | Bare metal to measure the supply on: 3.3 V on the upper face, ground on the lower one, behind the printed box. |

The drawing is adapted from the [Fomu EVT board layout](https://github.com/im-tomu/fomu-hardware/blob/9fdebede731c1d963335d65d25c7663cb934f925/archive/evt/pcb/tomu-fpga.kicad_pcb) by the Fomu project, licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). It was changed: redrawn in flat colours with the tracks left out, some printing left out and the rest enlarged. The drawing is under the same licence.

## How it sits on its Raspberry Pi

The Fomu EVT connects to the Pi in two ways. The first is the GPIO header: the Fomu sits on the Pi's 40-pin header, which carries reset, CDONE, the SPI flash and the UART. The second is USB: the Fomu's USB-A connector plugs into the Pi's USB port, through an inline [USB analyser](usb-analysers.md) when one is fitted.

The USB interface is live only when the DFU bootloader or a USB-enabled bitstream is loaded. The custom test bitstreams (UART echo, GPIO loopback) do not include USB, so the Fomu disappears from USB after programming. That is expected, not a fault. The board then has no USB serial device. It does have a serial port: two pins on the GPIO header, opened as `/dev/serial0` on the Pi.

The board documentation treats the serial port as a debugging extra, on the grounds that USB (CDC-ACM or DFU) is the Fomu's primary channel. That is not how fpgas.online uses it. The reasons are on [Programming a Fomu EVT](programming.md).
