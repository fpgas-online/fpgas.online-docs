---
type: explanation
owner: documentation maintainers
reader: a visitor choosing a board on tinytapeout.fpgas.online
review: 2026-11-10
---

# The Tiny Tapeout chip demo boards on fpgas.online

This page explains what a Tiny Tapeout chip demo board is and what its page offers a visitor on
tinytapeout.fpgas.online. It does not cover setting one up, which is
[Tiny Tapeout chip demo boards](../../../boards/tt-asic/index.md) under Admin documentation.

## The board

A chip demo board is a Tiny Tapeout demo board with a manufactured shuttle chip on it, real silicon. The board carries a
microcontroller that runs the Tiny Tapeout MicroPython SDK. The SDK selects the project inside the chip and drives its
clock and reset. The controller is an RP2040 on a TT03p5 to TT08 board and an RP2350 on a board of TT09 or later
([Tiny Tapeout shuttles and their demo boards](../../../boards/tt-asic/overview/shuttles.md)).

## Which boards you can use

Only boards that are connected can be used. The index of [tinytapeout.fpgas.online](https://tinytapeout.fpgas.online/)
shows which are connected; no page of this site lists them.

Under **Tiny Tapeout ASIC boards** each board has its own card, named by its chip and its USB serial number: "Tiny
Tapeout 7, board ...", or for a newer chip "Tiny Tapeout board ... (ttgf0p2)". Two boards with the same chip are two
cards.

The boards you can use come first, with **Use this board** and the time their boot check passed. Other cards say **Read
about it**:

- **"not offered"**: the board is there, but its boot check did not pass. Its page says what failed, and keeps the camera
  and the Power-cycle board button. It has no Commander.
- **"not connected"**: no such board is plugged in at the moment. Its page only describes it.

## The board's page

To send someone a link to one board, use `https://tinytapeout.fpgas.online/board/tt-<serial>/`, with the board's USB
serial number. It leads to that board wherever it is plugged in.

The page has the board's title, a tag for its kind, a link "<shuttle> chip page", and a status pill such as
"board present · 1 viewer". It has a **Power-cycle board** button, which asks "Power-cycle this board? Anyone else using
it will be interrupted.", a **Reset video** button and a **Ping** button. The camera sits beside the Tiny Tapeout
Commander.

Below them are:

- **About this board**: the demo board's revision, the USB serial number and the boot check.
- **Useful links**: Tiny Tapeout's guides and pinouts.
- **Accessing directly**: the camera's address for your own player, and the command for
  [your own ssh client](../../own-ssh-client.md).
- **Status log**: the Pi's boot messages, and the answers to Ping and Power-cycle board.

The Commander has four tabs: **Config**, **Interact**, **Pinout** and **REPL**. Once it has connected, "Shuttle:" and
"Firmware:" appear above the tabs, with a **Reconnect** button, and a **Debug log** sits below. Everyone who opens the
page sees the same board. Other people may be driving it too.

## The safe idle state

At every start the board's SDK selects the chip's factory test, `tt_um_factory_test`. It drives pins the board's own
wiring also drives. To avoid that clash, the host puts the board into a safe state once each time the board starts up.
It does so only if nobody has connected within 30 seconds and the board is still on that start project.

The project clock is stopped, the controller's `uio` pins are released and `ui_in` is driven to 0. A project you
select stays until the board's SDK starts again, for example after a power cycle. The SDK then starts on its start
project, the factory test
([fpgas.online-tt README](https://github.com/fpgas-online/fpgas.online-tt/blob/main/README.md)).

## What a visitor changes

A visitor selects a project that is already in the chip, and sets its clock. Nothing these pages ask of a visitor writes,
replaces or deletes a file on the board.

## Next

The steps are in [How to select a design on a Tiny Tapeout chip demo board](select-design.md).
