---
type: explanation
owner: documentation maintainers
reader: someone asking how the flash tool reaches an Acorn's flash
review: 2026-11-10
---

# Reaching an Acorn's flash through PCIe

This page explains how the flash tool `fpgas-acorn-flash` reads and writes an Acorn's flash. It also says what the tool checks first and which two hardware properties it handles. It is for someone following [How to install the fpgas.online images on an Acorn](install-images.md) or writing their own reader. It does not give the install steps.

## What the tool does

The tool drives the SoC's flash core through PCIe BAR0 from Python, with no kernel module. Its source is [`spi_flash.py`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/verify/src/fpgas_online_verify/boards/acorn/spi_flash.py) in fpgas.online-test-designs. It is read-only unless told otherwise, and before anything is erased it checks the image against the slot.

The golden slot wants the flavour that chain-loads `0x400000`, and the operational slot the one with the watchdog. Both want the IDCODE given with `--idcode`: the tool compares the image with that, and does not read the card's own. It refuses the golden slot without `--i-know-this-writes-golden`.

## Two properties of the hardware

The first SPI transfer after every configuration is lost. `STARTUPE2` does not pass the first three `USRCCLKO` edges to the flash clock pin. The first command therefore arrives three clocks short and reads back as all ones. The tool spends those clocks with the flash deselected.

The tool reads BAR0 only with aligned 32-bit reads. Through `/sys/bus/pci/devices/<bdf>/resource0`, a 4-byte slice of the `mmap` (`struct.unpack("<I", m[off:off + 4])`) returns the register. Never take a 1-byte or 2-byte slice: what a Pi 5 does with such a read is untested ([test-designs issue 454](https://github.com/fpgas-online/fpgas.online-test-designs/issues/454)). Memory decoding must be on first. The tool switches it on for its own reads and puts it back.

## Why the power has to go

Do not count on a `sudo reboot` to start the FPGA from its flash, nor to keep its configuration. Whether a reboot drops the M.2 rail is not sourced. On a Pi 5 at welland, one plain reboot did reload the FPGA ([bench run of 22 Dec 2026](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-7924922919)). A shutdown alone is no better: a halted Raspberry Pi 5 [keeps its power rails on](https://datasheets.raspberrypi.com/pcie/pcie-connector-standard.pdf). The FPGA starts from its flash for certain when the supply is unplugged, the PoE port is off, or a JTAG `openFPGALoader --reset` reloads it ([record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8027719127)).

On 23 December 2026 a JTAG `--reset` with the `libgpiod` cable returned 0, but a rescan 0.2 s later found no card. A rescan 21 s after the four JTAG pins were set to inputs found it. Whether the pins or the wait mattered was not known then ([the record](https://github.com/fpgas-online/fpgas.online-test-designs/issues/120#issuecomment-7973609757)). Five timed runs on a CLE-215+ on 24 December 2026 point to the wait ([the record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8027719127)). With nothing run between reset and rescan, the card was back by 0.53 s in four runs and by 1.02 s in the fifth.

A Pi 5 that boots from the network takes more than 90 s to finish its boot check. On 21 December 2026 one answered ssh after 62 s, and ended its boot check after 96 s ([the record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-7894630999)).
