---
type: explanation
owner: documentation maintainers
reader: someone who wants to know how a design reaches the FPGA
review: 2027-06-20
---

# Programming a Tiny Tapeout FPGA demo board

**You want to know how a bitstream gets from a Raspberry Pi into the iCE40UP5K of a Tiny Tapeout FPGA demo board.**

This page keeps the protocol, the connection and the tools apart. The pins are on [Tiny Tapeout FPGA demo board specifications](specifications.md#programming-interface). The port a tool must own is explained on [Serial port ownership on a Tiny Tapeout FPGA demo board](serial-port.md).

```{image} ../../programming-figures/tt-fpga.svg
:alt: openFPGALoader or the fpgas-tt daemon, USB-C to the RP2350, iCE40 SPI configuration, then SRAM, lost without power
:width: 600px
:class: only-light
```

```{image} ../../programming-figures/tt-fpga-dark.svg
:alt: openFPGALoader or the fpgas-tt daemon, USB-C to the RP2350, iCE40 SPI configuration, then SRAM, lost without power
:width: 600px
:class: only-dark
```

## The protocol

The iCE40UP5K is configured over its slave SPI configuration port (iCE40 UltraPlus data sheet, 3.2.2 Device Configuration). The bitstream is a `.bin` file (Tiny Tapeout's FPGA breakout guide), and a load into the FPGA's SRAM is volatile. Lattice's FPGA-TN-02001-3.5, section 1: "once power is removed from the device, its configuration is lost".

The RP2350 asserts CRESET_B low and then high, which resets the iCE40 into configuration mode (`ttMicropython.cpp:474-483`; the SDK's `fabricfoxv2.py:67-73` at v3.1.0, commit baaf0a2). It then streams the bitstream over SPI. Nothing reads the FPGA's CDONE afterwards: neither `ttMicropython.cpp` nor the SDK's `fabricfoxv2.py` and `fpga_mux.py` read it. The line numbers of `ttMicropython.cpp` on this page are at mithro/openFPGALoader 2cb8947, the fork's `fpgas-online/v1.2.0` that fpga-tools pins.

## The connection

The iCE40 is programmed through the RP2350 on the demo PCB, over USB CDC, and not directly from the Raspberry Pi. On 24 December 2026 the RP2350s of welland's four such boards each showed a CDC ACM interface, bound to Linux's `cdc_acm` ([the walk's record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8028400290)). The USB-C socket is J1 in Tiny Tapeout's `tinytapeout-demo.kicad_pcb`.

The Raspberry Pi reaches the RP2350 over USB-C as the serial port `/dev/ttyACM0` (test-designs `tt_fpga.py:386` at 59fc812), which shows the MicroPython REPL (`ttMicropython.cpp:325-378`). The check's loader drives the iCE40 configuration port with SCK on GPIO6, MOSI on GPIO3, SS on GPIO5 and CRESET_B on GPIO1. Those pins are in openFPGALoader's `src/ttMicropython.cpp:494-498`.

After the check's load, the RP2350 starts the 50 MHz clock on GPIO16 and then releases its GPIO pins to high impedance. The SPI pins and all `ui_in`, `uo_out` and `uio` pins (GPIO17 to GPIO40) become inputs with no pull (`ttMicropython.cpp:694-743`). This is critical, because the controller shares the same nets as the PMOD headers. In the demo board's layout each signal joins its socket pin (J11 to J13) and an RP2350 pad (U3). Without the release its output drivers contend with the Raspberry Pi's GPIO signals coming through the PMOD HAT, as `ttMicropython.cpp:700-703` says.

A visitor's load goes through the `fpgas-tt` daemon and the Tiny Tapeout SDK, and leaves the board differently. Before the load, the daemon makes the `ui_in` pins it drove for the last load inputs with a pull-down. The SDK's loader streams the bitstream at 1 MHz, and ends with SS high, leaving its SPI pins as they are. Then the daemon sets the design's own clock, when its record has one.

A library design also has its other `ui_in` bits released. After a load that worked, its mask's bits are driven, skipping any that reads high. These are fpgas.online-tt `src/fpgas_tt/designs.py:336-397` and `:480` at 1562929. The SDK's loader is `src/ttboard/fpga/fabricfoxv2.py:77-177` at its release v3.1.0, commit baaf0a2.

## The tools

The check loads every design with `openFPGALoader -b tt_fpga -d /dev/ttyACM0 <bitstream>`, from the [fpgas.online-fpga-tools](https://github.com/fpgas-online/fpgas.online-fpga-tools) build (`openfpgaloader-fpgasonline` or `-git`). The check's package asks for build 0.0.post105 or later (test-designs `packaging/debs/build_debs.py:63-67` at 59fc812). Upstream openFPGALoader has no `tt_fpga` board at commit e408369 of 17 December 2026; the fork adds it at `src/board.hpp:284` (2cb8947). Debian packages upstream's openFPGALoader as `openfpgaloader`, 0.13.1-1 in Debian 13. One load of a 104,090-byte design took 20.18 s on 16 October 2026, with build 0.0.post102 ([fpga-tools issue #16](https://github.com/fpgas-online/fpgas.online-fpga-tools/issues/16)).

It enters the RP2350's MicroPython raw REPL, asserts CRESET (GPIO1) and streams the bitstream over SPI (SCK=GPIO6, MOSI=GPIO3, SS=GPIO5). It then starts the clock, releases CRESET with a pull-up and releases the pins. CDONE is not read ([fpga-tools issue #17](https://github.com/fpgas-online/fpgas.online-fpga-tools/issues/17)): the tests that follow are what show the design runs. It exits non-zero when the stream, the clock or the release fails, and prints `SRAM programming complete` when all of it worked. The pins are the v3 values, hardcoded for `TTDBv3` in `ttMicropython.cpp:640-758`.

On the host side, the `fpgas-tt` daemon on the Raspberry Pi loads bitstreams for the public site. The check's tools, `fpgas-tt-fpga-verify` and `fpgas-tt-fpga-debug test ...`, load the test designs: [How to install the Tiny Tapeout FPGA packages](../setup/packages.md). Their package needs the fpgas.online-fpga-tools repository added first, on every release, for its openFPGALoader, as test-designs `packaging/debs/build_debs.py:63-67` at 59fc812 requires ([installing fpgas-verify, step 2](../../../verify/installing.md#installing)). They stream the bitstream to the FPGA through the RP2350, and store nothing on the board. The check's page says it this way: "Like every load it is streamed: nothing is stored on the board" ([fpgas-verify: the Tiny Tapeout demo boards](../../../verify/tt-fpga.md#what-the-tt-fpga-is-left-running)).

To load a design of your own from a shell on the Pi, follow [Load a design of your own](https://github.com/fpgas-online/fpgas.online-tt#load-a-design-of-your-own-from-a-shell-on-the-pi) in the daemon's README. For a board that hangs, follow [When the board does not answer](https://github.com/fpgas-online/fpgas.online-tt#when-the-board-does-not-answer) there. Neither writes a file on the board: the README says "Nothing writes to the demo board's filesystem". The test-designs scripts are listed on [Tiny Tapeout FPGA demo board test designs](../checks/test-designs.md). The UART test wrapper, `tt_test_wrapper.py:118-196` at 59fc812, first calls `reset_rp2350()`, which sends Ctrl-C to a stuck script, and retries after a USB power cycle.

Once the FPGA is programmed and the controller's pins are released, the Raspberry Pi reaches it through the PMOD HAT. Programming is the only Tiny Tapeout specific step.
