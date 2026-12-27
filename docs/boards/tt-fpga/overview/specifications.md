---
type: reference
owner: documentation maintainers
reader: someone looking up a figure of the board
review: 2026-11-10
---

# Tiny Tapeout FPGA demo board specifications

**You want to look up a figure of the board: its FPGA, interface, clock, display, switches or programming interface.**

The board as a whole is on [The Tiny Tapeout FPGA demo board](board.md). Its signal-by-signal pins are on [Tiny Tapeout FPGA demo board pin mapping](pin-mapping.md). The figures follow the Tiny Tapeout [ETR demo board specification](https://tinytapeout.com/specs/pcb-etr/), for TT09 and later, and the [FPGA breakout guide](https://tinytapeout.com/guides/fpga-breakout/).

## Key specifications

Parameter names the figure, Value gives it, and Source is where it comes from. The files in the Source column are listed under Sources, at the end.

| Parameter | Value | Source |
|-----------|-------|--------|
| FPGA | Lattice iCE40UP5K-SG48 (on FPGA breakout board) | `tt_fpga_platform.py:70`; the FPGA breakout guide names the UP5K |
| Package | SG48 (48-pin QFN) | data sheet, 5.4 Ordering Part Numbers |
| Logic cells | 5,280, each a LUT4 and a flip-flop | data sheet, Table 2.1 |
| SPRAM | 128 KB (4 x 32 KB blocks) | data sheet, Table 2.1: 4 blocks, 1,024 kbits |
| Block RAM (EBR) | 120 Kbit (30 blocks of 4 Kbit, 15 KB total) | data sheet, Table 2.1 |
| Clock | 50 MHz from RP2350 PWM (GPIO16), after the check's load; see Clock, below | `ttMicropython.cpp:722-735` |
| Toolchain | Yosys, nextpnr-ice40 and IceStorm (open source) | `tt_fpga_platform.py:68`, LiteX's `icestorm` toolchain |
| Controller | RP2350B (on demo PCB) | `tinytapeout-demo.kicad_pcb` U3, an RP2350 in the 80-pin QFN; `ttMicropython.cpp:701` names it the RP2350B |
| USB | USB-C (via the controller) | `tinytapeout-demo.kicad_pcb` J1, a USB-C receptacle |
| Display | 7-segment LED display | the ETR specification |
| DIP switches | 8, on the `ui_in` pins | `tt-fpga-sources.md:29`, from Tiny Tapeout's KiCad files |
| PMOD headers | Three 12-pin sockets: J11 for `ui_in`, J12 for `uio`, J13 for `uo_out` | `tinytapeout-demo.kicad_pcb` J11 to J13 |
| I/O voltage | 3.3V | `tt_fpga_platform.py`, LVCMOS33 on every pin |

## Tiny Tapeout I/O interface

Signal Group names the signals, Width their count, Direction the direction seen from the FPGA, and Description what they carry. The descriptions are not sourced.

| Signal Group | Width | Direction | Description |
|-------------|-------|-----------|-------------|
| `ui_in[7:0]` | 8 bits | Input | User inputs (directly from DIP switches or RP2350) |
| `uo_out[7:0]` | 8 bits | Output | User outputs (directly to 7-segment display or RP2350) |
| `uio[7:0]` | 8 bits | Bidirectional | User bidirectional I/O |
| `clk` | 1 bit | Input | Clock |
| `rst_n` | 1 bit | Input | Active-low reset |

A Tiny Tapeout design also has an `ena` port, but the FPGA board has no pin for it: the breakout's `fabricfox.pcf` maps none.

## Serial interface

Signal is the UART signal, TT Pin the Tiny Tapeout pin that carries it, and Direction the direction from the FPGA's perspective. Both options are on Tiny Tapeout's pinouts page, under "UART to USB"; option 1 is also in `tt_fpga_platform.py:13`.

### Option 1 (Default TT UART)

| Signal | TT Pin | Direction (FPGA perspective) |
|--------|--------|------------------------------|
| RX | ui_in[3] | Input |
| TX | uo_out[4] | Output |

### Option 2 (Alternate)

| Signal | TT Pin | Direction (FPGA perspective) |
|--------|--------|------------------------------|
| RX | ui_in[1] | Input |
| TX | uo_out[0] | Output |

:::{note}
**Corrected on 23 December 2026.** Until then, from 3 September 2026, option 2 gave RX on `ui_in[7]`. `ui_in[1]` is
right, as the table says now; TX on `uo_out[0]` was right. A design built for option 2 from the old table listens on
the wrong pin.
:::

## PMOD headers

Item names the property and Value gives it.

| Item | Value |
|------|-------|
| Count | Three, along the bottom edge: J11 for `ui_in`, J12 for `uio` and J13 for `uo_out` |
| Standard | All follow the [Digilent specification](../../pmod/index.md) |
| Connector | 12-pin (8 signal + 2 GND + 2 VCC) |
| Signal voltage | 3.3V |
| Routing | each signal is one net, from its socket pin to the demo board's socket for the breakout (J5) and to the RP2350 (U3) |
| Recommended layouts | [Tiny Tapeout PMOD layouts](../../pmod/tinytapeout.md) |
| Source | `tinytapeout-demo.kicad_pcb`, footprints J11 to J13, J5 and U3; the Digilent standard row is not sourced |

## Clock

Item names the clock property, Value gives it, and From is the file that sets it.

| Item | Value | From |
|------|-------|------|
| Pin | RP2350 PWM on GPIO16 (`RP_PROJCLK`) | `ttMicropython.cpp:725` |
| Frequency, after the check's load | 50 MHz | `ttMicropython.cpp:722-735` |
| Frequency, after a visitor's load | the design's own rate, which the daemon asks the SDK for; a design with no rate in its record gets no clock setting | fpgas.online-tt `designs.py:397` |
| System clock for LiteX SoC designs | 12 MHz, divided down by the iCE40UP5K's internal PLL | `tt_fpga_crg.py:35-39` |

## 7-segment display

The display is connected to the `uo_out` pins. Segment names the display segment, and TT Output Pin the output that drives it. The table follows `tt-fpga-pins-other.md:40-49`, and agrees with the layout: `uo_out0` to `uo_out7` reach the display, U2, through JP1 to JP8. The iCE40 ball behind each segment is on [Tiny Tapeout FPGA demo board pin mapping](pin-mapping.md#7-segment-display-pins).

| Segment | TT Output Pin |
|---------|--------------|
| a | uo_out[0] |
| b | uo_out[1] |
| c | uo_out[2] |
| d | uo_out[3] |
| e | uo_out[4] |
| f | uo_out[5] |
| g | uo_out[6] |
| dp | uo_out[7] |

## DIP switches

Item names the property and Value gives it.

| Item | Value |
|------|-------|
| Connected to | the `ui_in` pins, switch 1 to `ui_in[0]` through switch 8 to `ui_in[7]` (`tt-fpga-sources.md:29`) |
| Use | manual input to the FPGA design during development and testing |
| On | lever down, towards the board, by the maker's drawing of the switch. The board prints no ON, and we have not checked it on a board. On, it pulls the input up to 3.3 V through 1 kΩ (`tt-fpga-sources.md:29`) |

## Programming interface

Parameter names the interface item, Value gives it, and Source is where it comes from. How the steps run is on [Programming a Tiny Tapeout FPGA demo board](programming.md). The check loads with openFPGALoader's `tt_fpga` board; a visitor's load goes through the fpgas-tt daemon and the Tiny Tapeout SDK.

| Parameter | Value | Source |
|-----------|-------|--------|
| Programmed through | the RP2350 over USB CDC, not directly from the Raspberry Pi | both loaders below |
| Interface, the check | RP2350 SPI0 → iCE40 SPI configuration port; SS is a plain GPIO | `ttMicropython.cpp:494-498` |
| Interface, a visitor's load | an RP2350 PIO state machine that writes SPI | SDK `fabricfoxv2.py:77-101`; fpgas.online-tt `designs.py:11-14` |
| USB device | `/dev/ttyACM0` (MicroPython REPL) | the check's port, `tt_fpga.py:386`; its raw REPL, `ttMicropython.cpp:662-665` |
| USB VID:PID | `2e8a:0005`, MicroPython's id, read on an FPGA board | `tt_fpga.py:308-312`; MicroPython `ports/rp2/mpconfigport.h:286` |
| Also matched | `2e8a:000f`, which Raspberry Pi lists as "RP2350 boot", not MicroPython | fpgas.online-tt `60-fpgas-tt.rules:4`; Raspberry Pi's USB PID list |
| Bitstream type | `.bin` (volatile SRAM load) | the FPGA breakout guide for `.bin`; the data sheet's 3.2.2 for a load into the configuration RAM over SPI; "volatile" is not sourced |
| SPI clock | 2 MHz for the check, 1 MHz for a visitor's load; the iCE40 accepts 1 to 25 MHz | `ttMicropython.cpp:496`; SDK `fabricfoxv2.py:77`, called without a rate at `fpga_mux.py:149`; data sheet, Table 4.24 |

### RP2350 SPI programming pins

Signal names the SPI signal, RP2350 GPIO the controller pin that drives it, and Function what the signal does. The pins are those of the check's loader, `ttMicropython.cpp:494-498`.

| Signal | RP2350 GPIO | Function |
|--------|-------------|----------|
| SCK | GPIO6 | SPI clock |
| MOSI | GPIO3 | SPI data out |
| SS | GPIO5 | SPI chip select |
| CRESET_B | GPIO1 | iCE40 configuration reset |

## Sources

Each line names a file the Source column cites, at the commit read on 23 December 2026.

- `tt_fpga_platform.py`, `tt_fpga_crg.py` and `tt-fpga-sources.md`, `tt-fpga-pins-other.md` (under `docs/wiring/tt-fpga/generated/`), and `verify/src/fpgas_online_verify/boards/tt_fpga.py`: [fpgas.online-test-designs](https://github.com/fpgas-online/fpgas.online-test-designs) at d94e0fd.
- `ttMicropython.cpp`: [mithro/openFPGALoader](https://github.com/mithro/openFPGALoader/blob/fpgas-online/master/src/ttMicropython.cpp), the same lines on `fpgas-online/master` (2e5bcf3) and `fpgas-online/v1.2.0` (2cb8947).
- `designs.py` and `debian/60-fpgas-tt.rules`: [fpgas.online-tt](https://github.com/fpgas-online/fpgas.online-tt) at 1562929.
- `fabricfoxv2.py` and `fpga_mux.py` under `src/ttboard/fpga/`: the [Tiny Tapeout SDK](https://github.com/TinyTapeout/tt-micropython-firmware/tree/v3.1.0) at its release v3.1.0. A demo board ran v3.1.0 on 5 October 2026, as test-designs `designs/_host/tt_main_py.py:46` records.
- `ports/rp2/mpconfigport.h`: MicroPython, github.com/micropython/micropython, at 2a26d8e.
- Raspberry Pi's [USB PID list](https://github.com/raspberrypi/usb-pid).
- `tinytapeout-demo.kicad_pcb`: Tiny Tapeout's tt-demo-pcb at 0277545, demo board v3.2, read on 23 December 2026.
- The pinouts page: tinytapeout.com/specs/pinouts/, read on 23 December 2026.
- The [iCE40 UltraPlus data sheet](https://www.latticesemi.com/view_document?document_id=51968), FPGA-DS-02008-2.4.
