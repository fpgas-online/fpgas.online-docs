---
type: explanation
owner: documentation maintainers
reader: someone who wants to know how the check reaches the design's registers
review: 2027-06-20
---

# The Acorn Wishbone bridges test

**This page explains the two ways a host reaches the registers of an Acorn that runs the fpgas.online design, and what tests each.**

It is for someone who wants to know what the check does over each bridge, on a Raspberry Pi 5 or in a Compute Blade. The page gives no steps.

## What it is

The bridges are part of [the fpgas.online Acorn design](../overview/design.md), in both its images. From the
design's source
([`acorn_pcie_soc.py`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/designs/acorn-pcie/gateware/acorn_pcie_soc.py)),
the design is reachable two ways, with the same registers behind both:

- **PCIe BAR0 to Wishbone**: PCIe Gen2 x1, with one DMA channel beside it (`ndmas=1` in the design's source).
- **UARTBone on the P2 serial pair**, K2 (FPGA TX) and J2 (FPGA RX). The link comes out of reset at 1200
  baud. The host writes the PHY's `tuning_word` register to move it to 921600. A UART break (J2 low for
  50 ms) resets the PHY and the bridge, which puts it back. A command has 1 s to complete, so that
  transfers of several words work at 1200 baud. Where the pair lands on each carrier is on the wiring pages: [Raspberry Pi 5](../setup/rpi-5/wiring.md), [Compute
  Blade](../setup/compute-blade/wiring.md).
- The BIOS console is on the crossover UART, so it can be read through either bridge.

A host reads BAR0 with aligned 32-bit reads, after it turns memory decoding on in the endpoint's `COMMAND` register. With no driver bound it is off: `COMMAND` read `0000` on a CLE-215+ in a Pi 5 on 24 December 2026. With decoding turned on, aligned reads at `0x800`, `0x804` and `0x4` gave the identifier's first two characters and the scratch register's `0x12345678`. An unaligned 32-bit read ended in a bus error in the reading program, before it reached the card ([the walk's record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8028426863)). The flash tool that
[How to install the fpgas.online images on an Acorn](../setup/install-images.md) uses, `fpgas-acorn-flash`, turns decoding on the same way (test-designs `spi_flash.py:344-369` at 59fc812).

Never read BAR0 with a 1-byte or 2-byte read. The design answers every read with one whole 32-bit word, so a narrower read gets a reply that does not match it ([test-designs issue 454](https://github.com/fpgas-online/fpgas.online-test-designs/issues/454)). What a Pi 5 does with that reply is unknown, so no such read was tried: it may hang, or the host may go down. The boot check reads BAR0 only in aligned 32-bit loads (test-designs `spi_flash.py:336` at 9dd5eed; the Pi's `memcpy`, read on 25 December 2026). So on a Pi 5, its passing at every boot says nothing about narrower reads (test-designs issue 454, comment 8039530956).

## How the check tests it

From the check's document ([fpgas-verify: what an Acorn check tests](../../../verify/acorn.md)):

| Test | Over | Passes when |
|---|---|---|
| `pcie-bar0` | BAR0 | the operational build runs, the flash identifies itself, the device DNA is neither all zeros nor all ones, and the XADC temperature and voltages are in range |
| `p2-uart` | P2 | the UARTBone identifier at 1200 baud is BAR0's; at 921600 baud the identifier, DNA and XADC readings are right and the DNA is BAR0's. The link is left at 1200 baud |
| `scratch` | BAR0 and P2 | the `ctrl` scratch register holds two patterns written over each bridge; its value is put back |

On a Raspberry Pi 5, a `p2-uart` test needs the header's serial port on (`/dev/ttyAMA0`) and the kernel console off it:
[the Pi's settings](../setup/rpi-5/pi-settings.md#the-serial-port).
The check runs these tests alone as `sudo fpgas-acorn-verify --test pcie-bar0 --test p2-uart --test scratch`. It runs on either carrier: [on a Raspberry Pi 5](rpi-5.md), [on a Compute Blade](compute-blade.md). On a Compute Blade the P2 tests need a boot with the header's serial port on ([why](jtag-and-the-pcie-endpoint.md#why-a-blade-needs-its-serial-port-off-for-jtag)). On 24 December 2026 all three passed on a CLE-215+ in a Pi 5, in the walk above.

More: the design's source is [`designs/acorn-pcie`](https://github.com/fpgas-online/fpgas.online-test-designs/tree/main/designs/acorn-pcie) in fpgas.online-test-designs, and its programming notes are [`docs/hardware/acorn-pcie-programming.md`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/docs/hardware/acorn-pcie-programming.md).
