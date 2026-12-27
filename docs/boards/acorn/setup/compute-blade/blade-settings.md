---
type: reference
owner: documentation maintainers
reader: someone looking up a Compute Blade's pins and settings for an Acorn
review: 2026-11-10
---

# A Compute Blade's pins and settings for an Acorn

This page is for someone with an Acorn wired to a Compute Blade. It lists what each pin of the two headers is and what the blade must have set for the serial pair. It also says where the kernel console must not be. To set a blade up, follow [How to set up a Compute Blade for an Acorn](set-up-blade.md).

The wiring has been run on a Compute Module 5. A Compute Module 4 has the same pins there by Uptime Lab's [GPIO table](https://docs.computeblade.com/blade/guides/gpio), and has not been run with an Acorn's JTAG.

Why JTAG and the serial pair share a line is on [The line JTAG and the serial port share on a Compute Blade](shared-line.md).

How JTAG is run on a blade is on [How to run JTAG by hand on an Acorn on a Compute Blade](../../checks/compute-blade-jtag-by-hand.md). Which wire goes where is on [Acorn wiring on a Compute Blade](wiring.md).

## The blade's connectors and their GPIOs

Each row of the table is a connector of the blade, the GPIOs it carries and its pins.

| Connector | GPIOs | Pins |
|-----------|-------|------|
| Extension Port (2×5) | GPIO2, GPIO3, GPIO4, GPIO14, GPIO15 | printed 1-10 |
| UART (1×4), beside the Extension Port | GPIO14, GPIO15 | printed 1-4 |
| UART Front (3-pin) | GPIO14, GPIO15 | TX, RX, GND |
| Fan Unit (4-pin) | GPIO12, GPIO13 | PWM0/UART5-TX, PWM1/UART5-RX |
| Not brought out | GPIO8-11 (SPI0) | none |

GPIO14 and GPIO15 are the same lines at every connector that carries them. The vendor's [GPIO table](https://docs.computeblade.com/blade/guides/gpio) lists GPIO14 at "Expansion Module Port, UART Front(3pin), UART Back(4pin)" as "UART0 TX", and GPIO15 at the same three as "UART0 RX". GPIO2 and GPIO3, which carry TDI and TDO here, are also SDA1 and SCL1.

Each row of the next table is one Extension Port pin by printed number: silkscreen, GPIO, matching Pi header pin and wire.

```{include} ../../generated/acorn-blade-ext.md
```

Each row of the next table is one pin of the UART header by printed number. The 5 V pin can be an input or an output (vendor note), so it is live whenever the blade is powered.

```{include} ../../generated/acorn-blade-uart.md
```

## The serial port

```{include} ../../inc/serial-pair.inc
```

Each row of the next table is a setting of the header's serial port and its value.

| Setting | Value |
|---------|-------|
| Device | `/dev/ttyAMA0` |
| Baud rate | depends on the design that the FPGA runs: the fpgas.online design's P2 UART comes out of reset at 1200 and the host moves it to 921600 (`uart_reset_baud` and `uart_fast_baud` in the package's `acorn-<variant>-csr.json`); the UART SoC runs at 115200 ([`build_helpers.py`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/designs/_shared/build_helpers.py)); pin-ID sends at 1200; the loopback design returns the line inverted and sets no rate, and [its page](../../checks/uart-gpio-loopback.md) uses 115200 |
| Overlay on a CM5 | none: `enable_uart=1` gives `/dev/ttyAMA0` |
| Pre-test | `systemctl stop serial-getty@ttyAMA0` |

Each row of the next table is a state of the header's serial port and what JTAG and the serial pair do in it.

| Kernel | Header serial port | `/dev/ttyAMA0` | JTAG on GPIO14 |
|--------|--------------------|----------------|----------------|
| 6.18 | on (`enable_uart=1`) | present | cannot run: the kernel's serial driver holds GPIO14 |
| 6.18 | off | absent | ran on pi20 at ps1 on 7 October 2026, the one blade it was tried on. Its kernel was read at 11:24 that morning, before the 14:22 reboot ([test-designs issue #213](https://github.com/fpgas-online/fpgas.online-test-designs/issues/213#issuecomment-8077748842)) |
| 6.12 | on | present | recorded as working on pi20 at ps1 on 20 September 2026 ([test-designs issue #241](https://github.com/fpgas-online/fpgas.online-test-designs/issues/241)); the serial pair in that boot is not recorded |

```{include} ../../inc/gpio-contention.inc
```

## Kernel console on the FPGA UART

```{include} ../../inc/kernel-console.inc
```

When a wire does not answer: [Acorn wiring faults on a Compute Blade](../../troubleshooting/compute-blade-wiring.md).
