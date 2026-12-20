---
type: landing
owner: documentation maintainers
reader: someone about to put an Acorn on a Raspberry Pi 5
review: 2027-06-20
---

# An Acorn on a Raspberry Pi 5

## Set the card up, in this order

1. [How to set up a Raspberry Pi 5 for an Acorn](set-up-pi.md): its ports, the console and SysRq, before any cable is on.
2. Fit the HAT and its stacking header on the Pi, with the power unplugged: [Waveshare's page for the HAT](https://www.waveshare.com/wiki/PoE_M.2_HAT%2B_(B)) shows it. Do not press hard on the HAT's transformer.
3. [The two cables on a Raspberry Pi 5](cables.md): the two cables, the pages that build them, and the bench check.
4. [How to fit the cables and the card (Raspberry Pi 5)](fitting.md): fitting the plugs, the card and the housings.
5. [Power for an Acorn](../power.md): the one supply to plug in. Then `lspci -nn` on the Pi lists the card.
6. [How to run the Acorn check on a Raspberry Pi 5](../../checks/rpi-5.md): its step 1 installs the packages. A card as sold ends in `fail`, with `pcie-link` and `jtag` at `pass`.
7. [How to install the fpgas.online images on an Acorn](../install-images.md): for a CLE-215+ only, and it cannot be undone. The check then passes.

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
