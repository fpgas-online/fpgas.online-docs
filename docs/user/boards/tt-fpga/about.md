---
type: explanation
owner: documentation maintainers
reader: a visitor choosing a board on tinytapeout.fpgas.online
review: 2027-06-20
---

# A Tiny Tapeout FPGA demo board on fpgas.online

This page explains what a Tiny Tapeout FPGA demo board is and what its page offers a visitor on
tinytapeout.fpgas.online. It does not cover setting one up, which is
[Tiny Tapeout FPGA demo board](../../../boards/tt-fpga/index.md) under Admin documentation.

## The board

The board is a Tiny Tapeout demo board with an FPGA breakout in place of a chip. Its iCE40UP5K runs a Tiny Tapeout
design as the chip would, and the demo board's RP2350 drives the design's clock and pins. The board is on a Raspberry
Pi's USB port, and a camera over it shows the board.

The same boards are on [the welland site](https://welland.fpgas.online/fpgas/) too, as "TT FPGA" and the board's serial
number. Some have another name on the Tiny Tapeout site, such as "TT FPGA emulation board 1". The board's page there gives
the serial number too, under **About this board**.

## The board's page

The page has a status pill, the camera, the Tiny Tapeout Commander and a status log. **Reset video** starts the
camera's picture again. **Power-cycle board** restarts the board and its Pi ([How to reset a board](../reset.md)). **Ping** asks whether the Pi answers, and the
status log shows the replies. **Designs on this board** lists the
bundled designs and visitors' uploads, each with a **Run** button. **VGA library** has designs that draw a picture on
a VGA screen, from projects people sent to Tiny Tapeout. An upload form takes your own bitstream and the clock to run
it at.

The tab **Linux shell**, beside **Commander**, is a terminal on the Pi that carries the board. Do not open the board's
serial port in it. The Commander uses that port, for everyone on the page. **Restart the shell** ends the terminal and
opens another.

A board has these controls once its boot check has passed. Until then its page says why not, and what helps
([When a board cannot be used](../tt-asic/about.md#when-a-board-cannot-be-used)).

**Accessing directly** has the camera's address for your own player and the command for
[your own ssh client](../../own-ssh-client.md). Its last command gives the designs on the board, and which one is
running, as JSON:

```console
$ curl https://tinytapeout.fpgas.online/api/board/BOARD/designs
```

`BOARD` is the last part of the page's address. The page shows the command with it filled in.

Everyone who opens the page drives the same board. A design one visitor runs is the design every visitor sees.

## How a design reaches the FPGA

A design is a file on the Pi, never on the board. Run sends the file's bytes through the board's MicroPython console
into the RP2350's memory, and the board's own loader clocks them into the iCE40. Nothing is written to the board's
files. Your uploads stay on the Pi until its next reboot.

When nobody has used a board for a minute, its Pi loads a design that keeps the display moving. A design a visitor
loaded is not replaced.
