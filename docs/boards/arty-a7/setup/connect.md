---
type: how-to
owner: documentation maintainers
reader: someone with an Arty A7 and a Raspberry Pi
review: 2026-11-10
---

# How to connect an Arty A7 to its Raspberry Pi

**You have an Arty A7 and a Raspberry Pi, and want every cable between them in place.** The USB cable alone is enough to load a design. The [check](packages.md) also needs the Ethernet adapter and the three ribbons, and fails a board without them.

Without those parts, do steps 1 and 5 to 7, and install the packages without running the check. The packages also run it at every start of the Pi. It then fails, and it replaces the design in the FPGA: load your design again after each start.

**Before rewiring:** look into an Arty socket with its board below: pin 1 is at the right of the top row, VCC at the left. Each ribbon joins pin 1 to pin 1: HAT JA to Arty JA, JB to JB and JC to JC. On Arty JC the maker's documents put U12 on pin 1, but the wiring test expects V12, as every scan read. The cause is not known. If only HAT JC pins 1 and 2 fail, reading U12 and V12, report it on test-designs issue 247 instead of plugging again.

```{image} cabling-figure/arty-a7-cabling.svg
:alt: Three ribbons from the Arty A7 to the PMOD HAT on a Raspberry Pi, JA to JA, JB to JB, JC to JC, and the USB and Ethernet connectors
:class: only-light
```

```{image} cabling-figure/arty-a7-cabling-dark.svg
:alt: Three ribbons from the Arty A7 to the PMOD HAT on a Raspberry Pi, JA to JA, JB to JB, JC to JC, and the USB and Ethernet connectors
:class: only-dark
```

Both boards are drawn from above and to one scale. The length of the ribbons is not to scale, and the lower part of the Arty is left out. The figure places pin 1 of each Arty socket by the PMOD numbering; it has not been confirmed on a board. Confirm pin 1 against the printing on your own board, as the section on the three ribbons below says, before you connect anything.

## What you need

- An Arty A7 and a Raspberry Pi with a 40-pin header, with the Pi's own power supply.
- Raspberry Pi OS on the Pi's SD card, a network, and a login with `sudo`. Raspberry Pi's [getting started guide](https://www.raspberrypi.com/documentation/computers/getting-started.html) says how to write the card and switch ssh on.
- A USB cable from Type-A to micro-USB that carries data, not only power.
- For the check, a USB Ethernet adapter and a network cable. It is one adapter more than the Pi needs for its own network. On a Raspberry Pi 3B+, keep the built-in port for the Pi's own network ([why](wiring.md#the-ethernet-adapter)).
- For the check, a [Digilent PMOD HAT](../../pmod/rpi-hat.md) and three ribbons that leave pins 6 and 12 free. Each needs a strip of pin header at both ends, two rows of five pins, because the ribbons and the sockets are both female.

## Steps

1. Shut the Pi down and unplug its power. If its network cable powers it, unplug that too. Unplug the Arty's USB cable and its power socket.
2. Press the HAT onto the Pi's header: all 40 pins go in, and the holes of the HAT are over the holes of the Pi. Leave the HAT's power jack empty.
3. Plug the three ribbons between the ports of the same name, as in the next section.
4. Plug the Ethernet adapter into a USB port of the Pi, and join it to the Arty's Ethernet jack with the network cable.
5. Plug the USB cable into the Arty's micro-USB connector, at the corner beside **JA**, and into another USB port of the Pi.
6. On an older Arty with a jumper marked **5V SELECT**, put the cap in its **USB** position (not sourced). The 2018 manual describes no such jumper.
7. Give the Pi its power. The Arty starts with it.

### The three ribbons

| Port of the HAT | PMOD connector of the Arty |
| --------------- | -------------------------- |
| **JA**          | **JA**                     |
| **JB**          | **JB**                     |
| **JC**          | **JC**                     |

On the Arty, **JA** is the one nearest the USB connector. The fourth, **JD**, stays empty.

:::{warning}
**Plug the ribbons only while both boards are off.** A ribbon of ten wires with one plug turned by half a turn puts ground on the signal pins 1 and 7. On **JB** and **JC** nothing in the Arty protects against such a short (2018 manual, section 10.2). Let the `wiring` test of the [check](packages.md) confirm the ribbons before you run a design of your own.
:::

Each ribbon has to meet three conditions.

- **Pin 1 goes to pin 1.** On the Arty, pins 5 and 6 of each connector have **GND** and **VCC** printed at them, and pin 1 is at the other end of that row. On the HAT a **1** is printed beside it. Neither printing is sourced: the 2018 manual's photograph is too small to read.
- **Pins 6 and 12 stay free at both ends**, the two pins at the **VCC** end. A ribbon of ten wires on pins 1 to 5 and 7 to 11 leaves them free. The reason is under [Power](#power).
- **The ribbon turns over on its way**, by half a twist or a fold, as the figure shows. The figure puts pin 1 at the upper right of both sockets as you look into them, so an ordinary ribbon must turn over. On the Arty, that place rests on the PMOD numbering, not on a photo.

The colour at the edge of a ribbon does not say which pin is pin 1. To be sure, use a multimeter set to continuity, before you plug the ribbon in. Hold one plug against its socket on the Arty, the way round you will plug it, and mark the hole that faces pin 1. The hole at the other end that buzzes with it belongs on pin 1 of the HAT's port: mark it too.

## Power

The Arty takes its power from the USB cable, and needs nothing else for most designs.

| Socket | What to connect |
| ------ | --------------- |
| The Arty's micro-USB connector, J10 | The Pi. The Arty takes up to 1 A from it, the limit of its USB load switch. |
| The Arty's power socket, for 7 to 15 V | Nothing, or a supply of 7 to 15 V DC and 1 A or more, **plus on the inner contact** of a 2.1 mm (or 2.5 mm) plug |
| Pin 8 (**VIN**) of the Arty's header J7 | Nothing. It is for a battery, and the manual forbids a battery there while a supply is in the power socket. |
| The HAT's power jack | Nothing. The HAT's manual forbids a supply there while the Pi has its own (not sourced). |

The Arty's values in this table are what the 2018 manual says. The revision of a given board is not in it, and a later one may differ. The Arty's pins 6 and 12, below, are from section 10 of the same manual.

- **When a supply in the power socket is worth it:** the design needs more than the USB port gives. The four USB ports of a Raspberry Pi 3B+ give [1.2 A together](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#power-supply), and the Ethernet adapter takes its part.
- **Which of the two the Arty uses** depends on its age (not sourced). Look for a jumper marked **5V SELECT** between the power socket and the Ethernet jack (not sourced).
  - An Arty with that jumper, such as revision C, uses USB with the cap on **USB**, and the power socket with the cap on **REG**. That is not sourced.
  - The 2018 manual says the Arty A7 chooses by itself. It uses a supply in the power socket, whatever is on USB.
- **The USB cable stays in either way.** It carries JTAG and the serial port.
- **With a supply in the power socket the Arty stays on when the Pi is off.** Switch that supply on after the Pi and off before it. Otherwise one board drives pins of the other while it has no power.
- **Why pins 6 and 12 stay free:** on both boards they are the output of that board's own 3.3 V supply. For the HAT that is not sourced. A ribbon of twelve wires joins the two supplies, and then one works against the other.

The facts about the Arty are from sections 3, 8 and 10 of Digilent's [Arty A7 reference manual](https://media.digikey.com/pdf/Data%20Sheets/Digilent%20PDFs/Arty_A7_RM_Web.pdf). That is the copy created 20 Jun 2018, sha256 `ece2f5e2e192ae97`. Those for the older board would be from its [revision C manual](https://www.farnell.com/datasheets/2549187.pdf), whose server did not answer on 2026-12-23. Those for the HAT would be from [its manual](https://digilent.com/reference/add-ons/pmod-hat/reference-manual), which Digilent's website refused (HTTP 403). The lines marked not sourced wait on those two.

## Check

- The Arty's power-good LED, LD11, is lit. Where it sits, and what is printed at it, is not sourced.
- On the Pi, `lsusb` lists `0403:6010`, the Arty's USB chip.
- On the Pi, `ls /dev/ttyUSB*` lists two devices: the JTAG channel, then the serial port.
- On the Pi, `ip -brief link` lists one Ethernet interface more than without the adapter.

The ribbons are tested by the `wiring` test of the [check](packages.md), which names a ribbon that is missing or in the wrong port. [What the wiring test says](wiring.md#what-the-wiring-test-says-when-a-ribbon-is-wrong) lists what each of its readings means, and what to change. A turned plug shorts signal pins to ground, and a plug one column off can short a supply. Switch both boards off before you plug again.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| LD11 is dark | No power reaches the Arty, or **5V SELECT** is on **REG** with nothing in the power socket | Check the jumper and the USB cable, then try another port of the Pi |
| LD11 is lit, and `lsusb` does not list `0403:6010` | The cable carries power only, or the power socket feeds the board and the USB cable is not in | Use a USB cable that carries data |
| The check finds no free USB Ethernet adapter | The adapter is missing, or the Pi uses it for its own network | Plug in an adapter that the Pi does not use itself |

## Next

- [How to install the Arty A7 packages](packages.md)
- [How to load a design onto an Arty A7](load-design.md)
- [Arty A7 wiring to a Raspberry Pi](wiring.md)
