---
type: reference
owner: documentation maintainers
reader: someone looking up a Raspberry Pi 5's settings for an Acorn
review: 2027-06-20
---

# A Raspberry Pi 5's settings for an Acorn

This page is for someone with an Acorn wired to a Raspberry Pi 5. It lists what the Pi must have set for the card's serial pair and for JTAG, and where the kernel console must not be. To set a Pi up, follow [How to set up a Raspberry Pi 5 for an Acorn](set-up-pi.md). Why each setting is what it is is on [The serial port, the console and JTAG on a Raspberry Pi 5](serial-and-console.md). Which wire goes where is on [Acorn wiring on a Raspberry Pi 5](wiring.md).

## The serial port

```{include} ../../inc/serial-pair.inc
```

Each row of the next table is a setting of the Pi's header serial port and its value.

| Setting | Value |
|---------|-------|
| Device | `/dev/ttyAMA0` |
| Baud rate | depends on the design that the FPGA runs: the fpgas.online design's P2 UART comes out of reset at 1200 and the host moves it to 921600 (`uart_reset_baud` and `uart_fast_baud` in the package's `acorn-<variant>-csr.json`); the UART SoC runs at 115200 ([`build_helpers.py`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/designs/_shared/build_helpers.py)); pin-ID sends at 1200; the loopback design returns the line inverted and sets no rate, and [its page](../../checks/uart-gpio-loopback.md) uses 115200 |
| Overlay | `[pi5] dtoverlay=uart0-pi5` in `config.txt` |
| Pre-test | no getty on the port: `systemctl is-active serial-getty@ttyAMA0` prints `inactive`, as it does on the fpgas.online root; if it prints `active`, `sudo systemctl stop serial-getty@ttyAMA0` |

```{include} ../../inc/gpio-contention.inc
```

## JTAG from the Pi

Each row of the next table is a setting of JTAG from a Pi 5 and its value. To run JTAG, follow [How to run JTAG by hand on an Acorn on a Raspberry Pi 5](../../checks/jtag-by-hand.md).

| Setting | Value |
|---------|-------|
| Pins | SPI0, GPIO8-11 |
| SPI modules | need not be unloaded: `pinctrl` shows GPIO8-11 unclaimed with them loaded |
| The 40-pin header's GPIO chip | the one `gpiodetect` lists as `pinctrl-rp1`, numbered 11 to 15: `/dev/gpiochip15` under kernel 6.12 |
| Cable these pages use | `libgpiod`, which opens `/dev/gpiochip0` unless `--device` names another chip |
| Link before the `libgpiod` cable runs | the header's chip as `/dev/gpiochip0`, made again at each boot |
| Package in the Welland NFS root | `openfpgaloader-fpgasonline-git`, from [fpgas.online-fpga-tools](https://github.com/fpgas-online/fpgas.online-fpga-tools) ([What runs on a Pi host](../../../../setup/pi.md)) |
| Other cable of that package | `rp1pio` (RP1 PIO-driven JTAG), which needs `/dev/pio0`. Do not load an Acorn with it. On a CLE-215+ on a Raspberry Pi 5 at welland, 23 December 2026, `--detect` took 58 ms. A load of the 2.3 MB release bitstream reached 5 % in 3 minutes, and was stopped ([rp1-jtag issue 34](https://github.com/mithro/rp1-jtag/issues/34)). Load with `libgpiod`, as these pages do |

Each row of the next table is an action of that openFPGALoader build and what it does to the card.

| Action | Effect |
|--------|--------|
| `--detect` | read-only; safe against a live PCIe endpoint |
| `--read-dna`, `--read-xadc` | read-only |
| `--read-register STAT`, `--read-register BOOTSTS` | read-only; the flag needs a register's name. On a CLE-215+ on a Raspberry Pi 5 at welland, 21 December 2026, `STAT` read `0x501079fc` with `Done 0x1`, and `BOOTSTS` read `0x5`, `FALLBACK 0 Normal configuration` |
| Loading a bitstream | not safe against a live PCIe endpoint: [why the endpoint is detached before a load](../../checks/jtag-and-the-pcie-endpoint.md#why-the-endpoint-is-detached-before-a-load) |

## Kernel console on the FPGA UART

```{include} ../../inc/kernel-console.inc
```

When a wire does not answer: [Acorn wiring faults on a Raspberry Pi 5](../../troubleshooting/rpi-5-wiring.md).
