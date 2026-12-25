---
type: reference
owner: documentation maintainers
reader: someone looking up which wire goes to which pin of a Compute Blade
review: 2027-06-20
---

# Acorn wiring on a Compute Blade

This page is for someone with an Acorn in a [Compute Blade](https://computeblade.com/) with a Compute Module 5, which has no 40-pin header. It lists which wire of the card's two connectors goes to which pin of the blade's Extension Port and UART header. The blade's settings are on [the blade's pins and settings](blade-settings.md).

This wiring has not been checked wire by wire on a Compute Blade. Its JTAG GPIOs have read the FPGA's ID code on a Compute Module 5, and its serial-pair tests have not been run on a blade. The record is [test-designs issue 241](https://github.com/fpgas-online/fpgas.online-test-designs/issues/241).

Why JTAG and the serial pair share a line is on [The line JTAG and the serial port share on a Compute Blade](shared-line.md). An Acorn on a Raspberry Pi 5 is wired differently and has [its own page](../rpi-5/wiring.md). To build and fit the cables, follow [The two cables on a Compute Blade](cables.md).

## The wiring sheet

[![Acorn to Compute Blade wiring sheet](../../generated/acorn-wiring-computeblade.png)](../../generated/acorn-wiring-computeblade.svg){.only-light}
[![Acorn to Compute Blade wiring sheet](../../generated/acorn-wiring-computeblade-dark.png)](../../generated/acorn-wiring-computeblade-dark.svg){.only-dark}

The `--pins` numbers on the sheet are GPIO numbers, not printed pin numbers. Select the sheet for the full-size drawing.

```{include} ../../inc/board-connectors.inc
```

## Pin numbering

Each row of the table is a header of the blade and the pin numbers it prints. The photo on the wiring sheet above shows both headers with their printed numbers; turn the blade to match the photo. This page uses the printed numbers, not Raspberry Pi header numbers. The Extension Port's ten pins are electrically Raspberry Pi header pins 1-10, in the same arrangement. TX and RX on the UART header are named from the blade's side. Every pin of the two headers is listed under [the blade's connectors and their GPIOs](blade-settings.md#the-blades-connectors-and-their-gpios).

| Header | Printed pins |
|--------|--------------|
| Extension Port (printed "Extention Port") | One column is printed `3.3V`, `IO2`, `IO3`, `IO4`, `GND`: pins 1 to 5 in that order. The other is printed `5V`, `5V`, `GND`, `IO14`, `IO15`: pins 6 to 10 |
| UART header (the vendor's "UART Back") | Printed `5V`, `GND`, `TX`, `RX`: pins 1 to 4 in that order |

## P1: JTAG, on the Extension Port

Each row is one wire: a P1 pin, its Extension Port pin, GPIO and direction, resistor and shared line.

![The Acorn's connector end from below, with socket P1 and its pin 1 marked; P2 and the pad greyed](../../views/acorn.bottom.p1.png){.only-light}

![The Acorn's connector end from below, with socket P1 and its pin 1 marked; P2 and the pad greyed](../../views/acorn.bottom.p1-dark.png){.only-dark}

```{include} ../../generated/acorn-blade-p1.md
```

## P2: serial pair, on the UART header

Each row is one wire: a P2 pin, its UART pin, GPIO and direction, resistor and shared line. The 470 Ω resistor is soldered into the J2 wire near its housing end. Why it is there: [The line JTAG and the serial port share on a Compute Blade](shared-line.md). Fitting it: [How to prepare the UART cable's wires (Compute Blade)](uart-wires.md).

![The Acorn's connector end from below, with socket P2 and its pin 1 marked; P1 and the pad greyed](../../views/acorn.bottom.p2.png){.only-light}

![The Acorn's connector end from below, with socket P2 and its pin 1 marked; P1 and the pad greyed](../../views/acorn.bottom.p2-dark.png){.only-dark}

```{include} ../../generated/acorn-blade-p2.md
```

## Housings

Each row of the table is the Dupont housing of one connector and the cavities that stay empty. No cavity holds two wires.

| Connector | Housing | Covers | Cavities that stay empty |
|-----------|---------|--------|--------------------------|
| P1, on the Extension Port | 2×5 | the whole port | 1, 5, 6, 7 and 10 |
| P2, on the UART header | 1×4 | the whole header | 1 |

:::{warning}
**Extension Port pins 6 and 7 and UART pin 1 are 5 V and sit inside a housing. Their cavities must stay empty.** A housing turned round puts a wire there.
:::

Each housing is marked at its pin 1, and the mark goes on printed pin 1.

When a wire does not answer: [Acorn wiring faults on a Compute Blade](../../troubleshooting/compute-blade-wiring.md).
