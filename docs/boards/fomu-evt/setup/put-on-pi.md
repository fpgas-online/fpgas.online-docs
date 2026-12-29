---
type: how-to
owner: documentation maintainers
reader: someone with a Fomu EVT and a Raspberry Pi
review: 2026-11-10
---

# How to put a Fomu EVT on its Raspberry Pi

**You have a Fomu EVT and a Raspberry Pi 3B+, and want the board on the Pi's 40-pin header and on its USB.** This page covers fit and power. The wires it makes are on [Fomu EVT wiring to a Raspberry Pi](wiring.md). The parts of the board are on [The Fomu EVT board](../overview/board.md).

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
- A USB extension cable, from a Type-A plug to a Type-A socket. The Fomu's USB plug is at the Pi's SD card end. It points away from the Pi's USB ports, so it reaches none of them by itself.

**Power comes from the Pi, and from nothing else.** The Fomu joins header pins 2 and 4 to its USB plug's 5 V contact, with no switch, fuse or diode between them. Whatever is on the USB plug is therefore joined to the 5 V of the Pi. The board makes its 3.3 V, 2.5 V and 1.2 V from that wire. The Pi's 3.3 V, pins 1 and 17, reach nothing on the Fomu.

| The Fomu is | Its USB plug may go to |
| ----------- | ---------------------- |
| On the Pi's header | A USB port of the same Pi, or nothing. **Never** another computer, a USB charger, or a hub with its own power supply. |
| Not on a header | One computer, which then powers the board. |

- **Why not two:** a second supply on the USB plug would push against the Pi's own. A Raspberry Pi 3B+ has no protection at its supply input ([Raspberry Pi's HAT guide](https://github.com/raspberrypi/hats/blob/master/designguide.md#back-powering-the-pi-via-the-gpio-header)).
- **Unplugging the USB cable does not switch the Fomu off.** It still has power from the header. To start it again, press its **Reset** button or switch the Pi's power off and on.
- **A [USB analyser](../overview/usb-analysers.md) goes between the Fomu and the same Pi.** Its side for the host goes into a USB port of that Pi.

These statements are read from the EVT2 board layout, which the drawing above is made from.

## Steps

:::{warning}
**Check step 4 before you press.** The socket also fits turned round by half a turn, with the Fomu beside the Pi instead of over it. Then the 5 V of the Pi goes to ground on the Fomu, which can damage both boards.
:::

1. Shut the Pi down and unplug its power, and its network cable too if that powers it.
2. Lay the Pi face up on a flat surface, with its 40-pin header towards you.
3. Hold the Fomu over the Pi face up, with its buttons and touch pads on top.
4. Turn the Fomu so the edge printed **Raspberry Pi** faces you and its USB plug points away from the Pi's USB ports.
5. Lower the Fomu so that the socket under that edge goes onto the header, and press until the socket is seated.
6. Plug the extension cable's socket onto the Fomu's USB plug, with the plug's gold contacts, on its upper face only, towards the socket's plastic tongue.
7. Plug the other end of the cable into a USB port of **the same Pi**.
8. Give the Pi its power.

## Check

- The socket covers all 40 pins of the header: no pin is free at either end.
- With the Pi on, the Fomu's red LED **Pwr** is lit.
- On the Pi, `lsusb` lists `1209:5bf0`, the Fomu's bootloader, after the power came on. It stays listed until a load, unless the user image's header tells the bootloader to start that image ([why](../overview/programming.md#the-protocol-usb-dfu)). A design with no USB then leaves the list.
- On the Pi, `pinctrl get 17` shows `hi`. The pin is the FPGA's CDONE, high once it has loaded a design.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| **Pwr** stays dark | The Fomu has no 5 V, or it is reversed: no power from the Pi, or the socket turned round (the warning above the steps) | Switch the Pi off at once, and do steps 1 to 5 again |
| `lsusb` does not list `1209:5bf0`, and **Pwr** is lit | The user image's header told the bootloader to start it, or the USB contacts do not touch | Press **Reset** and run `lsusb` again. If it is still missing, switch the Pi off and do step 6 again |
| `pinctrl get 17` shows `lo` | The socket is not seated, or the FPGA found no design in its flash | Switch the Pi off and do steps 1 to 5 again. If it stays `lo`, the flash has no bootloader: a Fomu needs [foboot](https://github.com/im-tomu/foboot) in it |

## Next

- [How to install the Fomu packages](packages.md)
- [How to load a design onto a Fomu EVT with openFPGALoader](load-design.md)
- [Fomu EVT wiring to a Raspberry Pi](wiring.md)
