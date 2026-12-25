---
type: reference
owner: documentation maintainers
reader: someone wiring or checking the cables to a Raspberry Pi
review: 2026-11-10
---

# Tiny Tapeout FPGA demo board wiring to a Raspberry Pi

**You want to know which signal of the board goes to which port or pin of its Raspberry Pi.**

The pin of every signal is on [Tiny Tapeout FPGA demo board pin mapping](../overview/pin-mapping.md). The PMOD HAT itself is on [Raspberry Pi PMOD HAT](../../pmod/rpi-hat.md).

## USB

Connection names the link, Value gives it, and Source is where it comes from.

| Connection | Value | Source |
|------------|-------|--------|
| Cable | USB-C from the demo PCB to the Raspberry Pi | the demo board's end is J1, a USB-C receptacle, in Tiny Tapeout's `tinytapeout-demo.kicad_pcb` at tt-demo-pcb 0277545; the cable and the Pi's end are not sourced |
| Device | `/dev/ttyACM0`, VID:PID `2e8a:0005`, the product "Board in FS mode" | MicroPython's rp2 port and `shared/tinyusb/tusb_config.h`; our check's `tt_fpga.py:308-312` at test-designs 59fc812, which has read `0005` on an FPGA board |
| Symlink | `/dev/ttboard`, which the Pi daemon opens | fpgas.online-tt `debian/60-fpgas-tt.rules:3-4` at 1562929 |
| `2e8a:000f` | the rule also matches it, but Raspberry Pi's [USB PID list](https://github.com/raspberrypi/usb-pid) names it "RP2350 boot", the boot loader, not MicroPython | fpgas.online-tt `debian/60-fpgas-tt.rules:4` at 1562929 |

## PMOD HAT cabling

```{include} ../../pmod/tinytapeout-cabling/ribbons.inc
```

The check tests this cabling wire by wire: [The wiring test](../../../verify/tt-fpga.md#the-wiring-test).

## Shared GPIOs of JA and JB

HAT JB pins 2-4 and HAT JA pins 2-4 are the [same RPi GPIO lines](../../pmod/rpi-hat.md), the shared SPI0 bus. That sharing is a property of the HAT. RPi GPIO is the shared line. HAT JA Pin and HAT JB Pin are the two connector pins on it, and TT Signal the signal on each. The table agrees with test-designs `tt-fpga-pins-ui-uo.md:24-26` and `tt-fpga-pins-uio-uart.md:24-26`, at 59fc812.

| RPi GPIO | HAT JA Pin | TT Signal (ui_in) | HAT JB Pin | TT Signal (uio) |
| -------- | ---------- | ----------------- | ---------- | --------------- |
| GPIO10   | JA2        | ui_in[1]          | JB2        | uio[1]          |
| GPIO9    | JA3        | ui_in[2]          | JB3        | uio[2]          |
| GPIO11   | JA4        | ui_in[3]          | JB4        | uio[3]          |

## Effect of the shared GPIOs

Three `ui_in` signals and three `uio` signals are electrically connected at the Raspberry Pi side. In a normal design `ui_in` is an input, so the short does not make two FPGA outputs fight. The pin-id design, which drives everything, is the exception. Case names the situation, and Effect what happens. The loopback design's pins are in test-designs `gpio_loopback_tt.py:28-29`, and the SPI modules in `tt_pmod_wiring.py:1636`, at 59fc812.

| Case | Effect |
|------|--------|
| GPIO loopback test | works: it drives `ui_in` (JA) and reads `uo_out` (JC); driving `ui_in[1:3]` also drives `uio[1:3]`, and the loopback design does not use `uio` |
| Design that drives `uio[1,2,3]` | also drives `ui_in[1,2,3]`, so the Raspberry Pi must leave GPIO10, GPIO9 and GPIO11 as inputs or it fights the FPGA |
| Raspberry Pi that drives `ui_in[1,2,3]` | also drives `uio[1,2,3]`, so those `uio` bits must be inputs in the design |
| Bidirectional I/O test | cannot test `uio[1,2,3]` independently of `ui_in[1,2,3]` |
| SPI kernel modules | `sudo rmmod spidev spi_bcm2835` unloads them, because GPIO7-11 overlap with HAT JA pins 1-4 and JB pins 1-4 |
| Unshared `uio` bits | `uio[0]` and `uio[4:7]` are on JB pins 1 and 7-10, use unique RPi GPIOs and work correctly |
