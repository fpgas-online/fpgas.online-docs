---
type: how-to
owner: documentation maintainers
reader: someone whose Acorn on a Raspberry Pi 5 no longer boots a working image
review: 2026-11-10
---

# How to recover an Acorn with a bad golden image

**You have an Acorn CLE-215+ on a Raspberry Pi 5 whose golden image is bad, and want to write a good one back over JTAG.**

If only the operational image at 0x400000 is bad, do not use this page: [update the operational image](../setup/update-operational-image.md). The watchdog fires, the FPGA reloads from 0x0, and the golden image brings PCIe up. The operational slot stays bad until a person writes a good image there. The images and the flash layout are on [the fpgas.online Acorn design](../overview/design.md).

A Compute Blade is recovered only once the site operator has taken it out of service. There, use `--pins 2:3:4:14` and the card's address from `lspci` ([how to run JTAG on a Compute Blade](../checks/compute-blade-jtag-by-hand.md)).

**This procedure is for a CLE-215+.** On a CLE-101 in a Pi 5 it stops at step 3: the design loaded into SRAM does not come up on PCIe ([test-designs issue #329](https://github.com/fpgas-online/fpgas.online-test-designs/issues/329)), so step 4 cannot reach the flash through PCIe. A CLE-101's flash has been written over JTAG instead, once; there are no steps for it. Do not start: say on the issue that you have such a card ([test-designs issue #206](https://github.com/fpgas-online/fpgas.online-test-designs/issues/206)).

Nobody has carried out this procedure from a bad golden image to a good one ([test-designs issue #228](https://github.com/fpgas-online/fpgas.online-test-designs/issues/228)). The nearest run, during an install, loaded a design into SRAM over JTAG and wrote the golden slot through it.

:::{danger}
**Never write flash address 0x0 during normal operation.** The golden image there is the recovery mechanism. Overwrite it badly and the way back is the procedure below. On a board whose JTAG does not answer, there is no way back at all. `fpgas-acorn-flash` refuses 0x0 without `--i-know-this-writes-golden`; `litepcie_util` does not check. Use 0x400000 for operational updates.
:::

## What you need

- JTAG wired and answering `--detect` on the Pi (step 1). A card whose JTAG does not answer cannot be rescued, and its golden slot must not be written. The cards known not to answer: [test-designs issue #214](https://github.com/fpgas-online/fpgas.online-test-designs/issues/214).
- The JTAG wiring left connected on every deployed board. Without JTAG a bad golden image bricks the board until JTAG is reconnected.
- `openFPGALoader` with the `libgpiod` cable, and the flash tool `fpgas-acorn-flash` from [How to install the Acorn packages](../setup/packages.md).
- The package `fpgas-online-acorn-bitstreams`. It puts three files for a CLE-215+ in `/usr/share/fpgas-online/acorn-pcie/images/`: the operational design as a `.bit` for SRAM, and the golden and operational flash images.
- `tmux` on the Pi (`sudo apt install tmux`). Run the steps in it, so that a lost ssh connection does not stop a write.
- Power to the board until step 4 completes: the SRAM-loaded design is volatile.

## Steps

1. On the Pi, make sure `gpiochip0` is the header's GPIO chip, then read the IDCODE. It is `0x3636093` on a CLE-215+ (XC7A200T); a CLE-101 or LiteFury carries an XC7A100T and reports `0x3631093`.

   ```{include} ../inc/gpiochip0.inc
   ```

   ```console
   $ openFPGALoader --cable libgpiod --pins 10:9:11:8 --detect
   ```

2. On the Pi, detach the endpoint and load the operational design into SRAM. With a corrupt golden image there is no card on the bus.
   If neither `lspci` line below prints anything, that is the expected case: the detach then reports `No such file or directory`, and you carry on to the load.
   If a card is listed at another address than `0001:01:00.0`, stop.

   ```{include} ../inc/detach-pi5.inc
   ```

   ```console
   $ cd /usr/share/fpgas-online/acorn-pcie/images
   $ openFPGALoader --cable libgpiod --pins 10:9:11:8 acorn-cle-215p-sqrl_acorn.bit
   $ for p in 8 9 10 11; do sudo pinctrl set $p ip pd; done
   ```

3. On the Pi, bring the card back and list it; it enumerates as the design. If step 2's detach found the card, rescan:

   ```console
   $ echo 1 | sudo tee /sys/bus/pci/rescan
   $ lspci -nn -s 0001:01:00.0
   ```

   If the detach reported `No such file or directory`, the PCIe host bridge removed itself at boot, with no link to the card. Bind it again, with no unbind first. This command has not been run on a Pi 5; it was checked against the kernel's source (test-designs issue #228):

   ```console
   $ echo 1000110000.pcie | sudo tee /sys/bus/platform/drivers/brcm-pcie/bind
   $ lspci -nn -s 0001:01:00.0
   ```

4. On the Pi, write the golden image to 0x0, then the operational one to 0x400000. Each prints `RESULT: PASS`.

   ```bash
   cd /usr/share/fpgas-online/acorn-pcie/images
   lspci -nn -s 0001:01:00.0 | grep 10ee:7021 &&
   sudo fpgas-acorn-flash write acorn-cle-215p-golden-sqrl_acorn_fallback.bin \
     0x0 --idcode 0x3636093 --i-know-this-writes-golden &&
   sudo fpgas-acorn-flash write acorn-cle-215p-sqrl_acorn_operational.bin \
     0x400000 --idcode 0x3636093
   ```

5. Take the card's power away; the golden image then boots from flash and chain-loads the operational one.

   ```{include} ../inc/power-cycle.inc
   ```

## Check

After step 5 `lspci -nn -s 0001:01:00.0` shows the design's ID again, without any JTAG load. Step 3 shows the same line before the flash is written.

```text
Memory controller [0580]: Xilinx Corporation Device [10ee:7021]
```

## If it fails

- **Step 1 lists no `idcode` line, or prints nothing:** this board cannot be rescued over JTAG; stop and repair the JTAG wiring.
- **Step 3 shows the SQRL ID `1e24:021f`, or no device:** the JTAG load did not take; go back to step 2 rather than writing flash.
- **The board lost power before step 4 completed:** the flash still holds the corrupt golden image; start again from step 2.
- **The bind in step 3 reports `No such device`:** the card still has no link; go back to step 2.
- **The rescan in step 3 finds nothing on a Pi that booted with the card:** re-probe the slot's root complex. The re-probe commands are under "If it fails" on [How to check an Acorn's PCIe link by hand on a Raspberry Pi 5](../checks/pcie-by-hand.md#if-it-fails).

## Next

- [How to check an Acorn's PCIe link by hand on a Raspberry Pi 5](../checks/pcie-by-hand.md)
- [How to run JTAG by hand on an Acorn on a Raspberry Pi 5](../checks/jtag-by-hand.md)
- [Acorn wiring faults on a Raspberry Pi 5](rpi-5-wiring.md)
