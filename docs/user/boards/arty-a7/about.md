---
type: explanation
owner: documentation maintainers
reader: a visitor choosing a board on welland.fpgas.online
review: 2026-11-10
---

# An Arty A7 on fpgas.online

This page explains what an Arty A7 is and what a visitor can do with one on welland.fpgas.online or ps1.fpgas.online. It does not cover
setting one up, which is [Digilent Arty A7](../../../boards/arty-a7/index.md) under Admin documentation.

:::{admonition} Is there no Arty A7 on the list?
:class: warning

Then none is in service: a board is listed only while its check passes. The boards that are out of service:
[infra issue #125](https://github.com/fpgas-online/fpgas.online-infra/issues/125) for welland,
[infra issue #272](https://github.com/fpgas-online/fpgas.online-infra/issues/272) for ps1.
:::

## The board

The Digilent Arty A7 is a Xilinx Artix-7 development board. It has DDR3 memory, an Ethernet jack, a quad SPI flash,
four PMOD connectors, and LEDs, switches and buttons. One FTDI chip gives it a single USB cable for both programming
and a serial console ([The Arty A7 board](../../../boards/arty-a7/overview/board.md)).

## The host

Each Arty A7 is joined to a Raspberry Pi by that USB cable. The Pi sees the board as two `/dev/ttyUSB*` devices: the
JTAG channel and the UART channel. A board whose USB chip is not on the Pi's USB cannot be programmed or reached on
its console.

## What the board page offers

An Arty's page is the page every board has: a terminal, an upload, the camera and a Reset
([the board page](../board-page.md)). Beside those, an Arty's page has four Demo buttons, which type ready-made
commands into the terminal.

## Loading a design

A visitor loads a design with one command in the page's terminal. The load goes into the FPGA's SRAM, so the design is
gone at the next power cycle: a Reset ends it. The steps are in
[How to load a design onto an Arty A7 from its board page](load.md).
