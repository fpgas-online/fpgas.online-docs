---
type: how-to
owner: documentation maintainers
reader: someone with an Acorn on a Compute Blade who wants to run JTAG
review: 2026-11-10
---

# How to run JTAG by hand on an Acorn on a Compute Blade

**You have an Acorn wired to a Compute Blade and want to see its JTAG answer, then load a design over it.**

This page is for a blade the site operator has taken out of service for it; on a blade in the fleet the load is not run ([test-designs issue #241](https://github.com/fpgas-online/fpgas.online-test-designs/issues/241) records what has been run on a blade; [test-designs issue #237](https://github.com/fpgas-online/fpgas.online-test-designs/issues/237) asks for the run of these by-hand procedures).

Which wire goes where is on [Acorn wiring on a Compute Blade](../setup/compute-blade/wiring.md). The line JTAG shares with the serial pair is on [The line JTAG and the serial port share on a Compute Blade](../setup/compute-blade/shared-line.md). On a Raspberry Pi 5 the commands differ: [How to run JTAG by hand on an Acorn on a Raspberry Pi 5](jtag-by-hand.md).

Nobody has carried out these steps as written ([test-designs issue #237](https://github.com/fpgas-online/fpgas.online-test-designs/issues/237)). On 7 October 2026, outside these steps, a blade read its IDCODE and loaded a design over JTAG (test-designs issue #213).

## What you need

- An Acorn wired as on [Acorn wiring on a Compute Blade](../setup/compute-blade/wiring.md), on a blade with a CM4 or a CM5.
- The pin order `2:3:4:14` for `--pins`: TDI (GPIO2), TDO (GPIO3), TCK (GPIO4), TMS (GPIO14).
- `openFPGALoader` with the `libgpiod` cable; version 0.13.1 has `--read-dna`, `--read-xadc` and `--read-register`, all read-only.
- The header's serial port off in this boot:

  ```{include} ../inc/blade-jtag-serial-off.inc
  ```

- The card's PCI address in `BDF`:

  ```{include} ../inc/blade-first.inc
  ```

- The fpgas.online Acorn design's `.bit` file in `SOC`:

  ```{include} ../inc/soc-file.inc
  ```

## Steps

1. On the blade, run `gpiodetect` to find the header's chip: `pinctrl-rp1` on a CM5, `pinctrl-bcm2711` on a CM4. Do not copy the Pi 5's `gpiochip15` link.

   ```console
   $ gpiodetect
   ```

2. On the blade, make that chip `gpiochip0` if it is not already, because the `libgpiod` cable opens `/dev/gpiochip0`. Under kernel 6.18 the CM5's chip is already `gpiochip0`.

   ```console
   $ sudo ln -sfn /dev/gpiochipN /dev/gpiochip0   # N from gpiodetect; skip when the chip is gpiochip0
   ```

3. On the blade, detach the card's PCIe endpoint, so that the load cannot remove it under the host ([why](jtag-and-the-pcie-endpoint.md#why-the-endpoint-is-detached-before-a-load)); `lspci` no longer lists the card.

   ```{include} ../inc/blade-detach.inc
   ```

4. On the blade, read the IDCODE with a read-only `--detect`, which is safe without step 3; it prints the IDCODE. Then put the pins back, because openFPGALoader leaves GPIO2 and GPIO4 as outputs driving low.

   ```console
   $ openFPGALoader --cable libgpiod --pins 2:3:4:14 --detect
   $ sudo pinctrl set 2,4 no pu
   ```

5. On the blade, load the design into SRAM and put the pins back again; the load's last line ends with `done 1`.

   :::{warning}
   After the one load of the design on a Compute Blade, on 7 October 2026, the endpoint did not come back.
   It ran under kernel 6.18 (read that morning; the run was in a later boot, from the 14:22 reboot, where it was not read again).
   From 15:52, after the load, the blade restarted every few minutes for about two hours; the cause is not known: [test-designs issue #213](https://github.com/fpgas-online/fpgas.online-test-designs/issues/213#issuecomment-8077748842).
   :::

   ```console
   $ openFPGALoader --cable libgpiod --pins 2:3:4:14 $SOC
   $ sudo pinctrl set 2,4 no pu
   ```

6. If this boot has the serial port on, give GPIO14 and GPIO15 back to the serial port with the line for your module. Do this only when the loaded design treats J2 as an input: the fpgas.online design does, pin ID does not. The UART function differs per module, and `pinctrl funcs 14,15` lists them.

   On a CM4 (BCM2711), GPIO14 is TXD0 and GPIO15 is RXD0 at `a0`:

   ```console
   $ sudo pinctrl set 14,15 a0
   ```

   On a CM5 (RP1), they are TXD0 and RXD0 at `a4`:

   ```console
   $ sudo pinctrl set 14,15 a4
   ```

## Check

Step 4 prints the IDCODE of the chip. After step 5 the FPGA runs the design. The PCIe page confirms it by bringing the endpoint back.

```text
index 0:
	idcode 0x3631093
	manufacturer xilinx
	family artix a7 100t
	model  xc7a100
	irlength 6
```

That is an XC7A100T, an Acorn CLE-101 or LiteFury. On an XC7A200T, a CLE-215+ or NiteFury, the lines read `idcode 0x3636093`, `family artix a7 200t` and `model  xc7a200`.

Never pass `--write-flash` here. An SRAM load is lost at power-off, and the FPGA then loads its flash again. A reboot of the blade may not cut the card's power.

## If it fails

- **`gpiod_line_request_set_values_subset: Assertion 'request' failed`:** the serial driver holds GPIO14 (`enable_uart=1`; `dmesg` says `pin gpio14 already requested by 1f00030000.serial`). Ask the site operator, then boot with the header's serial port off ([why](jtag-and-the-pcie-endpoint.md#why-a-blade-needs-its-serial-port-off-for-jtag)).
- **`--detect` lists no `idcode` line, or prints nothing:** the P1 cable is unmated or miswired; check TCK for the Acorn's pull-up and reseat P1.
- **JTAG fails with `--pins 10:9:11:8`:** that is the Pi 5's pin order; use `--pins 2:3:4:14`.
- **`Open file … FAIL` in under 0.1 s:** the bitstream is gone, because `/home/pi` is a memory overlay that loses its files at reboot; copy it again.
- **The UART is dead after JTAG:** openFPGALoader left GPIO14 an output; run step 6 for your module.

## Next

- [How to check an Acorn's PCIe link by hand on a Compute Blade](pcie-by-hand-compute-blade.md)
- [JTAG loads and the PCIe endpoint](jtag-and-the-pcie-endpoint.md)
- [Acorn wiring faults on a Compute Blade](../troubleshooting/compute-blade-wiring.md)
