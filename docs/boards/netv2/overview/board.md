---
type: explanation
owner: documentation maintainers
reader: someone with a Kosagi NeTV2 who wants to know what is on it
review: 2026-11-10
---

# The NeTV2 board

**You have a Kosagi NeTV2 and want to know what the board is and what it carries.**

Its pins and figures are on [NeTV2 specifications](specifications.md). Its wires are on [NeTV2 wiring to a Raspberry Pi](../setup/wiring.md). How a design reaches it is on [Programming a NeTV2](programming.md).

The NeTV2 is a Xilinx Artix-7 video overlay and processing board produced by Alphamax (Kosagi). It stacks on the first 20 pins of a Raspberry Pi's 40-pin header. These pages cover it on a Raspberry Pi 3B+ and on a Raspberry Pi 5.

```{figure} board-figure/netv2-board.svg
:figclass: only-light
:alt: The NeTV2 from above and from below, to scale. The table below names each part that has a letter

Adapted from the [NeTV2 layout](https://github.com/AlphamaxMedia/netv2-mainboard) © 2018 Alphamax LLC, [CERN OHL v1.2](https://cern.ch/cernohl).
```

```{figure} board-figure/netv2-board-dark.svg
:figclass: only-dark
:alt: The NeTV2 from above and from below, to scale. The table below names each part that has a letter

Adapted from the [NeTV2 layout](https://github.com/AlphamaxMedia/netv2-mainboard) © 2018 Alphamax LLC, [CERN OHL v1.2](https://cern.ch/cernohl).
```

The drawing is revision PVT1B, the one the maker published. Its name is printed above the FPGA. It was adapted on 12 December 2026: only the outline, the main parts and some of the printing are taken from the layout.

**Where the Raspberry Pi goes:** it lies wholly under the board, face up. Its SD card end is on the side of the Ethernet jack (K). Its USB end is on the side of the sockets **TX0** and **RX0**. Its four mounting holes are under four holes of the board.

Each row gives a letter of the drawing, the part it marks and what the part is for. The words in bold are printed on the board.

| Letter | Part | What it is for |
| ------ | ---- | -------------- |
| A | FPGA | The Xilinx Artix-7 that runs the design. |
| B | DDR3 memory | Two chips of 256 MB, one on each face. |
| C | SPI flash | Stores the bitstream, and keeps it without power. |
| D | PCIe card edge | Four lanes. A PC can use all four; a Raspberry Pi 5 links at one (Gen2 x1). |
| E | Raspberry Pi socket | On the lower face. Goes on pins 1 to 20 of the Pi's header, the half at its SD card end. The view from below shows the Pi's numbers. The board's own printing differs: its 1 is the Pi's 2, its 2 the Pi's 1, its 19 the Pi's 20 and its 20 the Pi's 19. |
| F | HDMI output 0, **TX0** | Type A socket. |
| G | HDMI output 1, **TX1** | Micro (Type D) socket. |
| H | HDMI input 0, **RX0** | Type A socket. |
| J | HDMI input 1, **OVERLAY** | Type A socket. |
| K | Ethernet jack | The FPGA's own 100Base-T network port. |
| L | Micro-SD slot | A card for the design to use. |
| M | Power socket | **6-18V @ 12W, center +**: 6 V to 18 V, at least 12 W, plus on the inner contact. |
| N | Micro USB socket, **FUSB** | Its data wires go to the FPGA's pins C14 and C15. |
| P | Button **PROG** | Clears the FPGA. It then loads from its flash again, unless the jumper **JTAG MODE** is fitted. |
| Q | LEDs 0 and 1 | Driven by the design, one red and one green. |
| R | LEDs 2 and 3 | Driven by the design, one red and one green. |
| S | LEDs 4 and 5 | Driven by the design, one red and one green. |
| T | Serial port pins | **3V**, **RX**, **TX** and **GND**. **RX** and **TX** are named from the FPGA's side. They are the same wires as the Pi's pins 8 and 10. The header is not fitted, so a board may have only its holes. |
| U | Pins **GND**, **HAX7** and **HAX8** | The [second serial port](../setup/wiring.md#secondary-uart-on-the-pcie-hax-pins). The header is not fitted, so a board may have only its holes. |
| V | Two 3-pin headers, **SNOOP** and **SOURCE** | One for the clock and one for the data of output 0's display data channel (DDC). Set both alike. A jumper on the two pins next to the printed word **SNOOP** joins output 0 to input 0. One on the two pins next to **SOURCE** joins it to the FPGA. Both start at **SNOOP**. |
| W | Jumper **JTAG MODE** | With it fitted, the FPGA does not load from its flash and waits for JTAG. The header is not fitted, so a board may need two pins soldered in. |
| X | Fan plug, **FAN (12V)** | A fan that the FPGA switches from pin L14. It gets the voltage of the power socket. |
| Y | LED **PWR** | Lit while the board has its 5 V supply. |

## Where the legend comes from

The words in bold are in the layout, `netv2mvp-pvt1b.PCBDOC` at commit 3ec104d. The rest comes from the maker's [schematic](https://github.com/AlphamaxMedia/netv2-mainboard/blob/3ec104df3c818e4047db3680e910a49be251559d/netv2mvp-pvt1.pdf) and the FPGA's configuration guide. Each item below names its sheet, part or table.

- **M:** sheet 1 says "12W, 12V power supply with 2.1mm x 5.5mm plug" and "Will work with ~6-18V range".
- **P:** the button SW10C on sheet 2 pulls PROGRAM_B to ground. AMD's UG470 v1.17, Table 2-4: "When PROGRAM_B is pulsed Low, the FPGA configuration is cleared and a new configuration sequence is initiated."
- **T, U and W:** sheet 2 marks P10C and sheet 5 marks P15H "DNP", not fitted. Sheet 3 marks P10F "DNP", the header that takes the jumper **JTAG MODE**.
- **V:** sheet 5 shows P11H for the clock and P14H for the data. Pin 2 goes to output 0, pin 1 to input 0 and pin 3 to the FPGA. The note says "Both default in 1-2 position". In the layout, **SNOOP** is printed across pins 1 and 2 of each header, and **SOURCE** across pins 2 and 3. `tools/test_netv2_board_figure.py` checks that against the layout.
- **W:** on sheet 3, M0 is tied high, M1 low, and M2 is low unless P10F joins it to 3.3 V. UG470 Table 2-1 gives M[2:0] 001 as Master SPI and 101 as JTAG.

## What is on the board

The board carries these parts, each with its pins on [NeTV2 specifications](specifications.md):

- An Artix-7 FPGA, an XC7A35T by default or an XC7A100T on the large variant.
- 512 MB of DDR3 SDRAM on a 32-bit bus.
- An Ethernet PHY with an RMII interface, for 100Base-T.
- Two HDMI inputs and two HDMI outputs. Three have a full-size (Type A) socket; output 1 has a micro (Type D) one.
- A micro-SD slot and an 8 MB quad SPI flash.
- Six user LEDs, as three pairs of a red and a green one.
- A PCIe x4 card edge, which also works with x1 or x2.

## How it sits on its Raspberry Pi

The NeTV2 connects to the Raspberry Pi through the 40-pin GPIO header, and optionally through a PCIe link. JTAG and the serial port are direct GPIO connections, with no USB serial adapter anywhere in the path.

A Raspberry Pi 3B+ has no PCIe interface, so a NeTV2 on one is driven entirely over GPIO JTAG and a GPIO UART. A Raspberry Pi 5 adds a PCIe Gen2 x1 link through its PCIe connector. The board's second serial port is on the pins **HAX7** and **HAX8** of a header, U in the drawing. The board's Ethernet PHY has its own network connection, independent of the Raspberry Pi's network.
