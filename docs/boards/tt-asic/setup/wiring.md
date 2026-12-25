---
type: reference
owner: documentation maintainers
reader: someone wiring a Tiny Tapeout chip demo board
review: 2026-11-10
---

# Tiny Tapeout chip demo board wiring to a Raspberry Pi

This page lists the two links between a Tiny Tapeout chip demo board and its Raspberry Pi: USB and the three ribbons to the PMOD HAT.
What the board is, is on [The Tiny Tapeout chip demo boards](../overview/board.md).
Pin n of a socket goes to pin n of its HAT port; the GPIO behind each pin is on [Raspberry Pi PMOD HAT](../../pmod/rpi-hat.md).

## The USB link

Item names a property of the link; Value is what the Raspberry Pi sees.

| Item | Value |
| ---- | ----- |
| Carries | the controller's USB CDC serial console, the MicroPython REPL |
| USB name | "MicroPython Board in FS mode" |
| VID:PID | `2e8a:0005`; the udev rule also matches `2e8a:000f`, but Raspberry Pi's [USB PID list](https://github.com/raspberrypi/usb-pid) names it "RP2350 boot", the boot loader, not MicroPython |
| Device | `/dev/serial/by-id/usb-MicroPython_Board_in_FS_mode_<serial>-if00` |
| udev symlink | `/dev/ttboard`, to the board's `/dev/ttyACM<n>` (the kernel picks the number) |
| Owner of the port | the `fpgas-tt` daemon, which republishes it as a WebSocket on port 8765 |
| Liveness | `https://tinytapeout.fpgas.online/board/<slug>/status.json`, the daemon's `/health` plus `reachable` |

The daemon's endpoints are on [Serial port ownership on a Tiny Tapeout FPGA demo board](../../tt-fpga/overview/serial-port.md).
The steps to stop and start it are in [How to free a Tiny Tapeout board's serial port from fpgas-tt](free-the-serial-port.md).

## The PMOD HAT ribbons

```{include} ../../pmod/tinytapeout-cabling/ribbons.inc
```

The signal on each pin of a socket is on [Tiny Tapeout PMOD layouts](../../pmod/tinytapeout.md).
The check tests this cabling wire by wire: [The wiring test](../../../verify/tt-fpga.md#the-wiring-test).
How to install and run it is under [Checks](../overview/board.md#checks).
