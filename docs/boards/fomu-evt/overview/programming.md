---
type: explanation
owner: documentation maintainers
reader: someone who wants to know how a design reaches a Fomu EVT on fpgas.online
review: 2026-11-10
---

# Programming a Fomu EVT

**You want to know how a design reaches a Fomu EVT.** After a test design loads, the board leaves USB. The commands are on [How to load a design onto a Fomu EVT with openFPGALoader](../setup/load-design.md); the pins are on [Fomu EVT specifications](specifications.md).

```{image} ../../programming-figures/fomu-evt.svg
:alt: openFPGALoader over USB DFU to the SPI flash, kept without power; afterwards two GPIO pins carry the design's UART
:width: 600px
:class: only-light
```

```{image} ../../programming-figures/fomu-evt-dark.svg
:alt: openFPGALoader over USB DFU to the SPI flash, kept without power; afterwards two GPIO pins carry the design's UART
:width: 600px
:class: only-dark
```

## The protocol: USB DFU

The Fomu boots from its SPI flash into a DFU bootloader (DFU Bootloader v2.0.4). The DFU (Device Firmware Upgrade) protocol then writes a replacement bitstream into the flash's user image over USB and starts it. The bootloader resides in the SPI flash. It provides the USB DFU interface when no valid application is present or when the user triggers DFU mode. The iCE40UP5K otherwise loads its bitstream from the flash automatically on power-up.

The Fomu is programmed over USB DFU rather than over JTAG. The same USB interface can act as a CDC-ACM serial port or a custom USB device, depending on the loaded design.

## The connection: USB, then two header pins

A design is loaded through the Fomu's USB-A connector, which plugs into a USB port of the Raspberry Pi. An inline [USB analyser](usb-analysers.md) sits between them when one is fitted. The Fomu enumerates as `1209:5bf0` while its bootloader runs.

The test bitstreams contain no USB core, so the Fomu leaves USB the moment one is loaded. The harness then talks to the design over two pins on the GPIO header. Those pins are wired to the Pi's own GPIO UART, which the Pi opens as `/dev/serial0`. This is a direct connection, not through USB. The pins and the Pi's side are on [Fomu EVT wiring to a Raspberry Pi](../setup/wiring.md).

## The tool: openFPGALoader

fpgas.online loads the board from its Raspberry Pi with `openFPGALoader -b fomu`, which speaks DFU itself and needs nothing else installed on the Fomu side. That is the path the test harness takes. It loads a `.bin` bitstream. The bootloader writes it to the flash's user image at offset 0x40000 (262144) and starts it, as the [foboot README](https://github.com/im-tomu/foboot#loading-and-running-other-bitstreams) describes.

`sudo fpgas-fomu-debug reset` starts the bootloader again, and so does a power cycle, which the site operator does. The user image stays in the flash until the next DFU load.

## The bootloader's window

foboot leaves DFU by itself only when the user image in the flash carries a boot timeout in its header: the magic `0x4a6de3ac` and 1 to 255 s ([foboot's `init_timeout()`](https://github.com/im-tomu/foboot/blob/master/sw/src/main.c)). It then warm-boots the iCE40 into the user bitstream, which typically has no USB, so the Fomu leaves USB. With the images the fpgas.online check writes it stays in DFU: after the boot check of 18 December 2026 rewrote its user image, the Fomu EVT at welland stayed on USB as `1209:5bf0` from 10:04 that day to at least 07:40 on 21 December ([docs issue #326](https://github.com/fpgas-online/fpgas.online-docs/issues/326)). That record is for that image only; its header was not read.

`sudo fpgas-fomu-debug reset`, from the `fpgas-online-fomu-debug` package, resets the Fomu through the header and waits for foboot (`1209:5bf0`) on USB. A PoE power cycle of the Pi, which the site operator does, also resets the Fomu and restarts the DFU bootloader. After either, foboot is in DFU again, and the user image stays in the flash until the next DFU load. A Fomu missing from USB is therefore usually not broken: the fixes are on [Fomu EVT programming faults](../troubleshooting/programming-faults.md).
