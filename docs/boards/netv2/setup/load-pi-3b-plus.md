---
type: how-to
owner: documentation maintainers
reader: someone with a NeTV2 on a Raspberry Pi 3B+ loading a design
review: 2027-06-22
---

# How to load a design into a NeTV2 on a Raspberry Pi 3B+

**You want to load a bitstream into a NeTV2's FPGA on a Raspberry Pi 3B+, over GPIO JTAG with openFPGALoader.**

The load goes to the FPGA's SRAM and is lost at power-off; [How to write a design into a NeTV2's flash](write-flash.md) keeps it. A NeTV2 on a Raspberry Pi 5 is on [its own page](load-pi-5.md).

:::{warning}
On these hosts the FPGA's serial TX pin is the Pi's kernel console UART. A bitstream that drives that line crashes a netbooted Pi through SysRq. Step 1 checks for it.
:::

## What you need

- A NeTV2 wired as on [NeTV2 wiring to a Raspberry Pi](wiring.md#jtag).
- The Pi set up as on [How to set up a Raspberry Pi's serial port for a NeTV2](pi-settings.md).
- openFPGALoader on the Pi, which [the NeTV2 packages](packages.md) install.
- A bitstream, here `design.bit`. The test bitstreams that the NeTV2 packages install are a first one to try ([A NeTV2 on fpgas.online](../../../user/boards/netv2/about.md#designs-on-the-host)).

## Steps

1. On the Pi, run `/usr/sbin/sysctl kernel.sysrq` and `cat /proc/cmdline`. If `kernel.sysrq` does not read 0, run `sudo sysctl -w kernel.sysrq=0`, which holds until the next reboot. If the command line has `console=serial0`, do not load: the host is safe only without it. Step 3 of [How to set up a Raspberry Pi's serial port for a NeTV2](pi-settings.md) removes it.
2. On the Pi, run `sudo openFPGALoader --cable libgpiod --pins 27:22:4:17 --detect` to see the FPGA answer on JTAG.
3. On the Pi, run `sudo openFPGALoader --cable libgpiod --pins 27:22:4:17 design.bit` to load the bitstream. The `libgpiod` cable bit-bangs the pins, so a load is slow.
4. On the Pi, put the JTAG pins back to inputs.

   ```console
   $ for p in 4 17 27 22; do sudo pinctrl set $p ip pd; done
   ```

   On an Acorn openFPGALoader left three of the four driven ([test-designs issue 120](https://github.com/fpgas-online/fpgas.online-test-designs/issues/120#issuecomment-7973609757)). On a NeTV2 that is not measured, so this step is a precaution.

The pin order is `TDI:TDO:TCK:TMS`.

## Check

Step 2 lists the FPGA of an XC7A35T board as `idcode 0x362d093` with `irlength 6`, the IDCODE without its leading zero. An XC7A100T board prints `idcode 0x3631093`. The part and its IDCODE are in [FPGA device variants](../overview/specifications.md#fpga-device-variants).

In step 3, the load's last line ends with `done 1`. With `done 0` the FPGA is not configured, whatever the exit status; the STAT register printed under it says why.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| The Pi crashes or drops off when the design starts | The design drives the serial TX line while the Pi's kernel console and SysRq are on | Make both checks of step 1 before loading again |

## Next

- [How to write a design into a NeTV2's flash](write-flash.md)
- [How to free a NeTV2's serial port before a test](free-serial-port.md)
- [Programming a NeTV2](../overview/programming.md)
