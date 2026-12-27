---
type: reference
owner: documentation maintainers
reader: someone looking for the documents behind the NeTV2 pages
review: 2026-11-10
---

# NeTV2 references

**You want the outside documents and the LiteX files behind the NeTV2 pages.** Each line names a document and links it.

## The board

- Schematic of the production board, from the maker: [netv2mvp-pvt1.pdf](https://github.com/AlphamaxMedia/netv2-mainboard/blob/3ec104df3c818e4047db3680e910a49be251559d/netv2mvp-pvt1.pdf), 30 October 2018.
- Board layout, for Altium Designer, with the schematic's source files: [AlphamaxMedia/netv2-mainboard](https://github.com/AlphamaxMedia/netv2-mainboard). The pin tables on [NeTV2 specifications](specifications.md) agree with the nets of its `netv2mvp-pvt1b.PCBDOC`, as compared for docs PR 244.
- The designer's announcement of the NeTV2, from 2016, before the production board: [NeTV2 Tech Details Live](https://www.bunniestudios.com/blog/2016/netv2-details-live/), 1 November 2016, which links preliminary schematics.
- The board's campaign page: [Crowd Supply NeTV2](https://www.crowdsupply.com/alphamax/netv2). Not checked: the page answered 403 to our fetch on 23 December 2026.

## Code and settings

- LiteX platform file: [`litex_boards/platforms/kosagi_netv2.py`](https://github.com/litex-hub/litex-boards/blob/dc89d1177ca63d220e253d0c2f9970221e21378e/litex_boards/platforms/kosagi_netv2.py), the source of the pin tables on [NeTV2 specifications](specifications.md).
- LiteX target file: [`litex_boards/targets/kosagi_netv2.py`](https://github.com/litex-hub/litex-boards/blob/dc89d1177ca63d220e253d0c2f9970221e21378e/litex_boards/targets/kosagi_netv2.py).
- NeTV2 FPGA reference design: [AlphamaxMedia/netv2-fpga](https://github.com/AlphamaxMedia/netv2-fpga).
- NeTV2 MVP scripts: [alphamaxmedia/netv2mvp-scripts](https://github.com/alphamaxmedia/netv2mvp-scripts), whose [alphamax-rpi OpenOCD configuration](https://github.com/alphamaxmedia/netv2mvp-scripts/blob/7da9a5246fbe/alphamax-rpi.cfg) is the source of the JTAG pin mapping on [NeTV2 wiring to a Raspberry Pi](../setup/wiring.md).
- The RP1 PIO JTAG support: [mithro/openFPGALoader (feature/rp1pio-cable)](https://github.com/mithro/openFPGALoader/tree/feature/rp1pio-cable), carried in the fork's `fpgas-online/master` and `fpgas-online/v1.2.0`, and [mithro/rp1-jtag](https://github.com/mithro/rp1-jtag).
