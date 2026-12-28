---
type: how-to
owner: documentation maintainers
reader: a visitor with a NeTV2's page open on welland.fpgas.online
review: 2026-11-10
---

# How to load a design onto a NeTV2 from its board page

**You have a NeTV2's page open on welland.fpgas.online and a bitstream for it. You want the design to run**. The load
goes into the FPGA's SRAM and is lost at power-off. A reset or a reboot also empties `/home/pi`, uploads included. A
visitor never writes the board's flash.

No NeTV2 is on welland's list today, so no NeTV2 has a page to load from ([A NeTV2 on fpgas.online](about.md#on-welland-today)).
These steps are for the day one is. The Pi 5 steps are still waiting for their first run on a host: [test-designs issue #246](https://github.com/fpgas-online/fpgas.online-test-designs/issues/246).

## What you need

- A NeTV2's page, from [the welland list](https://welland.fpgas.online/fpgas/): a board whose label says NeTV2.
- A `.bit` file built for the board's FPGA, here `design.bit`. The FPGA is an XC7A35T, or an XC7A100T on the large variant.
  On a Pi 3B+, step 2 of its part reads the IDCODE that tells them apart; the Pi 5 steps do not show it.
  The host's own test bitstreams for both are in `/usr/share/fpgas-online/netv2/bitstreams/`.

## Steps

1. Upload the file with the page's **upload** button. It goes into `/home/pi/Uploads/` on the host.
2. In the page's terminal, find out which Pi the host is. The line names the model: a Pi 5 or a Pi 3B+.

   ```console
   $ cat /proc/device-tree/model
   ```

3. Follow the part below for your host.

### On a Pi 5

1. List the board's PCIe endpoint, and go by what it prints:

   ```console
   $ lspci -D -nn -s 0001:01:00.0
   ```

   - No line: there is nothing to detach. Go to step 3.
   - A line with `[10ee:` in it: the NeTV2's endpoint. Go on.
   - **Any other line: stop.** `[1de4:0001]` is the Pi's own chip for its network, USB and GPIO, and a kernel older
     than 6.12 can number it so (not sourced). Choose another board.

2. Detach it. The same `lspci` command then prints nothing. If it still prints the line, stop. The host's PCIe
   controller does not survive a load while the endpoint is enumerated.

   ```console
   $ echo 1 | sudo tee /sys/bus/pci/devices/0001:01:00.0/remove
   $ lspci -D -s 0001:01:00.0
   ```

3. Make sure `gpiochip0` is the header's GPIO chip, because the loader's cable opens `gpiochip0`.

   ```{include} ../../../boards/acorn/inc/gpiochip0.inc
   ```

   This page's commands keep `sudo`, which works for a user outside `plugdev` too.

4. Load the design into SRAM. The pin order is `TDI:TDO:TCK:TMS`.

   ```console
   $ sudo openFPGALoader --cable libgpiod --pins 27:22:4:17 Uploads/design.bit
   ```

   The steps use `libgpiod`, not `rp1pio`. On 23 December 2026 `rp1pio` loaded 5 % of an Acorn's bitstream in 3 minutes ([rp1-jtag issue 34](https://github.com/mithro/rp1-jtag/issues/34)).

5. Put the JTAG pins back to inputs.

   ```console
   $ for p in 4 17 27 22; do sudo pinctrl set $p ip pd; done
   ```

   On an Acorn openFPGALoader left three of the four driven ([test-designs issue 120](https://github.com/fpgas-online/fpgas.online-test-designs/issues/120#issuecomment-7973609757)). On a NeTV2 that is not measured, so this step is a precaution.

6. Rescan the bus to bring the endpoint back.

   ```console
   $ echo 1 | sudo tee /sys/bus/pci/rescan
   ```

7. List the host bridge's driver.

   ```console
   $ ls /sys/bus/platform/drivers/brcm-pcie/
   ```

   If it lists no `1000110000.pcie`, the host bridge removed itself at boot, with no link. Bind it again, with no unbind
   first, and give the link a few seconds. If it lists `1000110000.pcie`, skip the bind.

   ```console
   $ echo 1000110000.pcie | sudo tee /sys/bus/platform/drivers/brcm-pcie/bind
   ```

### On a Pi 3B+

1. Read the two settings that make a load safe. The kernel console UART shares the FPGA's serial TX pin.

   ```console
   $ /usr/sbin/sysctl kernel.sysrq
   $ cat /proc/cmdline
   ```

   If the command line has `console=serial0`, do not load on this host: choose another NeTV2 from the list. If
   `sysctl` does not print `kernel.sysrq = 0`, set it to 0.

   ```console
   $ sudo sysctl -w kernel.sysrq=0
   ```

2. See the FPGA answer on JTAG.

   ```console
   $ sudo openFPGALoader --cable libgpiod --pins 27:22:4:17 --detect
   ```

3. Load the design into SRAM. The `libgpiod` cable bit-bangs the pins, so a load is slow. The pin order is
   `TDI:TDO:TCK:TMS`.

   ```console
   $ sudo openFPGALoader --cable libgpiod --pins 27:22:4:17 Uploads/design.bit
   ```

4. Put the JTAG pins back to inputs, as a precaution, as in step 5 of the Pi 5 part.

   ```console
   $ for p in 4 17 27 22; do sudo pinctrl set $p ip pd; done
   ```

## Check

The load's last line ends with `done 1`. With `done 0` the FPGA is not configured, whatever the exit status; the STAT
register printed under it says why.

On a Pi 5, after the rescan, a design with a PCIe endpoint shows the NeTV2 as a Xilinx device, and the link reads
`Speed 5GT/s, Width x1`.

```console
$ lspci -D -s 0001:01:00.0
$ sudo lspci -vv -s 0001:01:00.0 | grep LnkSta
```

On a Pi 3B+, the detect step lists an XC7A35T board as `idcode 0x362d093` with `irlength 6`. An XC7A100T board prints `idcode 0x3631093`.

What the design does shows in the page's video: the board's HDMI output, through a USB grabber on the host, not the
board ([The camera on a board](../camera.md)).

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| The host crashes or drops off during the load on a Pi 5 | the endpoint was still enumerated | wait for the host to come back (press Reset, as on [How to reset a board](../reset.md), if it does not), then follow the steps again from step 1. If the host rebooted or you pressed Reset, `Uploads` is empty: upload the file again |
| The Pi 3B+ drops off when the design starts | the design drives the serial TX line while the kernel console and SysRq are on | make both checks of step 1 before loading again |
| your upload is gone | the host was restarted, by you or by another visitor | upload it again, and keep your files on your own computer |
| `done 0` | the FPGA did not configure | read the STAT register printed under it, and check that the file was built for the board's FPGA |

More causes are on [How to load a design into a NeTV2 on a Raspberry Pi 5](../../../boards/netv2/setup/load-pi-5.md#if-it-fails)
and [on a Raspberry Pi 3B+](../../../boards/netv2/setup/load-pi-3b-plus.md#if-it-fails).

## Next

- [A NeTV2 on fpgas.online](about.md)
- [The camera on a board](../camera.md)
