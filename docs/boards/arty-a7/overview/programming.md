---
type: explanation
owner: documentation maintainers
reader: someone who wants to know how a design reaches an Arty A7 on fpgas.online
review: 2027-06-20
---

# Programming an Arty A7

**You want to know how a design reaches an Arty A7.** Three layers answer it: the protocol, the cable and the tool. The commands are on [How to load a design onto an Arty A7](../setup/load-design.md) and [How to write a design into an Arty A7's flash](../setup/write-flash.md).

```{image} ../../programming-figures/arty-a7.svg
:alt: openFPGALoader, a USB cable, JTAG, then SRAM, lost without power, or the SPI flash with --write-flash, kept
:width: 600px
:class: only-light
```

```{image} ../../programming-figures/arty-a7-dark.svg
:alt: openFPGALoader, a USB cable, JTAG, then SRAM, lost without power, or the SPI flash with --write-flash, kept
:width: 600px
:class: only-dark
```

## The protocol

The Arty A7 is configured over JTAG, which reaches it through its on-board FTDI FT2232H.

## The connection

One USB cable joins the Arty to its Raspberry Pi. The FTDI chip carries JTAG on channel A and the UART on channel B. The host sees two `/dev/ttyUSB*` devices: `/dev/ttyUSB0` is the JTAG channel and `/dev/ttyUSB1` is the UART channel.

A board whose FTDI is disconnected has no `/dev/ttyUSB*` devices at all. It cannot be programmed or reached on its console. The pins of each channel are on [Arty A7 wiring to a Raspberry Pi](../setup/wiring.md).

## The tool

fpgas.online loads the Arty with openFPGALoader, selecting the board with `-b arty`. A bitstream is a `.bit` file. A plain load is a volatile load into the FPGA's SRAM, and it is lost at the next power cycle.

The same tool can write the on-board SPI flash with `--write-flash`. That replaces whatever the flash held, and the design then survives power cycles. The flash is the board's persistent bitstream storage.
