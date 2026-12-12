---
type: landing
owner: documentation maintainers
reader: someone about to put an Acorn on a host
review: 2026-11-10
---

# Setting up an Acorn

The steps on these pages take an Acorn CLE-215+ on a Raspberry Pi 5 to a full pass of the check. Any other card, a LiteFury for one, keeps the image it was sold with. The check then tests its PCIe link and its JTAG, lists the other tests as `not run`, and ends in `fail`.

On a Compute Blade the check ends in `fail` for every card as sold, because a card is not converted there. It tests the PCIe link, and JTAG once the blade's serial port is off.

## Set the card up on its host

- [An Acorn on a Raspberry Pi 5](rpi-5/index.md): the steps in their order, from the Pi's settings to the images in the flash.
- [An Acorn on a Compute Blade](compute-blade/index.md): the steps in their order, from the blade's settings to the check.
- [Power for an Acorn](power.md): what feeds the card, and which supply the host takes.

## The software and the flash

- [How to install the Acorn packages](packages.md): the fpgas.online packages and the check, for a card on a Raspberry Pi 5.
- [How to install the fpgas.online images on an Acorn](install-images.md): the two images, into the card's flash.
- [How to update the operational image of an Acorn](update-operational-image.md): a different operational image, into the flash.
- [How to generate multiboot bitstreams by hand](multiboot-bitstreams.md): the golden and operational flavours of another design.
- [Reaching an Acorn's flash through PCIe](flash-access.md): how the flash tool works, and what it checks.

```{toctree}
:hidden:

On a Raspberry Pi 5 <rpi-5/index>
On a Compute Blade <compute-blade/index>
power
packages
install-images
update-operational-image
multiboot-bitstreams
flash-access
```
