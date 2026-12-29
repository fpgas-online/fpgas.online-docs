---
type: how-to
owner: documentation maintainers
reader: someone with a Fomu EVT and a Raspberry Pi 3B+
review: 2026-11-10
---

# How to set up a Raspberry Pi's serial port for a Fomu EVT

**You want the Pi's header serial port free for a Fomu EVT.** Do this before the board is on the Pi. A Fomu with power starts the bootloader in its flash, which can start the design there.

The page covers a Raspberry Pi 3B+ that starts from an SD card. At welland the Fomu EVT is on a Pi 3B+ ([the Fomu EVT](../../../user/boards/fomu-evt/about.md)). Nobody has recorded a Fomu EVT on a Raspberry Pi 5, and there step 1 does not give the header its serial port. So use a Pi 3B+. A Pi that starts from a site's network has these settings already.

:::{warning}
The Fomu's serial lines are the Pi's GPIO 14 and GPIO 15. A design that drives them while the kernel console is on that port sends it garbage. Some of that is SysRq commands that reboot the Pi ([the kernel console on the FPGA UART](../../acorn/setup/rpi-5/pi-settings.md#kernel-console-on-the-fpga-uart)).
:::

## What you need

- A Raspberry Pi 3B+ that starts Raspberry Pi OS from its SD card, with no Fomu on it. Raspberry Pi's [getting started guide](https://www.raspberrypi.com/documentation/computers/getting-started.html) says how to write the card and switch ssh on.
- A login on the Pi with `sudo`. The two files to edit are `/boot/firmware/config.txt` and `/boot/firmware/cmdline.txt` ([Raspberry Pi's configuration guide](https://www.raspberrypi.com/documentation/computers/configuration.html)).

## Steps

1. On the Pi, add `dtoverlay=disable-bt` to `config.txt`, which gives the header's GPIO 14 and 15 the full UART, `/dev/ttyAMA0` ([the overlay's README](https://github.com/raspberrypi/firmware/blob/master/boot/overlays/README)).
2. In `cmdline.txt`, which is one line, delete every item that starts with `console=serial0`, `console=ttyAMA0` or `console=ttyS0`.
3. In the same line, keep exactly one `console=tty1`, which also takes the login off the port, because the login follows the console.
4. Switch SysRq off for every boot: run `echo 'kernel.sysrq=0' | sudo tee /etc/sysctl.d/99-fomu.conf`.
5. Reboot the Pi.

## Check

- `readlink -f /dev/serial0` prints `/dev/ttyAMA0`. Which set-up gives another name is on [Fomu EVT wiring](wiring.md#which-uart-the-header-uses).
- `cat /proc/cmdline` has no item `console=serial0`, `console=ttyAMA0` or `console=ttyS0`.
- `/usr/sbin/sysctl kernel.sysrq` prints `kernel.sysrq = 0`. The full path is needed: `/usr/sbin` is not on the `pi` user's `PATH`.
- `systemctl list-units 'serial-getty@*'` lists no login on `ttyAMA0` or `ttyS0`.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| `readlink` prints `/dev/ttyS0` | Bluetooth still holds the full UART | Do step 1, then reboot |
| A `serial-getty@` unit is still listed | The console is still on the port, or the login was enabled by hand | Do steps 2 and 3. Then run `sudo systemctl disable --now` with the name of the unit |
| The Pi reboots when a serial design loads | The kernel console is on the Fomu's serial port, with SysRq on | Do steps 2 to 4, then reboot |

To have the login back later, put `console=serial0,115200` into `cmdline.txt` again, as [Raspberry Pi's documentation](https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/configuration/boot-behaviour.adoc) gives it, and reboot. A login that somebody masked needs `sudo systemctl unmask` with its unit name first, such as `serial-getty@ttyAMA0.service`. SysRq stays off until you delete step 4's file, `/etc/sysctl.d/99-fomu.conf`.

## Next

- [How to put a Fomu EVT on its Raspberry Pi](put-on-pi.md)
- [How to install the Fomu packages](packages.md)
- [How to run the Fomu EVT UART test by hand](../checks/uart-by-hand.md)
