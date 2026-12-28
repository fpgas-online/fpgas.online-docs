---
type: how-to
owner: documentation maintainers
reader: someone with an Arty A7 on its Raspberry Pi who wants to run a design on it
review: 2026-11-10
---

# How to load a design onto an Arty A7

**You have an Arty A7 and a bitstream, and want to run the design on the board.**

This is a volatile load: the design is lost at the next power cycle. To keep a design, use [How to write a design into an Arty A7's flash](write-flash.md). The load replaces the design that is running. So does the [check](packages.md), which loads its test designs one after the other at every start of the Pi.

Nobody has recorded what a correct run prints ([test-designs issue #248](https://github.com/fpgas-online/fpgas.online-test-designs/issues/248)).

:::{warning}
**Are the three ribbons on? Then pins 2, 3 and 4 of JA and of JB are the same wires**: the PMOD HAT joins them ([Raspberry Pi PMOD HAT](../../pmod/rpi-hat.md)). A design that drives both ends of one of them sets two outputs of the FPGA against each other. The other ribbon wires go to pins of the Pi. Take the ribbons off, with both boards off, unless your design is made for them.
:::

## What you need

- The Arty A7 joined to the Raspberry Pi by its USB cable ([How to connect an Arty A7 to its Raspberry Pi](connect.md)).
- `openFPGALoader` on the Raspberry Pi ([How to install the Arty A7 packages](packages.md)).
- A bitstream, a `.bit` file made for your Arty, called `design.bit` below. For a first try on an Arty A7-35T, the packages bring one that echoes printable characters on the serial port: `/usr/share/fpgas-online/arty/bitstreams/uart-test-arty/digilent_arty.bit`.

## Steps

1. On the Raspberry Pi, load the design into the FPGA. The name `arty` is the Arty A7-35T; for an Arty A7-100T write `arty_a7_100t` in its place.

   ```console
   $ openFPGALoader -b arty design.bit
   ```

This needs no `sudo` if your user is in the group `plugdev`. A udev rule that comes with the fpgas.online openFPGALoader opens the Arty's USB chip to that group ([the rule](https://github.com/mithro/openFPGALoader/blob/2e5bcf3b2c853de075daf4ac4cb0bb7133008779/99-openfpgaloader.rules#L14)). To join it, run `sudo usermod -aG plugdev $USER`, then log out and in again; `id` then lists `plugdev`. On the fleet's Pis the user `pi` is in it, as `id` showed on 24 December 2026.

## Check

- The load's last line ends with `done 1`. With `done 0` the FPGA is not configured, whatever the exit status; the STAT register printed under it says why.
- The design for a first try sends back each printable character it gets on `/dev/ttyUSB1`; its LiteX BIOS acts on control characters instead. [The UART test](../checks/uart-by-hand.md) loads the same design and checks that.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| no `/dev/ttyUSB*` device at all | the Arty's FTDI is not on USB; a board in that state cannot be programmed or reached on its console | run `lsusb`. If it does not list the FT2232H, `0403:6010`, check the USB cable between the board and the Pi |
| `openFPGALoader` may not open the USB device | the Arty was plugged in before the packages were installed; or your user is not in the group `plugdev` | unplug the USB cable and plug it in again. If that does not help, run the command with `sudo` |
| `done 0` | the FPGA did not take the file: the STAT register printed under the last line says why | check that the name after `-b` and the file are both for your Arty |

## Next

- [How to write a design into an Arty A7's flash](write-flash.md)
- [How to run the Arty A7 UART test by hand](../checks/uart-by-hand.md)
