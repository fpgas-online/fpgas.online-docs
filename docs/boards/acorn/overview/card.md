---
type: explanation
owner: documentation maintainers
reader: someone with an Acorn-family card who wants to know what is on it
review: 2027-06-27
---

# The Acorn card

This page shows the Acorn as a whole and says what each part of the card is for. It is for someone holding an
SQRL Acorn CLE-215+, CLE-215 or CLE-101, or a LiteFury or NiteFury. What differs between the cards is on
[Acorn variants](../which-one.md); the figures and pins of each part are on [Acorn specifications](specifications.md).

:::{admonition} Figure to come
:class: placeholder

The whole Acorn, top and bottom, with numbered callouts that match the sections of this page. Tracked in [docs issue #121](https://github.com/fpgas-online/fpgas.online-docs/issues/121).
:::

## The card and its hosts

At welland, the card in front of a board page's camera is an SQRL Acorn. On 27 December 2026 the boot check of every
Acorn on welland's list named its variant `cle-215+`. It reads that from the PCI ID `1e24:021f`, which names the
variant an image was built for, not the card. Neither the PCI ID nor the JTAG IDCODE tells a CLE-215+ from a CLE-215, as
Acorn variants says.
The card is an M.2 PCIe FPGA accelerator. On fpgas.online it sits in an
M.2 HAT on a Raspberry Pi 5, or in a Compute Blade's own M.2 slot.

## The connector end

![The connector end of a LiteFury, underside, in RHS Research's photograph: sockets P1 and P2, pin 1 marked, and the half-round pad.](../generated/acorn-card-underside.png){.only-light}

![The connector end of a LiteFury, underside, in RHS Research's photograph: sockets P1 and P2, pin 1 marked, and the half-round pad.](../generated/acorn-card-underside-dark.png){.only-dark}

The two 6-pin sockets P1 and P2 sit at the end of the card that the two cables plug into. P1 carries JTAG and P2 carries
the serial pair and spare pins. The card has no USB serial adapter of its own. P2 is therefore wired to the host's own
GPIO UART with an adapted Pico-EZmate cable. The wiring is on the pages for [a Raspberry Pi 5](../setup/rpi-5/wiring.md)
and for [a Compute Blade](../setup/compute-blade/wiring.md).

## The FPGA and its memory

The card carries a Xilinx Artix-7 FPGA, DDR3 SDRAM, and a quad-SPI flash chip. The flash holds the images that
configure the FPGA when the card powers on. How an image reaches the FPGA is on [Programming an Acorn](programming.md).

## The PCIe edge and the LEDs

The card plugs into an M.2 M-key slot, which gives it PCIe and [its power](../setup/power.md). The card also has four user LEDs and a 200 MHz system clock. The
pins of each are in [Acorn specifications](specifications.md).
