---
type: explanation
owner: documentation maintainers
reader: someone with a Fomu EVT who wants to know what it is
review: 2026-11-10
---

# The Fomu EVT board

**You have a Fomu EVT and want to know what the board is.** Its pins are on [Fomu EVT specifications](specifications.md). How a design reaches it is on [Programming a Fomu EVT](programming.md). Its wires to the Pi are on [Fomu EVT wiring to a Raspberry Pi](../setup/wiring.md).

The Fomu is a tiny FPGA board that fits inside a USB Type-A port, designed by the Fomu project. The EVT (Engineering Validation Test) revision is the one used in the fpgas.online test infrastructure. It is built around a Lattice iCE40UP5K, which has no USB block: the USB device is a soft core in the FPGA's fabric (ValentyUSB, in the bootloader foboot), on ordinary I/O pins. So there is no external PHY and no FTDI. The board therefore enumerates as a USB device by itself, and it is programmed over USB DFU rather than over JTAG.

The EVT itself is a larger board than the Fomu it was made to test, 90 mm by 50 mm. Its USB plug is a tongue cut into one corner.

```{image} board-figure/fomu-evt-board.svg
:alt: The Fomu EVT from above and from below, to scale. The table below names each part that has a letter
:class: only-light
```

```{image} board-figure/fomu-evt-board-dark.svg
:alt: The Fomu EVT from above and from below, to scale. The table below names each part that has a letter
:class: only-dark
```

The drawing is revision EVT2, which has **Tomu FPGA EVT2** printed on it. A board with EVT3 printed on it has a second row of holes, **PMODb**, beside the touch pads and on their signals.

Each row gives a letter of the drawing, the part it marks and what the part is for. The words in bold are printed on the board.

| Letter | Part | What it is for |
| ------ | ---- | -------------- |
| A      | USB contacts | Take the cable to a USB port of the Pi. The contacts are on the upper face only. |
| B      | FPGA | The Lattice iCE40UP5K that runs the design. |
| C      | SPI flash | Stores the bitstream, and keeps it without power. |
| D      | RGB LED | One red, green and blue light, 1 mm square, driven by the design. |
| E      | Touch pads **1** to **4** | Four inputs that sense a finger. |
| F      | Buttons **5** and **6** | Two push buttons for the design to read: BTN0 is **5** and BTN1 is **6**. |
| G      | Button **Reset** | Holds the FPGA in reset while it is pressed. |
| H      | **PMOD** | Holes for a half-PMOD: four signals, ground (**G**) and 3.3 V (**3V**). Pin 1 is the square one. |
| J      | **Raspberry Pi** header | The socket underneath goes on the Pi's 40-pin header. It carries power, reset, CDONE, the SPI flash, the UART and the six debug signals. Pin 1 is the square one. |
| K      | Power LED **Pwr** | Lit while the board has power. |
| L      | **3.3V** and **GND** pads | Bare metal to measure the supply on: 3.3 V on the upper face, ground on the lower one, behind the printed box. |

The drawing is adapted from the [EVT2 board layout](https://github.com/im-tomu/fomu-hardware/blob/evt2/hardware/pcb/tomu-fpga.kicad_pcb) of the Fomu project, copyright 2018 Sean Cross, under the [BSD 3-Clause licence](https://github.com/im-tomu/fomu-hardware/blob/evt2/LICENSE). It was changed: redrawn in flat colours with the tracks left out, some printing left out and the rest enlarged.

## How it sits on its Raspberry Pi

The Fomu EVT connects to the Pi in two ways. The first is the GPIO header: the Fomu sits on the Pi's 40-pin header, which carries power, reset, CDONE, the SPI flash and the UART. The second is USB: a cable goes from the Fomu's USB plug to a USB port of the same Pi, through an inline [USB analyser](usb-analysers.md) when one is fitted. Which way round it goes, and what may give it power, is on [How to put a Fomu EVT on its Raspberry Pi](../setup/put-on-pi.md).

The USB interface is live only when the DFU bootloader or a USB-enabled bitstream is loaded. The custom test bitstreams (UART echo, GPIO loopback) do not include USB, so the Fomu disappears from USB after programming. That is expected, not a fault. The board then has no USB serial device. It does have a serial port: two pins on the GPIO header, opened as `/dev/serial0` on the Pi.

The Fomu project's documentation treats the serial port as a debugging extra, on the grounds that USB (CDC-ACM or DFU) is the Fomu's primary channel. That is not how fpgas.online uses it. The reasons are on [Programming a Fomu EVT](programming.md).
