---
type: how-to
owner: documentation maintainers
reader: someone with a Fomu EVT on its Raspberry Pi who wants to load a design into it
review: 2026-11-10
---

# How to load a design onto a Fomu EVT with openFPGALoader

**You have a Fomu EVT on a Pi and a `.bin` bitstream, and want it running.**

The load writes your design into the Fomu's flash, in place of the last one, and starts it. Why the board leaves USB afterwards is on [Programming a Fomu EVT](../overview/programming.md).

:::{warning}
**The Fomu's check replaces your design.** With `fpgas-online-fomu` installed it runs at every start of the Pi. It loads its test designs the same way, and a check that passes ends with the bootloader running. Keep your own copy of the `.bin` file, and load it again after the check.
:::

## What you need

- A Raspberry Pi 3B+ with the Fomu EVT on its GPIO header and on its USB ([How to put a Fomu EVT on its Raspberry Pi](put-on-pi.md)).
- The Fomu packages, which bring `openFPGALoader` ([How to install the Fomu packages](packages.md)), and the debug tool: `sudo apt install fpgas-online-fomu-debug`.
- A bitstream, a `.bin` file for the Fomu EVT, called `design.bin` below. For a first try, the packages bring one that echoes on the serial port: `/usr/share/fpgas-online/fomu/bitstreams/uart-test-fomu/kosagi_fomu_evt.bin`.

## Steps

1. Start the Fomu's bootloader. The command resets the Fomu through the header and waits up to 10 s for it on USB.

   ```console
   $ sudo fpgas-fomu-debug reset
   ```

2. Load the design straight after step 1. The bootloader waits for it, unless the user image's header sets a timeout ([why](../overview/programming.md#the-bootloaders-window)):

   ```console
   $ sudo openFPGALoader -b fomu design.bin
   ```

`sudo` is needed here: the udev rules that come with openFPGALoader do not list the Fomu's `1209:5bf0`.

## Check

- `openFPGALoader` ends without an error message.
- A design with no USB, such as the one for a first try, leaves USB: `lsusb` no longer lists `1209:5bf0`.
- The design for a first try sends back each character that it gets on `/dev/serial0`. [The UART test](../checks/uart-by-hand.md) loads the same design and checks that.

To load another design, start again at step 1.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| `fail: foboot (1209:5bf0) did not come back on USB within 10 s` | The reset through the header did not restart the bootloader, or the USB cable does not reach the Pi | Check the cable, then switch the Pi's power off and on. Then check that `lsusb` lists `1209:5bf0` |
| `error: the closing reset could not be done` | The host is not a Raspberry Pi, the header could not be read, or a line of it was left an output | Switch the Pi's power off and on, then check that `lsusb` lists `1209:5bf0` |
| `openFPGALoader` finds no device | The user image's header set a timeout that has run out, or a design with no USB is running | Do step 1 again, then step 2 straight after it |
| `openFPGALoader` may not open the device | It was run without `sudo` | Run it with `sudo` |

On a site, the operator switches the Pi's power. More faults are on [Fomu EVT programming faults](../troubleshooting/programming-faults.md).

## Next

- [How to run the Fomu EVT UART test by hand](../checks/uart-by-hand.md)
- [Fomu EVT checks](../checks/index.md)
