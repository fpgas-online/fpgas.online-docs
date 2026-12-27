---
type: explanation
owner: documentation maintainers
reader: a visitor choosing a board on welland.fpgas.online
review: 2027-06-27
---

# A Fomu EVT on fpgas.online

This page explains what a Fomu EVT is and what a visitor can do with one on welland.fpgas.online. It does not cover
setting one up, which is [Fomu EVT](../../../boards/fomu-evt/index.md) under Admin documentation.

## The board

The Fomu is a tiny FPGA board that fits inside a USB Type-A port. The EVT is a larger board made to test its
design, 90 mm by 50 mm. It is built around the same FPGA, a Lattice iCE40UP5K, whose USB is a soft core in the FPGA's fabric. The board enumerates as a
USB device by itself, and it is programmed over USB DFU, not over JTAG
([Fomu EVT specifications](../../../boards/fomu-evt/overview/specifications.md)).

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

At welland the Fomu EVT is on a Raspberry Pi 3B+. It sits on the Pi's 40-pin header, where its boot check finds it
([`fomu.py`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/d94e0fd85bced7d2a1bef62afa74d5779bc052fd/verify/src/fpgas_online_verify/boards/fomu.py#L1-L5)),
and a cable joins it to the Pi's USB. The host's USB also lists an OpenVizsla USB analyser
([test-designs issue #135](https://github.com/fpgas-online/fpgas.online-test-designs/issues/135)), `1d50:607c` (test-designs `docs/hardware/fomu-evt.md`).

## What the board page offers

A Fomu's page is the page every board has: a terminal, an upload, the camera and a Reset
([the board page](../board-page.md)). The camera shows the Fomu's upper face, with its RGB LED
([The camera on a board](../camera.md)).

## Loading a design

A visitor loads a design onto the Fomu from its page: [How to load a design onto a Fomu EVT from its board
page](load.md). The page's upload puts the file in `/home/pi/Uploads/` on the host. The terminal runs as the `pi`
user, and a udev rule lets that user open the Fomu's bootloader on USB, `1209:5bf0`. `openFPGALoader -b fomu` then hands the design to the bootloader, which starts it.

On welland's Fomu on 23 December 2026 the rule was in place, and the load as `pi` took about 6 s ([bench run](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-7955643324)). The Fomu then left USB, and on
the camera the bootloader's cyan light went dark while a red light stayed lit. Whether the design is also written
into the Fomu's flash has not been measured ([test-designs issue 260](https://github.com/fpgas-online/fpgas.online-test-designs/issues/260)).

Each time the host starts, its boot check loads test designs into the Fomu by DFU and tests
them ([test-designs issue #135](https://github.com/fpgas-online/fpgas.online-test-designs/issues/135)). It runs as root: its service, test-designs `packaging/debs/fpgas-verify.service`, names no other user.

On 23 December 2026 the bootloader was back on USB 60 s after a Reset (the same bench run). The check then took it off USB and back until it
passed, 97 s after the press. In that Reset the power was off for under a second by the status log's clock. Since 24 December 2026
a Reset keeps it off for 10 s (docs issue 254, comment 8007315686).

On 24 December 2026, with the 10 s off, two Resets from the board page were timed (docs issue 254, comment 8028633589). Each took 105 s to `piview: fpga-verified`.
A third, on 26 December 2026, also took 105 s (docs issue 254, comment 8102587884).
So a visitor waits for
`piview: fpga-verified` in the status log before loading. A design you
loaded kept running until the page's Reset, which brought the bootloader back.

## What the Fomu runs after a check

A check that passes ends by resetting the Fomu into its bootloader, which is on USB as `1209:5bf0`. The user image is
the last test design that the check loaded. The bootloader starts it only if its header asks for that
([Programming a Fomu EVT](../../../boards/fomu-evt/overview/programming.md)). For the image the check leaves, it
did not: after the check of 18 December 2026, the Fomu EVT at welland stayed in its bootloader. It was on USB as
`1209:5bf0` from 10:04 that day to at least 07:40 on 21 December ([docs issue #326](https://github.com/fpgas-online/fpgas.online-docs/issues/326)).

## Designs on the host

Where the Fomu packages are installed, the host carries the test bitstreams in
`/usr/share/fpgas-online/fomu/bitstreams/` ([fpgas-verify: installing it](../../../verify/installing.md)).
