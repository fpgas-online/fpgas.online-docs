---
type: explanation
owner: documentation maintainers
reader: a visitor choosing a board on welland.fpgas.online
review: 2027-06-24
---

# A NeTV2 on fpgas.online

This page explains what a NeTV2 is and what a visitor can do with one on welland.fpgas.online. It does not cover
setting one up, which is [Kosagi NeTV2](../../../boards/netv2/index.md) under Admin documentation.

## On welland today

On 23 December 2026 none of welland's five NeTV2s was on the list, so a visitor cannot open one's page. The list
shows only boards whose boot check passed ([`is_offered`](https://github.com/fpgas-online/fpgas.online-site/blob/b2d07083d16fed4ce446c9ac8446778fc28fecf3/fleet/src/fleet/services.py#L368-L376)). Three of
the five report, and each check failed only on Ethernet, for which the boot check has no test
([`check_groups.py`](https://github.com/fpgas-online/fpgas.online-site/blob/b2d07083d16fed4ce446c9ac8446778fc28fecf3/management/src/management/check_groups.py#L50-L52), [test-designs issue #341](https://github.com/fpgas-online/fpgas.online-test-designs/issues/341)).
The other two have not reported since about 12 December 2026. The rest of this page describes a board that is not offered.

## The board

The Kosagi NeTV2 is a Xilinx Artix-7 board for video, with two HDMI inputs and two HDMI outputs. It stacks on a
Raspberry Pi's 40-pin header. The FPGA is an XC7A35T, or an XC7A100T on the large variant. It also carries 512 MB of
DDR3 memory, a quad SPI flash and six user LEDs ([NeTV2 specifications](../../../boards/netv2/overview/specifications.md)).

## The host

At welland on 23 December 2026 each of the five NeTV2s sat on a Raspberry Pi 3B+ ([welland](../../../sites/welland.md)).
A Pi 3B+ has no PCIe link, so it drives the board only over its GPIO header. The load page also has steps for a Pi 5,
which has a PCIe link to the board. No run of those steps on a Pi 5 is recorded: [test-designs issue #246](https://github.com/fpgas-online/fpgas.online-test-designs/issues/246) asks for one.

## What the board page offers

A NeTV2's page is the page every board has, with a terminal, an upload, the camera and a Reset
([the board page](../board-page.md)). The page does not load a design for you. You load it from the terminal, as on
[How to load a design onto a NeTV2 from its board page](load.md).

The video is the picture of the board's HDMI output, through a USB grabber, on a host that has one. It is not a view of
the board, and it is black until a design drives that output ([The camera on a board](../camera.md)). A host without a
grabber has no video: the NeTV2 host checked on 22 December 2026 had none ([bench run](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-7925508743)).

A load goes into the FPGA's SRAM and is lost at power-off. A visitor never writes the board's flash.

## Designs on the host

Where the NeTV2 packages are installed, the host carries the XC7A35T and XC7A100T test bitstreams in
`/usr/share/fpgas-online/netv2/bitstreams/` ([fpgas-verify: installing it](../../../verify/installing.md)).
