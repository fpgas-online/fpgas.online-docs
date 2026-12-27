---
type: reference
owner: documentation maintainers
reader: someone looking up a figure or a pin of the Acorn card
review: 2026-11-10
---

# Acorn specifications

This page lists the figures and FPGA pins of the Acorn: FPGA, PCIe interface, clock, LEDs, serial pins, flash and
memory. It does not describe the card as a whole: that is [The Acorn card](card.md).

:::{admonition} Figure to come
:class: placeholder

Each part in its own crop of the whole-card picture: the LEDs, the flash chip, the DDR3 and the two connectors. Tracked in [docs issue #121](https://github.com/fpgas-online/fpgas.online-docs/issues/121).
:::

## Key specifications

Parameter names a property, Value is its figure for the CLE-215+, and Source is where the figure comes from.
DS180 is AMD's [7 Series overview](https://docs.amd.com/v/u/en-US/ds180_7Series_Overview) v2.6.1, and DS181 the
[Artix-7 data sheet](https://docs.amd.com/v/u/en-US/ds181_Artix_7_Data_Sheet) v1.27.1. The platform file is LiteX's
[`sqrl_acorn.py`](https://github.com/litex-hub/litex-boards/blob/51a4f958a7c8e8504650624b6c0426128de584a8/litex_boards/platforms/sqrl_acorn.py), the SoC is our [`acorn_pcie_soc.py`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/810c783/designs/acorn-pcie/gateware/acorn_pcie_soc.py), and the README is
[RHS Research's](https://github.com/RHSResearchLLC/NiteFury-and-LiteFury/blob/6d1b8512f74c2faecec00a25a1cbf362eee2bf72/README.md), for the NiteFury, which the platform file (lines 11-12) calls the CLE-215's equivalent. The other cards are in [Acorn variants](../which-one.md#compatible-boards).

| Parameter        | Value | Source |
| ---------------- | ----- | ------ |
| FPGA             | Xilinx Artix-7 XC7A200T-FBG484-3 | platform file, line 175 |
| Package          | FBG484 (484-ball BGA) | platform file, line 175, the part name |
| Logic cells      | 215,360 | DS180 table 4 |
| CLB flip-flops   | 269,200 (33,650 slices of eight) | DS180 table 4 |
| DSP slices       | 740 | DS180 table 4 |
| Block RAM        | 13,140 Kb | DS180 table 4 |
| GTP transceivers | 4 (up to 6.6 Gb/s each) | DS180 table 5; DS181 table 52, speed grade -3 in an FB package |
| DDR3 SDRAM       | 1 GiB (one MT41K512M16, 16-bit) | SoC lines 117-118; LiteDRAM's geometry for the part, 8 banks of 65,536 rows of 1,024 columns |
| SPI Flash        | Spansion S25FL256S (256 Mbit, quad SPI) | read from the card at welland: JEDEC ID `0x010219`, family `0x80`; 32 MiB factory images |
| Flash layout     | multiboot: a fallback image at `0x0` that loads the operational one at `0x400000` | platform file, lines 197-209 |
| PCIe             | Gen2 x4 (M.2 M-key) | README line 11 for Gen2 x4; M-key: test-designs `docs/wiring/acorn/wiring.toml`, line 70 |
| Form factor      | M.2 2280 | README line 17: 22 x 80 mm |
| Power            | Via the M.2 slot (3.3 V) | the NiteFury schematic, pages 2 and 8, as [Power for an Acorn](../setup/power.md) says |
| Process          | 28 nm HPL | DS180, the first paragraph |

## PCIe interface

Parameter names a property, Value is what the card or the host shows for it, and Source is where that comes from.

| Parameter | Value | Source |
| --------- | ----- | ------ |
| Link | Gen2 x4 (4-lane GTP transceivers) | README line 11 |
| Connector | M.2 M-key | test-designs `docs/wiring/acorn/wiring.toml`, line 70 |
| Reference clock | Differential (FPGA pins F6/E6) | SoC lines 107-108 |
| Reset | LVCMOS33 (FPGA pin J1, internal pull-up) | SoC line 106 |
| Vendor:Device, CLE-215+ factory (mining) firmware | `1e24:021f` (Squirrels Research Labs "Acorn CLE-215+") | seen at welland, SoC lines 93-99; the name from `pci.ids` |
| Vendor:Device, CLE-101 factory firmware | `1e24:0101` | seen on a CLE-101, SoC lines 93-99; `pci.ids` names it "Acorn CLE-101" |
| Vendor:Device, vendor (RHS Research) XDMA sample image | `10ee:7011` (Xilinx) | RHS Research's [LiteFury sample `Top.bd`](https://github.com/RHSResearchLLC/NiteFury-and-LiteFury/blob/6d1b8512f74c2faecec00a25a1cbf362eee2bf72/Sample-Projects/Project-0/FPGA/LiteFury/project/project.srcs/sources_1/bd/Top/Top.bd#L1812-L1837) at 6d1b851, lines 1812-1837 |
| Vendor:Device, the fpgas.online SoC (built with Vivado and Xilinx's PCIe IP) | `10ee:7021` | SoC line 93; `lspci` on a welland Pi 5 |
| Vendor:Device, test-designs' `pcie-enumeration` Acorn builds (the open-source `pcie_7x` core) | `10ee:7011` | test-designs `docs/toolchains/vivado.md` at 59fc812, line 194; CI builds them in the `yosys-nextpnr` flow only, and the Acorn packages do not install them (`packaging/debs/build_debs.py` at 59fc812, lines 11-12); not read on a card |
| PCIe bus address on a Raspberry Pi 5 | `0001:01:00.0` | `lspci` on a welland Pi 5 |
| PCIe bus address of the RP1 south bridge on a Raspberry Pi 5 | `0002:01:00.0` | `lspci` on a welland Pi 5; the Pi 5 device tree puts RP1 on `pcie2`, domain 2 |

## Clock

Signal names the clock, FPGA Pins are its balls, Standard is its I/O standard, Frequency its rate.

| Signal         | FPGA Pins | Standard    | Frequency |
| -------------- | --------- | ----------- | --------- |
| System clock   | J19 / H19 | DIFF_SSTL15 | 200 MHz   |
| PCIe ref clock | F6 / E6   | —           | 100 MHz, the rate LiteX's PCIe PHY is built for |

The balls are from litex-boards' `sqrl_acorn.py`, and the rate is the default of litepcie's `S7PCIEPHY`, at the commits fpgas.online-test-designs pins.

## User LEDs

LED is the LED's number and FPGA Pin the ball that drives it.

| LED | FPGA Pin |
| --- | -------- |
| 0   | G3       |
| 1   | H3       |
| 2   | G4       |
| 3   | H4       |

## Serial (UART)

Signal is the line on the P2 connector and FPGA Pin the ball behind it.

| Signal | FPGA Pin |
| ------ | -------- |
| RX     | J2       |
| TX     | K2       |

## SPI Flash

Signal is the flash line and FPGA Pin the ball behind it.

| Signal | FPGA Pin |
| ------ | -------- |
| CS_n   | T19      |
| MOSI   | P22      |
| MISO   | R22      |
| WP     | P21      |
| HOLD   | R21      |

## DDR3 SDRAM

Parameter names a property of the memory, Value is its figure, and Source is where it comes from.

| Parameter | Value | Source |
| --------- | ----- | ------ |
| Part | MT41K512M16 (x16) | SoC lines 117-118 |
| Capacity | 1 GiB | LiteDRAM's geometry for the part: 8 x 65,536 x 1,024 x 16 bits |
| Data width | 16 bits, two byte lanes | platform file, DQ0 to DQ15 and DQS0, DQS1 |
| PHY | 7-series DDR PHY (A7DDRPHY) | SoC line 243 |
| Rate in the fpgas.online Acorn design | 800 MT/s | SoC lines 145 and 183: a 400 MHz memory clock, two transfers each |

Signal is the DDR3 line and FPGA pins are the balls behind it. They run from the lowest bit to the highest, as in the LiteX
platform file `sqrl_acorn.py`.

| Signal       | FPGA pins |
| ------------ | --------- |
| A0 to A15    | M15 L21 M16 L18 K21 M18 M21 N20 M20 N19 J21 M22 K22 N18 N22 J22 |
| BA0 to BA2   | L19 J20 L20 |
| DQ0 to DQ7   | D19 B20 E19 A20 F19 C19 F20 C18 |
| DQ8 to DQ15  | E22 G21 D20 E21 C22 D21 B22 D22 |
| DM0, DM1     | A19 G22 |
| DQS_P0, DQS_P1 | F18 B21 |
| DQS_N0, DQS_N1 | E18 A21 |
| CLK_P / CLK_N | K17 / J17 |
| CKE          | H22 |
| ODT          | K19 |
| RAS_N        | H20 |
| CAS_N        | K18 |
| WE_N         | L16 |
| RESET_N      | K16 (LVCMOS15) |
| CS_N         | none in the platform file |

Lines is the group of DDR3 lines and I/O standard the standard they use.

| Lines                              | I/O standard |
| ---------------------------------- | ------------ |
| Every line except RESET_N, DQS and the clock pairs | SSTL15 |
| DQS and clock pairs                | DIFF_SSTL15  |
| RESET_N                            | LVCMOS15     |
