---
type: how-to
owner: documentation maintainers
reader: someone with an Acorn on a Raspberry Pi 5 who wants to run JTAG by hand
review: 2027-06-20
---

# How to run JTAG by hand on an Acorn on a Raspberry Pi 5

**You have an Acorn wired to a Raspberry Pi 5 and want to see its JTAG answer, then load a design over it.**

The boot check reads the IDCODE and the device DNA over P1 by itself (`jtag`): [Acorn tests and their wires on a Raspberry Pi 5](rpi-5-tests.md). On a Compute Blade the commands differ: [How to run JTAG by hand on an Acorn on a Compute Blade](compute-blade-jtag-by-hand.md).

## What you need

- An Acorn wired as on [Acorn wiring on a Raspberry Pi 5](../setup/rpi-5/wiring.md), in the M.2 HAT slot, where the card is at `0001:01:00.0`.
- `openFPGALoader` on the Pi, with the `libgpiod` cable.
- The pin order `10:9:11:8` (TDI:TDO:TCK:TMS) for the `--pins` option.
- The fpgas.online Acorn design's `.bit` file in `SOC`:

  ```{include} ../inc/soc-file.inc
  ```

## Steps

On a CLE-101 do steps 2 and 3 only. The load of step 4 takes that card off the PCIe bus, and a rescan does not bring it back ([what to do after such a load](pcie-by-hand.md#if-it-fails)).

1. On the Pi, detach the card's PCIe endpoint, so that the load cannot remove it under the host ([why](jtag-and-the-pcie-endpoint.md#why-the-endpoint-is-detached-before-a-load)); `lspci` no longer lists the card.

   ```{include} ../inc/detach-pi5.inc
   ```

2. On the Pi, make sure `gpiochip0` is the header's GPIO chip, because the `libgpiod` cable opens `/dev/gpiochip0`.

   ```{include} ../inc/gpiochip0.inc
   ```

3. On the Pi, read the IDCODE with a read-only `--detect`, which is safe without step 1; it prints the IDCODE of the chip.

   ```console
   $ openFPGALoader --cable libgpiod --pins 10:9:11:8 --detect
   $ for p in 8 9 10 11; do sudo pinctrl set $p ip pd; done
   ```

   `openFPGALoader` leaves the JTAG pins driven; the second line makes them inputs again, here and in step 4.

4. On the Pi, load the design into SRAM. Over `libgpiod` the load runs at about 100 kB/s: the 2.3 MB design of a CLE-215+ took 22.6 s, on a CLE-215+ on a Raspberry Pi 5 at welland, 21 December 2026.

   ```console
   $ openFPGALoader --cable libgpiod --pins 10:9:11:8 $SOC
   $ for p in 8 9 10 11; do sudo pinctrl set $p ip pd; done
   ```

5. On the Pi, bring the endpoint back with `echo 1 | sudo tee /sys/bus/pci/rescan`; the card is enumerated again.

## Check

The IDCODE from step 3 tells the chip: `0x3636093` for an XC7A200T (CLE-215+, CLE-215, NiteFury) and `0x3631093` for an XC7A100T (CLE-101, LiteFury).

```text
index 0:
	idcode 0x3636093
	manufacturer xilinx
	family artix a7 200t
	model  xc7a200
	irlength 6
```

A load over JTAG lands in SRAM and works on every variant. An SRAM load is lost at power-off, and the FPGA then loads its flash again. A reboot of the Pi may not cut the card's power. Never pass `--write-flash` here: [How to install the fpgas.online images on an Acorn](../setup/install-images.md) writes the flash.

## If it fails

- **`JTAG init failed with: Unable to open gpio chip`:** the `gpiochip0` link of step 2 is missing; link the chip again. If the link is there, your user is not in the group `plugdev`, which the openFPGALoader package gives the GPIO chips to: run `sudo usermod -aG plugdev $USER` and log in again.
- **No `idcode` line from `--detect`, but PCIe enumerates:** the P1 cable is unmated or miswired; check TCK for the Acorn's pull-up and reseat P1.
- **`Open file … FAIL` in under 0.1 s:** the bitstream is gone. `/home/pi` is a memory overlay (`overlayroot=tmpfs`) that loses its files at reboot; copy it again.
- **The Pi drops SSH and reboots during the load:** the endpoint was still enumerated; detach it (step 1) before every load.
- **JTAG programming fails:** the pin order is wrong; use `--pins 10:9:11:8`.

## Next

- [How to check an Acorn's PCIe link by hand on a Raspberry Pi 5](pcie-by-hand.md)
- [JTAG loads and the PCIe endpoint](jtag-and-the-pcie-endpoint.md)
- [Acorn wiring faults on a Raspberry Pi 5](../troubleshooting/rpi-5-wiring.md)
