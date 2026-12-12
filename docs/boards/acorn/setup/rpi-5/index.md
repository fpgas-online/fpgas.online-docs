---
type: landing
owner: documentation maintainers
reader: someone about to put an Acorn on a Raspberry Pi 5
review: 2026-11-10
---

# An Acorn on a Raspberry Pi 5

## Set the card up, in this order

1. [How to set up a Raspberry Pi 5 for an Acorn](set-up-pi.md): the serial port, the console and SysRq, before any cable is on the header.
2. [The two cables on a Raspberry Pi 5](cables.md): the two cables, the pages that build them, and the bench check.
3. [How to fit the cables and the card (Raspberry Pi 5)](fitting.md): fitting the plugs, the card and the housings.
4. [Power for an Acorn](../power.md): the one supply to plug in.
5. [How to install the Acorn packages](../packages.md): the fpgas.online packages for the card.
6. [How to run the Acorn check on a Raspberry Pi 5](../../checks/rpi-5.md): a card as sold ends in `fail`, with `pcie-link` and `jtag` at `pass`.
7. [How to install the fpgas.online images on an Acorn](../install-images.md): for a CLE-215+ only. The check then passes.

## Look something up

- [A Raspberry Pi 5's settings for an Acorn](pi-settings.md): each setting and its value, and where fpgas.online's own Pis have it.
- [Acorn wiring on a Raspberry Pi 5](wiring.md): which wire goes to which pin.
- [The serial port, the console and JTAG on a Raspberry Pi 5](serial-and-console.md): why the Pi's settings are what they are.

```{toctree}
:hidden:

set-up-pi
cables
fitting
pi-settings
wiring
serial-and-console
```
