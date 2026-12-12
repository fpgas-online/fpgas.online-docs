---
type: reference
owner: documentation maintainers
reader: someone who needs to know which controller and firmware a Tiny Tapeout shuttle's demo board has
review: 2026-11-10
---

# Tiny Tapeout shuttles and their demo boards

This page lists each Tiny Tapeout shuttle with the controller on its demo board, and the firmware each controller can run.
It does not say which boards are deployed; the public site for them is <https://tinytapeout.fpgas.online>.

## Shuttles and controllers

The demo PCB version is fixed by the shuttle: v1 (RP2040) carries TT03p5 to TT05, v2 (RP2040) carries TT06 to TT08 and v3 (RP2350) carries TT09 onwards.
For TT04 to TT08, Tiny Tapeout's [list of earlier demo boards](https://github.com/TinyTapeout/tt-demo-pcb/blob/bbf3dd1f771d5aed249b07ddf130b3ddc8261d60/doc/historic/README.md) gives the revision that each shuttle shipped with.
For TT03p5, the [README of its breakout boards](https://github.com/TinyTapeout/breakout-pcb/blob/91a2bf189b53b0523ef83e2edc4d76c770e7d5b4/README.md) says that the shuttle used the breakout of TT04 and TT05.
From TT06 on the breakout is wider, so that an earlier one fits only a v1 board.

TT02 and TT03 have an earlier demo PCB, whose [board layout](https://github.com/TinyTapeout/tt123-demo-pcb) has no microcontroller: its USB-C connector supplies power only.
Chip page is the shuttle's page on tinytapeout.com; a dash means there is none that opens.
Controller is the microcontroller on the demo PCB, with the demo PCB version where it is known.

| Shuttle | Chip page | Controller |
| ------- | --------- | ---------- |
| TT02 | [tt02](https://tinytapeout.com/chips/tt02/) | none; a place for a Raspberry Pi Pico underneath |
| TT03 | [tt03](https://tinytapeout.com/chips/tt03/) | none; a place for a Raspberry Pi Pico underneath |
| TT03p5 | — | RP2040 (v1) |
| TT04 | [tt04](https://tinytapeout.com/chips/tt04/) | RP2040 (v1) |
| TT05 | [tt05](https://tinytapeout.com/chips/tt05/) | RP2040 (v1) |
| TT06 | [tt06](https://tinytapeout.com/chips/tt06/) | RP2040 (v2) |
| TT07 | [tt07](https://tinytapeout.com/chips/tt07/) | RP2040 (v2) |
| TT08 | [tt08](https://tinytapeout.com/chips/tt08/) | RP2040 (v2) |
| TT09 | [tt09](https://tinytapeout.com/chips/tt09/) | RP2350 (v3) |
| TTSKY25a | [ttsky25a](https://tinytapeout.com/chips/ttsky25a/) | RP2350 (v3) |
| TTSKY25b | [ttsky25b](https://tinytapeout.com/chips/ttsky25b/) | RP2350 (v3) |
| TTGF0p2 | [ttgf0p2](https://tinytapeout.com/chips/ttgf0p2/) | RP2350 (v3) |
| TTGF0p3 | [ttgf0p3](https://tinytapeout.com/chips/ttgf0p3/) | RP2350 (v3) |

The table follows the demo board version rule for TT09.
The test-designs hardware README lists TT09 as `USB (RP2040)`; the disagreement is tracked in fpgas.online-docs [#7](https://github.com/fpgas-online/fpgas.online-docs/issues/7).
The page `tinytapeout.com/chips/tt03p5/` returns 404, which is why the TT03p5 row has no chip page.

## Firmware by controller

Firmware is the Tiny Tapeout MicroPython SDK flashed to the controller.
Which build a board can run depends on both the controller and the shuttle.

| Board | Firmware it can run |
| ----- | ------------------- |
| RP2040 | TT SDK **2.0.4**, the last RP2040 build |
| RP2350 | the TT SDK 3.x series, which is RP2350-only |
| TT03p5 (RP2040) | demo-board firmware **1.2.2**, the last release that supports the shuttle |

The TT03p5 chip is not supported by SDK 2.0 or later.
It has no chip ROM to identify itself from, so its board identifies the shuttle from `/shuttles/tt03p5.json` and `rom_fallback.txt` on its file system.
The web Commander's current release does not drive demo-board firmware 1.2.x. While such a board passes its boot check, its page shows the [legacy Commander](https://github.com/fpgas-online/tt-commander-app/releases/tag/legacy-embed-v0.1.0) instead.
