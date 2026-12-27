---
type: how-to
owner: documentation maintainers
reader: a visitor with a Fomu EVT's page open on welland.fpgas.online
review: 2027-06-23
---

# How to load a design onto a Fomu EVT from its board page

**You have a Fomu EVT's page open on welland.fpgas.online and a `.bin` bitstream for it. You want the design to
run**. After the host starts, its boot check loads its own test designs into the Fomu by DFU. When it passes, it
leaves the Fomu's bootloader waiting for a load. A reset or a reboot empties `/home/pi`, uploads included, and
ends a design you loaded.

## What you need

- A Fomu EVT's page, from [the welland list](https://welland.fpgas.online/fpgas/): a board whose label says Fomu.
- A `.bin` file for the Fomu, here `design.bin`.

No design of your own? The host carries the boot check's test designs in `/usr/share/fpgas-online/fomu/bitstreams/`.
List them first:

```console
$ ls -R /usr/share/fpgas-online/fomu/bitstreams/
```

The UART echo is `uart-test-fomu/kosagi_fomu_evt.bin` in that folder.
To load it, skip step 1, and give its whole path in step 4 in place of the upload's.

Sources: the designs come from the package `fpgas-online-fomu-bitstreams` (test-designs `packaging/debs/build_debs.py`), which welland's
root installs (infra `ansible/roles/onpi/defaults/main.yml`). The UART echo's name is in test-designs `verify/src/fpgas_online_verify/boards/fomu.py`.

## Steps

1. Upload the file with the page's **upload** button, and it goes into `/home/pi/Uploads/` on the host.
2. If the board was reset or restarted in the last few minutes, wait until the status log shows `piview: fpga-verified`.
3. In the page's terminal, find the Fomu's bootloader in the list, `1209:5bf0`.

   ```console
   $ lsusb
   Bus 001 Device 009: ID 1209:5bf0 Generic Fomu EVT running DFU Bootloader v2.0.4
   ```

4. Load the design, and the bootloader starts it.

   ```console
   $ openFPGALoader -b fomu /home/pi/Uploads/design.bin
   ```

   For the host's UART echo, give its path:

   ```console
   $ openFPGALoader -b fomu /usr/share/fpgas-online/fomu/bitstreams/uart-test-fomu/kosagi_fomu_evt.bin
   ```

## Check

`openFPGALoader` ends with these lines, about 6 s after it starts, and with no error message:

```text
Loading: [==================================================] 100.00%
Done
send zero sized download request: DONE
```

A design with no USB core, such as the UART echo, takes the Fomu off USB within about a second. `lsusb`
then no longer lists `1209:5bf0`, and the Fomu stays off USB while the design runs. On the camera, the bootloader's
cyan light goes dark and a red light stays lit. This was measured on welland's Fomu on 23 December 2026 with
`uart-test-fomu-evt.bin`, a build of the UART echo from test-designs' releases
([bench run](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-7955643324)).
On 27 December 2026 the host's copy, loaded as `pi` with step 4's second command, printed the three lines above,
then was off USB ([record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8113840230)).

Two things have not been measured. How to see the UART echo's output on the Pi's header is not, so this page gives no
steps for it. Whether the bootloader also writes the design into the Fomu's flash, or only configures the FPGA,
is not either ([test-designs issue 260](https://github.com/fpgas-online/fpgas.online-test-designs/issues/260)).

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| `1209:5bf0` is not in `lsusb` before the load | a design is running, your own or an earlier one | press Reset, as on [How to reset a board](../reset.md). Wait for `piview: fpga-verified` in the status log. In three Resets on 24 and 26 December 2026 it came 105 s after the press (docs issue 254, comments 8028633589 and 8102587884). The terminal connects again by itself ([the 26 December record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8102587884)). Upload the file again, because the reset emptied `Uploads` |
| `1209:5bf0` comes and goes in `lsusb` | the boot check is running: it takes the Fomu off USB and back between its tests | wait for `piview: fpga-verified`. Whether a load during the check works has not been measured ([test-designs issue 135](https://github.com/fpgas-online/fpgas.online-test-designs/issues/135)) |

More faults are on [Fomu EVT programming faults](../../../boards/fomu-evt/troubleshooting/programming-faults.md).

## Next

- [A Fomu EVT on fpgas.online](about.md)
- [How to reset a board](../reset.md)
