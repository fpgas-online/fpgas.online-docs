---
type: how-to
owner: documentation maintainers
reader: someone about to run a test over a NeTV2's GPIO UART
review: 2027-06-22
---

# How to free a NeTV2's serial port before a test

**You want to run a test that reads a NeTV2 design's output on the Pi's GPIO UART.**

A login console on that port eats or corrupts the design's output. The device for each Pi model is in [Serial device by Raspberry Pi model](../overview/specifications.md#serial-device-by-raspberry-pi-model).

## What you need

- A NeTV2 wired as on [NeTV2 wiring to a Raspberry Pi](wiring.md#primary-uart).
- The Pi set up as on [How to set up a Raspberry Pi's serial port for a NeTV2](pi-settings.md).
- The `fpgas-online-netv2-debug` package, which brings `fpgas-netv2-debug`: `sudo apt install fpgas-online-netv2-debug` ([How to install the NeTV2 packages](packages.md)).
- `sudo` on the Pi: the port is opened with `sudo`.

## Steps

1. On the Pi, run the UART test on your Pi model's device, from [UART test parameters](../overview/specifications.md#uart-test-parameters). It loads the UART design over JTAG first. `/dev/ttyAMA0` is the default:

   ```console
   $ sudo fpgas-netv2-debug --port /dev/ttyAMA0 test uart
   ```

## Check

The test reads the design's output and ends without an error. A correct run on a Raspberry Pi 3B+ ends with these lines:

```text
Opening /dev/ttyAMA0 at 115200 baud...
Skipping banner check (--skip-banner)
PASS: Echo test -- all 95 printable bytes echoed correctly

RESULT: PASS — UART test completed successfully
```

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| The design's output is missing or corrupt | A login console still holds the port | Run `sudo systemctl stop 'serial-getty@*'` on the Pi, then the test again |
| The output is still corrupt on the maker's stock NeTV2 image | A `netv2-status.js` monitor under pm2 also holds the port | `pm2 stop all`, then `pkill -f netv2-status` |
| On a Raspberry Pi 5 the port is silent | GPIO14 and GPIO15 are plain GPIO, not the UART | Run `sudo pinctrl set 14 a4` and `sudo pinctrl set 15 a4` on the Pi, which restores ALT4 (TXD0/RXD0), then the test again |
| The test reads nothing on `/dev/ttyAMA0` on a Raspberry Pi 3 with Bluetooth enabled | The GPIO UART there is the mini UART at `/dev/ttyS0` | Do step 1 of [How to set up a Raspberry Pi's serial port for a NeTV2](pi-settings.md), or change the test's `--port` to `/dev/ttyS0` |

## Next

- [UART test parameters](../overview/specifications.md#uart-test-parameters)
- [NeTV2 checks](../checks/index.md)
