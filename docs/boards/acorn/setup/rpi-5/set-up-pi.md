---
type: how-to
owner: documentation maintainers
reader: someone with a Raspberry Pi 5 that is about to carry an Acorn
review: 2026-11-10
---

# How to set up a Raspberry Pi 5 for an Acorn

**You want a Raspberry Pi 5 ready for an Acorn, with its serial port free and its PCIe port on.**

Do this before the card's cables are on the Pi's header. The page is for a Pi 5 that starts Raspberry Pi OS from its own card or drive. A Pi that starts from fpgas.online's network has its own settings: [A Raspberry Pi 5's settings for an Acorn](pi-settings.md) lists them. The steps have not been run on a Pi that starts from its own card. On a Pi at welland only the Check could run, and it matched ([bench run of 21 Dec 2026](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-7894104201)).

:::{warning}
**The card's serial wires go to the Pi's GPIO14 and GPIO15.** A design that sends there while the kernel console is on that port gives the kernel garbage. Some of it is SysRq commands that restart or crash the Pi ([why](serial-and-console.md#the-kernel-console)).
:::

## What you need

- A Raspberry Pi 5 that starts Raspberry Pi OS, with no Acorn cable on its header. Raspberry Pi's [getting started guide](https://www.raspberrypi.com/documentation/computers/getting-started.html) says how to write the card and switch ssh on.
- A login on the Pi with `sudo`.

## Steps

1. Keep a copy of the two files you are about to change.

   ```console
   $ sudo cp /boot/firmware/config.txt /boot/firmware/config.txt.before-acorn
   $ sudo cp /boot/firmware/cmdline.txt /boot/firmware/cmdline.txt.before-acorn
   ```

2. Open `config.txt` with `sudo nano /boot/firmware/config.txt` and add these lines at its end. The first setting switches the PCIe port on, as [Waveshare's page for the HAT](https://www.waveshare.com/wiki/PoE_M.2_HAT%2B_(B)) asks. The second switches the header's serial port on. A Pi 5 leaves both off: Raspberry Pi's [overlays README](https://github.com/raspberrypi/linux/blob/73f9ff1d14b6/arch/arm/boot/dts/overlays/README) gives `pciex1` the default "off", and [the overlay](serial-and-console.md#the-overlay) says why the serial port is off.

   ```text
   [pi5]
   dtparam=pciex1
   dtoverlay=uart0-pi5

   [all]
   ```

3. Open `cmdline.txt` with `sudo nano /boot/firmware/cmdline.txt`. Replace `console=serial0,115200` with `console=ttyAMA10,115200`, the Pi 5's own debug connector. Do the same to any `console=ttyAMA0` item. If the file has neither, change nothing in it. Leave everything else as it is, and keep the file on one line.

4. Switch SysRq off for every start.

   ```console
   $ echo 'kernel.sysrq=0' | sudo tee /etc/sysctl.d/99-acorn.conf
   ```

5. Restart the Pi with `sudo reboot`.

## Check

- `ls -l /dev/ttyAMA0` lists the device.
- `cat /proc/cmdline` has no item `console=serial0` or `console=ttyAMA0`.
- `sysctl kernel.sysrq` prints `kernel.sysrq = 0`.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| No `/dev/ttyAMA0` | The overlay line is missing, or is not under `[pi5]` | Do step 2 again, then restart |
| `console=serial0` is still there | `cmdline.txt` was not saved, or another copy was changed | Do step 3 again on `/boot/firmware/cmdline.txt`, then restart |
| The Pi does not start | `cmdline.txt` is not one line, or `config.txt` has a bad line | Put the Pi's card in another computer, and copy both `.before-acorn` files over the originals |

To undo all of it, put the two copies back, remove the SysRq file and restart:

```console
$ sudo cp /boot/firmware/config.txt.before-acorn /boot/firmware/config.txt
$ sudo cp /boot/firmware/cmdline.txt.before-acorn /boot/firmware/cmdline.txt
$ sudo rm /etc/sysctl.d/99-acorn.conf
$ sudo reboot
```

## Next

- [Waveshare's page for the HAT](https://www.waveshare.com/wiki/PoE_M.2_HAT%2B_(B))
- [The two cables on a Raspberry Pi 5](cables.md)
- [Power for an Acorn](../power.md)
