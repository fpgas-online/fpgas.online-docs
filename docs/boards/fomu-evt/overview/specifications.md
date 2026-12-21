---
type: reference
owner: documentation maintainers
reader: someone looking up a Fomu EVT's FPGA, memory or pin assignments
review: 2026-11-10
---

# Fomu EVT specifications

**You want the Fomu EVT's key specifications and the iCE40 pin of each peripheral.**

The pins are those of revision EVT2, from its [board layout](https://github.com/im-tomu/fomu-hardware/blob/evt2/hardware/pcb/tomu-fpga.kicad_pcb). A board with EVT3 printed on it differs under [PMOD](#pmod) and [Debug signals](#debug-signals). The signal names and I/O standards come from the [LiteX platform file for the Fomu EVT](https://github.com/litex-hub/litex-boards/blob/master/litex_boards/platforms/kosagi_fomu_evt.py). LiteX numbers the PMOD and debug pins as on EVT3, and this page says where EVT2 differs. The parts are pictured on [The Fomu EVT board](board.md). The wires to the Raspberry Pi are on [Fomu EVT wiring to a Raspberry Pi](../setup/wiring.md).

## Key specifications

Each row gives a parameter of the board and its value. The oscillator, the RGB LED and the power LED are the parts in the EVT2 [schematic](https://github.com/im-tomu/fomu-hardware/blob/evt2/hardware/pcb/tomu-fpga.sch).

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
| USB                  | Native USB 1.1 Full Speed (ValentyUSB core) |
| SPI Flash            | Quad SPI for bitstream storage            |
| RGB LED              | 1, a Cree UHD1110-FKA of [1.0 x 1.0 mm](https://www.cree.com/led-components/media/documents/ds-UHD1110-FKA.pdf) (active-low, pins R=39, G=41, B=40) |
| Touch pads           | 4 (pins 48, 47, 46, 45)                   |
| Buttons              | 2 push buttons and a reset button         |
| Power LED            | 1, red (D1), lit from the 2.5 V supply    |
| PMOD                 | 1 half-PMOD (4 signals), holes with no connector fitted |
| Supply pads          | 3.3 V on the upper face, ground on the lower face |
| External SDRAM       | None (SPRAM only)                         |
| Size                 | 90 mm x 50 mm, with the USB Type-A plug cut into one corner |

## USB interface

The board implements a full USB 1.1 Full Speed device with the ValentyUSB soft core on the iCE40UP5K, and needs no external USB PHY. Each row gives a USB signal, the iCE40 pin it is on, its I/O standard and its use. All USB pins use the LVCMOS33 I/O standard.

| Signal    | iCE40 Pin | I/O Standard | Description                             |
| --------- | --------- | ------------ | --------------------------------------- |
| D+        | 34        | LVCMOS33     | USB data positive                       |
| D-        | 37        | LVCMOS33     | USB data negative                       |
| Pull-up   | 35        | LVCMOS33     | 1.5K resistor to D+: pulls it up for Full Speed |
| Pull-down | 36        | LVCMOS33     | 1.5K resistor to D-. The row has LiteX's name; the board's net is `PU_CTRL_USBN` |

## Serial (UART)

Each row gives a serial signal of the board, its FPGA pin, its I/O standard and a note.

| Signal | FPGA Pin | I/O Standard | Notes       |
| ------ | -------- | ------------ | ----------- |
| RX     | 21       | LVCMOS33     |             |
| TX     | 13       | LVCMOS33     | Has PULLUP  |

## SPI flash

The board stores its bitstream in an external SPI flash on dedicated iCE40 SPI pins. Each row gives a flash signal, its iCE40 pin and its I/O standard. Quad SPI (4x) mode is supported, via the `spiflash4x` resource in the LiteX platform file.

| Signal     | iCE40 Pin | I/O Standard |
| ---------- | --------- | ------------ |
| CS_N       | 16        | LVCMOS33     |
| CLK        | 15        | LVCMOS33     |
| MOSI (DQ0) | 14        | LVCMOS33     |
| MISO (DQ1) | 17        | LVCMOS33     |
| WP (DQ2)   | 18        | LVCMOS33     |
| HOLD (DQ3) | 19        | LVCMOS33     |

## RGB LED

The board has a single RGB LED, driven by the iCE40UP5K's internal LED driver IP through the `SB_RGBA_DRV` primitive. Each row gives a colour as the board layout names it, its FPGA pin and the level that lights it. LiteX's `rgb_led` names the colours otherwise (R=40, G=39, B=41), so a LiteX design lights another colour than it names. Its `user_led_n` signal (active-low) is on pin 41 (green).

| Color | FPGA Pin | Active |
| ----- | -------- | ------ |
| Red   | 39       | Low    |
| Green | 41       | Low    |
| Blue  | 40       | Low    |

## Touch pads

The board has 4 capacitive touch pads that can be used as user inputs, directly connected to FPGA I/O pins. Each row gives a pad, named as printed on the board, and its FPGA pin. LiteX numbers them from 0. Capacitive touch sensing is implemented in the FPGA fabric.

| Pad     | FPGA Pin |
| ------- | -------- |
| **1**   | 48       |
| **2**   | 47       |
| **3**   | 46       |
| **4**   | 45       |

## Buttons

The board has two push buttons for the design and one that resets the FPGA. All three are active-low. Each row gives a button, the printing beside it, its FPGA pin and its I/O standard.

| Button | Printed   | FPGA Pin   | I/O Standard         |
| ------ | --------- | ---------- | -------------------- |
| BTN0   | **5**     | 42         | LVCMOS33             |
| BTN1   | **6**     | 38         | LVCMOS33             |
| Reset  | **Reset** | 8 (CRESET) | dedicated reset input |

## PMOD

The board has the holes of one half-PMOD: 4 signals plus GND and VCC, with no connector fitted. The holes are the connector that LiteX calls `pmoda_n`, which LiteX numbers as on EVT3. Each row gives a hole as printed on the board, its FPGA pin and the LiteX name of that pin.

| Printed | FPGA Pin | LiteX name  |
| ------- | -------- | ----------- |
| **1**   | 25       | `dbg:3`     |
| **2**   | 26       | `pmoda_n:2` |
| **3**   | 27       | `pmoda_n:1` |
| **4**   | 28       | `pmoda_n:0` |
| **G**   | GND      |             |
| **3V**  | 3.3 V    |             |

LiteX's `pmoda_n:3` is pin 23, which on EVT2 goes to the Raspberry Pi header as **D4**. LiteX's `pmodb_n` is the four touch pads' pins: only EVT3 has the holes for it.

## Debug signals

Six FPGA pins go to the Raspberry Pi header, for a design to talk to the Pi on. There is no separate debug connector. Each row gives a signal as printed beside the header, its FPGA pin, the Pi GPIO it reaches and the LiteX name of the pin.

| Printed | FPGA Pin | Pi GPIO | LiteX name  |
| ------- | -------- | ------- | ----------- |
| **D1**  | 20       | GPIO 2  | `dbg:0`     |
| **D2**  | 12       | GPIO 3  | `dbg:1`     |
| **D3**  | 11       | GPIO 4  | `dbg:2`     |
| **D4**  | 23       | GPIO 18 | `pmoda_n:3` |
| **D5**  | 10       | GPIO 22 | `dbg:4`     |
| **D6**  | 9        | GPIO 7  | `dbg:5`     |

LiteX's `dbg:3` is pin 25, which is **D4** on EVT3 and hole **1** of the PMOD on EVT2.

## I2C

LiteX's I2C signals are two of the debug signals, on the Pi's own I2C pins. Each row gives a signal, its iCE40 pin, the Pi GPIO it reaches and the I/O standard LiteX sets. LiteX sets LVCMOS18 (1.8 V), but the board supplies these pins' bank with 3.3 V.

| Signal | iCE40 Pin | Pi GPIO | I/O Standard |
| ------ | --------- | ------- | ------------ |
| SCL    | 12        | GPIO 3  | LVCMOS18     |
| SDA    | 20        | GPIO 2  | LVCMOS18     |

## Clock, LED and button signals

Each row gives a signal name of the platform file, its iCE40 pin, its I/O standard and its function.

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

Each row gives a parameter of the DFU interface that loads a design and its value.

| Parameter      | Value                                |
| -------------- | ------------------------------------ |
| Interface      | USB DFU (flash user image)           |
| USB VID:PID    | `1209:5bf0` (DFU bootloader)         |
| Tool           | `openFPGALoader -b fomu <bitstream>` |
| Bitstream type | `.bin` (flash user image, 0x40000)  |
| Bootloader     | DFU Bootloader v2.0.4                |

## LiteX integration

Each row gives a property of the LiteX support for the board and its value. The `Programmer` row is the LiteX platform's default; fpgas.online loads the board over USB DFU with `openFPGALoader`.

| Property        | Value                                             |
| --------------- | ------------------------------------------------- |
| Platform module | `litex_boards.platforms.kosagi_fomu_evt`          |
| Target module   | none for the EVT: `litex_boards.targets.kosagi_fomu` builds for the PVT platform |
| Default clock   | `clk48` (48 MHz, pin 44)                          |
| Programmer      | IceStorm (`iceprog`)                              |
| Toolchain       | Yosys + nextpnr-ice40 (open source, IceStorm flow) |
