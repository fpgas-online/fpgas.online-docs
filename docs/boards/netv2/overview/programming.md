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

The NeTV2 is configured over JTAG. Its JTAG interface has the signals TCK, TMS, TDI and TDO, and a reset line, SRST. A load over JTAG lands in the FPGA's SRAM. With `--write-flash` openFPGALoader writes the on-board SPI flash (test-designs `docs/hardware/netv2.md:146-147` at 59fc812). The FPGA loads from that flash at power-up: sheet 3 of the schematic straps its mode pins to Master SPI (UG470 Table 2-1).

## The connection

JTAG is wired directly to Raspberry Pi GPIO pins on the 40-pin header. TCK is on GPIO4, TMS on GPIO17, TDI on GPIO27, TDO on GPIO22 and SRST on GPIO24. The pins and their header positions are on [NeTV2 wiring to a Raspberry Pi](../setup/wiring.md#jtag). PCIe plays no part in programming.

On a Raspberry Pi 5 the PCIe link matters for another reason. Reconfiguring the FPGA over JTAG while its PCIe endpoint is enumerated is a surprise removal, and it crashes the BCM2712 root complex. That crash is recorded with the Acorn, on [JTAG loads and the PCIe endpoint](../../acorn/checks/jtag-and-the-pcie-endpoint.md); for the NeTV2 it is not sourced. Detach the endpoint first, as on [How to load a design into a NeTV2 on a Raspberry Pi 5](../setup/load-pi-5.md#steps). The check does not detach it for you: detach it before you run the check, too.

## The tools

openFPGALoader drives the JTAG signals, and its `--pins` order is `TDI:TDO:TCK:TMS`. On a Raspberry Pi 3B+ it uses the `libgpiod` cable, which drives the pins through the Linux GPIO subsystem. That is bit-banging.

On a Raspberry Pi 5 the `libgpiod` cable is slower: the Pi 5's GPIO pins sit on the RP1 chip, across PCIe (rp1-jtag's README). The `rp1pio` cable drives JTAG through the RP1's PIO block instead. It was measured on 22 September 2026 on one Pi 5 under kernel 6.12.47. A 3.8 MB XC7A100T bitstream took about 75 s with `libgpiod` and about 39 s with `rp1pio` ([rp1-jtag's README](https://github.com/mithro/rp1-jtag#performance)). That was its one measurement on a NeTV2.

On 23 December 2026 `rp1pio` loaded 5 % of an Acorn's 2.3 MB bitstream in 3 minutes on a Pi 5 ([rp1-jtag issue 34](https://github.com/mithro/rp1-jtag/issues/34)). The load-by-hand pages use `libgpiod`. The `rp1pio` cable is not in upstream openFPGALoader. It comes in the fpgas.online build of openFPGALoader (the `openfpgaloader-fpgasonline` or `openfpgaloader-fpgasonline-git` package, [What runs on a Pi host](../../../setup/pi.md)).

The check on the host uses a second tool on a Raspberry Pi 3 or 4. There it runs OpenOCD with the `bcm2835gpio` adapter, both to find the NeTV2 and to load a bitstream. The device DNA and the flash are still read there, with openFPGALoader and `libgpiod`. These are test-designs `verify/src/fpgas_online_verify/boards/netv2.py:1-18` and `:156-180`, at 59fc812. On a Raspberry Pi 5 the check uses openFPGALoader with the `rp1pio` cable, and the NeTV2 tools package installs both tools.

The package is built from the fork's integration branches [`fpgas-online/master`](https://github.com/mithro/openFPGALoader/tree/fpgas-online/master) and [`fpgas-online/v1.2.0`](https://github.com/mithro/openFPGALoader/tree/fpgas-online/v1.2.0) of mithro/openFPGALoader, which take the `rp1pio` cable from [`feature/rp1pio-cable`](https://github.com/mithro/openFPGALoader/tree/feature/rp1pio-cable), and the RP1 JTAG shared library [mithro/rp1-jtag](https://github.com/mithro/rp1-jtag).
