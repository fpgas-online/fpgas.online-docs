---
type: reference
owner: documentation maintainers
reader: someone wiring or checking a Fomu EVT on a Raspberry Pi
review: 2027-06-22
---

# Fomu EVT wiring to a Raspberry Pi

**You want to know which Fomu EVT signals reach the Raspberry Pi.** The board's pins are on [Fomu EVT specifications](../overview/specifications.md). Why the board leaves USB is on [Programming a Fomu EVT](../overview/programming.md).

## Connections to the Pi

The Fomu connects to the Pi in two ways. How to fit it is on [How to put a Fomu EVT on its Raspberry Pi](put-on-pi.md).

- **GPIO header**: the Fomu sits on the Pi's 40-pin header, which carries power, reset, CDONE, the SPI flash, the UART and six debug signals.
- **USB**: a cable goes from the Fomu's USB plug to a USB port of the same Pi. A [USB analyser](../overview/usb-analysers.md) can sit inline on it.

## The header, pin by pin

Every pin of the Fomu's header is on the Pi's pin of the same number. The pins are those of revision EVT2: on a board with EVT3 printed on it, **D4** is iCE40 pin 25 ([Debug signals](../overview/specifications.md#debug-signals)). Each row gives a header pin and its GPIO, then the Fomu's signal and the iCE40 pin it goes to. Pins 6, 9, 14, 20, 25, 30, 34 and 39 are ground. The other pins that are not in the table reach nothing on the Fomu.

| Pi pin | GPIO | Signal on the Fomu | iCE40 |
| ------ | ---- | ------------------ | ----- |
| 2, 4   |    | 5 V ([Power](put-on-pi.md#what-you-need)) | |
| 3      | 2  | debug signal **D1** | 20 |
| 5      | 3  | debug signal **D2** | 12 |
| 7      | 4  | debug signal **D3** | 11 |
| 8      | 14 | serial, Pi to Fomu  | 21 |
| 10     | 15 | serial, Fomu to Pi  | 13 |
| 11     | 17 | CDONE: high once the FPGA has loaded a design | 7 |
| 12     | 18 | debug signal **D4** | 23 |
| 13     | 27 | CRESET: low holds the FPGA in reset | 8 |
| 15     | 22 | debug signal **D5** | 10 |
| 18     | 24 | SPI flash, WP       | 18 |
| 19     | 10 | SPI flash, MOSI     | 14 |
| 21     | 9  | SPI flash, MISO     | 17 |
| 22     | 25 | SPI flash, HOLD     | 19 |
| 23     | 11 | SPI flash, CLK      | 15 |
| 24     | 8  | SPI flash, CS       | 16 |
| 26     | 7  | debug signal **D6** | 9 |

## Serial (UART) on the GPIO header

The FPGA's serial pins connect to the Pi's GPIO UART through the GPIO header. This is a direct connection, not through USB.

### The FPGA's serial pins

Each row gives a signal, its iCE40 pin, its direction and its I/O standard.

| Signal          | iCE40 Pin | Direction | I/O Standard      |
| --------------- | --------- | --------- | ----------------- |
| TX (FPGA → RPi) | 13        | Output    | LVCMOS33 (PULLUP) |
| RX (RPi → FPGA) | 21        | Input     | LVCMOS33          |

### The Pi's side

Each row gives a parameter of the Pi's side and its value.

| Parameter  | Value                                            |
| ---------- | ------------------------------------------------ |
| RPi device | `/dev/serial0`, which is `/dev/ttyAMA0` or `/dev/ttyS0` ([below](#which-uart-the-header-uses)) |
| Baud rate  | 115200                                           |
| Test args  | `--port /dev/serial0 --board fomu --skip-banner`: `/dev/serial0` is right whichever UART is on GPIO 14 and 15 |
| `/dev/serial0` on welland's Fomu host | `/dev/ttyAMA0` ([bench run of 22 Dec 2026](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-7925128469)) |
| `/dev/serial0` on other hosts | [test-designs issue #252](https://github.com/fpgas-online/fpgas.online-test-designs/issues/252) |

### Which UART the header uses

A Raspberry Pi 3B+ has two UARTs, and one line in `config.txt` decides which is on the header. Each row gives a set-up of the Pi, the UART on its header and the kernel device that `/dev/serial0` points at.

| Set-up of the Raspberry Pi 3B+ | UART on the header | Kernel device |
| ------------------------------ | ------------------ | ------------- |
| `dtoverlay=disable-bt` in `config.txt`: [a Pi set up for a Fomu](pi-settings.md), and [welland's root](../../../setup/pi/models.md) | PL011, the full UART | `/dev/ttyAMA0` |
| Raspberry Pi OS as installed, where Bluetooth holds the PL011 | mini UART | `/dev/ttyS0` |

[How to set up a Raspberry Pi's serial port for a Fomu EVT](pi-settings.md) keeps the console and the login off the port.

## The PMOD pins and the loopback gateware

The loopback gateware uses `pmoda_n` as input and `pmodb_n` as output, the names of LiteX. Their pins are on [Fomu EVT specifications](../overview/specifications.md#pmod). Each row of the table gives a LiteX connector, its loopback role and where its pins go on an EVT2.

| Connector | Role            | Where its pins go                                |
| --------- | --------------- | ------------------------------------------------ |
| `pmoda_n` | loopback input  | three PMOD holes, and the Pi's GPIO 18 (`pmoda_n:3`) |
| `pmodb_n` | loopback output | the four touch pads, and no pin of the Pi's header: the Pi reads nothing back |

### Not a loopback on the EVT

The `pmod` test of the debug tool `fpgas-fomu-debug` drives GPIO 27 and reads GPIO 9
([`test_pmod_loopback.py`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/810c783c2c222bbba09252c6addbb1fa0a82f640/designs/pmod-loopback/host/test_pmod_loopback.py#L50-L55)). That is not a loopback pair on an EVT on the Pi's header: no net joins
the two. What the test becomes is [test-designs issue #202](https://github.com/fpgas-online/fpgas.online-test-designs/issues/202).
Each row gives a Pi GPIO and the net of the EVT it is on.

| Pi GPIO | Net on the EVT |
| ------- | -------------- |
| GPIO 27 | the iCE40's CRESET, a dedicated reset input |
| GPIO 9  | the flash's MISO |

The Pi lines that an iCE40 design can drive on this board are:

- the six [debug signals](../overview/specifications.md#debug-signals), on GPIO 2, 3, 4, 18, 22 and 7;
- the UART, on GPIO 14 and 15;
- the SPI pins it shares with its flash, on GPIO 8-11, 24 and 25, once the design has loaded: never while the Pi holds
  the iCE40 in reset to read the flash.
