---
type: how-to
owner: documentation maintainers
reader: a visitor with a Tiny Tapeout FPGA demo board's page open
review: 2027-06-24
---

# How to run a bundled design

**You have a Tiny Tapeout FPGA demo board's page open on tinytapeout.fpgas.online. You want one of its designs to run,
and to drive it**.

## What you need

- A board's page: on [the Tiny Tapeout site](https://tinytapeout.fpgas.online/), under "FPGA emulation boards", press **Use this board**.

At welland, the Tiny Tapeout site's FPGA boards are also on [the welland list](https://welland.fpgas.online/fpgas/), as TT FPGA.
Their page there has no upload form. It links the board's page on the Tiny Tapeout site: run designs there.

Everyone on the page drives the same board, so a design you run replaces the one another visitor was using.

```{figure} ../screenshots/tt-board-page.png
:alt: The top of a board's page: three buttons under its name, the camera on the left, and the Commander and Linux shell tabs on the right

The top of the page "TT FPGA emulation board 1", 28 Dec 2026, running the bundled Tiny Tapeout Factory Test. Under
the board's name are **Power-cycle board**, **Reset video** and **Ping**. The camera is on the left, and the
**Commander** and **Linux shell** tabs are on the right. **Designs on this board** and its **Run** buttons are below
this part of the page.
```

## Steps

1. Under **Designs on this board**, choose a design. For a first time, take **7-Segment Hex Counter**: the board's display
   counts from 0 to F, and input 7 stops it. [The bundled designs](designs.md) says what each one does and which inputs it uses.
2. Press its **Run** button, in the design's box under **Designs on this board**, not the Commander's **LOAD DESIGN** in the picture. The page shows `Loading <design>…`, then `<design> is running, with a clock of <N> Hz`.
3. In the Commander, open the **Interact** tab and tick **ui_in**. The buttons 0 to 7 are the design's inputs `ui[0]` to `ui[7]`:
   press the ones the design uses.

   ```{figure} ../screenshots/tt-commander-interact.png
   :alt: The Commander's Interact tab: a ui_in tick box with the buttons 0 to 7 beside it, greyed, and a uo_out tick box below

   The Commander's **Interact** tab as step 3 opens it, before **ui_in** and **uo_out** are ticked.
   ```

4. Tick **uo_out** to see the design's outputs.

## Check

The design's button reads **Running**, and the status log shows `design <design> loaded`. The camera and the **uo_out** row show the board's
outputs change as you set the inputs.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| `another task is running` | the board was busy with another load | wait a moment, then press Run again |
| `board not present` | the board is not on its Pi's USB | press **Power-cycle board** and confirm ([How to reset a board](../reset.md)). The power comes back on by itself, and the page loads itself again about five minutes later. If you opened the **Linux shell** tab or chose a file to upload, it does not reload: it says "The board should be ready. Load this page again when you have finished here." Then try again |
| a line that starts `Pi unreachable`, or `HTTP 502` | the board's service does not answer: it is stopped, or the Pi went down less than 3 minutes ago. The status pill then says "board service not answering" | wait five minutes, then reload the page: the Pi takes about two to start, and the board's check about three more. If the line stays, press **Power-cycle board** and confirm ([How to reset a board](../reset.md)) |
| no Commander and no designs, and "This board is not ready" or "This board is not offered" | the board's boot check is still running, or it did not pass | do what the page says, or choose another board ([When a board cannot be used](../tt-asic/about.md#when-a-board-cannot-be-used)) |
| no picture from the camera | the board's Pi sends none | you can go on without it: the **uo_out** row shows the outputs. Or [see what the camera does](../camera.md) |
| a line that starts `Could not reach the Pi` | your browser's connection to the site failed | check your connection, then reload the page |

No Reset of a Tiny Tapeout host has been timed since its power-off became about 10 s.

The `Pi unreachable` row comes from fpgas.online-site `ttsite/src/ttsite/daemon.py` and `views.py`. Its times, two minutes and three more, are the
site's own words ([`boards.py`](https://github.com/fpgas-online/fpgas.online-site/blob/b2d07083d16fed4ce446c9ac8446778fc28fecf3/ttsite/src/ttsite/boards.py#L146)).
The welland page's link comes from fpgas.online-site `pibfpgas/src/pibfpgas/templates/fpga.html`.

## Next

- [How to run your own design](own-bitstream.md)
