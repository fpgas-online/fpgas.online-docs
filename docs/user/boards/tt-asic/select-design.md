---
type: how-to
owner: documentation maintainers
reader: a visitor with a Tiny Tapeout chip demo board's page open
review: 2027-06-20
---

# How to select a design on a Tiny Tapeout chip demo board

**You have a Tiny Tapeout chip demo board's page open on `tinytapeout.fpgas.online`. You want a project in the chip to
run, and to drive it**.

## What you need

- The index of [tinytapeout.fpgas.online](https://tinytapeout.fpgas.online/), and a board on it that is connected.

Everyone on the page drives the same board, so a project you select replaces the one another visitor was using.

## Steps

1. On the index, under **Tiny Tapeout ASIC boards**, press **Use this board** on the board's card. A card that shows
   "not connected", or a status and "Read about it", has no controls: choose another card.
2. In the Commander, beside the camera or on a phone under it, open the **Config** tab.
3. Click the **Project** field and choose a project from the list. Type part of a title or an author to narrow the list.
   The **Index** field shows its number, and **Clock speed (Hz)** fills in with the project's own clock, where it has one.
4. Press **Select**. A project marked with a warning icon has a reason on the icon: hover over it to read it. A project
   marked with a red error icon cannot be selected. **Select** also unticks **ui_in**
   on the Interact tab.

   ```{figure} ../screenshots/tt-commander-chip-config.png
   :alt: The Config tab: Project "TinyTapeout 7 Factory Test", Index 1, the Select button, and below them Clock speed, Preset and Set

   The Config tab. A clock speed of 0 means no clock. The yellow button and the links beside it are not needed here.
   ```

5. To use another clock, do it after **Select**. Type it in **Clock speed (Hz)**, or choose a **Preset**. Then press
   **Set**. **Select** sends the project's own clock, so a clock set before it is not used.
6. Open the **Interact** tab and tick **ui_in**. The buttons 0 to 7 are the project's inputs `ui_in[0]` to `ui_in[7]`:
   press the ones the project uses. The keys 0 to 7 do the same.
7. Tick **uo_out** to see the project's outputs. Press **Reset (R)** to reset the project, or **Clock once (C)** to give
   it one clock pulse.

## Try it with the chip's own test

On most of the chips, project 1 is the factory test: its title says "Factory Test", not "Analog". On 24 December 2026 that held on 7 of the 8 shuttles at welland. On TT03p5, project 1 is "Simon Says", and its test design, "TinyTapeout 3p5 Test", is at 54; it was not tried. These come from Tiny Tapeout's project index, `index.tinytapeout.com`, which the Commander's list loads. The factory test counts clock pulses,
so you can see that the board does what you press.

1. In **Config**, choose the factory test and press **Select**.
2. In **Interact**, tick **ui_in** and **uo_out**, and press **Reset (R)**.
3. Press the input button **0**. **uo_out** shows 0. Before that it shows the levels on the board's own `uio` pins.
4. Press **Clock once (C)** three times. **uo_out** shows 0, 1, 2: the first press leaves it at 0.

   ```{figure} ../screenshots/tt-commander-chip-interact.png
   :alt: The Interact tab: ui_in and uo_out ticked, input button 0 pressed and green, uo_out reading 2, 0x02, 0b00000010

   The Interact tab after step 4.
   ```

5. Press **Reset (R)**. **uo_out** is 0 again.

If the number jumps by itself, most likely another visitor is using the board (the page is shared); a second page of yours does too.

## Check

At the bottom of the Commander, the **Debug log** shows a line that starts `> select_design(`, with the project's
number in it: Select was sent. With **uo_out** ticked, its row shows the project's output as
a decimal number, a hexadecimal number and eight binary digits. The row changes as you set the inputs. On a Tiny Tapeout 7 chip demo board at welland on 24 December 2026, the steps matched, with `> select_design(1, 0)`. Another clock, a Preset, an author's name, the keys and the phone layout were not tried ([the record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8028682869)).

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| a card with "not connected", or the board page's banner "This board is not connected" | no board's boot check reports it | choose a connected board on the index |
| the board page says "This board is not ready" | its Raspberry Pi is restarting, or its boot check is running | wait: the page loads itself again, and says what to do if the wait goes on too long |
| the board page says "This board is not offered" | a boot check did not pass | read what the page says helps, or choose another board ([When a board cannot be used](about.md#when-a-board-cannot-be-used)) |
| the status pill reads "board service not answering" | the Pi still checks in with the site, but the board's service on it does not answer (seen on an FPGA board's page on 24 December 2026, [the record](https://github.com/fpgas-online/fpgas.online-site/issues/329#issuecomment-8041082050)). Or the Pi went down less than 3 minutes ago (fpgas.online-site PR 330's code) | wait two minutes: the pill asks again every 10 seconds by itself. Hold the pointer over the pill to see when the Pi last checked in, in UTC. If it stays, press **Power-cycle board** and confirm ([How to reset a board](../reset.md)) |
| the status pill reads "Pi offline" | the site heard the Pi go offline, or has not heard from it for 3 minutes, or its power was cut (off or restarting). The pill's title gives when it last checked in (site PR 330's code; no walk saw it by 25 December 2026) | wait two minutes: the pill asks again every 10 seconds by itself; if it stays, press **Power-cycle board** and confirm ([How to reset a board](../reset.md)). The power comes back on by itself, and the page loads itself again about five minutes later. If you opened the **Linux shell** tab or chose a file to upload, it does not reload: it says "The board should be ready. Load this page again when you have finished here." |
| the status pill reads "board not detected", or the Commander shows "The Pi is reachable but no Tiny Tapeout board is detected on it. Try "Power-cycle board" on the page." | the Pi cannot see the board | press **Power-cycle board** and confirm ([How to reset a board](../reset.md)) |
| "Connecting to the board…" stays on screen | the page has not reached the board yet | wait; if it stays, reload the page |
| "Disconnected (…). Retrying in N s (attempt N).", with **Retry now** | the page lost its link to the board | press **Retry now**, or wait: the page retries by itself |
| a banner that starts "This board runs demo-board firmware" | the firmware is older than the Commander expects | some features may not work; the maintainers upgrade it, and a visitor cannot |
| **Select** is greyed, with a red error icon | the project is marked as dangerous to select | choose another project |
| **Select** is greyed, with an error icon whose text starts "Subtile projects require firmware" | the board's firmware is older than the project needs | choose another project |
| **Project** reads "Loading projects..." and stays so | the project list has not loaded | wait a moment, then reload the page |

## Next

- [The Tiny Tapeout chip demo boards on fpgas.online](about.md)
- [How to reset a board](../reset.md)
