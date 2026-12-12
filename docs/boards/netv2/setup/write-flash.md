---
type: how-to
owner: documentation maintainers
reader: someone who wants a bitstream to stay on a NeTV2
review: 2026-11-10
---

# How to write a design into a NeTV2's flash

**You want a bitstream written to a NeTV2's SPI flash, so that it survives a power cycle.**

The write replaces the bitstream in the NeTV2's own SPI flash. Step 4 copies that bitstream region into `backup.bin` on the Pi, and you copy it to your own machine. This page is for someone setting up or looking after a NeTV2; a visitor to a site's board page never writes the flash. Loading into SRAM only is on [the Raspberry Pi 3B+ page](load-pi-3b-plus.md) and [the Raspberry Pi 5 page](load-pi-5.md).

This procedure is waiting for its run: [test-designs issue #249](https://github.com/fpgas-online/fpgas.online-test-designs/issues/249).

## What you need

- A NeTV2 wired as on [NeTV2 wiring to a Raspberry Pi](wiring.md#jtag), with the Pi [set up for it](pi-settings.md). The pins are `27:22:4:17`, in the order `TDI:TDO:TCK:TMS`.
- The cable for your Pi: `-c rp1pio` on a Raspberry Pi 5, `--cable libgpiod` on a Raspberry Pi 3B+.
- On a Raspberry Pi 5, and on any Pi that runs Debian bookworm: the fpgas.online build of openFPGALoader. Bookworm's own build cannot read back an XC7A35T board's flash, as step 4 does ([How to install the NeTV2 packages](packages.md)).
- The FPGA's part and the size of its bitstream region in bytes. An XC7A35T board is `xc7a35tfgg484` and `2228224`; an XC7A100T board is `xc7a100tfgg484` and `3866624`. Step 3 says which of the two your board is.
- A bitstream, here `design.bit`, no larger than the region. The test bitstreams that the NeTV2 packages install are a first one to try ([A NeTV2 on fpgas.online](../../../user/boards/netv2/about.md#designs-on-the-host)).

## Steps

1. On a Raspberry Pi 5, run `lspci -D -nn -s 0001:01:00.0`, and go by what it prints:

   - No line: there is nothing to detach. Go to step 3.
   - A line with `[10ee:` in it: the NeTV2's endpoint. Go on.
   - **Any other line: stop.** `[1de4:0001]` is the Pi's own chip for its network, USB and GPIO, and a kernel older than 6.12 can number it so. Run `sudo apt update && sudo apt full-upgrade`, restart the Pi, and do this step again.

2. On a Raspberry Pi 5, detach it. The command acts only on a Xilinx device, and prints its ID `0x10ee` first. Then run `lspci -D -s 0001:01:00.0` again: it prints nothing. If it still prints the line, stop.

   ```console
   $ CARD=/sys/bus/pci/devices/0001:01:00.0
   $ grep -x 0x10ee $CARD/vendor && echo 1 | sudo tee $CARD/remove
   ```

3. On the Pi, find which FPGA your board has. Put your cable in place of `CABLE`. The `idcode` line reads `0x362d093` on an XC7A35T and `0x3631093` on an XC7A100T ([FPGA device variants](../overview/specifications.md#fpga-device-variants)).

   ```console
   $ sudo openFPGALoader CABLE --pins 27:22:4:17 --detect
   ```

4. On the Pi, keep a copy of the bitstream region. Put your cable, part and size in place of `CABLE`, `PART` and `SIZE`. `ls -l backup.bin` shows `SIZE` bytes. Copy `backup.bin` to your own machine: a netbooted Pi loses it at its next reboot.

   ```console
   $ sudo openFPGALoader CABLE --pins 27:22:4:17 --fpga-part PART --dump-flash --file-size SIZE backup.bin
   ```

5. On a Raspberry Pi 5, run `lspci -D -s 0001:01:00.0` again. If it prints a line, the endpoint came back after step 4: repeat step 2.
6. On the Pi, write the bitstream to the flash and read it back. Without `--fpga-part`, openFPGALoader writes nothing.

   ```console
   $ sudo openFPGALoader CABLE --pins 27:22:4:17 --fpga-part PART --write-flash --verify design.bit
   ```

To put the old bitstream back, run step 5, then step 6 with `backup.bin` in place of `design.bit`.

## Check

Step 6 prints no line with `failed` and no `Can't program SPI flash`. Read the output rather than the exit status: some openFPGALoader builds exit 0 after a failed write. With the jumper **JTAG MODE** fitted, the FPGA does not load from its flash ([The NeTV2 board](../overview/board.md)). Take it off before you look for the design after a power cycle. That the FPGA starts the design from flash waits for this page's run ([test-designs issue #249](https://github.com/fpgas-online/fpgas.online-test-designs/issues/249)).

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| The Pi crashes or drops off during the write | On a Raspberry Pi 5, the PCIe endpoint was still enumerated | Detach it as in steps 1 and 2, then write again |
| `Can't program SPI flash: missing device-package information` | the command had no `--fpga-part` | run it again with the part from What you need |
| `Verification failed at` an address | the flash does not hold what was written | write again; if it fails again, write `backup.bin` back |

## Next

- [How to load a design into a NeTV2 on a Raspberry Pi 3B+](load-pi-3b-plus.md)
- [How to load a design into a NeTV2 on a Raspberry Pi 5](load-pi-5.md)
- [Programming a NeTV2](../overview/programming.md)
