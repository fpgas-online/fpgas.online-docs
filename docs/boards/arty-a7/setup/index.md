---
type: landing
owner: documentation maintainers
reader: someone about to put an Arty A7 on a Raspberry Pi
review: 2026-11-10
---

# Setting up an Arty A7

## Set the board up, in this order

1. [How to connect an Arty A7 to its Raspberry Pi](connect.md): the USB cable, the Ethernet adapter, the three ribbons and the power.
2. [How to install the Arty A7 packages](packages.md): the fpgas.online packages for the board, and the check.

## Use the board

- [How to load a design onto an Arty A7](load-design.md): run a design in the FPGA until the next power cycle.
- [How to write a design into an Arty A7's flash](write-flash.md): keep a design across power cycles.
- [Arty A7 wiring to a Raspberry Pi](wiring.md): the cables, signal by signal.

```{toctree}
:hidden:

connect
packages
load-design
write-flash
wiring
```
