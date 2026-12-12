---
type: how-to
owner: documentation maintainers
reader: someone with a NeTV2 on a Raspberry Pi 3B+ or Raspberry Pi 5
review: 2026-11-10
---

# How to set up a Raspberry Pi's serial port for a NeTV2

**You have a NeTV2 on a Raspberry Pi and want the Pi's header serial port free for it.** The console must be off it. It covers a Raspberry Pi 3B+ and a Raspberry Pi 5 booted from an SD card. A Pi on a site's network root has them already.

:::{warning}
The NeTV2's serial lines are the Pi's GPIO14 and GPIO15. A design that drives them while the kernel console is on that port sends it garbage. Some of that is SysRq commands that reboot the Pi ([the kernel console on the FPGA UART](../../acorn/setup/rpi-5/pi-settings.md#kernel-console-on-the-fpga-uart)).
:::

## What you need

- A NeTV2 on its Pi ([How to put a NeTV2 on its Raspberry Pi](put-on-pi.md)).
- Root on the Pi, and a way to edit `config.txt` and `cmdline.txt`. The Raspberry Pi documentation says [where the two files are and how they are read](https://www.raspberrypi.com/documentation/computers/configuration.html).

## Steps

1. On a Raspberry Pi 3B+, add the line `dtoverlay=disable-bt` to `config.txt`. It frees the Pi's full UART for GPIO14 and GPIO15, so `/dev/ttyAMA0` exists ([Pi models and serial consoles](../../../setup/pi/models.md)).
2. On a Raspberry Pi 5, add `dtoverlay=uart0-pi5` to `config.txt`, under a line `[pi5]`. `disable-bt` does not give a Pi 5 this port ([the overlay](../../acorn/setup/rpi-5/serial-and-console.md#the-overlay)).
3. In `cmdline.txt`, replace every `console=serial0,...` and `console=ttyAMA0,...` item. Use `console=tty1` on a Raspberry Pi 3B+ and `console=ttyAMA10,115200` on a Raspberry Pi 5, the consoles of welland's root ([Pi models and serial consoles](../../../setup/pi/models.md)).
4. Switch SysRq off for every boot: run `echo 'kernel.sysrq=0' | sudo tee /etc/sysctl.d/90-netv2.conf`.
5. Reboot the Pi.

## Check

- `ls -l /dev/ttyAMA0` lists the device. It is the port the NeTV2's tests use ([Serial device by Raspberry Pi model](../overview/specifications.md#serial-device-by-raspberry-pi-model)).
- `cat /proc/cmdline` has no item `console=serial0` or `console=ttyAMA0`.
- `sysctl kernel.sysrq` prints `kernel.sysrq = 0`.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| No `/dev/ttyAMA0` on a Raspberry Pi 5 | The overlay line is missing, or is not under `[pi5]` | Do step 2, then reboot ([Acorn wiring faults on a Raspberry Pi 5](../../acorn/troubleshooting/rpi-5-wiring.md)) |
| No `/dev/ttyAMA0` on a Raspberry Pi 3B+, and `/dev/ttyS0` is there | Bluetooth still holds the full UART | Do step 1, then reboot |
| The Pi reboots when a serial design loads | The kernel console is on the NeTV2's serial port, with SysRq on | Do steps 3 and 4, then reboot |

## Next

- [How to install the NeTV2 packages](packages.md)
- [How to free a NeTV2's serial port before a test](free-serial-port.md)
- [NeTV2 wiring to a Raspberry Pi](wiring.md#primary-uart)
