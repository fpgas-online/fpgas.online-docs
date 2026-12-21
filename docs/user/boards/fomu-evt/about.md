---
type: explanation
owner: documentation maintainers
reader: a visitor choosing a board on welland.fpgas.online
review: 2027-06-20
---

# A Fomu EVT on fpgas.online

This page explains what a Fomu EVT is and what a visitor can do with one on welland.fpgas.online. It does not cover
setting one up, which is [Fomu EVT](../../../boards/fomu-evt/index.md) under Admin documentation.

## The board

The Fomu is a tiny FPGA board that fits inside a USB Type-A port. The EVT is a larger board made to test its
design, 90 mm by 50 mm. It is built around the same FPGA, a Lattice iCE40UP5K with native USB. The board enumerates as a
USB device by itself, and it is programmed over USB DFU, not over JTAG
([The Fomu EVT board](../../../boards/fomu-evt/overview/board.md)).

## The host

```{figure} ../../../boards/fomu-evt/setup/on-pi-figure/fomu-evt-on-pi.svg
:figclass: only-light
:alt: The Fomu EVT face up on a Raspberry Pi 3B+, with a cable from its USB plug at the SD card end to a USB port at the other end

Adapted from the [EVT2 layout](https://github.com/im-tomu/fomu-hardware/blob/evt2/hardware/pcb/tomu-fpga.kicad_pcb) © 2018 Sean Cross, [BSD 3-Clause](https://github.com/im-tomu/fomu-hardware/blob/evt2/LICENSE). Both boards are to one scale.
```

```{figure} ../../../boards/fomu-evt/setup/on-pi-figure/fomu-evt-on-pi-dark.svg
:figclass: only-dark
:alt: The Fomu EVT face up on a Raspberry Pi 3B+, with a cable from its USB plug at the SD card end to a USB port at the other end

Adapted from the [EVT2 layout](https://github.com/im-tomu/fomu-hardware/blob/evt2/hardware/pcb/tomu-fpga.kicad_pcb) © 2018 Sean Cross, [BSD 3-Clause](https://github.com/im-tomu/fomu-hardware/blob/evt2/LICENSE). Both boards are to one scale.
```

At welland the Fomu EVT is on a Raspberry Pi, with a USB analyser between the board and its host
([welland](../../../sites/welland.md)). It sits on the Pi's 40-pin header, and a cable joins it to the Pi's USB.

## What the board page offers

A Fomu's page is the page every board has: a terminal, an upload, the camera and a Reset
([the board page](../board-page.md)). The camera shows the Fomu's upper face, with its RGB LED
([The camera on a board](../camera.md)).

## Loading a design

No visitor has loaded a design into the Fomu. The page's upload only puts a file on the host.

The way in is the Fomu's DFU bootloader, which waits for a load after each reset of the Fomu, unless the user image's header sets a timeout. A check that
passes starts it again as its last step. A visitor's load after that step has not been tried
([test-designs issue #135](https://github.com/fpgas-online/fpgas.online-test-designs/issues/135),
[docs issue #203](https://github.com/fpgas-online/fpgas.online-docs/issues/203)).

## What the Fomu runs after a check

A check that passes ends by resetting the Fomu into its bootloader, which is on USB as `1209:5bf0`. The user image is
the last test design that the check loaded. The bootloader starts it only if its header asks for that
([Programming a Fomu EVT](../../../boards/fomu-evt/overview/programming.md)). For the image the check leaves, it
did not: after the boot check of 18 December 2026, the Fomu EVT at welland stayed in its bootloader, on USB as `1209:5bf0`, from 10:04 that day to at least 07:40 on 21 December ([docs issue #326](https://github.com/fpgas-online/fpgas.online-docs/issues/326)).

## Designs on the host

Where the Fomu packages are installed, the host carries the test bitstreams in
`/usr/share/fpgas-online/fomu/bitstreams/` ([fpgas-verify: installing it](../../../verify/installing.md)).
