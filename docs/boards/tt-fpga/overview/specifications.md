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

Parameter names the figure, and Value gives it.

| Parameter | Value |
|-----------|-------|
| FPGA | Lattice iCE40UP5K-SG48 (on FPGA breakout board) |
| Package | SG48 (48-pin QFN) |
| Logic cells | 5,280 LUT4s |
| SPRAM | 128 KB (4 x 32 KB blocks) |
| Block RAM (EBR) | 120 Kbit (30 blocks of 4 Kbit, 15 KB total, per the [iCE40 UltraPlus data sheet](https://www.latticesemi.com/view_document?document_id=51968)) |
| Clock | 50 MHz from RP2350 PWM (GPIO16) |
| Toolchain | Yosys, nextpnr-ice40 and IceStorm (open source) |
| Controller | RP2350B (on demo PCB) |
| USB | USB-C (via the controller) |
| Display | 7-segment LED display |
| DIP switches | 8, on the `ui_in` pins |
| PMOD headers | Two sets, following the Digilent spec: three for `ui_in`, `uio` and `uo_out`, and a set in the SPI, I2C and UART layouts |
| I/O voltage | 3.3V |

## Tiny Tapeout I/O interface

Signal Group names the signals, Width their count, Direction the direction seen from the FPGA, and Description what they carry.

| Signal Group | Width | Direction | Description |
|-------------|-------|-----------|-------------|
| `ui_in[7:0]` | 8 bits | Input | User inputs (directly from DIP switches or RP2350) |
| `uo_out[7:0]` | 8 bits | Output | User outputs (directly to 7-segment display or RP2350) |
| `uio[7:0]` | 8 bits | Bidirectional | User bidirectional I/O |
| `ena` | 1 bit | Input | Enable signal |
| `clk` | 1 bit | Input | Clock |
| `rst_n` | 1 bit | Input | Active-low reset |

## Serial interface

Signal is the UART signal, TT Pin the Tiny Tapeout pin that carries it, and Direction the direction from the FPGA's perspective.

### Option 1 (Default TT UART)

| Signal | TT Pin | Direction (FPGA perspective) |
|--------|--------|------------------------------|
| RX | ui_in[3] | Input |
| TX | uo_out[4] | Output |

### Option 2 (Alternate)

| Signal | TT Pin | Direction (FPGA perspective) |
|--------|--------|------------------------------|
| RX | ui_in[7] | Input |
| TX | uo_out[0] | Output |

## PMOD headers

Item names the property and Value gives it.

| Item | Value |
|------|-------|
| Count | Two sets: three along the bottom edge, one each for `ui_in`, `uio` and `uo_out`, and a second set that mixes the groups into the SPI, I2C and UART layouts |
| Standard | All follow the [Digilent specification](../../pmod/index.md) |
| Connector | 12-pin (8 signal + 2 GND + 2 VCC) |
| Signal voltage | 3.3V |
| Routing | through the Tiny Tapeout bidirectional I/O (`uio`) or directly to the FPGA breakout board |
| Recommended layouts | [Tiny Tapeout PMOD layouts](../../pmod/tinytapeout.md) |

## Clock

Item names the clock property and Value gives it.

| Item | Value |
|------|-------|
| Source | RP2350 PWM on GPIO16 (`RP_PROJCLK`) |
| Frequency | 50 MHz |
| System clock for LiteX SoC designs | 12 MHz, divided down by the iCE40UP5K's internal PLL ([clock and reset generator](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/designs/_shared/tt_fpga_crg.py)) |

## 7-segment display

The display is connected to the `uo_out` pins. Segment names the display segment, and TT Output Pin the output that drives it. The iCE40 ball behind each segment is on [Tiny Tapeout FPGA demo board pin mapping](pin-mapping.md#7-segment-display-pins).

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
| Connected to | the `ui_in` pins |
| Use | manual input to the FPGA design during development and testing |
| On | lever down, towards the board, as the arrow at **ON** on the switch shows; it drives the input high |

## Programming interface

Parameter names the interface item and Value gives it. How the steps run is on [Programming a Tiny Tapeout FPGA demo board](programming.md).

| Parameter | Value |
|-----------|-------|
| Programmed through | the RP2350 over USB CDC, not directly from the Raspberry Pi |
| Interface | RP2350 SPI0 → iCE40 SPI configuration port; SS is a plain GPIO |
| USB device | `/dev/ttyACM0` (MicroPython REPL) |
| USB VID:PID | `2e8a:0005` or `2e8a:000f` |
| Bitstream type | `.bin` (volatile SRAM load) |
| SPI clock | 2 MHz (the iCE40 accepts 1 to 25 MHz) |

### RP2350 SPI programming pins

Signal names the SPI signal, RP2350 GPIO the controller pin that drives it, and Function what the signal does.

| Signal | RP2350 GPIO | Function |
|--------|-------------|----------|
| SCK | GPIO6 | SPI clock |
| MOSI | GPIO3 | SPI data out |
| SS | GPIO5 | SPI chip select |
| CRESET_B | GPIO1 | iCE40 configuration reset |
