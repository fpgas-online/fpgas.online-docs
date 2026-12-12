---
type: explanation
owner: documentation maintainers
reader: someone asking how the flash tool reaches an Acorn's flash
review: 2026-11-10
---

# Reaching an Acorn's flash through PCIe

This page explains how the flash tool `fpgas-acorn-flash` reads and writes an Acorn's flash. It also says what the tool checks first and which two hardware properties it handles. It is for someone following [How to install the fpgas.online images on an Acorn](install-images.md) or writing their own reader. It does not give the install steps.

## What the tool does

The tool drives the SoC's flash core through PCIe BAR0 from Python, with no kernel module. Its source is [`spi_flash.py`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/verify/src/fpgas_online_verify/boards/acorn/spi_flash.py) in fpgas.online-test-designs. It is read-only unless told otherwise, and before anything is erased it checks the image against the slot. The golden slot wants the flavour that chain-loads `0x400000`, and the operational slot the one with the watchdog. Both want the IDCODE of the part that is there. It refuses the golden slot without `--i-know-this-writes-golden`.

## Two properties of the hardware

The first SPI transfer after every configuration is lost. `STARTUPE2` does not pass the first three `USRCCLKO` edges to the flash clock pin. The first command therefore arrives three clocks short and reads back as all ones. The tool spends those clocks with the flash deselected.

BAR0 answers only aligned 32-bit reads. Through `/sys/bus/pci/devices/<bdf>/resource0`, a 4-byte slice of the `mmap` (`struct.unpack("<I", m[off:off + 4])`) returns the register, and a byte-wise slice of the same window returns `0xff` for every byte. Memory decoding must be on first. The tool switches it on for its own reads and puts it back.

## Why the power has to go

After a `sudo reboot` the FPGA can keep its configuration, because a reboot need not drop the M.2 rail. A shutdown alone is no better: a halted Raspberry Pi 5 [keeps its power rails on](https://datasheets.raspberrypi.com/pcie/pcie-connector-standard.pdf). The FPGA starts from its flash for certain only when the Pi's supply is unplugged, or its PoE port is switched off. A Pi 5 that boots from the network takes more than 90 s to come back.
