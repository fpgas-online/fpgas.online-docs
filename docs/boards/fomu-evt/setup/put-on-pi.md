---
type: how-to
owner: documentation maintainers
reader: someone with a Fomu EVT and a Raspberry Pi
review: 2026-11-10
---

# How to put a Fomu EVT on its Raspberry Pi

**You have a Fomu EVT and a Raspberry Pi 3B+, and want the board on the Pi's 40-pin header and on its USB.** It covers fit and power. The wires it makes are on [Fomu EVT wiring to a Raspberry Pi](wiring.md), and the parts of the board are on [The Fomu EVT board](../overview/board.md).

```{figure} on-pi-figure/fomu-evt-on-pi.svg
:figclass: only-light
:alt: The Fomu EVT face up on a Raspberry Pi 3B+, with a cable from its USB plug at the SD card end to a USB port at the other end

Adapted from the [EVT2 layout](https://github.com/im-tomu/fomu-hardware/blob/evt2/hardware/pcb/tomu-fpga.kicad_pcb) © 2018 Sean Cross, [BSD 3-Clause](https://github.com/im-tomu/fomu-hardware/blob/evt2/LICENSE). Both boards are to one scale.
```

```{figure} on-pi-figure/fomu-evt-on-pi-dark.svg
:figclass: only-dark
:alt: The Fomu EVT face up on a Raspberry Pi 3B+, with a cable from its USB plug at the SD card end to a USB port at the other end

Adapted from the [EVT2 layout](https://github.com/im-tomu/fomu-hardware/blob/evt2/hardware/pcb/tomu-fpga.kicad_pcb) © 2018 Sean Cross, [BSD 3-Clause](https://github.com/im-tomu/fomu-hardware/blob/evt2/LICENSE). Both boards are to one scale.
```

## What you need

- A Fomu EVT.
- A Raspberry Pi 3B+, with its serial port already [set up for a Fomu EVT](pi-settings.md), and the Pi's own power supply.
- A USB extension cable, from a Type-A plug to a Type-A socket. The Fomu's USB plug is at the Pi's SD card end and points away from the Pi's USB ports, so it reaches none of them by itself.

## Steps

:::{warning}
**Check step 2 before you press.** The socket also fits turned round by half a turn, with the Fomu beside the Pi instead of over it. Then the 5 V of the Pi goes to ground on the Fomu, which can damage both boards.
:::

1. Shut the Pi down and unplug its power. If its network cable powers it, unplug that too. Lay the Pi on a flat surface, face up, with its 40-pin header towards you.
2. Hold the Fomu over the Pi, face up: its buttons and touch pads are on top. The edge with **Raspberry Pi** printed on it is towards you, and the USB plug points away from the Pi at the SD card end.
3. Lower the Fomu so that the socket under that edge goes onto the header, and press until it is seated. The socket has 40 holes: every pin of the header is in it, and no pin is free at either end.
4. Plug the socket of the extension cable onto the Fomu's USB plug. The gold contacts are on the Fomu's upper face only: turn the cable so that they face the plastic tongue inside its socket.
5. Plug the other end of the cable into a USB port of **the same Pi**.
6. Give the Pi its power.

## Power: the Pi gives it, and nothing else does

On the Fomu, pins 2 and 4 of the header and the 5 V contact of the USB plug are one wire, with no switch, fuse or diode between them. Whatever is on the USB plug is therefore joined to the 5 V of the Pi. The board makes its 3.3 V, 2.5 V and 1.2 V from that wire. The Pi's 3.3 V, pins 1 and 17, reach nothing on the Fomu.

| The Fomu is | Its USB plug may go to |
| ----------- | ---------------------- |
| On the Pi's header | A USB port of the same Pi, or nothing. **Never** another computer, a USB charger, or a hub with its own power supply. |
| Not on a header | One computer, which then powers the board. |

- **Why not two:** a second supply on the USB plug would push against the Pi's own. A Raspberry Pi 3B+ has no protection at its supply input ([Raspberry Pi's HAT guide](https://github.com/raspberrypi/hats/blob/master/designguide.md#back-powering-the-pi-via-the-gpio-header)).
- **Unplugging the USB cable does not switch the Fomu off.** It still has power from the header. To start it again, press its **Reset** button or switch the Pi's power off and on.
- **A [USB analyser](../overview/usb-analysers.md) goes between the Fomu and the same Pi.** Its side for the host goes into a USB port of that Pi.

These statements are read from the EVT2 board layout, which the drawing above is made from.

## Check

- With the Pi on, the Fomu's red LED **Pwr** is lit.
- On the Pi, `lsusb` lists `1209:5bf0`, the Fomu's bootloader, after the power came on. It stays listed until a load, unless the user image's header tells the bootloader to start that image ([why](../overview/programming.md#the-bootloaders-window)). A design with no USB then leaves the list.
- On the Pi, `pinctrl get 17` shows `hi`. The pin is the FPGA's CDONE, high once it has loaded a design.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| **Pwr** stays dark | The socket is not seated on the header | Switch the Pi off at once, and do steps 1 to 3 again |
| `lsusb` does not list `1209:5bf0`, and **Pwr** is lit | The user image's header told the bootloader to start it, or the USB contacts do not touch | Press **Reset** and run `lsusb` again. If it is still missing, switch the Pi off and do step 4 again |
| `pinctrl get 17` shows `lo` | The socket is not seated, or the FPGA found no design in its flash | Switch the Pi off and do steps 1 to 3 again. If it stays `lo`, the flash has no bootloader: a Fomu needs [foboot](https://github.com/im-tomu/foboot) in it |

## Next

- [How to install the Fomu packages](packages.md)
- [How to load a design onto a Fomu EVT with openFPGALoader](load-design.md)
- [Fomu EVT wiring to a Raspberry Pi](wiring.md)
