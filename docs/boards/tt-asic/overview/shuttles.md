---
type: reference
owner: documentation maintainers
reader: someone who needs to know which controller and firmware a Tiny Tapeout shuttle's demo board has
review: 2026-11-10
---

# Tiny Tapeout shuttles and their demo boards

This page lists the Tiny Tapeout shuttles from TT02 to TTGF0p3, leaving out the Open Frame, CAD and IHP shuttles. Every shuttle, the 2026 ones included, is in Tiny Tapeout's [shuttle index](https://github.com/TinyTapeout/tinytapeout-index). Each row has its silicon process, the controller on its demo board, and the firmware that
controller can run. It does not say which boards are connected: that is on
[tinytapeout.fpgas.online](https://tinytapeout.fpgas.online).

## Shuttles and controllers

The shuttle fixes the demo PCB version. Version 1 (RP2040) carries TT03p5 to TT05, version 2 (RP2040) TT06 to TT08, and version 3 (RP2350) TT09 onwards.
For TT04 to TT08, Tiny Tapeout's [list of earlier demo boards](https://github.com/TinyTapeout/tt-demo-pcb/blob/bbf3dd1f771d5aed249b07ddf130b3ddc8261d60/doc/historic/README.md) gives the revision that each shuttle shipped with.
For TT03p5, the [README of its breakout boards](https://github.com/TinyTapeout/breakout-pcb/blob/91a2bf189b53b0523ef83e2edc4d76c770e7d5b4/README.md) says that the shuttle used the breakout of TT04 and TT05.
From TT06 on the breakout is wider, so that an earlier one fits only a v1 board.

TT02 and TT03 have an earlier demo PCB, whose [board layout](https://github.com/TinyTapeout/tt123-demo-pcb) has no microcontroller: its USB-C connector supplies power only.
Each row gives a shuttle, its silicon process, and the microcontroller on its demo PCB with the PCB's version.
A shuttle's own page on tinytapeout.com is its name in lower case after `tinytapeout.com/chips/`, such as [tt06](https://tinytapeout.com/chips/tt06/); TT03p5 has none.

| Shuttle | Silicon process | Controller |
| ------- | --------------- | ---------- |
| TT02 | SKY130 | none; a place for a Raspberry Pi Pico underneath |
| TT03 | SKY130 | none; a place for a Raspberry Pi Pico underneath |
| TT03p5 | SKY130 | RP2040 (v1) |
| TT04 | SKY130 | RP2040 (v1) |
| TT05 | SKY130 | RP2040 (v1) |
| TT06 | SKY130 | RP2040 (v2) |
| TT07 | SKY130 | RP2040 (v2) |
| TT08 | SKY130 | RP2040 (v2) |
| TT09 | SKY130 | RP2350 (v3) |
| TTSKY25a | SKY130 | RP2350 (v3) |
| TTSKY25b | SKY130 | RP2350 (v3) |
| TTGF0p2 | GF180MCU | RP2350 (v3) |
| TTGF0p3 | GF180MCU | RP2350 (v3) |

Tiny Tapeout's [index](https://github.com/TinyTapeout/tinytapeout-index/blob/main/index/index.json) lists the later shuttles, those of 2026 among them, but names only a breakout family for each: `breakout-sky`, `breakout-gf` or `breakout-ihp`.
A breakout does not fix the controller: the GF180 [DIP breakout](https://github.com/TinyTapeout/breakout-pcb/blob/main/breakout-dip-gf/README.md) carries a CH32X035 microcontroller of its own.
So this page gives no controller for those shuttles until a source says which demo PCB each shipped on.

## Firmware by shuttle

Firmware is the Tiny Tapeout MicroPython SDK flashed to the controller.
Which release a board can run depends on both the controller and the shuttle.
[fpgas-verify's `sdk` test](../../../verify/tt-fpga.md) checks the release on a board.

| Shuttle | Controller | SDK release |
| ------- | ---------- | ----------- |
| TT03p5 | RP2040 | 1.2.x |
| TT04 to TT08 | RP2040 | 2.0.x; 2.0.4 is the last release for an RP2040 |
| TT09, TTSKY25b, TTGF0p2 | RP2350 | 3.0.x or 3.1.x |
| TTGF0p3 | RP2350 | 3.1.x |

TTSKY25a has no row, and neither has the variant of TTGF0p2 with power gating.
No release is known to support them, so the `sdk` test fails such a board.
The table is the test's own, `SDK_SUPPORTED` in fpgas.online-test-designs `verify/src/fpgas_online_verify/boards/tt_fpga.py`.

The TT03p5 chip has no ROM that says which shuttle it is.
Where no ROM answers, SDK 1.2.2 takes the chip for a TT03p5, and SDK 2.0.4 calls it `unknown` (`src/ttboard/boot/rom.py` of each [release](https://github.com/TinyTapeout/tt-micropython-firmware/tags)).
SDK 1.2.2 then loads the shuttle's projects from `/shuttles/tt03p5.json` on the board's file system.
The web Commander's current release does not drive demo-board firmware 1.2.x. While such a board passes its boot check, its page shows the [legacy Commander](https://github.com/fpgas-online/tt-commander-app/releases/tag/legacy-embed-v0.1.0) instead.
