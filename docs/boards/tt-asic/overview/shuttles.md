---
type: reference
owner: documentation maintainers
reader: someone who needs to know which controller and firmware a Tiny Tapeout shuttle's demo board has
review: 2026-11-10
---

# Tiny Tapeout shuttles and their demo boards

This page lists the Tiny Tapeout shuttles whose demo boards run the MicroPython SDK, from TT03p5 on. Each has its silicon
process, the controller on its demo board, and the firmware that controller can run. It does not say which boards are connected: that is on
[tinytapeout.fpgas.online](https://tinytapeout.fpgas.online).

## Shuttles and controllers

On the boards that fpgas.online has, demo board version 2 (RP2040) carries TT06 to TT08, and version 3 (RP2350) carries
TT09 and later.
Shuttle links to its page on tinytapeout.com; TT03p5 has none there, and links to its repository.
Controller is the microcontroller on the demo board, with the demo board's version where it is known.

| Shuttle | Silicon process | Controller |
| ------- | --------------- | ---------- |
| [TT03p5](https://github.com/TinyTapeout/tinytapeout-03p5) | SKY130 | RP2040 |
| [TT04](https://tinytapeout.com/chips/tt04/) | SKY130 | RP2040 |
| [TT05](https://tinytapeout.com/chips/tt05/) | SKY130 | RP2040 |
| [TT06](https://tinytapeout.com/chips/tt06/) | SKY130 | RP2040 (v2) |
| [TT07](https://tinytapeout.com/chips/tt07/) | SKY130 | RP2040 (v2) |
| [TT08](https://tinytapeout.com/chips/tt08/) | SKY130 | RP2040 (v2) |
| [TT09](https://tinytapeout.com/chips/tt09/) | SKY130 | RP2350 (v3) |
| [TTSKY25b](https://tinytapeout.com/chips/ttsky25b/) | SKY130 | RP2350 (v3) |
| [TTGF0p2](https://tinytapeout.com/chips/ttgf0p2/) | GF180MCU | RP2350 (v3) |
| [TTGF0p3](https://tinytapeout.com/chips/ttgf0p3/) | GF180MCU | RP2350 (v3) |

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

The TT03p5 chip is not supported by SDK 2.0 or later.
It has no chip ROM to identify itself from, so its board identifies the shuttle from `/shuttles/tt03p5.json` and `rom_fallback.txt` on its file system.
The web Commander does not support demo-board firmware 1.2.x: tt-commander-app [#9](https://github.com/fpgas-online/tt-commander-app/issues/9).
