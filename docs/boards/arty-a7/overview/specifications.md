---
type: reference
owner: documentation maintainers
reader: someone looking up a figure or a pin of the Digilent Arty A7
review: 2026-11-10
---

# Arty A7 specifications

**You want to look up a figure or an FPGA pin of an Arty A7.**

The page covers the device, serial pins, memory, Ethernet, PMOD connectors, and the flash with its part. The board as a whole is on [The Arty A7 board](board.md). The wires to the Raspberry Pi are on [Arty A7 wiring to a Raspberry Pi](../setup/wiring.md).

## Key specifications

The sources are Digilent's [constraint file](https://github.com/Digilent/digilent-xdc/blob/c8644a9/Arty-A7-35-Master.xdc) (XDC) and its [Vivado board files](https://github.com/Digilent/vivado-boards/tree/d8d43ed/new/board_files/arty-a7-35/E.0/1.1), with their memory project `mig.prj`. Digilent's website refused the [Digilent Arty A7 Reference Manual](https://digilent.com/reference/programmable-logic/arty-a7/reference-manual) on 2026-12-23 (HTTP 403). The "2018 manual" is [the copy created 20 Jun 2018](https://media.digikey.com/pdf/Data%20Sheets/Digilent%20PDFs/Arty_A7_RM_Web.pdf) on DigiKey's server, sha256 `ece2f5e2e192ae97`.

Values from it are what the 2018 manual says, and a later board revision may differ. Values that no source gives are marked not sourced. Parameter names a feature of the board, Value gives it, and Source says where the value comes from.

| Parameter | Value | Source |
|-----------|-------|--------|
| FPGA (A7-35 variant) | Xilinx Artix-7 XC7A35T**I**CSG324-1L | Board file, `part_name`; 2018 manual, table of variants |
| FPGA (A7-100 variant) | Xilinx Artix-7 XC7A100TCSG324-1 | Board file for the A7-100, `part_name` |
| Package | CSG324 (324-ball BGA) | The part name |
| System clock | 100 MHz (pin E3, LVCMOS33) | XDC, `CLK100MHZ`, period 10 ns |
| DDR3 SDRAM | 256 MB DDR3L, 16-bit bus, 1.35 V | Board file; `mig.prj`, `DataWidth` and `MemoryVoltage` |
| DDR3 part | MT41K128M16JT-125 | 2018 manual, section 5.1; LiteX's module is MT41K128M16, and `mig.prj` selects MT41K128M16XX-15E |
| Ethernet PHY | TI DP83848J, MII interface, 10/100 Mbps | 2018 manual, section 6; board file, `eth_mii`; the XDC heads its section "SMSC Ethernet PHY" |
| USB-UART/JTAG | FTDI FT2232H (dual-channel, USB ID 0403:6010) | test-designs `boards/arty.py` names the FT2232H; openFPGALoader's `digilent` cable gives the ID and channel A; the 2018 manual, section 8, names the part FT2232HQ |
| SPI Flash | Quad SPI (pins L13, L16, K17, K18, L14, M14) | LiteX `spiflash4x`; XDC `qspi_*` for all but the clock, L16 |
| User LEDs | 4 (H5, J5, T9, T10) + 4 RGB | XDC `led[0]` to `led[3]`; 2018 manual, section 9; board file, "4 RGB LEDs"; the colour of the four is not sourced |
| User switches | 4 (A8, C11, C10, A10) | XDC `sw[0]` to `sw[3]` |
| User buttons | 4 (D9, C9, B9, B8) | XDC `btn[0]` to `btn[3]` |
| PMOD connectors | 4x 12-pin (JA, JB, JC, JD) | XDC `ja` to `jd`, 8 signals each; board file, connectors JA to JD |
| I/O standard | LVCMOS33 (3.3V) for most I/O | XDC |
| Power | USB or external 7-15V | 2018 manual, section 3 |

The bold **I** in the A7-35 device string is the temperature grade (not sourced). The boards in the fleet are the industrial-grade, low-power part (not sourced), which is the `a7-35` variant below.

## FPGA device variants

Variant is the LiteX name, Device String is the part it selects, and Notes says how the two differ (the grades are not sourced). The [LiteX platform file](https://github.com/litex-hub/litex-boards/blob/master/litex_boards/platforms/digilent_arty.py) defines both.

| Variant | Device String | Notes |
|---------|--------------|-------|
| `a7-35` | `xc7a35ticsg324-1L` | Industrial temp, low power |
| `a7-100` | `xc7a100tcsg324-1` | Larger fabric, commercial temp |

## Serial (UART)

The primary serial port uses the FTDI FT2232H USB-to-UART bridge. It is not a GPIO connection. It goes through USB, so the FPGA's TX and RX pins face the on-board FTDI chip rather than the Raspberry Pi header. The chip has two channels: openFPGALoader's `digilent` cable uses channel A for JTAG, and the check opens the UART on channel B (test-designs `boards/arty.py`). The XDC names the two balls from the FTDI chip's side, `uart_rxd_out` (D10) and `uart_txd_in` (A9).

Signal names the line and its direction as seen from the Raspberry Pi. FPGA Pin is the ball, Direction is as the FPGA sees it, and IO Standard is its electrical standard.

| Signal | FPGA Pin | Direction | IO Standard |
| --------------- | -------- | --------- | ----------- |
| TX (FPGA → RPi) | D10      | Output    | LVCMOS33    |
| RX (RPi → FPGA) | A9       | Input     | LVCMOS33    |

## DDR3 SDRAM

The memory has these properties, from the [LiteX platform file](https://github.com/litex-hub/litex-boards/blob/master/litex_boards/platforms/digilent_arty.py):

- Part: MT41K128M16JT-125 (Micron, 128M x 16-bit = 256 MB), from the 2018 manual; `mig.prj` selects MT41K128M16XX-15E
- Interface: 16-bit data bus (DQ[15:0]), 2 byte lanes (DM/DQS pairs)
- I/O Standard: SSTL135 (1.35V)
- FPGA I/O bank 34 has INTERNAL_VREF set to 0.675V

Signal is a DDR3 line or bus, FPGA Pins lists its balls in bit order, and IO Standard is its electrical standard. Digilent's `mig.prj` gives the same 48 balls and standards.

| Signal        | FPGA Pins                                 | IO Standard  |
| ------------- | ----------------------------------------- | ------------ |
| A[13:0]       | R2 M6 N4 T1 N6 R7 V6 U7 R8 V7 R6 U6 T6 T8 | SSTL135      |
| BA[2:0]       | R1 P4 P2                                  | SSTL135      |
| DQ[7:0]       | K5 L3 K3 L6 M3 M1 L4 M2                   | SSTL135      |
| DQ[15:8]      | V4 T5 U4 V5 V1 T3 U3 R3                   | SSTL135      |
| DQS_P[1:0]    | N2 U2                                     | DIFF_SSTL135 |
| DQS_N[1:0]    | N1 V2                                     | DIFF_SSTL135 |
| DM[1:0]       | L1 U1                                     | SSTL135      |
| CLK_P / CLK_N | U9 / V9                                   | DIFF_SSTL135 |
| CKE           | N5                                        | SSTL135      |
| ODT           | R5                                        | SSTL135      |
| CS_N          | U8                                        | SSTL135      |
| RAS_N         | P3                                        | SSTL135      |
| CAS_N         | M4                                        | SSTL135      |
| WE_N          | P5                                        | SSTL135      |
| RESET_N       | K6                                        | SSTL135      |

## MII Ethernet

The Arty's Ethernet PHY, a TI DP83848J (2018 manual, section 6), uses a standard MII (Media Independent Interface), supporting 10/100 Mbps. Every MII signal is LVCMOS33. The pins are from the [LiteX platform file](https://github.com/litex-hub/litex-boards/blob/master/litex_boards/platforms/digilent_arty.py), and Digilent's XDC `eth_*` lines give the same balls. The LiteX target drives ref_clk at 25 MHz.

Signal is the MII line, FPGA Pin is its ball, and Direction is as the FPGA sees it.

| Signal | FPGA Pin | Direction |
|--------|----------|-----------|
| ref_clk | G18 | Output (25 MHz) |
| tx_clk | H16 | Input |
| rx_clk | F15 | Input |
| rst_n | C16 | Output |
| mdio | K13 | Bidirectional |
| mdc | F16 | Output |
| rx_dv | G16 | Input |
| rx_er | C17 | Input |
| rx_data[3:0] | D18 E17 E18 G17 | Input |
| tx_en | H15 | Output |
| tx_data[3:0] | H14 J14 J13 H17 | Output |
| col | D17 | Input |
| crs | G14 | Input |

## PMOD connectors

The Arty A7 has four 12-pin PMOD connectors (JA through JD). Each provides 8 signal pins plus power (VCC) and ground (GND). All PMOD I/O use the LVCMOS33 (3.3V) standard.

### PMOD pin numbering

Pins 1-4 are the top row's signals and pins 7-10 the bottom row's; pins 5 and 11 are GND, and 6 and 12 are VCC. LiteX numbers the eight signals 0-7, where 0-3 are the top row and 4-7 the bottom row. The per-connector tables below use the physical numbering, as does the [PMOD interface specification](../../pmod/index.md). Seen from the front, pin 1 is at the right and VCC at the left, as Figure 16 of the 2018 manual draws it.

```text
A socket seen from the front, with the board below:
           ┌─────────────────────────────────────┐
Top row:   │ VCC6  GND5  Pin4  Pin3  Pin2  Pin1  │
Bottom row:│ VCC12 GND11 Pin10 Pin9  Pin8  Pin7  │
           └─────────────────────────────────────┘
```

:::{note}
**Corrected on 20 and 24 December 2026.** Until 20 December this drawing numbered the bottom row as pins 5 to 8.
Pins 7 to 10 are right, with GND on 11 and VCC on 12. Until 24 December it put pin 1 at the left; seen from the front,
pin 1 is at the right. Both faults date from 3 September 2026. Check any wiring taken from the old drawing against
[How to connect an Arty A7 to its Raspberry Pi](../setup/connect.md).
:::

### PMOD FPGA pin assignments

LiteX Index is the signal's number in LiteX, and each other column is the ball on that connector. The balls are from `_connectors` in the [LiteX platform file](https://github.com/litex-hub/litex-boards/blob/master/litex_boards/platforms/digilent_arty.py). Digilent's XDC gives the same balls, as `ja[0]` to `jd[7]`, all LVCMOS33. Table 4 of the 2018 manual gives the same balls.

| LiteX Index | PMODA (JA) | PMODB (JB) | PMODC (JC) | PMODD (JD) |
|-------------|-----------|-----------|-----------|-----------|
| 0 (top pin 1) | G13 | E15 | U12 | D4 |
| 1 (top pin 2) | B11 | E16 | V12 | D3 |
| 2 (top pin 3) | A11 | D15 | V10 | F4 |
| 3 (top pin 4) | D12 | C15 | V11 | F3 |
| 4 (bottom pin 7) | D13 | J17 | U14 | E2 |
| 5 (bottom pin 8) | B18 | J18 | V14 | D2 |
| 6 (bottom pin 9) | A18 | K15 | T13 | H2 |
| 7 (bottom pin 10) | K16 | J15 | U13 | G2 |

### PMODA

PMOD Pin is the physical pin number and Signal Index is the LiteX resource name. FPGA Pin is the ball, and IO Standard is its electrical standard. The GPIO loopback test uses PMODA (input) and PMODB (output).

| PMOD Pin | Signal Index | FPGA Pin | IO Standard |
| -------- | ------------ | -------- | ----------- |
| 1        | pmoda:0      | G13      | LVCMOS33    |
| 2        | pmoda:1      | B11      | LVCMOS33    |
| 3        | pmoda:2      | A11      | LVCMOS33    |
| 4        | pmoda:3      | D12      | LVCMOS33    |
| 7        | pmoda:4      | D13      | LVCMOS33    |
| 8        | pmoda:5      | B18      | LVCMOS33    |
| 9        | pmoda:6      | A18      | LVCMOS33    |
| 10       | pmoda:7      | K16      | LVCMOS33    |

### PMODB

The columns are as for PMODA.

| PMOD Pin | Signal Index | FPGA Pin | IO Standard |
| -------- | ------------ | -------- | ----------- |
| 1        | pmodb:0      | E15      | LVCMOS33    |
| 2        | pmodb:1      | E16      | LVCMOS33    |
| 3        | pmodb:2      | D15      | LVCMOS33    |
| 4        | pmodb:3      | C15      | LVCMOS33    |
| 7        | pmodb:4      | J17      | LVCMOS33    |
| 8        | pmodb:5      | J18      | LVCMOS33    |
| 9        | pmodb:6      | K15      | LVCMOS33    |
| 10       | pmodb:7      | J15      | LVCMOS33    |

### PMODC

The columns are as for PMODA, with one more. The FPGA Pin column is the documented order. The 2018 manual's Table 4, the XDC and LiteX all put U12 on pin 1. The column "The wiring test expects" gives the ball the `wiring` test expects there, from `identify_pmod_pins.py`. It differs on pins 1 and 2, as the pin-id scans read.

The scans that read these pins were of one Arty at PS1 (2026-03-17) and the four at Welland (2026-09-29). Pin 1 read V12 on all five, and pin 2 read U12 on three. At Welland pin 2 was on a GPIO that two HAT ports share, which the check leaves out.

The cause is not known, and [test-designs issue 247](https://github.com/fpgas-online/fpgas.online-test-designs/issues/247) holds what would settle it. A board is cabled pin 1 to pin 1 whichever source is right. The scan is on [Arty A7 wiring to a Raspberry Pi](../setup/wiring.md#hat-jc-to-arty-jc).

| PMOD Pin | Signal Index | FPGA Pin | IO Standard | The wiring test expects |
| --- | --- | --- | --- | --- |
| 1 | pmodc:0 | U12 | LVCMOS33 | **V12** |
| 2 | pmodc:1 | V12 | LVCMOS33 | **U12** |
| 3 | pmodc:2 | V10 | LVCMOS33 | V10 |
| 4 | pmodc:3 | V11 | LVCMOS33 | V11 |
| 7 | pmodc:4 | U14 | LVCMOS33 | U14 |
| 8 | pmodc:5 | V14 | LVCMOS33 | V14 |
| 9 | pmodc:6 | T13 | LVCMOS33 | T13 |
| 10 | pmodc:7 | U13 | LVCMOS33 | U13 |

### PMODD

The columns are as for PMODA. PMODD is not cabled to the HAT.

| PMOD Pin | Signal Index | FPGA Pin | IO Standard |
| -------- | ------------ | -------- | ----------- |
| 1        | pmodd:0      | D4       | LVCMOS33    |
| 2        | pmodd:1      | D3       | LVCMOS33    |
| 3        | pmodd:2      | F4       | LVCMOS33    |
| 4        | pmodd:3      | F3       | LVCMOS33    |
| 7        | pmodd:4      | E2       | LVCMOS33    |
| 8        | pmodd:5      | D2       | LVCMOS33    |
| 9        | pmodd:6      | H2       | LVCMOS33    |
| 10       | pmodd:7      | G2       | LVCMOS33    |

## SPI flash

The on-board SPI flash holds a bitstream across power cycles. Every line is LVCMOS33. Quad SPI (4x) mode is supported through the `spiflash4x` resource, and the bitstream configuration enables SPI_BUSWIDTH=4.

Signal is the flash line and FPGA Pin is its ball.

| Signal | FPGA Pin |
|--------|----------|
| CS_N | L13 |
| CLK | L16 |
| MOSI (DQ0) | K17 |
| MISO (DQ1) | K18 |
| WP (DQ2) | L14 |
| HOLD (DQ3) | M14 |

### Which flash part a board has

Digilent has fitted three 128 Mbit parts over the board's life, and they differ in software. The Arty A7 Reference Manual, section 5.2, gives the part by PCB revision and by a sticker with the part number. This table is from a later edition, which Digilent's website refused, so it is not sourced here. The 2018 manual and Digilent's board file name only the Micron part. Manufacturer and P/N name the part, PCB revision and sticker say which boards have it, and Package marking is what the chip shows.

| Manufacturer | P/N | PCB revision and sticker | Package marking |
|---|---|---|---|
| Micron | `N25Q128A13ESF40` | revision C or earlier, no sticker | none |
| Spansion/Infineon | `S25FL128SAG[M\|N]FI00` | after C and up to E with no sticker, or E or later with a sticker | `FL128SAIF00` |
| Spansion/Infineon | `S25FL127SABMFx00` | E or later with a sticker | `FL127SxF00` |

The S25FL128S answers JEDEC ID `0x012018`, and the S25FL127S is said to answer the same (not sourced; the fpgas.online openFPGALoader assumes it, below). If so, a JEDEC read tells the Micron part from the Spansion parts and no more. The two Spansion parts are told apart by the package marking or the sticker, read by eye. How to read the ID from the board is in the [test-designs Arty A7 page](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/docs/hardware/arty-a7.md#which-flash-part-a-board-has).

Upstream openFPGALoader's flash list gives `0x012018` for the S25FL128S and `0x20ba18` for the N25Q128. LiteSPI's module list gives the same two IDs and has no S25FL127S. The fpgas.online build of openFPGALoader names `0x012018` "S25FL128S/S25FL127S", as two parts that share the ID.

### Secondary SPI

There is also a secondary SPI resource, on Digilent's "SPI connector J6" (board file), "ChipKit SPI" in the XDC. Digilent's XDC gives the same balls, as `ck_sck`, `ck_ss`, `ck_mosi` and `ck_miso`. The columns are Signal, FPGA Pin and IO Standard.

| Signal | FPGA Pin | IO Standard |
| ------ | -------- | ----------- |
| clk    | F1       | LVCMOS33    |
| cs_n   | C1       | LVCMOS33    |
| mosi   | H1       | LVCMOS33    |
| miso   | G1       | LVCMOS33    |
