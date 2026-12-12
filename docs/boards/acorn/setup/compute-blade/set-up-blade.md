---
type: how-to
owner: documentation maintainers
reader: someone with a Compute Blade of their own that is about to carry an Acorn
review: 2026-11-10
---

# How to set up a Compute Blade for an Acorn

**You want a Compute Blade's GPIO14 free for an Acorn's JTAG, and no kernel console there.** Do this before the card's cables are on the blade's headers.

These steps have not been run on a blade ([test-designs issue #241](https://github.com/fpgas-online/fpgas.online-test-designs/issues/241) records what has). They can leave you without a login, so read What you need first.

The page is for a blade with a Compute Module 5 that starts Raspberry Pi OS from its own storage. For a blade that starts from a site's network, follow [How to make a Compute Blade boot ready for JTAG](../../checks/compute-blade-jtag.md) instead.

On a blade, JTAG and the serial port share GPIO14 ([why](shared-line.md)). These steps choose JTAG. The check's serial tests need a converted card, and a card is not converted on a blade.

## What you need

- A Compute Blade with a Compute Module 5, with no Acorn cable on its headers.
- A login on the blade **over the network (ssh)**, with `sudo`. The steps switch the login on the header's serial port off.
- A way to write the blade's storage from another computer, in case the blade does not start. For a module's eMMC, see Uptime Lab's [USB boot guide](https://docs.computeblade.com/blade/advanced-guides/usbboot). Without one, do not change these files.

## Steps

1. Keep a copy of the two files you are about to change.

   ```console
   $ sudo cp /boot/firmware/config.txt /boot/firmware/config.txt.before-acorn
   $ sudo cp /boot/firmware/cmdline.txt /boot/firmware/cmdline.txt.before-acorn
   ```

2. Open `config.txt` with `sudo nano /boot/firmware/config.txt`. Raspberry Pi OS as it comes has no line for the serial port, so add these two at the end of the file:

   ```text
   [all]
   enable_uart=0
   ```

   Take out every line `enable_uart=1` and `uart_2ndstage=1`, and every line that starts with `dtoverlay=uart0` or `dtparam=uart0`.

3. Open `cmdline.txt` with `sudo nano /boot/firmware/cmdline.txt`. Take out `console=serial0,115200` and any `console=ttyAMA0` item. Leave `console=tty1`, and keep the file on one line.

4. Switch SysRq off for every start.

   ```console
   $ echo 'kernel.sysrq=0' | sudo tee /etc/sysctl.d/99-acorn.conf
   ```

5. Restart the blade with `sudo reboot`.

## Check

- `ls /dev/ttyAMA0` reports `No such file or directory`.
- `cat /proc/cmdline` has no item `console=serial0` or `console=ttyAMA0`.
- `sysctl kernel.sysrq` prints `kernel.sysrq = 0`.

Once the card is fitted, steps 7 and 8 of [How to make a Compute Blade boot ready for JTAG](../../checks/compute-blade-jtag.md) check GPIO14 before JTAG runs.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| `/dev/ttyAMA0` is still there | A line in `config.txt` still switches it on | Do step 2 again, then restart |
| `console=serial0` is still there | `cmdline.txt` was not saved | Do step 3 again, then restart |
| The blade does not start | A bad line in one of the two files | Reach its storage from another computer, and copy both `.before-acorn` files over the originals |

To undo all of it, put the two copies back, remove `/etc/sysctl.d/99-acorn.conf` and restart.

## Next

- [The two cables on a Compute Blade](cables.md)
- [Power for an Acorn](../power.md)
