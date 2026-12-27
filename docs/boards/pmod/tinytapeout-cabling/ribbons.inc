Three ribbons join the demo board to the HAT, one for each PMOD socket.

```{image} /boards/pmod/tinytapeout-cabling/tinytapeout-cabling.svg
:alt: Three ribbons from a demo board to the PMOD HAT on a Raspberry Pi, INPUT to JA, BIDIR to JB, OUTPUT to JC, with pin 1 marked at all six ends
:class: only-light
```

```{image} /boards/pmod/tinytapeout-cabling/tinytapeout-cabling-dark.svg
:alt: Three ribbons from a demo board to the PMOD HAT on a Raspberry Pi, INPUT to JA, BIDIR to JB, OUTPUT to JC, with pin 1 marked at all six ends
:class: only-dark
```

Both boards are drawn from above and to one scale; the length of the ribbons is not to scale.
The three sockets are in this order on every revision of the demo board, with the PMOD edge towards you.
In the table, Socket is the name printed on the demo board, Signals the group it carries and Driven By the side that drives it.

| Socket | Signals | HAT Port | Driven By |
| ------ | ------- | -------- | --------- |
| **INPUT** | `ui_in` | **JA** | the Raspberry Pi |
| **BIDIR** | `uio` | **JB** | either side |
| **OUTPUT** | `uo_out` | **JC** | the demo board |

:::{warning}
**Unplug the demo board's USB cable and turn the Raspberry Pi off before you plug a ribbon.**
Shut the Pi down, then unplug its power, and its network cable if that powers it.
A ribbon of ten wires with one plug turned half a turn joins pin n to pin 12-n, which puts ground on signal pins 1 and 7.
With twelve wires it joins pin n to pin 13-n: the 3.3 V of pins 6 and 12 lands on signal pins 7 and 1, and can damage an output.
:::

Each ribbon has to meet four conditions.

- **Pin 1 goes to pin 1.** On the demo board, pin 1 is at the right end of the socket's upper row, with the PMOD edge towards you. On the HAT a **1** is printed beside it.
- **Pins 6 and 12 stay free at both ends.** They are the 3.3 V pins, at the end marked **3V3** on the HAT. A ribbon of ten wires on pins 1 to 5 and 7 to 11 leaves them free. A straight ribbon of twelve wires would join the 3.3 V supplies of the two boards.
- **A strip of pin header joins each end to its socket.** The ends of the ribbons and the sockets are both female. The strip has two rows of five pins.
- **The ribbon turns over on its way**, by half a twist or a fold, as the figure shows. Both sockets have pin 1 at the upper right as you look into them. So an ordinary ribbon, with both plugs on the same face, must turn over. If it lies flat all the way between two boards that are face up, one of its plugs is the wrong way round. The warning shows this.

A coloured wire at the edge of a ribbon does not say which pin is pin 1.
It has to be at the pin 1 end of both sockets, or at the **3V3** end of both.
To be sure, set a multimeter to continuity before you plug the ribbon.
Hold one plug against its socket on the demo board, the way round you will plug it, and mark the hole that faces pin 1.
The hole at the other end that buzzes with it goes on pin 1 of the HAT port: mark it too.

Before you run the check, set all eight DIP switches of the demo board, **0** to **7**, to off.
A switch that is on holds its `ui_in` line at 3.3 V, and the check fails.
