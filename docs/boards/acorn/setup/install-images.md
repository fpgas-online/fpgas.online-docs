---
type: how-to
owner: documentation maintainers
reader: someone putting the fpgas.online images into an Acorn's flash
review: 2026-11-10
---

# How to install the fpgas.online images on an Acorn

**You have an Acorn CLE-215+ on a Raspberry Pi 5 whose JTAG answers. You want its flash to hold the fpgas.online golden and operational images.**

Only a CLE-215+ on a Raspberry Pi 5 can follow these steps:

- **CLE-101 or LiteFury:** leave the image it has. On a Pi 5 the CLE-101 design is not on the PCIe bus after the load of step 2. The later steps need it there ([test-designs issue #329](https://github.com/fpgas-online/fpgas.online-test-designs/issues/329)). There are no steps for writing its flash over JTAG ([test-designs issue #206](https://github.com/fpgas-online/fpgas.online-test-designs/issues/206)).
- **A card on a Compute Blade:** do not convert it there. [The Acorn check](../checks/about.md) says why.

What the two images are is on [the fpgas.online Acorn design](../overview/design.md).

## What you need

- The Acorn on a Raspberry Pi 5 with both cables, and the packages on the Pi ([How to install the Acorn packages](packages.md)). They bring the flash tool `fpgas-acorn-flash` and both flash images.
- The kernel console off the card's serial port, and SysRq off ([How to set up a Raspberry Pi 5 for an Acorn](rpi-5/set-up-pi.md)). The design of step 2 sends on that port. A console there reads stray bytes as SysRq commands, which can restart the Pi in the middle of a write.
- Your own computer with `ssh` and `scp` to the Pi, and 32 MiB free for the copy of the factory flash.
- Power that stays on until step 6. The design of step 2 is in the FPGA's SRAM, so a power cut removes it.
- At a site, the site operator's agreement to write this card's flash.

## Steps

1. On the Pi, check the console, SysRq and JTAG. No `console=` item may name `serial0` or `ttyAMA0`, and the second line must print `0`.

   ```console
   $ cat /proc/cmdline
   $ sysctl -n kernel.sysrq
   ```

   ```{include} ../inc/gpiochip0.inc
   ```

   Read the IDCODE. It must be `idcode 0x3636093`. With another one, or with none, stop here.

   ```console
   $ openFPGALoader --cable libgpiod --pins 10:9:11:8 --detect
   ```

2. On the Pi, take the card off the PCIe bus, load the operational design into SRAM and bring the card back. The factory design cannot write its own flash, and this load changes nothing in the flash. The last line must show `10ee:7021`.

   ```console
   $ echo 1 | sudo tee /sys/bus/pci/devices/0001:01:00.0/remove
   $ cd /usr/share/fpgas-online/acorn-pcie/images
   $ openFPGALoader --cable libgpiod --pins 10:9:11:8 acorn-cle-215p-sqrl_acorn.bit
   $ cd
   $ for p in 8 9 10 11; do sudo pinctrl set $p ip pd; done
   $ echo 1 | sudo tee /sys/bus/pci/rescan
   $ lspci -nn -s 0001:01:00.0
   ```

3. On the Pi, read the flash's identity, then read the whole flash twice. `id` must show `"size_bytes": 33554432` and `"quad_enabled": true`. The two checksums must be the same.

   ```console
   $ sudo fpgas-acorn-flash id
   $ sudo fpgas-acorn-flash dump factory.bin
   $ sudo fpgas-acorn-flash dump factory-2.bin
   $ sha256sum factory.bin factory-2.bin
   ```

4. On your own computer, copy the file off the Pi and compare its checksum with step 3's. Put your login and the Pi's name in place of `pi@HOST`. On a Pi that boots from the network, `/home/pi` is in memory and is gone at the next restart.

   ```console
   $ scp pi@HOST:factory.bin acorn-factory.bin
   $ sha256sum acorn-factory.bin
   ```

   Go on only when the checksum on your computer is the one of step 3. This file is the only way back to what the card held. Keep it with the card's name.

   :::{danger}
   **Step 5 replaces the image the card starts from.** If a write goes wrong, JTAG is the only way back. Do not cut the power or restart the Pi until step 5 has printed `RESULT: PASS` four times.
   :::

5. On the Pi, write the operational image, then the golden one, and check both. Each command starts only if the one before it passed, and each prints `RESULT: PASS`.

   ```bash
   cd /usr/share/fpgas-online/acorn-pcie/images
   OPERATIONAL=acorn-cle-215p-sqrl_acorn_operational.bin
   GOLDEN=acorn-cle-215p-golden-sqrl_acorn_fallback.bin
   sudo fpgas-acorn-flash write $OPERATIONAL 0x400000 --idcode 0x3636093 &&
   sudo fpgas-acorn-flash write $GOLDEN 0x0 --idcode 0x3636093 \
     --i-know-this-writes-golden &&
   sudo fpgas-acorn-flash verify $OPERATIONAL 0x400000 &&
   sudo fpgas-acorn-flash verify $GOLDEN 0x0
   ```

6. Take the card's power away, so that the FPGA starts from its flash.

   ```{include} ../inc/power-cycle.inc
   ```

7. On the Pi, run the check.

   ```console
   $ sudo fpgas-acorn-verify --no-publish
   ```

## Check

The first line starts with `fpgas-verify: pass`, and the card's lines include `flash 0x000000 match` and `flash 0x400000 match`. The card started from the golden image, which handed over to the operational one ([Multiboot](../overview/design.md#multiboot)).

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| No `idcode` line in step 1 | JTAG does not answer | Stop: without JTAG there is no way back from a bad write. Follow [Acorn wiring faults on a Raspberry Pi 5](../troubleshooting/rpi-5-wiring.md) |
| The Pi restarts in step 2 | The card was still on the PCIe bus, or the kernel console is on its serial port | Do step 1 again, then step 2 from its first line |
| `flash did not identify itself` in step 3 | The design of step 2 is not running, or the packages are old | Run `sudo apt update && sudo apt upgrade`, then do step 2 again |
| `the flash's QUAD bit is clear` in step 5 | The images load from the flash four bits at a time, and the tool cannot set that bit | Stop. Nothing was written. Say so in [an issue](https://github.com/fpgas-online/fpgas.online-test-designs/issues) |
| The power went before step 5 | The card lost the design of step 2 | Nothing was written. Start again at step 1 |
| A write or a `verify` ends in `RESULT: FAIL` | The slot does not hold the image | Keep the power on and run step 5 again |
| The card is missing, or the check fails, after step 6 | An image in the flash is bad | Follow [How to recover an Acorn with a bad image](../troubleshooting/recovery.md) |

## Next

- [How to update the operational image of an Acorn](update-operational-image.md)
- [Reaching an Acorn's flash through PCIe](flash-access.md)
- [How to recover an Acorn with a bad image](../troubleshooting/recovery.md)
