---
type: how-to
owner: documentation maintainers
reader: a visitor with a Fomu EVT's page open on welland.fpgas.online
review: 2026-11-10
---

# How to load a design onto a Fomu EVT from its board page

**You have a Fomu EVT's page open on welland.fpgas.online and a `.bin` bitstream for it. You want the design to
run**. After the host starts, its boot check, when it passes, rewrites the Fomu's user image by DFU and leaves the bootloader
waiting for a load. A reset or a reboot empties `/home/pi`, uploads included, and replaces a design you loaded.

:::{admonition} Not possible today
:class: warning

A visitor cannot load a design onto the Fomu yet: [A Fomu EVT on fpgas.online](about.md#loading-a-design).
As the `pi` user, step 3 stops with `Open device 1209:5bf0 Not found`, because no udev rule lets that user open the
bootloader ([fpgas.online-fpga-tools issue 33](https://github.com/fpgas-online/fpgas.online-fpga-tools/issues/33)). These steps are for the day that it works.
:::

## What you need

- A Fomu EVT's page, from [the welland list](https://welland.fpgas.online/fpgas/): a board whose label says Fomu.
- A `.bin` file for the Fomu, here `design.bin`.

## Steps

1. Upload the file with the page's **upload** button. It goes into `/home/pi/Uploads/` on the host.
2. In the page's terminal, find `1209:5bf0` in the list. The Fomu is then in its DFU bootloader.

   ```console
   $ lsusb
   ```

3. Load the design while `lsusb` lists `1209:5bf0`. The bootloader writes it into the Fomu's user image in its flash and starts
   it. The user image is the slot made for user designs: the next load replaces it, and the bootloader is untouched.

   ```console
   $ openFPGALoader -b fomu Uploads/design.bin
   ```

## Check

`openFPGALoader` ends without an error message. A design with no USB core, such as the UART echo, leaves USB, so
`lsusb` no longer lists `1209:5bf0`. That is expected. Such a design talks over the Pi's header pins, opened as
`/dev/serial0`.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| `1209:5bf0` is not in `lsusb` before the load | a bitstream with no USB core is running, or the user image's header told the bootloader to start it | press Reset, as on [How to reset a board](../reset.md): the Reset is a PoE power cycle of the host. After it, the host's boot check, when it passes, rewrites the Fomu's user image by DFU and leaves the bootloader running. Wait about two minutes, upload `design.bin` again, because the reset emptied `Uploads`, and load while `lsusb` lists `1209:5bf0` |

More faults are on [Fomu EVT programming faults](../../../boards/fomu-evt/troubleshooting/programming-faults.md).

## Next

- [A Fomu EVT on fpgas.online](about.md)
- [How to reset a board](../reset.md)
