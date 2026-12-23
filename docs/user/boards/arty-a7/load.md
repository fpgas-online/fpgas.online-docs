---
type: how-to
owner: documentation maintainers
reader: a visitor with an Arty A7's page open on welland.fpgas.online
review: 2027-06-23
---

# How to load a design onto an Arty A7 from its board page

**You have an Arty A7's page open on welland.fpgas.online and a `.bit` bitstream for it. You want the design to
run**. The load goes into the FPGA's SRAM, so a reset or a power cycle ends it. A reset or a reboot also empties
`/home/pi`, uploads included.

:::{admonition} No Arty A7 is on the list
:class: warning

On 23 December 2026 none of welland's six Arty A7s was on the list ([infra issue #125](https://github.com/fpgas-online/fpgas.online-infra/issues/125)), so none has a page to open. The two that report failed their boot check on their PMOD wiring: the ribbons are in the wrong ports. One of them also failed its Ethernet test, and the other four have not reported since October 2026. Each of those four failed its wiring test when it last did. The list offers a board only while its check passes ([`is_offered`](https://github.com/fpgas-online/fpgas.online-site/blob/5d68fac321c784f60068e0765e7a75be09700b9c/fleet/src/fleet/services.py#L368-L376)), and ps1's Artys are in [infra issue #272](https://github.com/fpgas-online/fpgas.online-infra/issues/272).
:::

The steps below are for the day one is back, and for welland only. The ps1 list shows host names, not board types
([the board page](../board-page.md)). A reset empties `/home/pi` because the host's writable layer is a tmpfs, thrown away at every
reboot ([Netboot](../../../setup/netboot.md)).

## What you need

- An Arty A7's page, from [the welland list](https://welland.fpgas.online/fpgas/): a board whose board type on the list is Arty A7.
- A `.bit` file for the Arty A7-35T, whose FPGA is an XC7A35T, here `design.bit`. The list has no other Arty A7: the boot check
  passes only [that FPGA](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/verify/src/fpgas_online_verify/boards/arty.py).

**No design of your own?** The host has one, a small LiteX system on chip whose BIOS console answers on its serial port:
`/usr/share/fpgas-online/arty/bitstreams/uart-test-arty/digilent_arty.bit`. Leave out step 1, and write that path in place of
`Uploads/design.bit` in step 2. The camera shows nothing of it: `done 1` shows that the FPGA took it.

## Steps

1. Choose `design.bit` with the page's file chooser, then press **upload**. It goes into `/home/pi/Uploads/` on the host.
2. In the page's terminal, load the design. The FPGA runs it from SRAM.

   ```console
   $ openFPGALoader -b arty Uploads/design.bit
   ```

## Check

- The load's last line ends with `done 1`. With `done 0` the FPGA is not configured, whatever the exit status; the
  STAT register printed under it says why.
- In the terminal, `ls /dev/ttyUSB*` lists two devices, the JTAG channel and the UART channel.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| no `/dev/ttyUSB*` device at all | the Arty's USB chip is not on the host's USB | run `lsusb` in the terminal. If it does not list `0403:6010`, the FT2232H, the host cannot reach the board, and a visitor cannot fix that: the cause is the USB cable between the board and its host |
| your upload is gone | the host was restarted, by you or by another visitor | upload it again, and keep your files on your own computer |
| the page shows no picture | the host sends none | wait a minute, then press **Restart the video**. You can load a design without the picture: the terminal shows the load's result |
| `done 0` | the FPGA did not configure | read the STAT register printed under it, and check that the file was built for an Arty A7 |

More causes are on [How to load a design onto an Arty A7](../../../boards/arty-a7/setup/load-design.md#if-it-fails).

## Next

- [An Arty A7 on fpgas.online](about.md)
- [How to reset a board](../reset.md)
