---
type: how-to
owner: test-designs maintainers
reader: someone with a Tiny Tapeout FPGA demo board installing the fpgas.online packages
review: 2026-11-10
---

# How to install the Tiny Tapeout FPGA packages

**You want to install the fpgas.online packages for a Tiny Tapeout FPGA demo board and check the board.**

The daemon that owns the board's serial port is a different package, described on [The Tiny Tapeout stack](../../../setup/tinytapeout.md).

These steps are for a Pi that starts from its own SD card or disk. A Pi that boots from the site's shared root loses an installed package at its next reboot, as [Installation](../../../setup/tinytapeout.md#installation) explains; there the package is part of the root.

Before the check in the last step, set the DIP switches off. The three ribbons of step 5 are only for a Pi with a Pmod HAT; every pin of them is on [Tiny Tapeout FPGA demo board wiring to a Raspberry Pi](wiring.md).

```{include} ../../generated/install-tt-fpga.md
```
