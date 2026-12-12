---
type: landing
owner: documentation maintainers
reader: someone about to put a Fomu EVT on a Raspberry Pi
review: 2026-11-10
---

# Setting up a Fomu EVT

## Set the Pi up, in this order

These pages are for a Raspberry Pi 3B+. They do not cover a Raspberry Pi 5: its header's serial port needs another setting.

1. [How to set up a Raspberry Pi's serial port for a Fomu EVT](pi-settings.md): the overlay, the console and SysRq, before the board is on the Pi.
2. [How to put a Fomu EVT on its Raspberry Pi](put-on-pi.md): which way round, the USB cable, and what may give it power.
3. [How to install the Fomu packages](packages.md): the fpgas.online packages for the board, and the check.

## Use the board

- [How to load a design onto a Fomu EVT with openFPGALoader](load-design.md): a bitstream into the board's flash over USB.
- [Fomu EVT wiring to a Raspberry Pi](wiring.md): every pin of the header, and the serial port.

```{toctree}
:hidden:

pi-settings
put-on-pi
packages
load-design
wiring
```
