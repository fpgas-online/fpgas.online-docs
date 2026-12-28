---
type: how-to
owner: documentation maintainers
reader: someone with an Arty A7 on its Raspberry Pi who wants a design to stay on it
review: 2026-11-10
---

# How to write a design into an Arty A7's flash

**You have an Arty A7 and a bitstream, and want the design to survive power cycles.**

**Both steps stop the design that is running.** To reach the flash, openFPGALoader first loads a design of its own into the FPGA. The write changes the on-board SPI flash, so step 1 keeps a copy of the bitstream region first. A load that is only run is on [How to load a design onto an Arty A7](load-design.md).

Nobody has carried out this procedure, so what a correct run prints is not known ([test-designs issue #248](https://github.com/fpgas-online/fpgas.online-test-designs/issues/248)). No Arty was available for the docs checks of 22 December 2026 (docs issue 254). The boot check runs step 1's read at every start, but never step 2's write.

## What you need

- An Arty A7-35T joined to the Raspberry Pi by its USB cable ([How to connect an Arty A7 to its Raspberry Pi](connect.md)). The commands are for that board.
- The jumper cap on the Arty's **JP1**, the one marked **MODE**. Without it the FPGA does not start from the flash ([Arty A7 reference manual](https://media.digikey.com/pdf/Data%20Sheets/Digilent%20PDFs/Arty_A7_RM_Web.pdf), section 4).
- `openFPGALoader` on the Raspberry Pi ([How to install the Arty A7 packages](packages.md)).
- A bitstream, a `.bit` file, called `design.bit` below.

## Steps

1. On the Raspberry Pi, keep a copy of the bitstream region. That is the first 2228224 bytes of the flash. `ls -l backup.bin` shows 2228224 bytes. Copy `backup.bin` to your own machine: a netbooted Pi loses it at its next reboot.

   ```console
   $ openFPGALoader -b arty --dump-flash --file-size 2228224 backup.bin
   ```

2. On the Raspberry Pi, write the design to the flash and read it back.

   ```console
   $ openFPGALoader -b arty --write-flash --verify design.bit
   ```

To put the old bitstream back, run step 2 with `backup.bin` in place of `design.bit`.

## Check

- `openFPGALoader` reads the flash back and ends without an error.
- The design starts by itself after a power cycle. Unplug the Arty's USB cable, and its power socket if that is in use, and plug it in again. The **DONE** LED lights, and the design runs.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| no `/dev/ttyUSB*` device at all | the Arty's FTDI is not on USB; a board in that state cannot be programmed or reached on its console | run `lsusb`. If it does not list the FT2232H, `0403:6010`, check the USB cable between the board and the Pi |
| the design does not start after a power cycle | JP1 is open, so the FPGA does not read the flash | put the cap on JP1, then do the power cycle again |
| `openFPGALoader` may not open the USB device | the Arty was plugged in before the packages were installed; or your user is not in the group `plugdev` | unplug the USB cable and plug it in again. If that does not help, run the commands with `sudo` |

## Next

- [How to load a design onto an Arty A7](load-design.md)
- [Programming an Arty A7](../overview/programming.md)
