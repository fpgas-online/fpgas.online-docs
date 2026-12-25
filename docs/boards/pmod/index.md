---
type: reference
owner: documentation maintainers
reader: someone looking up a PMOD connector type, its pins or its electrical figures
review: 2026-11-10
---

# PMOD interface

**The PMOD (Peripheral Module) interface is Digilent's standard for connecting peripheral modules to FPGA and microcontroller host boards**. This page is the reference for the standard PMOD connector types, their pins and the extended I2C interface. It follows the [Digilent PMOD Interface Specification 1.3.1](https://digilent.com/reference/_media/reference/pmod/pmod-interface-specification-1_3_1.pdf) and does not cover the pins of any one board. Digilent lists its modules at `digilent.com/reference/pmod/start`.

## Physical Connectors

PMOD connectors use standard 100 mil (2.54 mm) pitch pin headers in two widths.

### Single Width (6-pin, 1×6)

A single width connector has 4 signal pins, 1 GND and 1 VCC. The Function column names what each pin carries.

```text
A host's socket, seen from the front, with the host board below:

  ┌───┬───┬───┬───┬───┬───┐
  │ 6 │ 5 │ 4 │ 3 │ 2 │ 1 │
  └───┴───┴───┴───┴───┴───┘
   VCC GND IO  IO  IO  IO
```

Pin 1 is at the right and VCC at the left. The Arty A7's manual draws a host's socket the same way (section 10, Figure 16). The pins are 0.10" (2.54 mm) apart, and Figures 1 and 3 of the specification give the other dimensions.

| Pin | Function   |
| --- | ---------- |
| 1   | Signal I/O |
| 2   | Signal I/O |
| 3   | Signal I/O |
| 4   | Signal I/O |
| 5   | GND        |
| 6   | VCC        |

### Double Width (12-pin, 2×6)

A double width connector has 8 signal pins, 2 GND and 2 VCC, and its top row (pins 1-6) matches the single width pinout. The two Pin and Function column pairs are the top and bottom rows.

```text
A host's socket, seen from the front, with the host board below:

  ┌───┬───┬───┬───┬───┬───┐
  │ 6 │ 5 │ 4 │ 3 │ 2 │ 1 │  (top row)
  ├───┼───┼───┼───┼───┼───┤
  │12 │11 │10 │ 9 │ 8 │ 7 │  (bottom row, nearer the board)
  └───┴───┴───┴───┴───┴───┘
   VCC GND IO  IO  IO  IO   (both rows)
```

Pin 1 is at the right of the top row, above pin 7, and VCC is at the left. The Arty A7's manual draws a host's socket the same way (section 10, Figure 16). A module's male connector is numbered as the mirror image (section 4, Figure 2).

:::{note}
**Corrected on 24 December 2026.** Until then, from 3 September 2026, both drawings on this page put pin 1 at the
left of a host's socket. Pin 1 at the right is right, as they are drawn now. If you wired a module or a ribbon from
the old drawings, check that its pin 1 meets the socket's pin 1 before you power the boards. For an Arty A7, follow
[How to connect an Arty A7 to its Raspberry Pi](../arty-a7/setup/connect.md).
:::

| Pin | Function   | Pin | Function   |
| --- | ---------- | --- | ---------- |
| 1   | Signal I/O | 7   | Signal I/O |
| 2   | Signal I/O | 8   | Signal I/O |
| 3   | Signal I/O | 9   | Signal I/O |
| 4   | Signal I/O | 10  | Signal I/O |
| 5   | GND        | 11  | GND        |
| 6   | VCC        | 12  | VCC        |

### Electrical Characteristics

The Parameter column names a property of the connector and the Value column gives it, from sections 2 to 4 of the [specification](https://digilent.com/reference/_media/reference/pmod/pmod-interface-specification-1_3_1.pdf).

| Parameter           | Value                       |
| ------------------- | --------------------------- |
| VCC voltage         | 3.3 V on a host of the reduced subset; the full interface lets the host switch it between 3.3 V and 5.0 V |
| Max current from VCC | not specified; a module should not assume more than about 100 mA |
| I/O standard        | not specified; generally LVCMOS 3.3 V or LVTTL 3.3 V |
| Pin pitch           | 100 mil (2.54 mm)           |
| Connector type      | Standard 100 mil pin header |

## Standard PMOD Interface Types

Digilent's [PMOD interface specification 1.3.1](https://digilent.com/reference/_media/reference/pmod/pmod-interface-specification-1_3_1.pdf) defines the 12 interface types below. Direction is from the host's side: Out means from the host to the peripheral, and In from the peripheral to the host. In each table, Alternate signal is a use the specification allows for that pin, with its direction.

### Type 1 — GPIO (6-pin)

General-purpose logic: the host must let every signal be an input or an output. A PWM signal, if any, goes on pin 2.

| Pin | Signal | Direction | Alternate signal |
| --- | ------ | --------- | ---------------- |
| 1 | IO1 | In/Out | — |
| 2 | IO2 | In/Out | PWM (Out) |
| 3 | IO3 | In/Out | — |
| 4 | IO4 | In/Out | — |
| 5 | GND | — | — |
| 6 | VCC | — | — |

### Type 1A — Expanded GPIO (12-pin)

Type 1 on both rows. PWM signals, if any, go on pins 2 and 8.

| Pin | Signal | Direction | Alternate signal |
| --- | ------ | --------- | ---------------- |
| 1 | IO1 | In/Out | — |
| 2 | IO2 | In/Out | PWM (Out) |
| 3 | IO3 | In/Out | — |
| 4 | IO4 | In/Out | — |
| 5 | GND | — | — |
| 6 | VCC | — | — |
| 7 | IO5 | In/Out | — |
| 8 | IO6 | In/Out | PWM (Out) |
| 9 | IO7 | In/Out | — |
| 10 | IO8 | In/Out | — |
| 11 | GND | — | — |
| 12 | VCC | — | — |

### Type 2 — SPI (6-pin)

An SPI port, with the host as the master. CS is active low. On a 12-pin host port it uses the top row.

| Pin | Signal | Direction | Alternate signal |
| --- | ------ | --------- | ---------------- |
| 1 | CS | Out | — |
| 2 | MOSI | Out | — |
| 3 | MISO | In | — |
| 4 | SCK | Out | — |
| 5 | GND | — | — |
| 6 | VCC | — | — |

### Type 2A — Expanded SPI (12-pin)

Type 2 with control signals on the bottom row. An interrupt goes on pin 7, a reset on pin 8, and more chip selects on pins 9 and 10.

| Pin | Signal | Direction | Alternate signal |
| --- | ------ | --------- | ---------------- |
| 1 | CS | Out | — |
| 2 | MOSI | Out | — |
| 3 | MISO | In | — |
| 4 | SCK | Out | — |
| 5 | GND | — | — |
| 6 | VCC | — | — |
| 7 | GPIO | In/Out | INT (In) |
| 8 | GPIO | In/Out | RESET (Out) |
| 9 | GPIO | In/Out | CS2 (Out) |
| 10 | GPIO | In/Out | CS3 (Out) |
| 11 | GND | — | — |
| 12 | VCC | — | — |

### Type 3 — UART (6-pin)

A UART with optional hardware flow control, named from the host's side. TXD carries data from the host to the peripheral and RXD from the peripheral to the host. A module without flow control leaves pins 1 and 4 unused or uses them as GPIO.

| Pin | Signal | Direction | Alternate signal |
| --- | ------ | --------- | ---------------- |
| 1 | CTS | In | GPIO (In/Out) |
| 2 | TXD | Out | — |
| 3 | RXD | In | — |
| 4 | RTS | Out | GPIO (In/Out) |
| 5 | GND | — | — |
| 6 | VCC | — | — |

### Type 3A — Expanded UART (12-pin)

Type 3 with control signals on the bottom row: an interrupt on pin 7 and a reset on pin 8. The specification gives pin 4's alternate GPIO as In here.

| Pin | Signal | Direction | Alternate signal |
| --- | ------ | --------- | ---------------- |
| 1 | CTS | In | GPIO (In/Out) |
| 2 | TXD | Out | — |
| 3 | RXD | In | — |
| 4 | RTS | Out | GPIO (In) |
| 5 | GND | — | — |
| 6 | VCC | — | — |
| 7 | GPIO | In/Out | INT (In) |
| 8 | GPIO | In/Out | RESET (Out) |
| 9 | GPIO | In/Out | — |
| 10 | GPIO | In/Out | — |
| 11 | GND | — | — |
| 12 | VCC | — | — |

### Type 4 — H-Bridge (6-pin)

One H-bridge with speed feedback. EN is active high and is pulse-width modulated, and SA and SB are quadrature encoder signals. Pins 3 and 4 may be left unconnected.

| Pin | Signal | Direction | Alternate signal |
| --- | ------ | --------- | ---------------- |
| 1 | DIR | Out | — |
| 2 | EN | Out | — |
| 3 | SA | In | — |
| 4 | SB | In | — |
| 5 | GND | — | — |
| 6 | VCC | — | — |

### Type 5 — Dual H-Bridge (6-pin)

Two H-bridges without feedback, for two brushed motors or the two phases of a bipolar stepper. Each EN is active high.

| Pin | Signal | Direction | Alternate signal |
| --- | ------ | --------- | ---------------- |
| 1 | DIR1 | Out | — |
| 2 | EN1 | Out | — |
| 3 | DIR2 | Out | — |
| 4 | EN2 | Out | — |
| 5 | GND | — | — |
| 6 | VCC | — | — |

### Type 5A — Expanded Dual H-Bridge (12-pin)

Two H-bridges, each with speed feedback: motor 1 on the top row and motor 2 on the bottom row.

| Pin | Signal | Direction | Alternate signal |
| --- | ------ | --------- | ---------------- |
| 1 | DIR1 | Out | — |
| 2 | EN1 | Out | — |
| 3 | S1A | In | — |
| 4 | S1B | In | — |
| 5 | GND | — | — |
| 6 | VCC | — | — |
| 7 | DIR2 | Out | — |
| 8 | EN2 | Out | — |
| 9 | S2A | In | — |
| 10 | S2B | In | — |
| 11 | GND | — | — |
| 12 | VCC | — | — |

### Type 6 — I²C (6-pin)

An I²C bus, with an optional interrupt and reset; NC is not connected. The pull-ups for SCL and SDA are on the module, behind jumpers.

| Pin | Signal | Direction | Alternate signal |
| --- | ------ | --------- | ---------------- |
| 1 | NC | — | INT |
| 2 | NC | — | RESET |
| 3 | SCL | In/Out | — |
| 4 | SDA | In/Out | — |
| 5 | GND | — | — |
| 6 | VCC | — | — |

### Type 6A — Expanded I²C (12-pin)

Type 6 with four GPIO on the bottom row. A module may also have a female connector on its far side, for a daisy chain.

| Pin | Signal | Direction | Alternate signal |
| --- | ------ | --------- | ---------------- |
| 1 | NC | — | INT |
| 2 | NC | — | RESET |
| 3 | SCL | In/Out | — |
| 4 | SDA | In/Out | — |
| 5 | GND | — | — |
| 6 | VCC | — | — |
| 7 | GPIO | In/Out | — |
| 8 | GPIO | In/Out | — |
| 9 | GPIO | In/Out | — |
| 10 | GPIO | In/Out | — |
| 11 | GND | — | — |
| 12 | VCC | — | — |

### Type 7 — I²S CODEC (12-pin)

An I²S codec. Pin 9 may carry MCLK, a master clock that some I²S devices use.

| Pin | Signal | Direction | Alternate signal |
| --- | ------ | --------- | ---------------- |
| 1 | LRCLK | Out | — |
| 2 | DAC Data | Out | — |
| 3 | ADC Data | In | — |
| 4 | BCLK | Out | — |
| 5 | GND | — | — |
| 6 | VCC | — | — |
| 7 | GPIO | — | — |
| 8 | GPIO | — | — |
| 9 | GPIO | — | MCLK (Out) |
| 10 | GPIO | — | — |
| 11 | GND | — | — |
| 12 | VCC | — | — |

## Extended Interface: I2C (8-pin)

This 8-pin I2C connector is not one of the specification's types; their I²C type is [Type 6](#type-6--i²c-6-pin). The connector is listed in the [High Speed PMOD Spreadsheet](https://docs.google.com/spreadsheets/d/1D-GboyrP57VVpejQzEm0P1WEORo1LAIt92hk1bZGEoo/edit?gid=0#gid=0). It uses an 8-pin connector with each signal on two pins. The pairing lowers impedance, which suits 400 kHz Fast Mode and 1 MHz Fast Mode Plus (not sourced).

```text
  ┌───┬───┬───┬───┬───┬───┬───┬───┐
  │ 1 │ 2 │ 3 │ 4 │ 5 │ 6 │ 7 │ 8 │
  └───┴───┴───┴───┴───┴───┴───┴───┘
  SCL SCL SDA SDA GND GND VCC VCC
```

Each row gives two pins of the connector and the signal on each.

| Pin | Signal | Pin | Signal |
| --- | ------ | --- | ------ |
| 1   | SCL    | 2   | SCL    |
| 3   | SDA    | 4   | SDA    |
| 5   | GND    | 6   | GND    |
| 7   | VCC    | 8   | VCC    |

## Summary Table

Width is single (6-pin) or double (12-pin), and Protocol is what the signal pins carry.

| Type | Name | Width | Protocol |
| ---- | ---- | ----- | -------- |
| 1 | GPIO | Single | General I/O |
| 1A | Expanded GPIO | Double | General I/O (×8) |
| 2 | SPI | Single | SPI bus |
| 2A | Expanded SPI | Double | SPI + INT, RESET, CS2, CS3 |
| 3 | UART | Single | UART + flow control |
| 3A | Expanded UART | Double | UART + INT, RESET |
| 4 | H-Bridge | Single | Motor driver with feedback |
| 5 | Dual H-Bridge | Single | Two motor drivers |
| 5A | Expanded Dual H-Bridge | Double | Two motor drivers with feedback |
| 6 | I²C | Single | I²C bus |
| 6A | Expanded I²C | Double | I²C bus + GPIO |
| 7 | I²S CODEC | Double | I²S |
| — | I2C (extended) | Custom (8-pin) | I2C bus |

## Board-specific pinouts

How the PMOD signals map onto the Raspberry Pi HAT and onto Tiny Tapeout demo boards:

- [Raspberry Pi PMOD HAT](rpi-hat.md): the Raspberry Pi GPIOs behind each PMOD pin of the HAT.
- [Tiny Tapeout PMOD layouts](tinytapeout.md): the PMOD layouts of the Tiny Tapeout demo boards.

