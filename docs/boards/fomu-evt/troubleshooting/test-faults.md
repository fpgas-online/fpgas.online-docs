---
type: reference
owner: documentation maintainers
reader: someone whose Fomu EVT does not answer the UART test, or fails the `pmod` or `pmod-pin-id` test of `fpgas-fomu-debug`
review: 2026-11-10
---

# Fomu EVT test faults

**Your Fomu EVT is loaded, but its UART, `pmod` or `pmod-pin-id` test fails.**

The Pi's side of the UART test is on [How to set up a Raspberry Pi's serial port for a Fomu EVT](../setup/pi-settings.md).

Each row gives what you see, the likely cause and the fix.

| Problem | Likely cause | Fix |
|---------|--------------|-----|
| The test finds no `/dev/serial0` | The serial port of the header is off on this Pi | [Set the port up](../setup/pi-settings.md), then run the test again |
| The serial data never reaches the test | The kernel console or a login is on the port and takes the data | Take both off it, as on the page above, then reboot |
| The `pmod` or `pmod-pin-id` test never passes | An EVT on the Pi's header has no loopback pair: GPIO27 is CRESET and GPIO9 is the flash's MISO, and no net joins them | None on the board: [test-designs issue #202](https://github.com/fpgas-online/fpgas.online-test-designs/issues/202) |
