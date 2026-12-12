---
type: explanation
owner: documentation maintainers
reader: someone who runs or changes the site, and wants to know how a Tiny Tapeout board gets from its USB socket to its web page
review: 2027-02-12
---

# The Tiny Tapeout stack

This page explains the software behind [tinytapeout.fpgas.online](https://tinytapeout.fpgas.online/): which part does what, and where each part is kept. The boards themselves are under [Tiny Tapeout FPGA demo board](../boards/tt-fpga/index.md) and [Tiny Tapeout chip demo boards](../boards/tt-asic/index.md). What a visitor can do with them is in the [user documentation](../user/index.md).

## From the browser to the board

A board's page has a camera and the Commander, a program in the page that drives the board. The Commander is made by Tiny Tapeout for a board on your own USB port. Ours has the same buttons, but its bytes go over the network.

```
browser
  │ https
gateway: nginx
  ├─ pages, loads, uploads ─▶ ttsite
  │                            │ http
  ├─ camera                    │
  ├─ the Commander's files     │
  └─ the Commander's bytes     │
       │ WebSocket             │
Pi: fpgas-tt, port 8765 ◀──────┘
  │ /dev/ttboard
demo board
```

- **The gateway opens no serial port and builds nothing.** The Commander's bytes pass through nginx alone. Loads and uploads go through `ttsite`, which checks their size and that they come from the page.
- **The Pi runs one program for this,** the daemon `fpgas-tt`. It owns the board's serial port.
- **Nobody outside reaches the daemon.** It listens on port 8765 of the Pi. The [firewall](gateway.md) lets no connection from outside to that port, and keeps the Pis apart.

## The daemon, fpgas-tt

Everybody who has a board's page open shares that board. The daemon sends the board's bytes to all of them and takes bytes from all of them. Nothing decides whose turn it is, so one visitor's choice of design changes what the others see.

The daemon holds the port for as long as it runs. A tool of your own needs the port free first: [Serial port ownership](../boards/tt-fpga/overview/serial-port.md) explains it, and these pages have the steps for [an FPGA board](../boards/tt-fpga/setup/stop-daemon.md) and for [a chip board](../boards/tt-asic/setup/free-the-serial-port.md).

**Nothing is written to the demo board.** A design is a file on the Pi. To load it, the daemon sends it into the memory of the board's microcontroller, and that puts it into the FPGA. No file on the board changes. Designs come from three places:

| Design | Where it is on the Pi | After a restart of the Pi |
|---|---|---|
| Bundled designs | a package in the Pis' root | there |
| The VGA library | sent by the site when a visitor picks one | gone, and sent again |
| A visitor's upload | kept by the daemon | gone |

**When nobody uses a board,** the daemon looks after it. An FPGA board gets a design that keeps its display moving. A chip board is put into a safe state when the daemon starts.

**How it is doing.** The daemon answers `GET /health` on its port. The site keeps a short summary of that at `/board/NAME/status.json`, where NAME is the last part of the board page's address. It adds `reachable`: whether the daemon answered. The status on the board's page comes from it.

The daemon's [README](https://github.com/fpgas-online/fpgas.online-tt/blob/main/README.md) has its routes, its options and its error messages. The old name for a design's place, `/bitstreams` on the board, is not used: files found there are left from before October 2026.

## How the site knows its boards

**What a board is comes from the board.** The Pi's [check at start](../verify/tt-fpga.md) asks the board what it carries and reports it. The daemon reads that report on its Pi, and the site gets it from the [fleet's reports](webapp.md). No file says which board is on which Pi, so a board may be moved to another Pi or switch port and needs no change anywhere.

**Where a board is comes from its Pi.** The Pi's name, such as `pi-sw1-p7`, holds its switch and port. From that name the site makes the Pi's address, the address of its camera, and the port whose power the **Power-cycle board** button [cuts and restores](network/power-cycle.md).

**Words about a board come from a list.** Its title, its description and its page's address are in `tt_boards`, in the inventory of [fpgas.online-infra](https://github.com/fpgas-online/fpgas.online-infra). An entry for a board names it by the USB serial on its label. An entry for a kind of chip names the chip's shuttle. A deploy writes the list to `/etc/fpgas-online/tt-boards.yaml` on the gateway and loads it into the site. A board without an entry is shown all the same.

## Installation

Nobody installs the daemon by hand on a site's Pi. The packages `fpgas-online-tt` and `fpgas-online-tt-demos` are part of the root that all Pis start from, and so is the service `fpgas-tt`. A package that you install on a running Pi is gone at its next restart. [What runs on a Pi host](pi.md#packages) lists both.

A Pi with its own SD card is another case: [How to install the Tiny Tapeout FPGA packages](../boards/tt-fpga/setup/packages.md).

## The parts and their repositories

Each row is a part, the repository that holds it, and how a change in it gets to the site.

| Part | Repository | How it gets there |
|---|---|---|
| The daemon | [fpgas.online-tt](https://github.com/fpgas-online/fpgas.online-tt) | A merge to `main` makes a [package](../packages.md). The next Pi root has it. |
| The bundled designs | [tinytapeout-fpga-demos](https://github.com/fpgas-online/tinytapeout-fpga-demos) | The same. Its README says how to add a design. |
| The Commander | [tt-commander-app](https://github.com/fpgas-online/tt-commander-app), a copy of Tiny Tapeout's with [our additions](https://github.com/fpgas-online/tt-commander-app/blob/fpgas-online/README.fpgas-online.md) | A release is downloaded by a deploy. The inventory names its version and checksum. |
| The pages | [fpgas.online-site](https://github.com/fpgas-online/fpgas.online-site), the part `ttsite` | A deploy of the gateway: [The web application](webapp.md#deployment). |

A second, older Commander serves chip boards whose own software is too old for the current one.
