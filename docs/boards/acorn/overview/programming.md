---
type: explanation
owner: documentation maintainers
reader: someone who wants to know how a design reaches an Acorn on fpgas.online
review: 2027-06-26
---

# Programming an Acorn

This page explains how a design reaches an Acorn on fpgas.online, in three layers: the protocol, the connection and
the tool. It does not give the commands. Loading is on [How to run JTAG by hand on an Acorn on a Raspberry Pi 5](../checks/jtag-by-hand.md). Writing the flash is on
[How to install the fpgas.online images on an Acorn](../setup/install-images.md). The card's own hardware is on
[Acorn specifications](specifications.md).

```{image} ../../programming-figures/acorn.svg
:alt: Two paths: openFPGALoader over GPIO and JTAG to SRAM, lost without power; spi_flash.py over PCIe to the SPI flash, kept
:width: 600px
:class: only-light
```

```{image} ../../programming-figures/acorn-dark.svg
:alt: Two paths: openFPGALoader over GPIO and JTAG to SRAM, lost without power; spi_flash.py over PCIe to the SPI flash, kept
:width: 600px
:class: only-dark
```

## The protocol: JTAG

The Acorn is configured over JTAG. A load over JTAG lands in the FPGA's SRAM and is gone at the next power cycle.
The test-designs repository states that a JTAG load works whatever the card has loaded.

Anything persistent has to go into the SPI flash. The fpgas.online tools write it through PCIe. Writing it over the GPIO
JTAG wiring, with openFPGALoader's JTAG-to-flash bridge, has worked once, on a CLE-101: both images read back
identical. There are no steps for it, and it has not been run on a CLE-215+: [test-designs issue
#206](https://github.com/fpgas-online/fpgas.online-test-designs/issues/206).

## The connection: GPIO pins to P1, or PCIe

PCIe comes through the M.2 slot of the host. JTAG, the serial pair and the spare wires are carried on two cables to
GPIO pins of the host. The wiring depends on the carrier the Pi sits in, which sets how many GPIOs it brings out, and
not on the site.

### GPIO pins to P1

On a [Raspberry Pi 5 with an M.2 HAT](../setup/rpi-5/wiring.md) the full 40-pin header is available:

- P2 goes to header pins 5-10 and P1 to header pins 19-25.
- JTAG has its own pins, `10:9:11:8` in the order TDI:TDO:TCK:TMS.
- The serial pair is on GPIO14/15, and both spare balls (J5, H5) are wired.
- libgpiod opens `gpiochip0`, so on a Pi 5 `/dev/gpiochip0` must be the header's chip, the RP1's. Its number varies from 11 to 15, as test-designs states. A run of ours on 3 September 2026 found `gpiochip15` under kernel 6.12.

On a [Compute Blade with a CM4 or CM5](../setup/compute-blade/wiring.md) only GPIO2, 3, 4, 14 and 15 are brought out:

- P1 goes to the Extension Port, and JTAG is `2:3:4:14`: the I²C pair, GPIO4 and the UART TX line.
- P2's serial pair goes to the 4-pin UART header, and J5 and H5 are not connected.
- The UART header's TX pin is the same GPIO14 as TMS. The J2 wire has a 470 Ω resistor in it, so that JTAG wins by design; its measurement is [test-designs issue #221](https://github.com/fpgas-online/fpgas.online-test-designs/issues/221).
- The `gpiochip0` link of the Pi 5 is not made, and the PCIe bus address differs per blade.

The blade's pins are read off Uptime Lab's board photo and GPIO table. The test-designs repository states that no blade has been wired this way by us yet.

On both carriers the serial pair lands on the same GPIOs: K2 (FPGA TX) on GPIO15 and J2 (FPGA RX) on GPIO14. One set of
FPGA pin constraints and one set of host scripts therefore serves every host.

The pin order and the Pi 5 link are in [JTAG from the Pi](../setup/rpi-5/pi-settings.md#jtag-from-the-pi). The
`overlayroot=tmpfs` trap is in [How to run JTAG by hand on an Acorn on a Raspberry Pi 5](../checks/jtag-by-hand.md). The blade is in
[How to run JTAG by hand on an Acorn on a Compute Blade](../checks/compute-blade-jtag-by-hand.md).

:::{warning}
Detach the PCIe endpoint before loading a bitstream. Reconfiguring the FPGA underneath an enumerated endpoint is a
surprise removal, and the BCM2712 root complex does not survive it: the host crashes. A JTAG load on a Pi 5 at welland on 31 August 2026 did this. With the endpoint removed first, the same load completed. The rule, the per-host bus
address and bringing the endpoint back are in [why the endpoint is detached before a load](../checks/jtag-and-the-pcie-endpoint.md#why-the-endpoint-is-detached-before-a-load).
:::

### PCIe

PCIe programming only works on a board that is running a LiteX design with PCIe. With the fpgas.online Acorn design
running, the flash is written over PCIe BAR0 with `spi_flash.py`. That moves a board onto the golden and operational images, and updates the operational image. The steps are on
[How to install the fpgas.online images on an Acorn](../setup/install-images.md).

A CLE-215+ on the SQRL factory firmware or the vendor XDMA image first needs the design loaded into SRAM over JTAG. On a
CLE-101 in a Raspberry Pi 5 that does not bring PCIe up ([test-designs issue #329](https://github.com/fpgas-online/fpgas.online-test-designs/issues/329)). Which
bitstreams to use, and which prebuilt ones not to, is under [Images](design.md#images).

## The tools: openFPGALoader and spi_flash.py

openFPGALoader bit-bangs JTAG through libgpiod at about 100 kB/s. On a CLE-215+ on a Raspberry Pi 5 at welland, 21 December 2026, the 2.3 MB fpgas.online SoC
took 22.6 s and the 9.7 MB pin-ID design 1 min 31.7 s. These pages give no OpenOCD load. The loads on these pages go to SRAM only, which is what makes them safe to
experiment with.

`spi_flash.py` is standard-library Python over BAR0 and needs no kernel module. On the same card and day it read the
32 MiB flash in 53 s and in 54 s, and wrote and verified the 2.3 MB operational image in 17.9 s.

## The paths compared

Method names the path, Speed what it takes, Persistent whether the result survives a power cycle, and Requires what must
be in place first.

| Method                          | Speed                                            | Persistent | Requires                                                     |
|---------------------------------|--------------------------------------------------|------------|--------------------------------------------------------------|
| GPIO JTAG to SRAM               | 22.6 s (openFPGALoader, 2.3 MB)                  | No    | the P1 JTAG wiring, with the PCIe endpoint detached first    |
| PCIe to SPI flash, `spi_flash.py` | 53 s to read 32 MiB; 17.9 s to write the 2.3 MB operational image | Yes      | the fpgas.online Acorn design running, from flash or loaded into SRAM over JTAG |
| PCIe to SPI flash, `litepcie_util` | waits for its run: [test-designs issue #220](https://github.com/fpgas-online/fpgas.online-test-designs/issues/220) | Yes | a LiteX PCIe design and the `litepcie` kernel module |
