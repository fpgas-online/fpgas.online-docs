---
type: explanation
owner: documentation maintainers
reader: someone who wants to know how a design reaches a NeTV2's FPGA
review: 2026-11-10
---

# Programming a NeTV2

**You want to know how a bitstream gets from a Raspberry Pi into a NeTV2's FPGA.**

This page keeps the protocol, the connection and the tool apart. The commands are on [How to load a design into a NeTV2 on a Raspberry Pi 3B+](../setup/load-pi-3b-plus.md) and [on a Raspberry Pi 5](../setup/load-pi-5.md).

```{figure} programming-figure/netv2-programming.svg
:figclass: only-light
:alt: openFPGALoader or OpenOCD on the Pi, header pins 7, 11, 13, 15 and 18, and the NeTV2's JTAG signals TCK, TMS, TDI, TDO and SRST
```

```{figure} programming-figure/netv2-programming-dark.svg
:figclass: only-dark
:alt: openFPGALoader or OpenOCD on the Pi, header pins 7, 11, 13, 15 and 18, and the NeTV2's JTAG signals TCK, TMS, TDI, TDO and SRST
```

## The protocol

The NeTV2 is configured over JTAG. Its JTAG interface has the signals TCK, TMS, TDI and TDO, and a reset line, SRST. A load over JTAG lands in the FPGA's SRAM. With `--write-flash` the same protocol writes the on-board SPI flash, so that the bitstream survives a power cycle.

## The connection

JTAG is wired directly to Raspberry Pi GPIO pins on the 40-pin header. TCK is on GPIO4, TMS on GPIO17, TDI on GPIO27, TDO on GPIO22 and SRST on GPIO24. The pins and their header positions are on [NeTV2 wiring to a Raspberry Pi](../setup/wiring.md#jtag). PCIe plays no part in programming.

On a Raspberry Pi 5 the PCIe link matters for another reason. Reconfiguring the FPGA over JTAG while its PCIe endpoint is enumerated is a surprise removal, and it crashes the BCM2712 root complex. Detach the endpoint first, as on [How to load a design into a NeTV2 on a Raspberry Pi 5](../setup/load-pi-5.md#steps). The check does not detach it for you: detach it before you run the check, too.

## The tools

openFPGALoader drives the JTAG signals, and its `--pins` order is `TDI:TDO:TCK:TMS`. On a Raspberry Pi 3B+ it uses the `libgpiod` cable, which drives the pins through the Linux GPIO subsystem. That is bit-banging.

On a Raspberry Pi 5 the same `libgpiod` cable works but is slower, because the RP1 I/O controller adds latency to sysfs GPIO access. The `rp1pio` cable drives JTAG through the RP1's PIO peripheral instead, which is much faster. It is not in upstream openFPGALoader. It comes in the fpgas.online build of openFPGALoader (the `openfpgaloader-fpgasonline` or `openfpgaloader-fpgasonline-git` package, [What runs on a Pi host](../../../setup/pi.md)).

The check on the host uses a second tool on a Raspberry Pi 3 or 4. There it runs OpenOCD with the `bcm2835gpio` adapter, both to find the NeTV2 and to load a bitstream. On a Raspberry Pi 5 the check uses openFPGALoader with the `rp1pio` cable, and the NeTV2 tools package installs both tools.

The sources behind the package are [mithro/openFPGALoader (feature/rp1-jtag-netv2)](https://github.com/mithro/openFPGALoader/tree/feature/rp1-jtag-netv2), which has the RP1 PIO JTAG support, and the RP1 JTAG shared library [mithro/rp1-jtag](https://github.com/mithro/rp1-jtag).
