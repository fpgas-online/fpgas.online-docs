---
type: reference
owner: documentation maintainers
reader: someone looking up which Arty A7 signal goes to which Raspberry Pi port or pin
review: 2026-11-10
---

# Arty A7 wiring to a Raspberry Pi

**You have an Arty A7 on a Raspberry Pi and want to know what connects them.** One USB cable carries JTAG and the console. On a host fitted with a PMOD HAT, three ribbon cables also run from the HAT to the Arty. How to plug them, and what gives the board its power, is on [How to connect an Arty A7 to its Raspberry Pi](connect.md). The FPGA pins of each connector are on [Arty A7 specifications](../overview/specifications.md).

**Before rewiring:** look into an Arty socket with its board below: pin 1 is at the right of the top row, VCC at the left. Each ribbon joins pin 1 to pin 1: HAT JA to Arty JA, JB to JB and JC to JC. On Arty JC the maker's documents put U12 on pin 1, but the wiring test expects V12, as every scan read. The cause is not known. If only HAT JC pins 1 and 2 fail, reading U12 and V12, report it on [test-designs issue 247](https://github.com/fpgas-online/fpgas.online-test-designs/issues/247) instead of plugging again.

## The USB cable

The Arty has an on-board FTDI FT2232H that provides both JTAG and UART over a single USB connection. Parameter names a property of the JTAG channel and Value gives it.

| Parameter      | Value                                               |
| -------------- | --------------------------------------------------- |
| Interface      | USB JTAG (FTDI FT2232H, channel A)                  |
| Tool           | `openFPGALoader -b arty <bitstream>`                |
| USB device     | Appears as two `/dev/ttyUSB*` devices (JTAG + UART) |
| Bitstream type | `.bit` (volatile SRAM load)                         |

### The UART channel

The FPGA's UART reaches the host through the FTDI FT2232H (channel B) as a USB serial device. The FPGA-side pins are under Serial (UART) on [Arty A7 specifications](../overview/specifications.md#serial-uart). Parameter names a host-side setting and Value gives it.

| Parameter    | Value                              |
| ------------ | ---------------------------------- |
| RPi device   | `/dev/ttyUSB1` (channel B of FTDI) |
| Baud rate    | 115200                             |
| Flow control | None                               |
| Test args    | `--port /dev/ttyUSB1 --board arty` |

`/dev/ttyUSB0` is the JTAG channel and `/dev/ttyUSB1` is the UART channel.

## The Ethernet adapter

The Ethernet test uses a USB Ethernet adapter on the Raspberry Pi connected to the Arty's RJ45 jack. The test takes the one adapter that the Pi does not use itself, and fails when there is none or more than one.

The built-in Ethernet port of a Raspberry Pi 4 or 5 never counts as an adapter. That of a Raspberry Pi 3B+ is on USB inside the Pi. It counts whenever the Pi does not use it for its own network. A 3B+ on Wi-Fi with the adapter plugged in therefore has two, and the test fails.

The MII pins are on [Arty A7 specifications](../overview/specifications.md#mii-ethernet).

## PMOD cables

The Raspberry Pi side of these cables is on [RPi GPIO to PMOD pin mapping](../../pmod/rpi-hat.md#rpi-gpio-to-pmod-pin-mapping). It covers the HAT ports JA ([Type 2 (SPI)](../../pmod/index.md#type-2--spi-6-pin), CE0), JB ([Type 2 (SPI)](../../pmod/index.md#type-2--spi-6-pin), CE1) and JC ([Type 3 (UART)](../../pmod/index.md#type-3--uart-6-pin)). It also gives the GPIO each pin lands on and the Raspberry Pi GPIOs no port uses.

The cabling found on other boards differs from these tables: [test-designs issue #58](https://github.com/fpgas-online/fpgas.online-test-designs/issues/58) holds that survey. The ribbon cables in these tables connect straight through: **HAT JA to Arty JA**, **HAT JB to Arty JB** and **HAT JC to Arty JC**. Arty JD is not connected, because the HAT has only 3 ports. Pins 6 and 12 of each port, the 3.3 V of each board, [stay free](connect.md#power). The routing was read with the [`pmod-pin-id` design](../../pin-id.md), which sends each FPGA pin's ball name as 1200-baud UART on every PMOD pin.

Each table below has one row per HAT pin, and the column "RPi GPIO" gives the Raspberry Pi GPIO the pin lands on. "Digilent's order" gives the ball that the 2018 manual's Table 4 and Digilent's XDC put on that Arty pin. "The check expects" gives the ball in the wiring test's map, `BOARDS["arty"]` in test-designs' `identify_pmod_pins.py`. "Scanned FPGA Pin" gives the ball the scan read there. The columns differ only on the shared pins and on [Arty JC pins 1 and 2](#hat-jc-to-arty-jc).

Nothing in these tables has to be set: the `wiring` test of the [check](packages.md) reads the cables and compares them with its map. It leaves pins 2 to 4 of HAT JA and JB untested, as the tables mark. When it fails, the last section of this page says what its line means.

### HAT JA to Arty JA

| HAT Pin | RPi GPIO | Digilent's order (Arty JA) | The check expects | Scanned FPGA Pin |
| --- | --- | --- | --- | --- |
| 1 | GPIO8 | G13 | G13 | G13 |
| 2 | GPIO10 | B11 | not tested (shared\*) | E16 |
| 3 | GPIO9 | A11 | not tested (shared\*) | D15 |
| 4 | GPIO11 | D12 | not tested (shared\*) | C15 |
| 7 | GPIO19 | D13 | D13 | D13 |
| 8 | GPIO21 | B18 | B18 | B18 |
| 9 | GPIO20 | A18 | A18 | A18 |
| 10 | GPIO18 | K16 | K16 | K16 |

(\*) Pins 2-4 share GPIOs with JB pins 2-4. Both cables drive the same GPIO lines, and whichever wins is read: the scan in this table read Arty JB's balls (E16, D15, C15). The check leaves pins 2-4 of both HAT JA and HAT JB untested.

### HAT JB to Arty JB

The check tests pins 1 and 7-10. Pins 2-4 share GPIOs with HAT JA pins 2-4 (\*), so the check leaves them untested.

| HAT Pin | RPi GPIO | Digilent's order (Arty JB) | The check expects | Scanned FPGA Pin |
| --- | --- | --- | --- | --- |
| 1 | GPIO7 | E15 | E15 | E15 |
| 2 | GPIO10 | E16 | not tested (shared\*) | E16 |
| 3 | GPIO9 | D15 | not tested (shared\*) | D15 |
| 4 | GPIO11 | C15 | not tested (shared\*) | C15 |
| 7 | GPIO26 | J17 | J17 | J17 |
| 8 | GPIO13 | J18 | J18 | J18 |
| 9 | GPIO3 | K15 | K15 | K15 |
| 10 | GPIO2 | J15 | J15 | J15 |

### HAT JC to Arty JC

On pins 1 and 2 the check expects the reverse of Digilent's order. Pin 1 read V12 on all five Artys scanned there, at two sites. Pin 2 read U12 on three of them. The cause is not known, but it is not one faulty cable.

| HAT Pin | RPi GPIO | Digilent's order (Arty JC) | The check expects | Scanned FPGA Pin |
| --- | --- | --- | --- | --- |
| 1 | GPIO16 | U12 | **V12** | V12 |
| 2 | GPIO14 | V12 | **U12** | U12 |
| 3 | GPIO15 | V10 | V10 | V10 |
| 4 | GPIO17 | V11 | V11 | V11 |
| 7 | GPIO4 | U14 | U14 | U14 |
| 8 | GPIO12 | V14 | V14 | V14 |
| 9 | GPIO5 | T13 | T13 | T13 |
| 10 | GPIO6 | U13 | U13 | U13 |

The pin-id scan reads V12 on HAT JC pin 1 (GPIO16) and U12 on HAT JC pin 2 (GPIO14). The check expects V12 and then U12 on these two pins. The Scanned column is from test-designs' `docs/hardware/arty-a7-pin-mapping.md`, and on every other JC pin it agrees with Digilent's order. A second Arty at PS1 read nothing on these two pins.

The scans were of one Arty at PS1 (2026-03-17) and the four at Welland (2026-09-29), and pin 1 read V12 on all five. At Welland Arty JC was cabled to HAT JA, so its pin 2 landed on GPIO10, which HAT JB shares. There pin 2 read U12 on two of the four Welland Artys, and a ball on no Pmod on the other two. The check leaves GPIO10 out, so on a board cabled this way it does not test that wire. A rescan of the four with HAT JB's cable unplugged would settle pin 2, as the Arty design sends on both shared ports at once.

## What the wiring test says when a ribbon is wrong

The check's line for the `wiring` test gives its reason, as in this example:

```text
13/18 pins match: HAT JA reads Arty JA, HAT JB reads Arty JB, HAT JC reads Arty JC (no signal on HAT JA.1, HAT JA.7)
```

For each HAT port it names the Arty connector its wires come from, and it lists the HAT pins that heard nothing. `sudo fpgas-arty-debug test wiring`, from the package `fpgas-online-arty-debug`, prints the whole test. Its table has one row per pin, with the ball expected and the ball read.

The table below comes from the test's code, not from a board. The test's own functions, `evaluate_board` and `routing` in `identify_pmod_pins.py` at test-designs `d94e0fd`, were run on each miscabling of a ten-wire ribbon. None of these readings has been seen on a board. X is the HAT port, and "Arty pin 7's ball" is the ball that the column "The check expects" gives for Arty pin 7. On HAT JA and JB the check does not test pins 2 to 4, so it says nothing about them there.

| What is wrong | The reason says | The test's rows show | What to change |
|---|---|---|---|
| Two ribbons are in each other's ports, such as JA and JC | `HAT JA reads Arty JC, HAT JB reads Arty JB, HAT JC reads Arty JA` | Each tested pin of the two ports has the other connector's ball | Swap the two ribbons at one end |
| All three ribbons are moved round | Each HAT port reads another Arty connector | Each tested pin has another connector's ball | Plug each ribbon into the Arty connector of its HAT port's name |
| A ribbon is on Arty JD | `HAT JC reads Arty JD`, if it is HAT JC's ribbon | Arty JD's balls (D4, D3, F4, F3, E2, D2, H2, G2) on the tested pins | Move it from JD to the Arty connector the line leaves out |
| A ribbon is missing | `HAT JB reads nothing (no signal on HAT JB.1, …)` | `(none)` on each pin of that port | Plug it in at both ends |
| A plug is not pushed home | Not worked out: some pins may read nothing, or garbled | Some pins `(none)` or garbled | With both boards off, push it home |
| The two rows of one plug change places | `HAT X reads Arty X`, with no pin silent | X.1 has Arty pin 7's ball, X.7 pin 1's, and X.8 to X.10 pins 2 to 4's | Plug that ribbon again, pin 1 to pin 1 |
| One plug is turned half a turn | `HAT X reads Arty X (no signal on HAT X.1, HAT X.7)` | X.8, X.9 and X.10 have Arty pins 4, 3 and 2's balls | Plug that ribbon again, pin 1 to pin 1 |
| One plug has its columns in reverse order | `HAT X reads Arty X (no signal on HAT X.1, HAT X.7)` | X.9 matches, X.8 has Arty pin 10's ball and X.10 pin 8's | Plug that ribbon again, pin 1 to pin 1 |
| One plug is one column off, so each HAT pin reads the Arty pin one lower | `HAT X reads Arty X (no signal on HAT X.1, HAT X.7)` | X.8, X.9 and X.10 have Arty pins 7, 8 and 9's balls | Plug that ribbon again, pin 1 to pin 1 |
| One plug is one column off the other way, so each HAT pin reads the Arty pin one higher | `HAT X reads Arty X (no signal on HAT X.10)`, and on JC also `HAT JC.4` | X.1 has Arty pin 2's ball, and X.7 to X.9 have pins 8 to 10's | Plug that ribbon again, pin 1 to pin 1 |
| One plug is one row off, so the HAT's top row reads the Arty's bottom row | `HAT X reads Arty X (no signal on HAT X.7, HAT X.8, HAT X.9, HAT X.10)` | X.1 has Arty pin 7's ball | Plug that ribbon again, pin 1 to pin 1 |
| One plug is one row off the other way, so the HAT's bottom row reads the Arty's top row | `HAT X reads Arty X (no signal on HAT X.1)`, and on JC also `HAT JC.2, HAT JC.3, HAT JC.4` | X.7 to X.10 have Arty pins 1 to 4's balls | Plug that ribbon again, pin 1 to pin 1 |
| Perhaps nothing: HAT JC pins 1 and 2 read in Digilent's order | `16/18 pins match: HAT JA reads Arty JA, HAT JB reads Arty JB, HAT JC reads Arty JC` | Only JC.1 (U12) and JC.2 (V12) fail | Do not plug again: report it, with the Arty's label, on test-designs issue 247 |

Three faults give the same reason: a turned plug, reversed columns, and a plug one column off with each HAT pin one lower. The test's rows tell them apart, and each is fixed the same way. The reason alone cannot tell them apart; test-designs issue 443 proposes that it should. A plug one column off can join a board's 3.3 V pin to ground, and then the line may differ or not come. Switch both boards off before you plug again, and find pin 1 at each end as [the connect page](connect.md#the-three-ribbons) says.
