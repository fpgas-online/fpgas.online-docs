---
type: how-to
owner: documentation maintainers
reader: someone with an Acorn on a Raspberry Pi 5 who wants to test its serial pair
review: 2027-06-20
---

# How to run the Acorn UART and GPIO loopback on a Raspberry Pi 5

**You have an Acorn wired to a Raspberry Pi 5 and want to see that the serial pair of P2 carries in both directions.**

The loopback design (`pmod-loopback`) returns on K2 the inverse of what it sees on J2, and nothing else: GPIO14 to J2, inverted, K2, GPIO15. It does not touch J5 or H5; the boot check tests those two wires with `p2-gpio`. On a card that runs the fpgas.online design, the boot check tests the same wires itself (`p2-uart`, `p2-serial`). The tests are on [Acorn tests and their wires on a Raspberry Pi 5](rpi-5-tests.md).

On a Compute Blade this cannot be done by hand in one boot. The load needs the header's serial port off, and the test needs it on ([why](jtag-and-the-pcie-endpoint.md#why-a-blade-needs-its-serial-port-off-for-jtag)). The check tests the pair there with `p2-uart` and `p2-serial`.

This procedure was run on a CLE-215+ on a Raspberry Pi 5 at welland, 21 December 2026 ([test-designs issue #230](https://github.com/fpgas-online/fpgas.online-test-designs/issues/230)).

## What you need

- An Acorn wired as on [Acorn wiring on a Raspberry Pi 5](../setup/rpi-5/wiring.md), in the M.2 HAT slot, where the card is at `0001:01:00.0`.
- The fpgas.online images in the card's flash, so that it comes back after step 7. They go in as on [How to install the fpgas.online images on an Acorn](../setup/install-images.md).
- The kernel console off the FPGA's serial port, and SysRq disabled: [How to set up a Raspberry Pi 5 for an Acorn](../setup/rpi-5/set-up-pi.md). Check `cat /proc/cmdline` before the load.
- `openFPGALoader` with the `libgpiod` cable, and the pin order `10:9:11:8` for `--pins`.
- The loopback bitstream in `LOOPBACK`; for a CLE-215+ and the release's file the name is `pmod-loopback_acorn-cle-215p_vivado-vivado_sqrl_acorn.bit`:

  ```{include} ../inc/release-designs.inc
  ```

  `<variant>` is `cle-215p`, `cle-215` or `cle-101`.

## Steps

1. On the Pi, check that no getty holds the FPGA's serial port. On the fpgas.online root it is off already: the two
   lines print `disabled` and `inactive`.

   ```console
   $ systemctl is-enabled serial-getty@ttyAMA0
   $ systemctl is-active serial-getty@ttyAMA0
   ```

   Only if the second line prints `active`, stop and mask it:

   ```console
   $ sudo systemctl stop serial-getty@ttyAMA0
   $ sudo systemctl mask serial-getty@ttyAMA0
   ```

2. On the Pi, detach the card's PCIe endpoint, as before every JTAG load ([why](jtag-and-the-pcie-endpoint.md#why-the-endpoint-is-detached-before-a-load)); the card no longer shows in `lspci`.

   ```{include} ../inc/detach-pi5.inc
   ```

3. On the Pi, make sure `gpiochip0` is the header's GPIO chip, because the `libgpiod` cable opens `gpiochip0`.

   ```{include} ../inc/gpiochip0.inc
   ```

4. On the Pi, load the loopback bitstream into SRAM; the load's last line ends with `done 1`.

   ```console
   $ openFPGALoader --cable libgpiod --pins 10:9:11:8 $LOOPBACK
   $ for p in 8 9 10 11; do sudo pinctrl set $p ip pd; done
   ```

   `openFPGALoader` leaves three of the four JTAG pins driven; the second line makes them inputs again ([test-designs issue 120](https://github.com/fpgas-online/fpgas.online-test-designs/issues/120#issuecomment-7973609757)).

5. On the Pi, set the port and read it for three seconds without sending anything. Keep what it prints.

   ```console
   $ stty -F /dev/ttyAMA0 115200 raw -echo
   $ timeout 3 cat /dev/ttyAMA0 | od -An -tx1
   ```

6. On the Pi, read again while a word is sent. The loopback inverts each bit, so the bytes are not the bytes sent.

   ```console
   $ (sleep 1; echo test > /dev/ttyAMA0) &
   $ timeout 3 cat /dev/ttyAMA0 | od -An -tx1
   ```

7. If you masked the getty in step 1 on a Pi that boots from its own card, run `sudo systemctl unmask serial-getty@ttyAMA0` first. Then take the card's power away.

   ```{include} ../inc/power-cycle.inc
   ```

   The card loads its flash images again, and `lspci -nn -s 0001:01:00.0` lists it. A netbooted Pi's root is thrown away at every reboot ([Netboot and the NFS root](../../../setup/netboot.md)). On a netbooted Pi, a mask from step 1, the `gpiochip0` link and the port settings go with it.

## Check

Run step 6 twice. When J2 and K2 both carry, step 6 prints more bytes than step 5 each time. That is the expected result, and the run of 21 December 2026 showed it: one byte in step 5, and five in each of the two runs of step 6. Step 5 alone shows at most that K2 is driven: the design holds the idle line low, which the Pi reads as a break. The inverted bytes may arrive as framing errors, so the check counts bytes and cannot compare them; a loopback that can is [test-designs issue #297](https://github.com/fpgas-online/fpgas.online-test-designs/issues/297).

## If it fails

Two items below send you to the pin-ID design. Read its hazard first:

```{include} ../inc/gpio-contention.inc
```

- **Step 5 and step 6 both print nothing:** K2 or GPIO15 is not connected, serial-getty holds the port, or the baud is wrong. Check step 1 again, and that step 5 set 115200. Then run pin ID and check that GPIO15 reads `K2`.
- **Step 6 prints no more bytes than step 5:** nothing reached J2. J2 or GPIO14 is not connected, or K2 and J2 are not crossed over. Run pin ID and check that GPIO14 reads `J2`, then give GPIO14 back with `sudo pinctrl set 14 a4` and run again from step 4.
- **After any failure:** step 7 puts the card and the Pi back.
- **The Pi reboots when the design loads:** the kernel console is on the FPGA's serial port; fix it as in [How to set up a Raspberry Pi 5 for an Acorn](../setup/rpi-5/set-up-pi.md).

## Next

- [How to run the pin ID test on an Acorn on a Raspberry Pi 5](pin-id.md)
- [Acorn wiring faults on a Raspberry Pi 5](../troubleshooting/rpi-5-wiring.md)
- [How to run JTAG by hand on an Acorn on a Raspberry Pi 5](jtag-by-hand.md)
