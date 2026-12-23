---
type: reference
owner: documentation maintainers
reader: someone looking up which wire goes to which pin of a Raspberry Pi 5
review: 2027-06-24
---

# Acorn wiring on a Raspberry Pi 5

This page is for someone with an Acorn on a Raspberry Pi 5 with an M.2 HAT. It lists which wire of the card's two connectors goes to which pin of the Pi's 40-pin header. The settings the Pi needs for those wires are on [the Pi's settings](pi-settings.md). An Acorn in a Compute Blade is wired differently and has [its own page](../compute-blade/wiring.md). To build and fit the cables, follow [The two cables on a Raspberry Pi 5](cables.md). The tables and the sheet are made from test-designs' [`wiring.toml`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/d94e0fd/docs/wiring/acorn/wiring.toml), which names the source of each fact.

## The wiring sheet

[![Acorn to Raspberry Pi 5 wiring sheet](../../generated/acorn-wiring-pi5.png)](../../generated/acorn-wiring-pi5.svg){.only-light}
[![Acorn to Raspberry Pi 5 wiring sheet](../../generated/acorn-wiring-pi5-dark.png)](../../generated/acorn-wiring-pi5-dark.svg){.only-dark}

The `--pins` numbers at the top right of the sheet are GPIO numbers, not header pin numbers. A dashed outline is one Dupont housing, and a red cross is a pin or a wire that nothing goes on. Select the sheet for the full-size drawing.

```{include} ../../inc/board-connectors.inc
```

## P2: serial pair and spare GPIOs

P2 goes to a 2×3 Dupont housing on header pins 5-10. The outline in the first header picture is the whole housing. The second marks the header pins that carry a wire: a cavity over an unmarked pin stays empty. Each row of the table is one wire: a P2 pin, the header pin it lands on, its GPIO and the direction.

![The Acorn's connector end from below, with socket P2 and its pin 1 marked; P1 and the pad greyed](../../views/acorn.bottom.p2.png){.only-light}

![The Acorn's connector end from below, with socket P2 and its pin 1 marked; P1 and the pad greyed](../../views/acorn.bottom.p2-dark.png){.only-dark}

![The M.2 HAT's 40-pin header from above, with pins 5 to 10 marked: where the 2×3 housing goes](../../views/pi5-hat.top.pins-5-10.png){.only-light width="400px"}

![The M.2 HAT's 40-pin header from above, with pins 5 to 10 marked: where the 2×3 housing goes](../../views/pi5-hat.top.pins-5-10-dark.png){.only-dark width="400px"}

![The M.2 HAT's header, pins 3 to 12, with the pins that carry a P2 wire marked: 5, 6, 7, 8 and 10](../../views/pi5-hat.top.p2-pins.png){.only-light width="400px"}

![The M.2 HAT's header, pins 3 to 12, with the pins that carry a P2 wire marked: 5, 6, 7, 8 and 10](../../views/pi5-hat.top.p2-pins-dark.png){.only-dark width="400px"}

```{include} ../../generated/acorn-pi5-p2.md
```

## P1: JTAG

P1 goes to a 2×4 Dupont housing on header pins 19-26. The outline in the first header picture is the whole housing. The second marks the header pins that carry a wire: a cavity over an unmarked pin stays empty. Each row of the table is one wire: a P1 pin, the header pin it lands on, its GPIO and the direction.

![The Acorn's connector end from below, with socket P1 and its pin 1 marked; P2 and the pad greyed](../../views/acorn.bottom.p1.png){.only-light}

![The Acorn's connector end from below, with socket P1 and its pin 1 marked; P2 and the pad greyed](../../views/acorn.bottom.p1-dark.png){.only-dark}

![The M.2 HAT's 40-pin header from above, with pins 19 to 26 marked: where the 2×4 housing goes](../../views/pi5-hat.top.pins-19-26.png){.only-light width="400px"}

![The M.2 HAT's 40-pin header from above, with pins 19 to 26 marked: where the 2×4 housing goes](../../views/pi5-hat.top.pins-19-26-dark.png){.only-dark width="400px"}

![The M.2 HAT's header, pins 17 to 28, with the pins that carry a P1 wire marked: 19, 21, 23, 24 and 25](../../views/pi5-hat.top.p1-pins.png){.only-light width="400px"}

![The M.2 HAT's header, pins 17 to 28, with the pins that carry a P1 wire marked: 19, 21, 23, 24 and 25](../../views/pi5-hat.top.p1-pins-dark.png){.only-dark width="400px"}

```{include} ../../generated/acorn-pi5-p1.md
```

When a wire does not answer: [Acorn wiring faults on a Raspberry Pi 5](../../troubleshooting/rpi-5-wiring.md).
