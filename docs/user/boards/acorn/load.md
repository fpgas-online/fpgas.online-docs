---
type: how-to
owner: documentation maintainers
reader: a visitor with an Acorn's page open on welland.fpgas.online
review: 2026-11-10
---

# How to load a design onto an Acorn from its board page

**You have an Acorn's page open on welland.fpgas.online and want a design to run on the card: your own, or a first one to
try.** The load goes into the FPGA's SRAM, so a reset brings back the image in the card's flash. A reset or a reboot
also empties `/home/pi`, uploads included.

## What you need

- An Acorn's page, from [the welland list](https://welland.fpgas.online/fpgas/): a board whose label says Acorn.
- A `.bit` file built for the FPGA of the card on that page: `xc7a200t-fbg484-3` on a CLE-215+, `xc7a100t-fgg484-2` on a
  CLE-101.

**No design of your own?** Load the ready one, which is [the fpgas.online Acorn design](../../../boards/acorn/overview/design.md).
The host has it in `/usr/share/fpgas-online/acorn-pcie/images/`, so leave out step 1. Its name is
`acorn-cle-215p-sqrl_acorn.bit` for a CLE-215+, and `acorn-cle-101-sqrl_acorn.bit` for a CLE-101.

**To make one,** start from a design that works. [The UART design](https://github.com/fpgas-online/fpgas.online-test-designs/tree/main/designs/uart)
builds for every Acorn with openXC7, which is open source. In a copy of that repository on your own computer, run
`uv run python designs/uart/gateware/uart_soc_acorn.py --toolchain openxc7 --build`, with `--variant cle-101` for that
card. It changes nothing that the camera shows: it answers on the card's serial port, `/dev/ttyAMA0` on the host. The
card's clock, LEDs and other pins are on [Acorn specifications](../../../boards/acorn/overview/specifications.md#clock).

## Steps

Steps 2 to 6 run in the page's terminal. It is [shared](../../shared-terminal.md): everybody on the board sees what you type there, and its output. Never type a password or a token there.

1. Upload the file with the page's **upload** button. It goes into `/home/pi/Uploads/` on the host.
2. In the page's terminal, list the card. Two lines say which card it is: `1e24:021f` is a CLE-215+, and `1e24:0101` a
   CLE-101.

   ```console
   $ lspci -vnn -s 0001:01:00.0 | head -2
   ```

3. Detach the card from the PCIe bus. The card no longer shows in `lspci`. The host's PCIe controller does not survive a
   load while the card is on the bus: the host drops your terminal and reboots.

   ```console
   $ echo 1 | sudo tee /sys/bus/pci/devices/0001:01:00.0/remove
   ```

4. Make sure `gpiochip0` is the header's GPIO chip, because the loader's cable opens `gpiochip0`.

   ```{include} ../../../boards/acorn/inc/gpiochip0.inc
   ```

5. Load the design into SRAM. Put your file's name in place of `design.bit`:

   ```console
   $ openFPGALoader --cable libgpiod --pins 10:9:11:8 /home/pi/Uploads/design.bit
   ```

   Or load the ready one, here for a CLE-215+. On a CLE-101 it runs, but the card is gone from `lspci` until a Reset:

   ```console
   $ openFPGALoader --cable libgpiod --pins 10:9:11:8 /usr/share/fpgas-online/acorn-pcie/images/acorn-cle-215p-sqrl_acorn.bit
   ```

6. Rescan the bus and list the card again. The ready design on a CLE-215+ shows one line, with `10ee:7021`. A design
   without PCIe shows none, and the card stays off the bus until a Reset loads its flash image again.

   ```console
   $ echo 1 | sudo tee /sys/bus/pci/rescan
   $ lspci -nn -s 0001:01:00.0
   ```

## Check

The load's last line ends with `done 1`. With `done 0` the FPGA is not configured, whatever the exit status; the
STAT register printed under it says why. The page's camera cannot show the load: the ready design is the one that a
converted card already runs from its flash, the lit LEDs in the picture look as they did before, and the picture does
not show which card it is. `done 1` and the `10ee:7021` of step 6 are the proof.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| The terminal drops during the load, and the host reboots | the card was still on the PCIe bus | wait for the host to come back (press Reset, as on [How to reset a board](../reset.md), if it does not), then follow the steps again from step 1: the reboot emptied `Uploads` |
| your upload is gone | the host was restarted, by you or by another visitor | upload it again, and keep your files on your own computer |
| the page shows no picture | the host sends none | wait a minute, then press **Restart the video**. You can load a design without the picture: the terminal shows the load's result |
| `done 0` | the FPGA did not configure | read the STAT register printed under it, and check that the file was built for the card the page names |

More causes are on [How to check an Acorn's PCIe link by hand on a Raspberry Pi 5](../../../boards/acorn/checks/pcie-by-hand.md#if-it-fails).

## Next

- [An Acorn on fpgas.online](about.md)
- [The camera on a board](../camera.md)
