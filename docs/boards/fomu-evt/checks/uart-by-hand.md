---
type: how-to
owner: documentation maintainers
reader: someone with a Fomu EVT on its Raspberry Pi who wants to test its serial lines
review: 2027-06-20
---

# How to run the Fomu EVT UART test by hand

**You have a Fomu EVT on its Raspberry Pi and want to run the UART test by hand.**

The test loads a design that sends back what it receives, and talks to it on `/dev/serial0` at 115200 baud. The wires are on [Fomu EVT wiring to a Raspberry Pi](../setup/wiring.md#serial-uart-on-the-gpio-header).

Nobody has carried out this procedure ([test-designs issue #482](https://github.com/fpgas-online/fpgas.online-test-designs/issues/482)). The boot check runs the same UART test (`uart`).

:::{warning}
**The test replaces the design in the Fomu's flash.** The load writes the test design over your own one, as [every load does](../setup/load-design.md).
:::

## What you need

- A Fomu EVT on the Pi's header and on its USB ([How to put a Fomu EVT on its Raspberry Pi](../setup/put-on-pi.md)).
- The Pi's serial port [set up for a Fomu EVT](../setup/pi-settings.md), with no console on it.
- The fpgas.online apt repository on the Pi: [How to install the Fomu packages](../setup/packages.md). Step 1 installs the debug tool, which `fpgas-online-fomu` does not bring.

## Steps

1. On the Pi, install the debug tool, `fpgas-fomu-debug`.

   ```console
   $ sudo apt install fpgas-online-fomu-debug
   ```

2. On the Pi, start the Fomu's bootloader: the command resets the Fomu through the header and waits for `1209:5bf0` on USB.

   ```console
   $ sudo fpgas-fomu-debug reset
   ```

3. On the Pi, run the test straight after step 2; the tool stops a login on the port by itself.

   ```console
   $ sudo fpgas-fomu-debug test uart
   ```

4. On the Pi, start the bootloader again for the next load, because the test design has no USB and the Fomu is off USB.

   ```console
   $ sudo fpgas-fomu-debug reset
   ```

## Check

- The test ends with `RESULT: PASS`, and the command ends without an error.
- After step 4, `lsusb` lists `1209:5bf0` again.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| The test cannot load the design, and `lsusb` does not list `1209:5bf0` | The Fomu is out of its bootloader | Do step 2 again, then [Fomu EVT programming faults](../troubleshooting/programming-faults.md) |
| The test finds no `/dev/serial0`, reads nothing, or its output is corrupt | The Pi's serial port is not set up | [How to set up a Raspberry Pi's serial port for a Fomu EVT](../setup/pi-settings.md) |
| `fail: foboot (1209:5bf0) did not come back on USB within 10 s` | The reset through the header did not restart the bootloader | Switch the Pi's power off and on, then check that `lsusb` lists `1209:5bf0` |
| `error: the closing reset could not be done` | The host is not a Raspberry Pi, the header could not be read, or a line of it was left an output | Switch the Pi's power off and on, then check that `lsusb` lists `1209:5bf0` |

On a site, the operator switches the Pi's power.

## Next

- [How to load a design onto a Fomu EVT with openFPGALoader](../setup/load-design.md)
- [Fomu EVT test faults](../troubleshooting/test-faults.md)
- [What each board's check tests](../../../verify/tests.md#what-the-check-tests-on-each-board)
