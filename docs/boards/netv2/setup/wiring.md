---
type: reference
owner: documentation maintainers
reader: someone wiring or debugging a NeTV2 on a Pi
review: 2026-11-10
---

# NeTV2 wiring to a Raspberry Pi

**You want to know which NeTV2 signal goes to which Raspberry Pi pin.**

The NeTV2's 20-pin socket goes on pins 1 to 20 of the Pi's 40-pin header, so these connections are direct GPIO wires. Sheets 2 and 3 of the schematic put no buffer or series part on them. The board's own pins are on [NeTV2 specifications](../overview/specifications.md).

## JTAG

JTAG signal is the NeTV2's signal, RPi GPIO and RPi header pin are where it lands, and Direction is seen from the Pi. The mapping comes from the NeTV2 MVP scripts' [alphamax-rpi OpenOCD configuration](https://github.com/alphamaxmedia/netv2mvp-scripts/blob/7da9a5246fbe/alphamax-rpi.cfg). openFPGALoader's `--pins` order is TDI:TDO:TCK:TMS, so these pins are `--pins 27:22:4:17`. That configuration sets `reset_config none`, so OpenOCD does not drive SRST, and test-designs' `boards/netv2.py` does not use GPIO24.

| JTAG Signal | RPi GPIO | RPi Header Pin | Direction (from RPi) |
| ----------- | -------- | -------------- | -------------------- |
| TCK         | GPIO4    | Pin 7          | Output               |
| TMS         | GPIO17   | Pin 11         | Output               |
| TDI         | GPIO27   | Pin 13         | Output               |
| TDO         | GPIO22   | Pin 15         | Input                |
| SRST        | GPIO24   | Pin 18         | Output               |

## Primary UART

Signal is the NeTV2's serial signal, FPGA pin its ball, and RPi GPIO and RPi header pin the Pi's side. Both FPGA pins are LVCMOS33 in LiteX's `kosagi_netv2.py` platform. The FPGA's TX connects to the Pi's RX (GPIO15) and the FPGA's RX to the Pi's TX (GPIO14). The Pi's device for this port is in [Serial device by Raspberry Pi model](../overview/specifications.md#serial-device-by-raspberry-pi-model).

| Board | Signal  | FPGA Pin | RPi GPIO     | RPi Header Pin |
| ----- | ------- | -------- | ------------ | -------------- |
| NeTV2 | FPGA TX | E14      | GPIO15 (RXD) | Pin 10         |
| NeTV2 | FPGA RX | E13      | GPIO14 (TXD) | Pin 8          |

## Other pins of the header

Signal is a short name for the net on the NeTV2's [schematic](https://github.com/AlphamaxMedia/netv2-mainboard/blob/3ec104df3c818e4047db3680e910a49be251559d/netv2mvp-pvt1.pdf), and FPGA pin is its ball on sheet 3. RPi GPIO and RPi header pin are where it lands, through the socket P11C on sheet 2. The nets are FPGA_DONE, FPGA_INIT, MCU_INT0 and MCU_INT1, and INIT_B is the FPGA ball's name. SRST in the JTAG table is the FPGA's PROGRAM_B.

| Signal | FPGA Pin | RPi GPIO | RPi Header Pin |
| ------ | -------- | -------- | -------------- |
| DONE   | G11      | GPIO18   | Pin 12         |
| INIT_B | U12      | GPIO23   | Pin 16         |
| INT0   | D15      | GPIO2    | Pin 3          |
| INT1   | G13      | GPIO3    | Pin 5          |
| 5 V    |          |          | Pins 2 and 4   |
| Ground |          |          | Pins 6, 9, 14 and 20 |

Pins 1, 17 and 19 have no connection on the NeTV2. Pins 21 to 40 are beyond its socket. The JTAG and serial pins above also agree with P11C.

These are the Pi's pin numbers. **The numbers printed on the NeTV2 beside its socket are others.** In each pair the two change places: its 1 is the Pi's 2, and its 2 is the Pi's 1. Sheet 2 numbers P11C the same way, with the note "mirrored pinout because connector faces \*down\* on FPGA board". [The NeTV2 board](../overview/board.md) shows where the Pi lies under it.

The NeTV2 makes its 5 V itself, from its power socket or the PCIe slot. That is from the maker's schematic, sheets 1 and 5; we have not traced it. The Pi's 5 V pins, 2 and 4, are on the NeTV2's 5 V net, P5.0V, through P11C's pins 1 and 3. A NeTV2 with power therefore feeds the Pi, and a Pi with power feeds the NeTV2's 5 V. Only one of them may have a supply connected ([Power: one supply, never two](put-on-pi.md#power-one-supply-never-two)).

## Secondary UART on the PCIe hax pins

Signal is the serial signal, FPGA pin its ball, and PCIe hax pin the auxiliary pin on the PCIe connector that carries it. Both FPGA pins are in bank 16, which sheet 3 supplies from 3.3 V. These pins give a second serial channel. Which of the two is TX is in test-designs' notes only (not sourced).

On a Raspberry Pi 5 they are reachable over the PCIe connector (not sourced). They are also on the board's 3-pin header P15H: pin 1 is ground, pin 2 hax7 and pin 3 hax8. Sheet 5 marks P15H "DNP", not fitted, so a board may have only its holes.

| Signal | FPGA Pin | PCIe Hax Pin |
| ------ | -------- | ------------ |
| TX     | B17      | hax7         |
| RX     | A18      | hax8         |

## GPIO loopback

Drive RPi GPIO is the Pi pin that drives the FPGA input, and Read RPi GPIO is the Pi pin that reads the FPGA output. The loopback uses the same FPGA pins as the primary UART: a 1-bit loopback through GPIO14 and GPIO15. **The FPGA inverts it**, so GPIO15 reads the opposite of GPIO14 (`gpio_loopback_netv2.py` in the test designs).

| Drive RPi GPIO | FPGA Pin (Input) | Read RPi GPIO | FPGA Pin (Output) |
| -------------- | ---------------- | ------------- | ----------------- |
| GPIO14         | E13              | GPIO15        | E14               |
