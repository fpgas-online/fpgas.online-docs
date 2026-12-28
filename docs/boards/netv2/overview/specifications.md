---
type: reference
owner: documentation maintainers
reader: someone looking up a figure or a pin of the NeTV2
review: 2027-06-23
---

# NeTV2 specifications

**You want to look up a figure or a pin of a NeTV2.**

The board as a whole is on [The NeTV2 board](board.md). The pins that go to the Raspberry Pi are on [NeTV2 wiring to a Raspberry Pi](../setup/wiring.md). Every FPGA pin here is a ball of the FGG484 package. Every pin table below matches LiteX's NeTV2 platform at commit dc89d11, the one test-designs' `uv.lock` pins.

## Key specifications

Parameter names a property of the board, Value gives it, and Source says where it is written. Sheet means a sheet of the maker's [schematic](https://github.com/AlphamaxMedia/netv2-mainboard/blob/3ec104df3c818e4047db3680e910a49be251559d/netv2mvp-pvt1.pdf), and LiteX means its [NeTV2 platform](https://github.com/litex-hub/litex-boards/blob/dc89d1177ca63d220e253d0c2f9970221e21378e/litex_boards/platforms/kosagi_netv2.py) at commit dc89d11.

| Parameter            | Value                                             | Source |
| -------------------- | ------------------------------------------------- | ------ |
| FPGA (default)       | Xilinx Artix-7 XC7A35T-FGG484-2                   | sheet 3, U10 "XC7A35T-2FGG484C" |
| FPGA (large variant) | Xilinx Artix-7 XC7A100T-FGG484-2                  | LiteX, variant `a7-100` |
| Package              | FGG484 (484-ball BGA)                             | sheet 3, the part number |
| System clock         | 50 MHz (pin J19, LVCMOS33)                        | sheet 3, U11F "50 MHz oscillator" on SYSCLK at J19; LiteX `clk50` |
| DDR3 SDRAM           | 512 MB (32-bit wide, 4 byte lanes)                | sheet 4, U10D and U11D, MT41J128M16HA-125 (128M x 16 each); LiteX `ddram` |
| Ethernet             | RMII PHY, 100Base-T (independent of host network) | sheet 6, KSZ8081RND; LiteX `eth`; test-designs `docs/hardware/netv2.md:275` at 59fc812 |
| HDMI                 | 2x HDMI In + 2x HDMI Out (TMDS_33); output 1 is a micro (Type D) socket, the others Type A | sheet 5, "HDMI-D connector - source" and three HDMI-A; LiteX |
| PCIe                 | x1 / x2 / x4                                      | sheet 5, P13H "PCIeX4"; LiteX `pcie_x1`, `pcie_x2`, `pcie_x4` |
| SD Card              | Micro-SD slot (SPI and 4-bit modes)               | sheet 6, CTFD001; the layout's J11E, "Captive Micro-SD card"; LiteX `spisdcard`, `sdcard` |
| SPI Flash            | Quad SPI, 8 MB (64 Mbit)                          | sheet 2, U10C W25Q64JVSSIM |
| User LEDs            | 6 (M21, N20, L21, AA21, R19, M16)                 | LiteX `user_led` |

## FPGA device variants

Variant is the name the pages and CI use, Device string is the Vivado part, and IDCODE is the part's code at version 0. The device strings are LiteX's, and the IDCODEs are in AMD UG470 v1.17, Table 1-1. A scan reads the version in the top digit, which varies: UG470 writes it as X. Both variants share the FGG484 package and identical pin assignments, so every table on this page applies to either. CI builds the bitstreams `*-netv2-a7-35t` and `*-netv2-a7-100t`.

`openFPGALoader --detect` prints the IDCODE without its leading zero and without its version ([the JTAG IDCODE](../../../verify/idcode-and-dna.md#the-jtag-idcode)).

| Variant  | Device string       | IDCODE       |
| -------- | ------------------- | ------------ |
| `a7-35`  | `xc7a35t-fgg484-2`  | `0x0362D093` |
| `a7-100` | `xc7a100t-fgg484-2` | `0x03631093` |

## Serial device by Raspberry Pi model

Raspberry Pi is the model and its configuration, from Raspberry Pi's documentation, "Primary and secondary UARTs" and "Linux device names". GPIO UART device is the kernel device that GPIO14 and GPIO15 appear as. Symlink is its stable name, and Reason says why.

| Raspberry Pi                      | GPIO UART device | Symlink        | Reason                                     |
| --------------------------------- | ---------------- | -------------- | ------------------------------------------ |
| Raspberry Pi 5                    | `/dev/ttyAMA0`   | none           | RP1 PL011 UART on GPIO14/15                |
| Raspberry Pi 3, Bluetooth enabled | `/dev/ttyS0`     | `/dev/serial0` | Mini UART (Bluetooth claims the PL011)     |
| Raspberry Pi 3B+, Bluetooth disabled | `/dev/ttyAMA0` | `/dev/serial0` | PL011 on GPIO14/15, free because Bluetooth is disabled |

## UART test parameters

Parameter is an option or setting of the UART test, and Value is what the NeTV2 uses (test-designs `test_uart.py` and `boards/netv2.py`). `/dev/ttyAMA0` is the device on a Raspberry Pi 5, and on a Raspberry Pi 3B+ with Bluetooth off. Change `--port` to match the host, for example `/dev/ttyS0` on a Raspberry Pi 3 with Bluetooth enabled.

| Parameter        | Value                                                                                |
| ---------------- | ------------------------------------------------------------------------------------ |
| Baud rate        | 115200                                                                               |
| Test args        | `--port /dev/ttyAMA0 --board netv2 --skip-banner`                                    |
| `--skip-banner`  | Skips the wait for the BIOS banner, "assume FPGA is already booted"                  |

## DDR3 SDRAM

512 MB DDR3 on a 32-bit wide bus, 4 byte lanes, at 1.5V. Signal names the DDR3 signal, FPGA pins lists its balls in bit order, and I/O standard is the Vivado standard.

| Signal        | FPGA Pins                                      | I/O Standard  |
| ------------- | ---------------------------------------------- | ------------- |
| A[13:0]       | U6 V4 W5 V5 AA1 Y2 AB1 AB3 AB2 Y3 W6 Y1 V2 AA3 | SSTL15_R      |
| BA[2:0]       | U5 W4 V7                                       | SSTL15_R      |
| DQ[7:0]       | C2 F1 B1 F3 A1 D2 B2 E2                        | SSTL15_R      |
| DQ[15:8]      | J5 H3 K1 H2 J1 G2 H5 G3                        | SSTL15_R      |
| DQ[23:16]     | N2 M6 P1 N5 P2 N4 R1 P6                        | SSTL15_R      |
| DQ[31:24]     | K3 M2 K4 M3 J6 L5 J4 K6                        | SSTL15_R      |
| DQS_P[3:0]    | E1 K2 P5 M1                                    | DIFF_SSTL15_R |
| DQS_N[3:0]    | D1 J2 P4 L1                                    | DIFF_SSTL15_R |
| DM[3:0]       | G1 H4 M5 L3                                    | SSTL15_R      |
| CLK_P / CLK_N | R3 / R2                                        | DIFF_SSTL15_R |
| CKE           | Y8                                             | SSTL15_R      |
| ODT           | W9                                             | SSTL15_R      |
| CS_N          | V9                                             | SSTL15_R      |
| RAS_N         | Y9                                             | SSTL15_R      |
| CAS_N         | Y7                                             | SSTL15_R      |
| WE_N          | V8                                             | SSTL15_R      |
| RESET_N       | AB5                                            | LVCMOS15      |

## PCIe

The NeTV2 supports PCIe x1, x2 and x4 configurations, which share the same clock and reset pins. Signal names the pin, FPGA pin(s) gives its balls, and Notes gives its standard or role.

| Signal        | FPGA Pin(s) | Notes           |
| ------------- | ----------- | --------------- |
| RST_N         | E18         | LVCMOS33        |
| CLK_P / CLK_N | F10 / E10   | Reference clock, MGTREFCLK1 (sheet 3) |

## PCIe lane assignments

Config is the link width and lane, and the four columns are the balls of that lane's receive and transmit pairs.

| Config    | RX_P | RX_N | TX_P | TX_N |
| --------- | ---- | ---- | ---- | ---- |
| x1 lane 0 | D11  | C11  | D5   | C5   |
| x2 lane 1 | B10  | A10  | B6   | A6   |
| x4 lane 2 | D9   | C9   | D7   | C7   |
| x4 lane 3 | B8   | A8   | B4   | A4   |

## PCIe detection on a Raspberry Pi 5

Parameter names what a Raspberry Pi 5 would read, and Value gives it for the NeTV2's one-lane test design ([`pcie_soc_netv2.py`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/d94e0fd85bced7d2a1bef62afa74d5779bc052fd/designs/pcie-enumeration/gateware/pcie_soc_netv2.py#L165-L175)). The device ID depends on the core: the two Yosys flows use the open-source `pcie_7x` core, whose ID is `7011` ([`pcie_7x.v`](https://github.com/regymm/pcie_7x/blob/fbf811181cb081dfc8196fd1c24890f13c99deef/src/pcie_7x.v#L11)). A pure Vivado build uses Xilinx's IP instead, and LitePCIe then sets 7020 plus the lane count, `7021` ([`s7pciephy.py`](https://github.com/enjoy-digital/litepcie/blob/aceef740dbfeae08c4349d2b497c917070d7bfe9/litepcie/phy/s7pciephy.py#L556)). CI builds the NeTV2's PCIe test bitstreams in the `yosys-nextpnr` flow only (`pcie-enumeration-build.yml` at test-designs 8ba6ac8, lines 107 and 163): expect `7011`. They are CI artifacts only: the NeTV2 packages install six other designs, none with PCIe (`verify/src/fpgas_online_verify/boards/netv2.py` at test-designs 59fc812, lines 62-81).

test-designs' `docs/toolchains/vivado.md` at 59fc812, line 194, also gives `7011` for the Yosys flows. `7011` is also the ID of the vendor's [XDMA sample image](../../acorn/which-one.md) on an Acorn, so the ID alone does not tell the two apart. Earlier on 24 December 2026 this page gave `7021`, from the LitePCIe line alone ([test-designs issue #440](https://github.com/fpgas-online/fpgas.online-test-designs/issues/440)). Only a Raspberry Pi 5 has PCIe to the NeTV2, and nobody has recorded a NeTV2 read on one. The FPGA enumerates only once a design with a PCIe endpoint is loaded.

| Parameter | Value                 |
| --------- | --------------------- |
| Vendor ID | `10ee` (Xilinx)       |
| Device ID | `7011` (a Vivado IP build: `7021`) |
| Link      | Gen2 x1               |
| Command   | `lspci -d 10ee:` |

## RMII Ethernet

The board has its own Ethernet PHY with an RMII interface, a 100Base-T connection independent of the Raspberry Pi's network. The RMII reference clock runs at 50 MHz on pin D17. Signal is the RMII signal, FPGA pin its ball, and I/O standard its Vivado standard.

| Signal       | FPGA Pin | I/O Standard |
| ------------ | -------- | ------------ |
| ref_clk      | D17      | LVCMOS33     |
| rst_n        | F16      | LVCMOS33     |
| rx_data[1:0] | A20 B18  | LVCMOS33     |
| crs_dv       | C20      | LVCMOS33     |
| tx_en        | A19      | LVCMOS33     |
| tx_data[1:0] | C18 C19  | LVCMOS33     |
| mdc          | F14      | LVCMOS33     |
| mdio         | F13      | LVCMOS33     |
| rx_er        | B20      | LVCMOS33     |
| int_n        | D21      | LVCMOS33     |

## HDMI input 0

The board has two HDMI inputs and two HDMI outputs, all with the TMDS_33 I/O standard. Signal is the HDMI signal pair, FPGA pins its positive and negative balls, and Notes says whether the pair is inverted.

| Signal            | FPGA Pins | Notes      |
| ----------------- | --------- | ---------- |
| CLK_P / CLK_N     | L19 / L20 | Inverted   |
| DATA0_P / DATA0_N | K21 / K22 | Inverted   |
| DATA1_P / DATA1_N | J20 / J21 | Inverted   |
| DATA2_P / DATA2_N | J22 / H22 | Inverted   |
| SCL / SDA         | T18 / V18 | DDC, the I2C lines: DDC_SCL_LV_N, DDC_SDA_LV_N (sheet 3) |

## HDMI input 1

Signal is the HDMI signal pair, FPGA pins its balls, and Notes says whether the pair is inverted.

| Signal            | FPGA Pins   | Notes        |
| ----------------- | ----------- | ------------ |
| CLK_P / CLK_N     | Y18 / Y19   | Inverted     |
| DATA0_P / DATA0_N | AA18 / AB18 | Not inverted |
| DATA1_P / DATA1_N | AA19 / AB20 | Inverted     |
| DATA2_P / DATA2_N | AB21 / AB22 | Inverted     |
| SCL / SDA         | W17 / R17   | SCL inverted |

## HDMI output 0

Signal is the HDMI signal pair, FPGA pins its balls, and Notes says whether the pair is inverted.

| Signal            | FPGA Pins | Notes    |
| ----------------- | --------- | -------- |
| CLK_P / CLK_N     | W19 / W20 | Inverted |
| DATA0_P / DATA0_N | W21 / W22 |          |
| DATA1_P / DATA1_N | U20 / V20 |          |
| DATA2_P / DATA2_N | T21 / U21 |          |

## HDMI output 1

Signal is the HDMI signal pair, FPGA pins its balls, and Notes says whether the pair is inverted.

| Signal            | FPGA Pins | Notes    |
| ----------------- | --------- | -------- |
| CLK_P / CLK_N     | G21 / G22 | Inverted |
| DATA0_P / DATA0_N | E22 / D22 | Inverted |
| DATA1_P / DATA1_N | C22 / B22 | Inverted |
| DATA2_P / DATA2_N | B21 / A21 | Inverted |

## SPI flash

The FPGA loads from the on-board quad SPI flash at power-up: sheet 3 straps its mode pins to Master SPI (UG470 Table 2-1). The `spiflash4x` pad group gives quad SPI mode. Signal is the flash signal, FPGA pin its ball, and I/O standard its Vivado standard.

| Signal     | FPGA Pin | I/O Standard |
| ---------- | -------- | ------------ |
| CS_N       | T19      | LVCMOS33     |
| MOSI (DQ0) | P22      | LVCMOS33     |
| MISO (DQ1) | R22      | LVCMOS33     |
| VPP (DQ2)  | P21      | LVCMOS33     |
| HOLD (DQ3) | R21      | LVCMOS33     |

## SD card in SPI mode

The micro-SD slot works in SPI mode or in 4-bit mode. The two modes share the clock pin and use the data pins differently. Signal is the SD signal and FPGA pin its ball.

| Signal | FPGA Pin       |
| ------ | -------------- |
| CLK    | K18            |
| CS_N   | M13            |
| MOSI   | L13 (PULLUP)   |
| MISO   | L15 (PULLUP)   |

## SD card in 4-bit mode

Signal is the SD signal and FPGA pin its ball or balls.

| Signal    | FPGA Pin                     |
| --------- | ---------------------------- |
| CLK       | K18                          |
| CMD       | L13 (PULLUP)                 |
| DATA[3:0] | L15 L16 K14 M13 (PULLUP)     |

## User LEDs

LED is the LED's number, FPGA pin its ball, and I/O standard its Vivado standard.

| LED | FPGA Pin | I/O Standard |
| --- | -------- | ------------ |
| 0   | M21      | LVCMOS33     |
| 1   | N20      | LVCMOS33     |
| 2   | L21      | LVCMOS33     |
| 3   | AA21     | LVCMOS33     |
| 4   | R19      | LVCMOS33     |
| 5   | M16      | LVCMOS33     |

## LiteX integration

Property names a LiteX setting of the board, and Value gives it.

| Property        | Value                                                  |
| --------------- | ------------------------------------------------------ |
| Platform module | `litex_boards.platforms.kosagi_netv2`                  |
| Target module   | `litex_boards.targets.kosagi_netv2`                    |
| Default clock   | `clk50` (50 MHz, pin J19)                              |
| Programmer      | `create_programmer()`: OpenOCD with `openocd_netv2_rpi.cfg` (the default), or openFPGALoader with `digilent_hs2`. fpgas.online loads it its own way: [Programming](programming.md) |
| Toolchain       | Vivado (proprietary), or the open-source f4pga, yosys+nextpnr or openxc7 (LiteX's `xilinx/platform.py`) |
