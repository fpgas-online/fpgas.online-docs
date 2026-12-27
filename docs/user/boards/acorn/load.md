---
type: how-to
owner: documentation maintainers
reader: a visitor with an Acorn's page open on welland.fpgas.online
review: 2027-06-26
---

# How to load a design onto an Acorn from its board page

**You have an Acorn's page open on welland.fpgas.online and want a design to run on the card: your own, or a first one to
try.** The load goes into the FPGA's SRAM, so a reset brings back the image in the card's flash. A reset or a reboot
also empties `/home/pi`, uploads included.

## What you need

- An Acorn's page, from [the welland list](https://welland.fpgas.online/fpgas/): a board whose label says Acorn.
- A `.bit` file built for the FPGA of a CLE-215+, `xc7a200t-fbg484-3`. The card's own name is on its page.

**No design of your own?** Load the ready one, which is [the fpgas.online Acorn design](../../../boards/acorn/overview/design.md).
The host has it in `/usr/share/fpgas-online/acorn-pcie/images/`, so leave out step 1 under Steps. Its name is
`acorn-cle-215p-sqrl_acorn.bit`.

### To make a design

Start from [the UART design](https://github.com/fpgas-online/fpgas.online-test-designs/tree/main/designs/uart), which builds for the CLE-215+ with openXC7, an open-source toolchain.
It drives none of the card's LEDs, so the camera shows no change: it answers on the card's serial port, `/dev/ttyAMA0` on the host.
The card's clock, LEDs and other pins are on [Acorn specifications](../../../boards/acorn/overview/specifications.md#clock).
Build it on your own computer, with the build that test-designs CI runs for this card. [`designs/README.md`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/designs/README.md#design-types) gives it, under Design Types and Building:

1. Install `uv`, then the tools CI installs before the build, here as CI installs them on its Ubuntu runner. Meson, which
   an SoC design such as this one needs, comes with step 3.

   ```console
   $ sudo apt-get update
   $ sudo apt-get install -y yosys gcc-riscv64-unknown-elf picolibc-riscv64-unknown-elf
   $ wget -q https://github.com/openXC7/openXC7-snap/releases/download/0.8.2/openxc7_0.8.2_amd64.snap
   $ sudo snap install --classic --dangerous ./openxc7_0.8.2_amd64.snap
   $ sudo snap alias openxc7.nextpnr-xilinx nextpnr-xilinx
   $ sudo snap alias openxc7.fasm2frames fasm2frames
   $ sudo snap alias openxc7.xc7frames2bit xc7frames2bit
   $ sudo snap alias openxc7.bbasm bbasm
   ```

2. Clone the test-designs repository and go into it:

   ```console
   $ git clone https://github.com/fpgas-online/fpgas.online-test-designs.git
   $ cd fpgas.online-test-designs
   ```

3. Install its build dependencies:

   ```console
   $ uv sync --extra build
   ```

4. Build the design for the CLE-215+. `GIT_CEILING_DIRECTORIES` keeps the repository's commit out of the design's BIOS. A
   build without it works.

   ```console
   $ GIT_CEILING_DIRECTORIES="$PWD" uv run python designs/uart/gateware/uart_soc_acorn.py --variant cle-215+ --toolchain openxc7 --build
   ```

   The build keeps openXC7's chip databases in `chipdb/` at the repository's top, and creates it. The first build
   writes the card's database there. To use another directory, set `CHIPDB` to its absolute path; that directory must
   exist.

5. Take the `.bit` from `designs/uart/build/acorn-cle-215p-yosys-nextpnr/gateware/`.

CI ran this build for the CLE-215+ on 26 December 2026, with `CHIPDB` set in its environment: test-designs run 51900485065, job "Acorn CLE-215+". The `chipdb/` default came after it, in test-designs PR 491 (b2165f5, 27 December 2026). A build by hand outside CI has not been checked.

## Steps

Steps 2 to 7 run in the page's terminal. It is [shared](../../shared-terminal.md): everybody on the board sees what you type there, and its output. Never type a password or a token there.

1. Upload the file with the page's **upload** button, which puts it in `/home/pi/Uploads/` on the host.
2. In the page's terminal, list the card. On 22 December 2026 its first line had `[10ee:7021]`, the fpgas.online design. Its second had the subsystem `[1e24:021f]`, a CLE-215+ ([bench run](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-7924922919)). Both were the same on 24 December 2026:

   ```console
   $ lspci -vnn -s 0001:01:00.0 | head -2
   ```

3. Detach the card from the PCIe bus, so that `lspci` no longer lists it: a load while it is on the bus reboots the host.

   ```console
   $ echo 1 | sudo tee /sys/bus/pci/devices/0001:01:00.0/remove
   ```

4. Make sure `gpiochip0` is the header's GPIO chip, because the loader's cable opens `gpiochip0`.

   ```{include} ../../../boards/acorn/inc/gpiochip0.inc
   ```

5. Load the design into SRAM: your file with the first command, its name in place of `design.bit`, or the ready one with the second.

   ```console
   $ openFPGALoader --cable libgpiod --pins 10:9:11:8 /home/pi/Uploads/design.bit
   ```

   ```console
   $ openFPGALoader --cable libgpiod --pins 10:9:11:8 /usr/share/fpgas-online/acorn-pcie/images/acorn-cle-215p-sqrl_acorn.bit
   ```

   On 26 December 2026 a walk through these steps uploaded the ready design's file and loaded it from `Uploads`. The load
   took about 24 s, from the command to the prompt ([the walk's record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8092027092)).
   That file is 2.2 MB.

   On 27 December 2026 the UART design's file, 9.3 MB, took 92 s on acorn-willow. It took 92 s again on acorn-sycamore
   (docs issue 254, comments 8110293681 and 8110551514). Allow about a minute and a half for a file of that size.

6. Put the JTAG pins back to inputs, because openFPGALoader leaves three of the four driven ([test-designs issue 120](https://github.com/fpgas-online/fpgas.online-test-designs/issues/120#issuecomment-7973609757)).

   ```console
   $ for p in 8 9 10 11; do sudo pinctrl set $p ip pd; done
   ```

7. Wait one second, then rescan the bus and list the card again. After a load on 24 December 2026, a rescan 0.1 s later found the card ([the record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8027719127)). After an `openFPGALoader --reset`, one at once missed it, so the wait is a precaution.

   ```console
   $ sleep 1
   $ echo 1 | sudo tee /sys/bus/pci/rescan
   $ lspci -nn -s 0001:01:00.0
   ```

## Check

The load's last line ends with `done 1`. Note the whole line, to compare it with these. A good load on acorn-willow on 26 December 2026 ended `ir: 1 isc_done 1 isc_ena 0 init 1 done 1`
(the walk's record, linked in step 5).
Of five loads on acorn-olive on 26 and 27 December 2026, four ended the same way and the card came back.
One ended `ir: 1 isc_done 0 isc_ena 0 init 1 done 1`, and step 7 then listed no card (e2e-tests issue 124, comment 8105512713).
With `done 0` the FPGA is not configured, whatever the exit status; the
STAT register printed under it says why. `done 1` and a line for the card in step 7 are the proof. That line has `10ee:7021`
for the ready design, and your own design's PCI ID otherwise. A design without PCIe, such as the UART design, shows no line
there, and none is expected. Then `done 1` is the only proof from the steps. The card stays off the bus until a Reset
loads its flash image again. The UART design also answers on its serial port, as below.

The page's camera is no proof of the load. The ready design is the one that a
converted card already runs from its flash, so the lit LEDs should look as they did before. In [the walk of 24 December 2026](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8028427413) the frames before and after looked the same, but too blurred to count the LEDs.

### The UART design's serial port

This is for a design with a UART on the card's serial pins, K2 and J2, such as the UART design. The ready design has a
bridge there, UARTBone, and no console, so it gives no prompt.

1. Check that no program holds the port. `fuser` prints nothing when the port is free. If it names a program, someone
   is using the port: wait until they have finished.

   ```console
   $ fuser -v /dev/ttyAMA0
   ```

2. Open the port at 115200 baud. The page's terminal takes Ctrl-A, picocom's usual command key (setup-pi issue 44), so
   `--escape g` makes it Ctrl-G.

   ```console
   $ picocom -b 115200 --escape g /dev/ttyAMA0
   ```

3. Press Enter. The UART design answers with its prompt, `litex>`. Type `ident` and press Enter. It answers with its name:

   ```text
   litex> ident
   Ident: fpgas-online UART Test SoC -- Acorn/LiteFury
   ```

4. Leave picocom with Ctrl-G, then Ctrl-X. Then `Thanks for using picocom` appears, and the terminal's prompt comes back.

On 27 December 2026 these steps gave that answer on acorn-willow and on acorn-sycamore. The exit was run on
acorn-sycamore, with the keys sent by a test tool to headless Chrome (docs issue 254, comments 8110293681 and 8110551514).

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| The terminal drops during the load, and the host reboots | the card was still on the PCIe bus | wait for the host to come back (press Reset, as on [How to reset a board](../reset.md), if it does not), then follow the steps again from step 1: the reboot emptied `Uploads` |
| your upload is gone | the host was restarted, by you or by another visitor | upload it again, and keep your files on your own computer |
| the page shows no picture | the host sends none | the page asks again every 15 seconds; press **Restart the video** to ask at once. You can load a design without the picture: the terminal shows the load's result |
| `done 1`, but step 7 lists no line for the card, with a design that has PCIe | the card did not come back on the PCIe bus after the load | press Reset on the board's page, as on How to reset a board. It restarts the Pi, and the reboot empties `Uploads`. When the board is back, follow the steps again from step 1, which uploads your file, or from step 2 for the ready design |
| `done 0` | the FPGA did not configure | read the STAT register printed under it, and check that the file was built for the card the page names |

More causes are on [How to check an Acorn's PCIe link by hand on a Raspberry Pi 5](../../../boards/acorn/checks/pcie-by-hand.md#if-it-fails).

## Next

- [An Acorn on fpgas.online](about.md)
- [The camera on a board](../camera.md)
