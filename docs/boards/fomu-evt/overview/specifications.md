---
type: reference
owner: documentation maintainers
reader: someone looking up a Fomu EVT's FPGA, memory or pin assignments
review: 2026-11-10
---

# Fomu EVT specifications

This page lists the Fomu EVT's figures and the iCE40 pin of each part, for revision EVT2. The pins come from its
[board layout](https://github.com/im-tomu/fomu-hardware/blob/evt2/hardware/pcb/tomu-fpga.kicad_pcb), and the signal names and I/O standards from the
[LiteX platform file for the Fomu EVT](https://github.com/litex-hub/litex-boards/blob/master/litex_boards/platforms/kosagi_fomu_evt.py). A board printed EVT3 differs under
[PMOD](#pmod) and [Debug signals](#debug-signals), and LiteX numbers those pins as on EVT3. The parts are pictured on
[The Fomu EVT board](board.md), and the wires to the Raspberry Pi are on [Fomu EVT wiring to a Raspberry Pi](../setup/wiring.md).

## Key specifications

Parameter names a property of the board and Value its figure; a part named is the one in the EVT2 [schematic](https://github.com/im-tomu/fomu-hardware/blob/evt2/hardware/pcb/tomu-fpga.sch).

| Parameter            | Value                                     |
| -------------------- | ----------------------------------------- |
| FPGA                 | Lattice iCE40UP5K-SG48                    |
| Package              | SG48 (48-pin QFN)                         |
| Logic cells          | 5,280 LUT4s                               |
| SPRAM                | 128 KB (4 x 32 KB blocks)                 |
| DPRAM (EBR)          | 120 Kbit (30 blocks of 4 Kbit, per the [iCE40 UltraPlus data sheet](https://www.latticesemi.com/view_document?document_id=51968)) |
| DSP blocks           | 8 (16x16 multiply-accumulate)             |
| System clock         | 48 MHz from U7, an ECS-2520MV oscillator (pin 44, LVCMOS33) |
| Internal oscillators | 48 MHz HFOSC, 10 kHz LFOSC                |
| USB                  | Native USB 1.1 Full Speed, from the ValentyUSB soft core in the FPGA, with no external USB PHY |
| SPI Flash            | Quad SPI, on the iCE40's own SPI pins, for bitstream storage (LiteX `spiflash4x`) |
| RGB LED              | 1, a Cree UHD1110-FKA of [1.0 x 1.0 mm](https://www.cree.com/led-components/media/documents/ds-UHD1110-FKA.pdf) (active-low, pins R=39, G=41, B=40), driven through the iCE40's `SB_RGBA_DRV` |
| Touch pads           | 4 user inputs, capacitive, on FPGA I/O pins 48, 47, 46 and 45, sensed in the FPGA fabric |
| Buttons              | 2 push buttons for a design and a reset button, all active-low |
| Power LED            | 1, red (D1), lit from the 2.5 V supply    |
| PMOD                 | 1 half-PMOD (4 signals), holes with no connector fitted |
| Supply pads          | 3.3 V on the upper face, ground on the lower face |
| External SDRAM       | None (SPRAM only)                         |
| Size                 | 90 mm x 50 mm, with the USB Type-A plug cut into one corner |

## USB interface

Signal is the USB line, iCE40 Pin its pin, I/O Standard its standard and Description its use.

| Signal    | iCE40 Pin | I/O Standard | Description                             |
| --------- | --------- | ------------ | --------------------------------------- |
| D+        | 34        | LVCMOS33     | USB data positive                       |
| D-        | 37        | LVCMOS33     | USB data negative                       |
| Pull-up on D+ | 35  | LVCMOS33     | 1.5K resistor to D+: pulls it up for Full Speed |
| Pull-up on D- | 36  | LVCMOS33     | 1.5K resistor to D-: pulls it up for Low Speed. LiteX names this signal `pulldown`; the board's net is `PU_CTRL_USBN`. Corrected on 26 December 2026: from 3 September 2026 this row called it a pull-down; it is a pull-up on D- |

## Serial (UART)

Signal is the serial line, FPGA Pin its pin, I/O Standard its standard and Notes anything more.

| Signal | FPGA Pin | I/O Standard | Notes       |
| ------ | -------- | ------------ | ----------- |
| RX     | 21       | LVCMOS33     |             |
| TX     | 13       | LVCMOS33     | Has PULLUP  |

## SPI flash

Signal is the flash line, with its quad SPI name, iCE40 Pin its pin and I/O Standard its standard.

| Signal     | iCE40 Pin | I/O Standard |
| ---------- | --------- | ------------ |
| CS_N       | 16        | LVCMOS33     |
| CLK        | 15        | LVCMOS33     |
| MOSI (DQ0) | 14        | LVCMOS33     |
| MISO (DQ1) | 17        | LVCMOS33     |
| WP (DQ2)   | 18        | LVCMOS33     |
| HOLD (DQ3) | 19        | LVCMOS33     |

## RGB LED

Color is the colour as the board layout names it, FPGA Pin its pin, Active the level that lights it, and LiteX name the
platform file's signal on that pin. LiteX names the colours otherwise, so a LiteX design lights another colour than it names.

| Color | FPGA Pin | Active | LiteX name |
| ----- | -------- | ------ | ---------- |
| Red   | 39       | Low    | `rgb_led.g` |
| Green | 41       | Low    | `rgb_led.b`, and `user_led_n` |
| Blue  | 40       | Low    | `rgb_led.r` |

## Touch pads

Pad is the pad as printed on the board, FPGA Pin its pin, and LiteX name the platform file's name for that pin.

| Pad     | FPGA Pin | LiteX name |
| ------- | -------- | ---------- |
| **1**   | 48       | `touch_pins:0`, and `pmodb_n:0`, a hole on EVT3 only |
| **2**   | 47       | `touch_pins:1`, and `pmodb_n:1`, a hole on EVT3 only |
| **3**   | 46       | `touch_pins:2`, and `pmodb_n:2`, a hole on EVT3 only |
| **4**   | 45       | `touch_pins:3`, and `pmodb_n:3`, a hole on EVT3 only |

## Buttons

Button is the button, Printed the printing beside it, FPGA Pin its pin and I/O Standard its standard.

| Button | Printed   | FPGA Pin   | I/O Standard         |
| ------ | --------- | ---------- | -------------------- |
| BTN0   | **5**     | 42         | LVCMOS33             |
| BTN1   | **6**     | 38         | LVCMOS33             |
| Reset  | **Reset** | 8 (CRESET) | dedicated reset input |

## PMOD

Printed is the hole as printed on the board, FPGA Pin its pin, and LiteX name the platform file's name for that pin.

| Printed | FPGA Pin | LiteX name  |
| ------- | -------- | ----------- |
| **1**   | 25       | `dbg:3`     |
| **2**   | 26       | `pmoda_n:2` |
| **3**   | 27       | `pmoda_n:1` |
| **4**   | 28       | `pmoda_n:0` |
| **G**   | GND      |             |
| **3V**  | 3.3 V    |             |
| no hole: **D4** of the Pi header | 23 | `pmoda_n:3` |

## Debug signals

Printed is one of the six signals for a design to talk to the Pi on, as printed beside the Pi header. FPGA Pin is its pin, Pi GPIO the GPIO it reaches, and LiteX name the platform file's name for that pin.

| Printed | FPGA Pin | Pi GPIO | LiteX name  |
| ------- | -------- | ------- | ----------- |
| **D1**  | 20       | GPIO 2  | `dbg:0`     |
| **D2**  | 12       | GPIO 3  | `dbg:1`     |
| **D3**  | 11       | GPIO 4  | `dbg:2`     |
| **D4**  | 23       | GPIO 18 | `pmoda_n:3` |
| **D5**  | 10       | GPIO 22 | `dbg:4`     |
| **D6**  | 9        | GPIO 7  | `dbg:5`     |
| hole **1** of the PMOD, not the header (**D4** on EVT3) | 25 | — | `dbg:3` |

## I2C

Signal is LiteX's I2C signal, on two of the debug pins, and iCE40 Pin its pin. Pi GPIO is the GPIO it reaches, and I/O Standard what LiteX sets.

| Signal | iCE40 Pin | Pi GPIO | I/O Standard |
| ------ | --------- | ------- | ------------ |
| SCL    | 12        | GPIO 3  | LVCMOS18 (1.8 V), though the board's bank for the pin is at 3.3 V |
| SDA    | 20        | GPIO 2  | LVCMOS18 (1.8 V), though the board's bank for the pin is at 3.3 V |

## Clock, LED and button signals

Signal is the platform file's name, iCE40 Pin its pin, IO Standard its standard and Function what it does on the board.

| Signal          | iCE40 Pin | IO Standard | Function                 |
| --------------- | --------- | ----------- | ------------------------ |
| clk48           | 44        | LVCMOS33    | 48 MHz oscillator input  |
| user_led_n      | 41        | LVCMOS33    | User LED (active low), the RGB LED's green |
| rgb_led.r       | 40        | LVCMOS33    | RGB LED blue             |
| rgb_led.g       | 39        | LVCMOS33    | RGB LED red              |
| rgb_led.b       | 41        | LVCMOS33    | RGB LED green            |
| user_btn_n[0]   | 42        | LVCMOS33    | Push button **5**        |
| user_btn_n[1]   | 38        | LVCMOS33    | Push button **6**        |

## DFU bootloader

Parameter names a property of the DFU interface that loads a design, and Value is its value.

| Parameter      | Value                                |
| -------------- | ------------------------------------ |
| Interface      | USB DFU (flash user image)           |
| USB VID:PID    | `1209:5bf0` (DFU bootloader)         |
| Tool           | `openFPGALoader -b fomu <bitstream>` |
| Bitstream type | `.bin` (flash user image, 0x40000)  |
| Bootloader     | DFU Bootloader v2.0.4                |

## LiteX integration

Property names a part of LiteX's support for the board, and Value is what it is.

| Property        | Value                                             |
| --------------- | ------------------------------------------------- |
| Platform module | `litex_boards.platforms.kosagi_fomu_evt`          |
| Target module   | none for the EVT: `litex_boards.targets.kosagi_fomu` builds for the PVT platform |
| Default clock   | `clk48` (48 MHz, pin 44)                          |
| Programmer      | IceStorm (`iceprog`), the platform's default; fpgas.online loads the board over USB DFU with `openFPGALoader` |
| Toolchain       | Yosys + nextpnr-ice40 (open source, IceStorm flow) |
