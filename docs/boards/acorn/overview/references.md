---
type: reference
owner: documentation maintainers
reader: someone looking for the documents behind the Acorn pages
review: 2027-06-22
---

# Acorn references

This page lists the vendor's and LiteX's documents, our own repositories, and the source of the generated wiring.
The wiring sheets, the pin tables and the cable pages are generated from that one source.
Each list gives one link per document, with a description of what it holds.

## Our repositories

- Wiring source, the table `wiring.toml` and its generator: [fpgas.online-test-designs `docs/wiring/acorn/`](https://github.com/fpgas-online/fpgas.online-test-designs/tree/main/docs/wiring/acorn)
- The fpgas.online Acorn design: [`designs/acorn-pcie`](https://github.com/fpgas-online/fpgas.online-test-designs/tree/main/designs/acorn-pcie)

## LiteX

- Platform definition: [`litex_boards/platforms/sqrl_acorn.py`](https://github.com/litex-hub/litex-boards/blob/master/litex_boards/platforms/sqrl_acorn.py)
- Target definition: [`litex_boards/targets/sqrl_acorn.py`](https://github.com/litex-hub/litex-boards/blob/master/litex_boards/targets/sqrl_acorn.py)
- The target's build command: `python3 -m litex_boards.targets.sqrl_acorn --build`
- Wiki: [Use LiteX on the Acorn CLE-215](https://github.com/enjoy-digital/litex/wiki/Use-LiteX-on-the-Acorn-CLE-215)
- PCIe core: [LitePCIe](https://github.com/enjoy-digital/litepcie)
- ICAP core: [LiteX `icap.py`](https://github.com/enjoy-digital/litex/blob/master/litex/soc/cores/icap.py)

## What the LiteX target provides

- A DDR3 SDRAM controller (LiteDRAM).
- With `--with-pcie`: a PCIe Gen2 x4 endpoint with DMA, SPI flash access (`S7SPIFlash`) and ICAP for warm-boot and multiboot.
  The build command above has no `--with-pcie`, so it builds none of the three.
- With `--with-sata`, instead of `--with-pcie`: SATA, through a PCIe-to-SATA adapter.

The options are the target's own (`litex_boards/targets/sqrl_acorn.py`, litex-boards dc89d11, as test-designs pins it). test-designs corrected its own copy of this list in 2a49976 (`docs/hardware/acorn.md`).

## The card and its documents

- Running Linux: [Acorn CLE-215+ blog post, archived](https://web.archive.org/web/20201101043332/https://spoolqueue.com/new-design/fpga/migen/litex/2020/08/11/acorn-cle-215.html)
- Flashing with OpenOCD: [NiteFury/Acorn flashing guide](https://github.com/Gbps/nitefury-openocd-flashing-guide)
- NiteFury and LiteFury: [RHSResearchLLC/NiteFury-and-LiteFury](https://github.com/RHSResearchLLC/NiteFury-and-LiteFury)
- MultiBoot with SPI: [Xilinx XAPP1247](https://docs.amd.com/v/u/en-US/xapp1247-multiboot-spi)

## Parts and carriers

- Molex Pico-EZmate cable: [Molex 0369200601 at DigiKey](https://www.digikey.fr/en/products/detail/molex/0369200601/10233018)
- Compute Blade: [computeblade.com](https://computeblade.com/)
- Compute Blade GPIO: [GPIO guide](https://docs.computeblade.com/blade/guides/gpio)
- Compute Blade source: [uptime-lab/compute-blade](https://github.com/uptime-lab/compute-blade)
