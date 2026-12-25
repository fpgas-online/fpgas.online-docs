## Board connectors

The Acorn has two 6-pin Molex Pico-EZmate connectors. Both are on the **underside** of the card (the face without the FPGA and heatsink). They sit side by side along one long edge, at the end away from the M.2 edge connector. The silkscreen beside them reads `I/O` / `P2` and `JTAG` / `P1`, and P2 is the one nearer the end of the card.

Pin 1 of each connector is the end **nearest the M.2 edge connector**, and it is GND on both. The wires of the cable these pages use are all black, so a wire is told by its position from pin 1.

Each row of the table is one pin, with its signal on P2 and on P1. The names follow the picture "Pico-EZmate connectors pinout on Acorn, Nite/LiteFury" on the [LiteX Acorn CLE-215 wiki](https://github.com/enjoy-digital/litex/wiki/Use-LiteX-on-the-Acorn-CLE-215/fc8cfd3a43d136d50da2b603d0cd109131a5b681), as of its revision fc8cfd3.

**That picture and this table differ on P2's pins 2 and 3.** The picture shows J2 at pin 2 and K2 at pin 3. The NiteFury schematic (`Hardware/uEVB.pdf` at 6d1b851, page 9) and this table put K2 at pin 2. Wire from this table. The picture's TX and RX labels agree with this table: pin 2 is the FPGA's transmitter, which the schematic and this table call K2.

```{include} /boards/acorn/generated/acorn-connectors.md
```

:::{warning}
**The VCC (3.3 V) wire of both P1 and P2 must never be connected to the host.** Cut it back and insulate it. Connected, it would join the card's 3.3 V supply to the host's header.
:::
