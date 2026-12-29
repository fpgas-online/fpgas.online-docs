---
type: how-to
owner: documentation maintainers
reader: someone with an Acorn in a Compute Blade who wants to check its PCIe link
review: 2026-11-10
---

# How to check an Acorn's PCIe link by hand on a Compute Blade

**You have an Acorn in a Compute Blade and want to load the fpgas.online design and bring the card back on the PCIe bus.**

This page is for a blade the site operator has taken out of service for it; on a blade in the fleet the load is not run ([test-designs issue #241](https://github.com/fpgas-online/fpgas.online-test-designs/issues/241) records what has been run on a blade; [test-designs issue #237](https://github.com/fpgas-online/fpgas.online-test-designs/issues/237) asks for the run of these by-hand procedures).

The boot check reads the link by itself (`pcie-link`). On a blade it does not run `pcie-bar0`, because the card there is not converted: [Acorn tests and their wires on a Compute Blade](compute-blade-tests.md). The design is built for the CLE-215+, the CLE-215 and the CLE-101. On a Raspberry Pi 5 the addresses and the way back differ. That page is [How to check an Acorn's PCIe link by hand on a Raspberry Pi 5](pcie-by-hand.md).

Nobody has carried out the whole procedure ([test-designs issue #237](https://github.com/fpgas-online/fpgas.online-test-designs/issues/237)). Steps 2 to 6 ran once, on 7 October 2026, and the endpoint did not come back (the note under step 3).

## What you need

- An Acorn in the M.2 slot of a Compute Blade with a CM4 or a CM5.
- The JTAG wiring of [Acorn wiring on a Compute Blade](../setup/compute-blade/wiring.md), and `openFPGALoader` with the `libgpiod` cable.
- The header's chip as `gpiochip0`, as in [How to run JTAG by hand on an Acorn on a Compute Blade](compute-blade-jtag-by-hand.md).
- ```{include} ../inc/blade-jtag-serial-off.inc
  ```

- ```{include} ../inc/blade-first.inc
  ```

- The fpgas.online Acorn design's `.bit` file in `SOC`:

  ```{include} ../inc/soc-file.inc
  ```

## Steps

1. On the blade, list the card with `lspci`; it shows one line, whose ID says which image it runs.

   ```console
   $ lspci -nn -s $BDF
   ```

   ```{include} ../inc/lspci-ids.inc
   ```

2. On the blade, detach the card's PCIe endpoint before any JTAG load ([why](jtag-and-the-pcie-endpoint.md#why-the-endpoint-is-detached-before-a-load)); the card no longer shows in `lspci`.

   ```{include} ../inc/blade-detach.inc
   ```

3. On the blade, load the design into SRAM and put the pins back; the load's last line ends with `done 1`.

   :::{warning}
   The one run of steps 2 to 6 on a Compute Blade, on 7 October 2026, did not bring the endpoint back.
   It ran under kernel 6.18, read that morning. The run was in a later boot, from the 14:22 reboot, where it was not read again ([the kernel record](https://github.com/fpgas-online/fpgas.online-test-designs/issues/213#issuecomment-8077748842)).
   From 15:52, after the load, the blade restarted every few minutes for about two hours; the cause is not known: [test-designs issue #213](https://github.com/fpgas-online/fpgas.online-test-designs/issues/213).
   :::

   ```console
   $ openFPGALoader --cable libgpiod --pins 2:3:4:14 $SOC
   $ sudo pinctrl set 2,4 no pu
   ```

4. On the blade, rescan the bus and list the Xilinx devices; with the LiteX design on a CM5 the list is empty ([why](jtag-and-the-pcie-endpoint.md#what-coming-back-looks-like)).

   ```console
   $ echo 1 | sudo tee /sys/bus/pci/rescan
   $ lspci -nn -d 10ee:
   ```

5. On the blade, find the root complex of the slot and print its name, which is `1000110000.pcie` on a CM5.

   ```console
   $ RC=$(readlink -f /sys/bus/pci/devices/${BDF%%:*}:00:00.0 | grep -o '[0-9a-f]*\.pcie')
   $ echo $RC
   ```

6. On the blade, unbind and bind the root complex to re-probe the slot. Under kernel 6.12 the link came up at 5 GT/s x1, on a CM5 on 20 September 2026 (this repository's `docs/boards/acorn/pcie-programming.md` at e4c5dc4). Under kernel 6.18 (read on the morning of 7 October 2026: the warning at step 3), it did not ([test-designs issue #213](https://github.com/fpgas-online/fpgas.online-test-designs/issues/213)).

   ```console
   $ echo $RC | sudo tee /sys/bus/platform/drivers/brcm-pcie/unbind
   $ echo $RC | sudo tee /sys/bus/platform/drivers/brcm-pcie/bind
   ```

7. On the blade, list the Xilinx devices again; the card is back, as the LitePCIe default for one lane.

   ```console
   $ lspci -nn -d 10ee:
   ```

   :::{note}
   The one run of steps 2 to 6 on a Compute Blade, on 7 October 2026, did not bring the endpoint back. If the card is not listed, see **If it fails** below.
   :::

## Check

Step 7 shows the fpgas.online design's ID.

:::{note}
The one run of steps 2 to 6 on a Compute Blade, on 7 October 2026, did not bring the endpoint back.
:::

```text
Xilinx Corporation Device [10ee:7021]
```

## If it fails

- **The Acorn does not appear in step 1:** the M.2 card is not seated; reseat it and read `dmesg | grep -i pci`.
- **The blade reboots or SSH drops during the load:** the endpoint was still enumerated; detach it (step 2) before every load.
- **`gpiod_line_request_set_values_subset: Assertion 'request' failed` in step 3:** the serial port was on. Ask the site operator, then boot with it off.
- **`bind` fails with `No such device`:** the link was down, so the root port is gone. Load a design that links (or `openFPGALoader --reset`), then `bind` again.
- **The card still does not link:** check that the build's I/O report has the lane on B10 and B6.
- **The blade restarts every few minutes after the load:** on 7 October 2026 it restarted every 2 to 3 minutes from 15:52. It stopped at about 18:09 ([test-designs issue #213](https://github.com/fpgas-online/fpgas.online-test-designs/issues/213)). No power cycle was run, and the cause is not known. Stop, load nothing more on the blade, and ask the site operator.

## Next

- [How to run JTAG by hand on an Acorn on a Compute Blade](compute-blade-jtag-by-hand.md)
- [JTAG loads and the PCIe endpoint](jtag-and-the-pcie-endpoint.md)
- [How to recover an Acorn with a bad golden image](../troubleshooting/recovery.md)
