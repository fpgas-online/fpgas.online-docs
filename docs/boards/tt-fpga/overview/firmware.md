---
type: explanation
owner: documentation maintainers
reader: someone who wants to know what runs on the demo board's controller
review: 2027-06-20
---

# The firmware on a Tiny Tapeout FPGA demo board

**You want to know what runs on the RP2350 of a Tiny Tapeout FPGA demo board, and why it is left as it is.**

The programming the controller does is on [Programming a Tiny Tapeout FPGA demo board](programming.md). The faults it can show are on [Tiny Tapeout FPGA demo board faults](../troubleshooting/board-faults.md).

The boards run the Tiny Tapeout MicroPython SDK, release 3.1.1. On 24 December 2026 all four welland FPGA boards said so in their boot check's record ([the walk's record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8028400290)). The SDK of TT FPGA emulation board 1 also printed `TT SDK v3.1.1` after a soft reset. The SDK's revision, `d485c7a9`, is the commit of its [`v3.1.1` tag](https://github.com/TinyTapeout/tt-micropython-firmware/tree/v3.1.1).

With that release the Tiny Tapeout Commander connects, reads the shuttle as `FPGA`, and shows "Shuttle: FPGA". The daemon's `/health` then reports the board present. On that day, opening a board's page soft-reset the board, with the site's Commander 0.6.0 ([tt-commander-app issue 19](https://github.com/fpgas-online/tt-commander-app/issues/19)). Its SDK started again and enabled its default project, and the daemon then loaded its idle display again.

The `ttdbv3` build the boards shipped with hung in `DemoBoard()` at boot. The stock `main.py` of the RP2350 calls `DemoBoard()`, and a power cycle of the board's Pi resets a board that hangs there. These come from test-designs' `docs/hardware/tt-fpga.md`. The walk did not try to make a board hang.

[The Tiny Tapeout site](https://tinytapeout.fpgas.online) depends on the SDK's boot (test-designs' `docs/hardware/tt-fpga.md` at 59fc812, lines 363-365). The boot check starts the SDK before it asks who the board is (line 374). The daemon loads a design only once the SDK has started (fpgas.online-tt `src/fpgas_tt/designs.py:433-442` and `:487` at 1562929). A `main.py` that does nothing never starts the SDK, so the boot check cannot identify the board ([test-designs issue 117](https://github.com/fpgas-online/fpgas.online-test-designs/issues/117)). The board's `main.py` therefore stays the SDK's own.

The check that runs on the host is on [fpgas-verify: the Tiny Tapeout demo boards](../../../verify/tt-fpga.md).
