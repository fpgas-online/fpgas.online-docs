---
type: reference
owner: documentation maintainers
reader: someone looking for the test designs of the board
review: 2027-06-20
---

# Tiny Tapeout FPGA demo board test designs

**You want to know which test designs exist for the board, what each verifies, and which script loads it.**

This page lists three test designs under `designs/` and what loads each one. The check runs the UART and pin-ID designs, and `fpgas-tt-fpga-debug` the PMOD loopback. The check also loads `spram` and `tt-display`; its own page says how. Every design is loaded with `openFPGALoader -b tt_fpga`, from the [fpgas.online-fpga-tools](https://github.com/fpgas-online/fpgas.online-fpga-tools) build (`openfpgaloader-fpgasonline` or `-git`, build 0.0.post105 or later). What the check runs, what it leaves running and what it needs, including every DIP switch off, is on [fpgas-verify: the Tiny Tapeout demo boards](../../../verify/tt-fpga.md).

Script names the file in the test-designs repository, and Purpose what it does.

| Script | Purpose |
|--------|---------|
| `openFPGALoader -b tt_fpga -d /dev/ttyACM0 <bitstream>` | Program a bitstream (not a script of the repository: our openFPGALoader build) |
| [`tt_test_wrapper.py`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/designs/_host/tt_test_wrapper.py) | Program (with openFPGALoader) + UART bridge (PTY) + run test |
| [`tt_pmod_wrapper.py`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/designs/_host/tt_pmod_wrapper.py) | Load the loopback design and release the GPIOs, then exit. It is still in `designs/_host`, but the check has not called it since 19 March 2026 |

Test names the test, Bitstream its design, Loaded by what loads it, and What it verifies what a pass shows.

| Test | Bitstream | Loaded by | What it verifies |
|------|-----------|---------|------------------|
| UART echo | [`uart/.../tt_fpga_platform.bin`](https://github.com/fpgas-online/fpgas.online-test-designs/tree/main/designs/uart/) | `tt_test_wrapper.py` | Serial TX/RX via RP2350 bridge |
| PMOD loopback | [`pmod-loopback/.../tt_fpga_platform.bin`](https://github.com/fpgas-online/fpgas.online-test-designs/tree/main/designs/pmod-loopback/) | `openFPGALoader`, then `test_pmod_loopback.py` | GPIO inversion across wired pin pairs |
| PMOD pin ID | [`pmod-pin-id/.../tt_fpga_platform.bin`](https://github.com/fpgas-online/fpgas.online-test-designs/tree/main/designs/pmod-pin-id/) | `openFPGALoader`, then `identify_pmod_pins.py` | UART TX on each GPIO pin |

The pin ID test is on [The pin-id design](../../pin-id.md). How to read a scan's output is on [How to scan an Arty A7's wiring with the pin-id design](../../pin-id/scan.md). The hardware verification script, [`verify_hardware.py`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/verify_hardware.py), orchestrates the tests.
