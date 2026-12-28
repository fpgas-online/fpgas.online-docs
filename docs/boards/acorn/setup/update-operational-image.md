---
type: how-to
owner: documentation maintainers
reader: someone replacing the operational image in an Acorn's flash
review: 2026-11-10
---

# How to update the operational image of an Acorn

You have an Acorn that runs the fpgas.online Acorn design from flash and want to write another operational image to it. This page covers a Raspberry Pi 5. It does not cover the first install, which is [How to install the fpgas.online images on an Acorn](install-images.md).

On 21 December 2026 steps 3, 4, 5 and 7 were carried out, writing back the release image already in the slot ([the record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-7894104201)). Steps 1, 2 and 6 are not recorded, and no other image has been written ([test-designs issue #223](https://github.com/fpgas-online/fpgas.online-test-designs/issues/223)).

## What the flash holds

The flash holds two images, in slots of 4 MiB. The golden image at `0x0` starts first and chain-loads the operational image at `0x400000` ([Multiboot](../overview/design.md#multiboot)). This page writes only `0x400000`, and leaves the golden image, the way back, alone. If the new image fails to configure, its watchdog should start the golden image instead. That brings PCIe back without JTAG, but no run of that fallback on a card is recorded.

An image that configures but has no working PCIe, or no flash core where the tool expects it, gives no fallback. Only a JTAG load brings that card back. Step 1's test load guards against it on a CLE-215+. A CLE-101 skips that test, and no published procedure brings one back ([test-designs issue #329](https://github.com/fpgas-online/fpgas.online-test-designs/issues/329)).

## What you need

- The Acorn running the fpgas.online Acorn design from flash, and the flash tool `fpgas-acorn-flash` from [How to install the Acorn packages](packages.md).
- The replacement image as `sqrl_acorn_operational.bin`, and its `.bit`, kept on your own machine. On a Pi that boots from the network every restart clears `/home/pi`, so the steps copy them again.
- The load command of [How to run JTAG by hand on an Acorn on a Raspberry Pi 5](../checks/jtag-by-hand.md).
- The rescan command of [How to check an Acorn's PCIe link by hand on a Raspberry Pi 5](../checks/pcie-by-hand.md).

## Steps

On a CLE-101 leave out the test: do not load the `.bit`, and start at step 3. Loaded into SRAM on a Pi 5, its design does not come up on PCIe ([test-designs issue #329](https://github.com/fpgas-online/fpgas.online-test-designs/issues/329)).

1. Copy the `.bit` and `sqrl_acorn_operational.bin` into `/home/pi` on the Pi, and run every command there. Test the image first: detach the endpoint, load the `.bit` into SRAM over JTAG, bring PCIe back and check it.
2. Take the card's power away, so that it runs its flash image again and not the test load of step 1.

   ```{include} ../inc/power-cycle.inc
   ```

3. On the Pi, keep what the flash holds: `sudo fpgas-acorn-flash dump backup.bin` reads all 32 MiB in about a minute. On 21 December 2026 it took 53 and 54 s ([the record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-7894104201)). It prints the file's SHA-256.
4. From your own machine, copy the file off with `scp pi@HOST:backup.bin .`, adding the options your `ssh` login needs. Run `sha256sum backup.bin` there, and go on only when it prints the SHA-256 of step 3.
5. Copy `sqrl_acorn_operational.bin` into `/home/pi` again, because step 2 cleared it. On the Pi, check that `lspci -nn -s 0001:01:00.0` lists `10ee:7021`, the fpgas.online design that the tool talks to. Then write the image with `sudo fpgas-acorn-flash write sqrl_acorn_operational.bin 0x400000 --idcode 0x3636093`. On a CLE-101 the IDCODE is `0x3631093`. The tool compares the image with the IDCODE you give, not with the card, so read the name on the card first.
6. Take the card's power away again, as in step 2.
7. Copy `sqrl_acorn_operational.bin` into `/home/pi` again. On the Pi, check that the slot holds the image of step 5: `sudo fpgas-acorn-flash verify sqrl_acorn_operational.bin 0x400000`.

:::{warning}
**Do not write the flash with `litepcie_util flash_write`**. It checks nothing before it writes, and without an offset it writes `0x0`, the golden slot. The flash tool `fpgas-acorn-flash` checks the image against the slot and refuses `0x0` without `--i-know-this-writes-golden`.
:::

## Check

Step 7 passes, and `lspci -nn -s 0001:01:00.0` lists the design's ID `10ee:7021` without any JTAG load. The golden image has the same ID, so also run `sudo fpgas-acorn-verify --no-publish`. Its `pcie-bar0` line must name your image, and must not say `running the golden image: the operational slot did not boot`.

From then on the Acorn check fails `pcie-bar0` with `runs '<id>', which is not in release <tag>`. Your image is not in the release its package pins. It then skips the tests that read BAR0, `flash` among them. `--update` does not clear that: a failed test is not a change that the check records.

## If it fails

- **The check says the card runs the golden image.** The new image is bad, and the golden one works. Write a good operational image to `0x400000` as in step 5, and leave `0x0` alone ([Acorn image install faults](../troubleshooting/install-images.md)).
- **No card in `lspci`.** The new image configured but brought no PCIe up, so there was no fallback. Load a good `.bit` into SRAM as in step 1, then write a good image to `0x400000` as in step 5 (not run). If the card does not come up even then, follow [How to recover an Acorn with a bad golden image](../troubleshooting/recovery.md).
- **`fpgas-acorn-flash` refuses to start, because the `litepcie` module is loaded.** Unload it with `sudo rmmod litepcie`, then run the step again.
- **`fpgas-acorn-flash` refuses the write.** The image does not match the slot. The operational slot wants the flavour with the watchdog, and the IDCODE given with `--idcode`.

## Next

- [How to install the fpgas.online images on an Acorn](install-images.md)
- [How to generate multiboot bitstreams by hand](multiboot-bitstreams.md)
