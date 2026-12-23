---
type: how-to
owner: documentation maintainers
reader: someone with a NeTV2 and a Raspberry Pi
review: 2026-11-10
---

# How to put a NeTV2 on its Raspberry Pi

**You have a NeTV2 and a Raspberry Pi, and want the board sitting on the Pi's 40-pin header.** It covers fit and power. The wires it makes are on [NeTV2 wiring to a Raspberry Pi](wiring.md), and the parts of the board are on [The NeTV2 board](../overview/board.md).

```{figure} ../overview/board-figure/netv2-board.svg
:figclass: only-light
:alt: The NeTV2 from above and from below, to scale. The view from below shows the 20-pin socket that goes on the Pi's header

Adapted from the [NeTV2 layout](https://github.com/AlphamaxMedia/netv2-mainboard) © 2018 Alphamax LLC, [CERN OHL v1.2](https://cern.ch/cernohl).
```

```{figure} ../overview/board-figure/netv2-board-dark.svg
:figclass: only-dark
:alt: The NeTV2 from above and from below, to scale. The view from below shows the 20-pin socket that goes on the Pi's header

Adapted from the [NeTV2 layout](https://github.com/AlphamaxMedia/netv2-mainboard) © 2018 Alphamax LLC, [CERN OHL v1.2](https://cern.ch/cernohl).
```

## What you need

- A NeTV2.
- A Raspberry Pi 3B+ or a Raspberry Pi 5, with its serial port already [set up for a NeTV2](pi-settings.md). On a Pi that is not, the board's first design can reboot the Pi.
- One power supply: which one is in [Power: one supply, never two](#power-one-supply-never-two).

## Steps

1. Shut the Pi down, and unplug every power supply from both boards. Lay the Pi on a flat surface, face up, with its SD card end on the side where the NeTV2's Ethernet jack (K) will be.
2. Hold the NeTV2 over the Pi with its Ethernet jack (K) over the Pi's SD card end. Its sockets **TX0** and **RX0** are then over the Pi's USB end, and the Pi's circuit board lies under the NeTV2's. Whether the Pi's USB and Ethernet jacks reach past the NeTV2's edge is not checked.
3. Move the board until four of its holes are over the Pi's four mounting holes. Its socket (E, on the lower face) is then over the first 20 pins of the Pi's header, the half at the SD card end.
4. Lower the board so that the socket goes onto pins 1 to 20 of the header, and press until the socket is seated.
5. Connect **one** power supply, as in the next section.

## Power: one supply, never two

The NeTV2 and the Pi share one 5 V wire, the Pi's pins 2 and 4, so one supply runs both. Two supplies that are on at once work against each other, and nothing on the NeTV2 keeps them apart. Its socket's 5 V pins go straight to its 5 V supply (P11C on sheet 2 of `netv2mvp-pvt1.pdf`). A Raspberry Pi 3B+ has no reverse-current ("ideal") diode at its own 5 V input either ([Raspberry Pi's HAT guide](https://github.com/raspberrypi/hats/blob/master/designguide.md#back-powering-the-pi-via-the-gpio-header)).

| Pi | Connect | Leave unconnected |
| -- | ------- | ----------------- |
| Raspberry Pi 3B+ | A 12 V DC, 12 W supply with a 2.1 mm x 5.5 mm plug, **plus on the inner contact**, in the NeTV2's power socket (M) | The Pi's own supply |
| Raspberry Pi 5 | The Pi's own supply, 5 V and 5 A ([Raspberry Pi's power supply table](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#typical-power-requirements)) | The NeTV2's power socket (M) |

- **The 12 V supply is the one that the maker's drawings name.** Sheet 1 of the maker's schematic, `netv2mvp-pvt1.pdf`, says "12W, 12V power supply with 2.1mm x 5.5mm plug". The 12 W are for both boards, so connect no USB device to the Pi that needs much power.
- **Check the plug first.** The board prints "6-18V @ 12W, center +" at the socket. Sheet 1 wires the socket straight to P12V, with only a TVS diode (D10P) across it, noted "Actual device is polarized". Nothing guards against a plug with plus on the outside, which can destroy the board (not sourced).
- **Why a Pi 5 uses its own supply:** the NeTV2's 5 V converter is designed for 3 A, for both boards. It is U16P on sheet 1, noted "For 5V @ 3A", a TPS54327 ([its data sheet](https://www.ti.com/lit/ds/symlink/tps54327.pdf): "3-A Output").
- **A PCIe slot or adapter that gives 12 V is a supply too.** Its 12 V and the power socket are the same wire, P12V on sheets 1 and 5.
- **How a site powers the pair** is on the page for setting up a new site (`setup/new-site.md`), under "The boards and the cameras". This page does not repeat it.

## Check

- With the supply on, the NeTV2's LED **PWR** (Y) is lit. It is D11P on sheet 1, fed from the 5 V, so it also lights when the Pi's supply feeds the board.
- The Pi's circuit board lies under the NeTV2's, and the Pi's four mounting holes are under four holes of the board.
- The socket covers the first 20 pins of the header, and pins 21 to 40 are free ([NeTV2 wiring to a Raspberry Pi](wiring.md#other-pins-of-the-header)).
- The numbers printed on the NeTV2 beside its socket are not the Pi's. In each pair they change places, so its 1 is the Pi's 2 and its 2 is the Pi's 1. The view from below shows the Pi's numbers.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| The Ethernet jack (K) is not on the Pi's SD card side | The board is turned the wrong way round | Lift the board off straight, turn it, and do steps 2 to 4 again |
| The four holes of the board are not over the Pi's four holes | The socket is on the wrong half of the header, or the board is turned | Lift the board off straight and do steps 2 to 4 again |
| The Pi's circuit board sticks out beyond the NeTV2's | The board is turned the wrong way round | Lift the board off straight, turn it, and do steps 2 to 4 again |

## Next

- [How to install the NeTV2 packages](packages.md)
- [NeTV2 wiring to a Raspberry Pi](wiring.md)
- [The NeTV2 board](../overview/board.md)
