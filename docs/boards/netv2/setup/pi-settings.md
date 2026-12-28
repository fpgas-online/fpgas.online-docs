---
type: how-to
owner: documentation maintainers
reader: someone with a NeTV2 on a Raspberry Pi 3B+ or Raspberry Pi 5
review: 2026-11-10
---

# How to set up a Raspberry Pi's serial port for a NeTV2

**You want the Pi's header serial port free for a NeTV2.** Do this before the board is on the Pi, because a NeTV2 with power starts the design in its flash. The page covers a Raspberry Pi 3B+ and a Raspberry Pi 5 that start from an SD card. A Pi that starts from a site's network has these settings already.

:::{warning}
The NeTV2's serial lines are the Pi's GPIO14 and GPIO15. A design that drives them while the kernel console is on that port sends it garbage. Some of that is SysRq commands that reboot the Pi ([the kernel console on the FPGA UART](../../acorn/setup/rpi-5/pi-settings.md#kernel-console-on-the-fpga-uart)).
:::

## What you need

- A Raspberry Pi 3B+ or 5 that starts Raspberry Pi OS from its SD card, with no NeTV2 on it. Raspberry Pi's [getting started guide](https://www.raspberrypi.com/documentation/computers/getting-started.html) says how to write the card and switch ssh on.
- A login on the Pi with `sudo`. The two files to edit are `/boot/firmware/config.txt` and `/boot/firmware/cmdline.txt` ([Raspberry Pi's configuration guide](https://www.raspberrypi.com/documentation/computers/configuration.html)).

## Steps

1. On a Raspberry Pi 3B+, add the line `dtoverlay=disable-bt` to `config.txt`. On Pis before the Pi 5 it "restores UART0/ttyAMA0 over GPIOs 14 & 15" ([the overlays README](https://github.com/raspberrypi/linux/blob/rpi-6.12.y/arch/arm/boot/dts/overlays/README)), so `/dev/ttyAMA0` exists.
2. On a Raspberry Pi 5, add two lines at the end of `config.txt`: `[pi5]`, and under it `dtoverlay=uart0-pi5`. The overlay will "Enable uart 0 on GPIOs 14-15. Pi 5 only" ([the overlays README](https://github.com/raspberrypi/linux/blob/rpi-6.12.y/arch/arm/boot/dts/overlays/README)). `disable-bt` does not give a Pi 5 this port ([the overlay](../../acorn/setup/rpi-5/serial-and-console.md#the-overlay)).
3. In `cmdline.txt`, which is one line, delete every item that starts with `console=serial0` or `console=ttyAMA0`: they put the kernel console on GPIO14 and GPIO15. Keep one console off those pins, such as `console=tty1`, the screen, on a Pi 3B+, or `console=ttyAMA10,115200`, the Pi 5's debug UART. Those are the values in infra's `cmdline.txt.j2` and `cmdline-pi5.txt.j2` ([Pi models and serial consoles](../../../setup/pi/models.md)).
4. Switch SysRq off for every boot: run `echo 'kernel.sysrq=0' | sudo tee /etc/sysctl.d/99-netv2.conf`.
5. Reboot the Pi.

## Check

- `ls -l /dev/ttyAMA0` lists the device. It is the port the NeTV2's tests use ([Serial device by Raspberry Pi model](../overview/specifications.md#serial-device-by-raspberry-pi-model)).
- `cat /proc/cmdline` has no item `console=serial0` or `console=ttyAMA0`.
- `/usr/sbin/sysctl kernel.sysrq` prints `kernel.sysrq = 0`. The full path is needed: `/usr/sbin` is not on the `pi` user's `PATH`.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| No `/dev/ttyAMA0` on a Raspberry Pi 5 | The overlay line is missing, or is not under `[pi5]` | Do step 2, then reboot |
| No `/dev/ttyAMA0` on a Raspberry Pi 3B+, and `/dev/ttyS0` is there | Bluetooth still holds the full UART | Do step 1, then reboot |
| The Pi reboots when a serial design loads | The kernel console is on the NeTV2's serial port, with SysRq on | Do steps 3 and 4, then reboot |

## Next

- [How to put a NeTV2 on its Raspberry Pi](put-on-pi.md)
- [How to install the NeTV2 packages](packages.md)
- [How to free a NeTV2's serial port before a test](free-serial-port.md)
- [NeTV2 wiring to a Raspberry Pi](wiring.md#primary-uart)
