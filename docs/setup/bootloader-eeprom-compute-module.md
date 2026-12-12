---
type: how-to
owner: documentation maintainers
reader: someone with a Compute Module in a Compute Blade who wants to know whether its bootloader needs anything
review: 2027-01-12
---

# How to check the bootloader of a Compute Module in a blade

This page is for a Compute Module 5 in a Compute Blade. It says whether the
module's bootloader needs anything. It changes nothing on the blade. A Raspberry
Pi 5 has [its own page](bootloader-eeprom-pi5.md).

## What you need

- A login on the blade.
- A Compute Module 5. On both Compute Module 4 blades that were tried (pi14 at ps1 and pi18 at ps1), `vcgencmd`
  [hangs and does not return](https://github.com/fpgas-online/fpgas.online-test-designs/issues/211), and why is
  not known. Do not run the command below on a Compute Module 4 that somebody else is using.

## Steps

1. On the blade, read the bootloader's settings.

   ```console
   $ vcgencmd bootloader_config
   [all]
   BOOT_UART=1
   # Default BOOT_ORDER for provisioning
   # SD -> NVMe -> USB -> Network
   BOOT_ORDER=0xf2461
   ```

2. Find the `BOOT_ORDER` line and read its digits from the last to the first.
   Each digit is one place the blade tries to start from.

   ```{image} bootloader-eeprom/boot-order-blade.svg
   :alt: 0xf2461 read from its last digit: SD card, NVMe, USB, then the network, then round again
   :width: 100%
   :class: only-light
   ```

   ```{image} bootloader-eeprom/boot-order-blade-dark.svg
   :alt: 0xf2461 read from its last digit: SD card, NVMe, USB, then the network, then round again
   :width: 100%
   :class: only-dark
   ```

(does-this-blade-need-anything)=
## Check

The blade needs nothing in either of these cases:

- it starts from the network, and `BOOT_ORDER` has a `2` in it;
- it is meant to start from its own SSD or card, and does.

The bootloader's date does not matter, and neither does `UPDATE AVAILABLE` from
`rpi-eeprom-update`.

(why-there-are-no-upgrade-steps)=
## If it fails

- **You see** no `2` in `BOOT_ORDER`, on a blade that must start from the network.
  **Cause:** its bootloader never tries the network. **Fix:** this depends on whose
  blade it is. For an fpgas.online blade, [open an issue](https://github.com/fpgas-online/fpgas.online-docs/issues)
  with the output above. On your own blade, follow Raspberry Pi's [Compute Module
  EEPROM bootloader](https://www.raspberrypi.com/documentation/computers/compute-module.html#compute-module-eeprom-bootloader).
  It writes the bootloader over USB. The [Dev model of the blade](https://docs.computeblade.com/blade/getting-started/image)
  has the USB port and the button for that. [What locks a Compute Module's
  bootloader](bootloader-eeprom-lock.md#compute-modules) depends on the carrier board.

## Next

- [The bootloader EEPROM lock](bootloader-eeprom-lock.md)
- [Set up an Acorn on a Compute Blade](../boards/acorn/setup/compute-blade/index.md)
