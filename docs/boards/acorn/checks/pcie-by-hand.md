---
type: how-to
owner: documentation maintainers
reader: someone with an Acorn in a Raspberry Pi 5 who wants to check its PCIe link
review: 2027-06-20
---

# How to check an Acorn's PCIe link by hand on a Raspberry Pi 5

**You have an Acorn on a Raspberry Pi 5 and want to load the fpgas.online design and bring the card back.**

:::{important}
**On a CLE-101, do step 1 only.** It shows which image the card runs, and loads nothing. After the load of step 4 the card does not come back on the bus. On the CLE-101 tried on a Pi 5, the design linked only when the FPGA started it from flash ([test-designs issue #329](https://github.com/fpgas-online/fpgas.online-test-designs/issues/329)).
:::

The boot check does the reading part by itself (`pcie-link`, `pcie-bar0`): [Acorn tests and their wires on a Raspberry Pi 5](rpi-5-tests.md). On a Compute Blade the addresses and the way back differ: [How to check an Acorn's PCIe link by hand on a Compute Blade](pcie-by-hand-compute-blade.md).

## What you need

- An Acorn in the M.2 slot of a Pi 5 with the M.2 HAT, where the card is at `0001:01:00.0`.
- The JTAG wiring of [Acorn wiring on a Raspberry Pi 5](../setup/rpi-5/wiring.md), and `openFPGALoader` with the `libgpiod` cable.
- The fpgas.online Acorn design's `.bit` file in `SOC`:

  ```{include} ../inc/soc-file.inc
  ```

## Steps

1. On the Pi, list the card with `lspci`; it shows one line, whose ID says which image it runs.

   ```console
   $ lspci -nn -s 0001:01:00.0
   ```

   ```{include} ../inc/lspci-ids.inc
   ```

2. On the Pi, detach the card's PCIe endpoint before any JTAG load ([why](jtag-and-the-pcie-endpoint.md#why-the-endpoint-is-detached-before-a-load)); the card no longer shows in `lspci`.

   ```{include} ../inc/detach-pi5.inc
   ```

3. On the Pi, make sure `gpiochip0` is the header's GPIO chip, because the `libgpiod` cable opens `gpiochip0`.

   ```{include} ../inc/gpiochip0.inc
   ```

4. On the Pi, load the design into SRAM; the load's last line ends with `done 1`.

   ```console
   $ openFPGALoader --cable libgpiod --pins 10:9:11:8 $SOC
   $ for p in 8 9 10 11; do sudo pinctrl set $p ip pd; done
   ```

   `openFPGALoader` leaves the JTAG pins driven; the second line makes them inputs again.

5. On the Pi, rescan the bus; the link is up the moment the load finishes, so the rescan enumerates the card.

   ```console
   $ echo 1 | sudo tee /sys/bus/pci/rescan
   ```

6. On the Pi, list the Xilinx devices; the card is back, as the LitePCIe default for one lane.

   ```console
   $ lspci -nn -d 10ee:
   ```

## Check

Step 6 shows the fpgas.online design's ID.

```text
Xilinx Corporation Device [10ee:7021]
```

## If it fails

- **The Acorn is not in step 1:** the M.2 card or the HAT's FPC cable is loose; reseat both and read `dmesg | grep -i pci`.
- **The Pi reboots or SSH drops during the load:** the endpoint was still enumerated; detach it (step 2) before every load.
- **You loaded a CLE-101 and step 6 shows nothing:** the card is off the bus, as the top of this page says. Step 2 must have detached it before the load. Then run the first block below, which loads the FPGA from its flash again, and after it the re-probe. The card then shows the ID it had in step 1.
- **Step 6 shows nothing on another card:** the card did not link; re-probe the slot's root complex with the second block below, then run step 6 again.
- **`bind` fails with `No such device`, and the driver logs `link down`:** the link was down, so the root port `0001:00:00.0` is gone. Run the first block below, then only the `bind` line of the second.
- **The card still does not link:** check that the build's I/O report has the lane on B10 and B6.

Load the FPGA from its flash again, and make the JTAG pins inputs. Do this only while `lspci` does not show the card: a
reset under a card that is on the bus reboots the Pi.

```console
$ openFPGALoader --cable libgpiod --pins 10:9:11:8 --reset
$ for p in 8 9 10 11; do sudo pinctrl set $p ip pd; done
```

Wait one second after the reset before the re-probe or the `bind`. In our timing a rescan straight after `--reset` found nothing, and one about half a second later found the card.

Re-probe the slot. `1000110000.pcie` is the root complex behind the M.2 HAT on every Pi 5.

```console
$ echo 1000110000.pcie | sudo tee /sys/bus/platform/drivers/brcm-pcie/unbind
$ echo 1000110000.pcie | sudo tee /sys/bus/platform/drivers/brcm-pcie/bind
$ lspci -nn -s 0001:01:00.0
0001:01:00.0 Memory controller [0580]: Xilinx Corporation Device [10ee:7021]
```

## Next

- [How to run JTAG by hand on an Acorn on a Raspberry Pi 5](jtag-by-hand.md)
- [JTAG loads and the PCIe endpoint](jtag-and-the-pcie-endpoint.md)
- [How to recover an Acorn with a bad golden image](../troubleshooting/recovery.md)
