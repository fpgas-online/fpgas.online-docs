---
type: reference
owner: documentation maintainers
reader: someone holding an Acorn-family card who wants to know which one it is
review: 2027-06-22
---

# Acorn variants

This page tells the cards of the Acorn family apart: the Acorn CLE-215+, CLE-215 and CLE-101, the LiteFury and the
NiteFury. It lists what differs between them and what you can read from a card to identify it.

:::{admonition} Figure to come
:class: placeholder

The five variants side by side, in the same orientation and at the same scale, with the difference between them marked. Tracked in [docs issue #123](https://github.com/fpgas-online/fpgas.online-docs/issues/123).
:::

## Compatible boards

All five share one PCB layout and pin assignments. LiteX's platform file `sqrl_acorn.py` picks the FPGA from its
variant: `cle-101`, `cle-215` or `cle-215+`. Its target always builds the DDR3 controller for an MT41K512M16, the 1 GiB
chip. So a CLE-101 needs an MT41K256M16 in its place, as the test designs' own SoC does. The LiteFury, also
512 MiB, is no variant of the LiteX platform.

:::{note}
**Corrected on 25 December 2026.** From 3 September 2026 this page said to "change only the device string". That
builds a CLE-101's DDR3 controller for the 1 GiB chip. The sources are the target `targets/sqrl_acorn.py`
(lines 44 and 107) and the platform (lines 167-169) of litex-boards at `dc89d11`, which test-designs pins. Also
`designs/acorn-pcie/gateware/acorn_pcie_soc.py` (lines 118-120) of fpgas.online-test-designs.
:::

Board names the card, and the other columns are its FPGA, speed grade, DDR3 size and PCIe link.

| Board          | FPGA     | Speed Grade | DDR3   | PCIe    |
| -------------- | -------- | ----------- | ------ | ------- |
| LiteFury       | XC7A100T-FGG484 | -L2 (low power) | 512 MiB | Gen2 x4 |
| NiteFury       | XC7A200T-FBG484 | -2          | 1 GiB  | Gen2 x4 |
| Acorn CLE-101  | XC7A100T-FGG484 | -2          | 512 MiB | Gen2 x4 |
| Acorn CLE-215  | XC7A200T-FBG484 | -2          | 1 GiB  | Gen2 x4 |
| Acorn CLE-215+ | XC7A200T-FBG484 | -3          | 1 GiB  | Gen2 x4 |

The CLE-215+ is the NiteFury with a faster FPGA: speed grade -3 against -2. Both have 1 GiB of DDR3.

The package differs with the FPGA: FGG484 for the XC7A100T and FBG484 for the XC7A200T. One PCB takes either, because their
footprints are the same ([7 Series overview, DS180](https://docs.amd.com/v/u/en-US/ds180_7Series_Overview), table 5).
`sqrl_acorn.py` names them the same way: `xc7a100t-fgg484-2` for the CLE-101.

The LiteFury is the same board as the CLE-101, apart from its low-power FPGA, as the header of `sqrl_acorn.py` says. The LiteFury and NiteFury rows come from the [NiteFury and LiteFury repository](https://github.com/RHSResearchLLC/NiteFury-and-LiteFury), and the Acorn rows from `sqrl_acorn.py` and the
[LiteX Acorn CLE-215 wiki](https://github.com/enjoy-digital/litex/wiki/Use-LiteX-on-the-Acorn-CLE-215).

## Telling the variants apart

Tell names what is read, Reads is the value it shows, and Identifies is the card or cards it points to.

| Tell                                                           | Reads         | Identifies                         |
| -------------------------------------------------------------- | ------------- | ---------------------------------- |
| PCI ID as sold, with SQRL's factory firmware in flash          | `1e24:021f`   | Acorn CLE-215+                     |
| PCI ID as sold, with SQRL's factory firmware in flash          | `1e24:0101`   | Acorn CLE-101                      |
| PCI ID on the maker's XDMA sample image                        | `10ee:7011`   | a card running RHS's XDMA sample design, or test-designs' open-source PCIe test build, LiteFury, NiteFury or another: read the IDCODE |
| PCI ID on the fpgas.online design                              | `10ee:7021`   | the same card as its PCI subsystem ID (`1e24:021f` or `1e24:0101`) |
| JTAG IDCODE                                                    | `0x3636093`   | XC7A200T: CLE-215+, CLE-215, NiteFury |
| JTAG IDCODE                                                    | `0x3631093`   | XC7A100T: CLE-101, LiteFury        |

Neither the PCI ID nor the IDCODE tells a CLE-215+ from a CLE-215 or a NiteFury ([docs issue #123](https://github.com/fpgas-online/fpgas.online-docs/issues/123)).

Where to read each tell:

- The PCI ID: the PCIe table of [Acorn specifications](overview/specifications.md#pcie-interface). Reading it is on
  [How to check an Acorn's PCIe link by hand on a Raspberry Pi 5](checks/pcie-by-hand.md).
- RHS's sample image: its block design, [`Top.bd`](https://github.com/RHSResearchLLC/NiteFury-and-LiteFury/blob/6d1b8512f74c2faecec00a25a1cbf362eee2bf72/Sample-Projects/Project-0/FPGA/LiteFury/project/project.srcs/sources_1/bd/Top/Top.bd#L1812-L1837), sets vendor `10EE` and device `7011`.
- The fpgas.online design: [Images](overview/design.md#images).
- The IDCODE: the `--detect` blocks of [How to run JTAG by hand on an Acorn on a Raspberry Pi 5](checks/jtag-by-hand.md).

## Wiring

The wiring is the same for every variant.

- [On a Raspberry Pi 5](setup/rpi-5/wiring.md)
- [On a Compute Blade](setup/compute-blade/wiring.md)
