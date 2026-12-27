---
type: how-to
owner: documentation maintainers
reader: someone putting the fpgas.online images into an Acorn's flash
review: 2026-11-10
---

# How to install the fpgas.online images on an Acorn

**You have an Acorn CLE-215+ on a Raspberry Pi 5, with SQRL's factory image and a JTAG that answers. You want its flash to hold the fpgas.online images.**

The steps have not been run on a card in this form. They follow [the project's own procedure](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/docs/hardware/acorn-pcie-programming.md#converting-a-factory-board-on-a-pi-5-with-the-waveshare-hat). **You cannot undo them:** nothing we publish can write the factory image back.

Read the name on the card first. These cards are not for this page:

- **CLE-215 or NiteFury:** they have the same IDCODE as a CLE-215+, so step 2 and the flash tool do not stop you.
- **CLE-101 or LiteFury:** the design of step 3 does not come up on PCIe on a Pi 5 ([test-designs issue #329](https://github.com/fpgas-online/fpgas.online-test-designs/issues/329)).
- **Any card on a Compute Blade:** [the Acorn check](../checks/about.md) says why.

What the two images are is on [the fpgas.online Acorn design](../overview/design.md). Step 6 writes the operational image at `0x400000`, then the golden one at `0x0`, which chain-loads it at power-on. If a golden write fails while the power stays on, the design of step 3 still runs, and step 6 can run again. Once the power goes with `0x0` partly erased or written, only JTAG can bring the card back. The flash tool refuses any other address, and an image larger than its 4 MiB slot (test-designs `spi_flash.py` at 59fc812, lines 157-160).

## What you need

- The Acorn on a Raspberry Pi 5 with both cables, and the packages on the Pi ([How to install the Acorn packages](packages.md)). They bring the flash tool `fpgas-acorn-flash` and both flash images.
- The kernel console off the card's serial port, and SysRq off ([How to set up a Raspberry Pi 5 for an Acorn](rpi-5/set-up-pi.md)). The design of step 3 sends on that port. A console there reads stray bytes as SysRq commands, which can restart the Pi in the middle of a write.
- `tmux` on the Pi (`sudo apt install tmux`), so that a lost ssh connection does not stop a write.
- Your own computer with `ssh` and `scp` to the Pi, and 32 MiB free for the copy of the factory flash.
- Power that stays on until step 7. The design of step 3 is in the FPGA's SRAM, so a power cut removes it.
- At a site, the site operator's agreement to write this card's flash.

## Steps

1. On the Pi, start `tmux`, and run every command for the Pi in it. Then look at the card and the Pi.

   ```console
   $ tmux new -s acorn
   ```

   ```console
   $ lspci -D -nn -d 1e24:
   $ cat /proc/cmdline
   $ sysctl -n kernel.sysrq
   $ systemctl is-active fpgas-verify
   ```

   - `lspci` must print one line. It must start with `0001:01:00.0` and contain `[1e24:021f]`. **At another address, stop:** before kernel 6.12, `0001:01:00.0` is the Pi's own I/O chip. Run `sudo apt update && sudo apt full-upgrade`, restart and look again.
   - No `console=` item may name `serial0` or `ttyAMA0`, and SysRq must be `0`.
   - The last line must not be `activating`: that is the check at boot, which uses the same wires. Wait until it has ended.

2. On the Pi, read the card's IDCODE over JTAG. It must be `idcode 0x3636093`. With another one, or with none, stop here.

   ```{include} ../inc/gpiochip0.inc
   ```

   ```console
   $ openFPGALoader --cable libgpiod --pins 10:9:11:8 --detect
   ```

3. On the Pi, take the card off the PCIe bus, load the operational design into SRAM and bring the card back. This changes nothing in the flash. The last line must show `10ee:7021`.

   ```bash
   CARD=/sys/bus/pci/devices/0001:01:00.0
   IMAGES=/usr/share/fpgas-online/acorn-pcie/images
   grep -x 0x1e24 $CARD/vendor &&
   echo 1 | sudo tee $CARD/remove &&
   openFPGALoader --cable libgpiod --pins 10:9:11:8 \
     $IMAGES/acorn-cle-215p-sqrl_acorn.bit
   for p in 8 9 10 11; do sudo pinctrl set $p ip pd; done
   echo 1 | sudo tee /sys/bus/pci/rescan
   lspci -nn -s 0001:01:00.0
   ```

4. On the Pi, read the flash's identity, then the whole flash twice. `id` must show `"size_bytes": 33554432` and `"quad_enabled": true`. The two checksums must be the same.

   ```bash
   cd
   lspci -nn -s 0001:01:00.0 | grep 10ee:7021 &&
   sudo fpgas-acorn-flash id &&
   sudo fpgas-acorn-flash dump factory.bin &&
   sudo fpgas-acorn-flash dump factory-2.bin
   sha256sum factory.bin factory-2.bin
   ```

5. On your own computer, copy the file off the Pi. Put your login and the Pi's name in place of `pi@HOST`. The checksum must be the one of step 4. Keep the file with the card's name. If `acorn-factory.bin` is there already, the command copies nothing: give the old file another name first.

   ```console
   $ test ! -e acorn-factory.bin && scp pi@HOST:factory.bin acorn-factory.bin
   $ sha256sum acorn-factory.bin
   ```

   :::{danger}
   **After step 6 the card cannot go back to its factory image.** No command we publish writes your copy back ([test-designs issue #164](https://github.com/fpgas-online/fpgas.online-test-designs/issues/164)). If you need the factory design, stop here.

   Do not cut the power or restart the Pi until step 6 has printed `RESULT: PASS` four times. If a write goes wrong, JTAG is the only way back. That recovery has not been run to its end on a Raspberry Pi 5 ([test-designs issue #228](https://github.com/fpgas-online/fpgas.online-test-designs/issues/228)).
   :::

6. On the Pi, write the operational image, then the golden one, and check both. First put the checksum that your own computer printed in `SAVED`. Each command starts only if the one before it passed.

   ```bash
   SAVED=checksum-from-your-own-computer
   IMAGES=/usr/share/fpgas-online/acorn-pcie/images
   OPERATIONAL=$IMAGES/acorn-cle-215p-sqrl_acorn_operational.bin
   GOLDEN=$IMAGES/acorn-cle-215p-golden-sqrl_acorn_fallback.bin
   echo "$SAVED  $HOME/factory.bin" | sha256sum -c &&
   lspci -nn -s 0001:01:00.0 | grep 10ee:7021 &&
   sudo fpgas-acorn-flash write $OPERATIONAL 0x400000 --idcode 0x3636093 &&
   sudo fpgas-acorn-flash write $GOLDEN 0x0 --idcode 0x3636093 \
     --i-know-this-writes-golden &&
   sudo fpgas-acorn-flash verify $OPERATIONAL 0x400000 &&
   sudo fpgas-acorn-flash verify $GOLDEN 0x0
   ```

7. Take the card's power away, so that the FPGA starts from its flash.

   ```{include} ../inc/power-cycle.inc
   ```

## Check

On the Pi, run the check and record the card as it now is. Without `--update`, a Pi that has checked the card before ends with `RESULT: CHANGED`. It prints a `CHANGED` line for each difference, because the card is not the one it recorded.

```console
$ sudo fpgas-acorn-verify --no-publish --update
```

The first line starts with `fpgas-verify: pass`, and the card's lines include `flash 0x000000 match` and `flash 0x400000 match`. The card started from the golden image, which handed over to the operational one ([Multiboot](../overview/design.md#multiboot)). A card left on the golden image fails with `running the golden image: the operational slot did not boot`.

## If it fails

Before step 6 nothing in the flash has changed: stop, and start again when the cause is gone. From step 6 on, **leave the power on** and find what you see on [Acorn image install faults](../troubleshooting/install-images.md) before you do anything else.

## Next

- [How to update the operational image of an Acorn](update-operational-image.md)
- [Reaching an Acorn's flash through PCIe](flash-access.md)
- [How to recover an Acorn with a bad golden image](../troubleshooting/recovery.md)
