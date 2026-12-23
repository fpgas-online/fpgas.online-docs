---
type: landing
owner: documentation maintainers
reader: a visitor using a board from a website
review: 2027-06-24
---

# Using a board

**New here? Start with a Tiny Tapeout FPGA demo board.** It has designs that start with one button, and you need only a
browser: [How to run a bundled design](tt-fpga/run-design.md). After that, [run a design of your own](tt-fpga/own-bitstream.md)
on the same board.

## The boards

The boards to use at a given moment are on the lists of [welland](https://welland.fpgas.online/fpgas/),
[ps1](https://ps1.fpgas.online/fpgas/) and [Tiny Tapeout](https://tinytapeout.fpgas.online/).

Each board is tested when its Raspberry Pi starts, and it is on a list only while it passes that test, the boot check
([`is_offered`](https://github.com/fpgas-online/fpgas.online-site/blob/b2d07083d16fed4ce446c9ac8446778fc28fecf3/fleet/src/fleet/services.py#L368-L376)).
Several visitors can use one board at the same time, so it may change under you. Is somebody else busy on it? Choose another.

- [Tiny Tapeout FPGA demo board](tt-fpga/index.md): an FPGA, which becomes the design that you load. Run a bundled design, or your own.
- [Acorn](acorn/index.md): an Acorn on welland, and how to load a design onto it.
- [Fomu EVT](fomu-evt/index.md): a Fomu EVT on welland, and why a visitor cannot load a design onto it.
- [Tiny Tapeout chip demo boards](tt-asic/index.md): a chip that was made with many people's projects in it. Select one of them, and drive it.

On 24 December 2026 these were not on welland's list ([what the site still has to provide](../../sites/welland.md#what-the-site-plans-to-provide)). Look for one on a
list before you build a design for it:

- [NeTV2](netv2/index.md): why none of welland's five is on the list, and how to load a design onto one.
- [Arty A7](arty-a7/index.md): why none of welland's six is on the list, and how to load a design onto one.

## Words on these pages

Each row is a word that the boards' pages use.

| Word | What it means |
|---|---|
| Host | The Raspberry Pi that a board is joined to. The terminal on a board's page is a shell on it. |
| Bitstream | The file that makes an FPGA into your design. Its name ends in `.bit` or `.bin`. |
| SRAM | The memory that an FPGA works from. A design loaded there is gone when the board loses its power. |
| Flash | Memory that keeps a design without power. The board starts with it. |
| JTAG | Wires through which the host loads a design into the FPGA. |
| PCIe | The slot that an Acorn plugs into. It joins the card to its host. |
| PoE | The network cable gives the host its power. So a site can switch a host off and on. |
| Commander | The panel on a Tiny Tapeout board's page that chooses a design, sets its clock and drives its inputs. |

## Every board's page

- [The board page on welland and ps1](board-page.md): each part of a board's page, and what it does.
- [How to reset a board](reset.md): start a board and its host again.
- [The camera on a board](camera.md): the two views, and what the camera points at.
- [Boards](../../boards/index.md), under Admin documentation: setting a board up, wiring it and checking it.

```{toctree}
:hidden:

acorn/index
tt-fpga/index
netv2/index
fomu-evt/index
arty-a7/index
tt-asic/index
board-page
reset
camera
```
