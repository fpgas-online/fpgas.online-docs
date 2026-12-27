---
type: reference
owner: documentation maintainers
reader: someone whose Tiny Tapeout FPGA demo board hangs, has no clock, or does not answer
review: 2027-06-27
---

# Tiny Tapeout FPGA demo board faults

**Your demo board hangs at boot, shows no clock, or does not answer, and you want the likely cause.**

What the firmware does is on [The firmware on a Tiny Tapeout FPGA demo board](../overview/firmware.md). What happens on the Raspberry Pi side is on [Tiny Tapeout FPGA demo board faults on the Raspberry Pi](pi-faults.md).

On a site, start at [When something does not work](../../../admin/when-it-does-not-work.md), which begins with what a visitor says.

What you see is the symptom, Likely cause the reason, and Fix what to do.

| What you see | Likely cause | Fix |
|---|---|---|
| The board never comes up | The stock `main.py` calls `DemoBoard()`, which probes I2C and can hang permanently. The `ttdbv3` firmware the boards shipped with did this | Follow [When the board does not answer](https://github.com/fpgas-online/fpgas.online-tt#when-the-board-does-not-answer): load the design again, then cut the board's power. On a site, see first that nobody is using the board, then press **Power-cycle board** on its page: that cuts the Raspberry Pi's power and the board's with it. The board is back when its page says `board present`. SDK 3.1.0 boots cleanly |
| The board's page says "This board is not offered" although the Pi is up. The board keeps its page, its camera and its power button, but not the Commander, the designs or the upload | A `main.py` that does nothing: the site and the daemon's design list depend on the SDK booting into `DemoBoard()` | A visitor cannot see this cause: press **Power-cycle board** once, as the board's page says. If the page then says the same, tell the people who run the site, with **Tell us on GitHub** at the top if the page shows it. The rest is for whoever runs the site. A power cycle does not help, and no tool of ours writes to the board, so the SDK files are not put back. Until it is repaired, step 3 of [When the board does not answer](https://github.com/fpgas-online/fpgas.online-tt#when-the-board-does-not-answer) loads a design at 50 MHz only, and stops the board's daemon. Report the board by [When you have to stop](../../../admin/when-it-does-not-work.md#when-you-have-to-stop) |
| `pin_indices()` returns wrong pin numbers | Not known to happen. Every public SDK release with the FPGA loader, v3.0.0 and later, maps the TTDBv3 pins. `GPIOMapTT04` exists only in v1.2.0 to v2.0.4, which have no FPGA loader | If it is seen, [report the board](../../../admin/when-it-does-not-work.md#when-you-have-to-stop) on a site; no tool of ours writes to the board. The site and the daemon load a design through the SDK's own loader, which takes its SPI and CRESET pins from `pin_indices()`. The daemon does not read CDONE, so the site may still name the design as loaded. Our openFPGALoader's `tt_fpga` loader sets `SCK=6`, `MOSI=3`, `SS=5` and `CRESET=1` itself. |
| The clock output on GPIO16 is stuck high instead of oscillating | The first `PWM()` call on GPIO16 of the RP2350 produces a stuck-HIGH output | Deinit and recreate the PWM object, as the code below shows |
| The check fails with `dip-switches fail: switch N is on` | A DIP switch on `ui_in` is on | Set all DIP switches off and run the check again: [The DIP switches](../../../verify/tt-fpga.md#the-dip-switches) |
| The check warns `wiring not tested: this Pi has no Pmod HAT` | The Pi has no Pmod HAT, so the board has no ribbons to test. Or it has one, and the Pi could not read it when it started | With no HAT, nothing is wrong. With one, turn the Pi off, press the HAT onto the header and start the Pi again |
| The check fails with `wiring fail: …` | A ribbon to the PMOD HAT is loose, turned round, one position over or on another port, or a DIP switch is on. On this board the message counts the matching pins and names the HAT connector (`HAT JA reads …`) | Turn the Pi off and unplug the board's USB cable. Compare the ribbons with the [cabling figure](../setup/wiring.md#pmod-hat-cabling), set all DIP switches off and run the check again. The messages are under [The wiring test](../../../verify/tt-fpga.md#the-wiring-test) |

The `pin_indices()` row was corrected on 25 December 2026. From 3 September 2026 it said the boards' firmware loaded `GPIOMapTT04`, and that every host script set the pins. No public SDK release with the FPGA loader loads `GPIOMapTT04`; the claim's only source was our own page.

## RP2350 PWM first-call bug

The first `PWM()` call on GPIO16 produces a stuck-HIGH output instead of oscillation. Two places carry the workaround: openFPGALoader's `tt_fpga` load, after every load ([`ttMicropython.cpp`](https://github.com/mithro/openFPGALoader/blob/fpgas-online/master/src/ttMicropython.cpp) in our openFPGALoader: "the first setup of an RP2350 PWM slice may not take"), and the UART bridge of [`tt_test_wrapper.py`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/designs/_host/tt_test_wrapper.py) ("RP2350 PWM initialization bug"). The workaround deinits and recreates the PWM object:

```python
clk = PWM(Pin(16))
clk.deinit()
utime.sleep_ms(1)
clk = PWM(Pin(16))  # Second call oscillates correctly
```
