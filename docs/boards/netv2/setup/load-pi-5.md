---
type: how-to
owner: documentation maintainers
reader: someone with a NeTV2 on a Raspberry Pi 5 loading a design
review: 2026-11-10
---

# How to load a design into a NeTV2 on a Raspberry Pi 5

**You want to load a bitstream into a NeTV2's FPGA on a Raspberry Pi 5, over GPIO JTAG with openFPGALoader.**

The load goes to the FPGA's SRAM and is lost at power-off. A NeTV2 on a Raspberry Pi 3B+ is on [its own page](load-pi-3b-plus.md).

This procedure is waiting for its run: [test-designs issue #246](https://github.com/fpgas-online/fpgas.online-test-designs/issues/246).

:::{warning}
Reconfiguring the FPGA over JTAG while its PCIe endpoint is enumerated is a surprise removal, and it crashes the BCM2712 root complex. Step 2 detaches it.
:::

## What you need

- A NeTV2 wired as on [NeTV2 wiring to a Raspberry Pi](wiring.md#jtag), with its PCIe link in the Pi 5's PCIe connector. Connect the link while the Pi is shut down and unplugged.
- The fpgas.online build of openFPGALoader, which carries the `rp1pio` cable ([What runs on a Pi host](../../../setup/pi.md)). `dpkg -l 'openfpgaloader*'` lists it as `openfpgaloader-fpgasonline` or `openfpgaloader-fpgasonline-git`. The apt repository is added as on [fpgas-verify: installing it](../../../verify/installing.md).
- The Pi set up as on [How to set up a Raspberry Pi's serial port for a NeTV2](pi-settings.md).
- A bitstream, here `design.bit`. The test bitstreams that the NeTV2 packages install are a first one to try ([A NeTV2 on fpgas.online](../../../user/boards/netv2/about.md#designs-on-the-host)).

## Steps

1. On the Pi, run `lspci -D -nn -s 0001:01:00.0`, and go by what it prints:

   - No line: there is nothing to detach. Go to step 3.
   - A line with `[10ee:` in it: the NeTV2's endpoint. Go on.
   - **Any other line: stop.** `[1de4:0001]` is the Pi's own chip for its network, USB and GPIO, and a kernel older than 6.12 can number it so. Run `sudo apt update && sudo apt full-upgrade`, restart the Pi, and do this step again.

2. On the Pi, detach it. The command acts only on a Xilinx device, and prints its ID `0x10ee` first. Then run `lspci -D -s 0001:01:00.0` again: it prints nothing. If it still prints the line, stop.

   ```console
   $ CARD=/sys/bus/pci/devices/0001:01:00.0
   $ grep -x 0x10ee $CARD/vendor && echo 1 | sudo tee $CARD/remove
   ```

3. On the Pi, run `sudo openFPGALoader --cable rp1pio --pins 27:22:4:17 design.bit` to load the bitstream through the RP1's PIO peripheral.
4. On the Pi, run `echo 1 | sudo tee /sys/bus/pci/rescan` to bring the endpoint back. If `ls /sys/bus/platform/drivers/brcm-pcie/` lists no `1000110000.pcie`, the host bridge removed itself at boot, with no link. Bind it again, with no unbind first: `echo 1000110000.pcie | sudo tee /sys/bus/platform/drivers/brcm-pcie/bind`. Give the link a few seconds before the Check. This bind waits for its run on a Pi 5 (test-designs issue #246).

The pin order is `TDI:TDO:TCK:TMS`. The FPGA enumerates only after a bitstream is loaded, and from then on step 1 lists a line and step 2 is mandatory.

## Check

The load's last line in step 3 ends with `done 1`. With `done 0` the FPGA is not configured, whatever the exit status; the STAT register printed under it says why.

After step 4, `lspci -D -s 0001:01:00.0` lists the NeTV2 as a Xilinx device, if the design has a PCIe endpoint. `sudo lspci -vv -s 0001:01:00.0 | grep LnkSta` shows `Speed 5GT/s, Width x1`, a Gen2 x1 link.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| openFPGALoader does not know the `rp1pio` cable | The openFPGALoader build lacks it; the fpgas.online build has it | Install that build, or run the same command with `--cable libgpiod`, which is slower because the RP1 adds latency to GPIO access |
| The Pi crashes or drops off during the load | The endpoint was still enumerated | Detach it as in step 2, then load again |

## Next

- [How to write a design into a NeTV2's flash](write-flash.md)
- [How to free a NeTV2's serial port before a test](free-serial-port.md)
- [Programming a NeTV2](../overview/programming.md)
