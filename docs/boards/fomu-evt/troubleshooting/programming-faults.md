---
type: reference
owner: documentation maintainers
reader: someone whose Fomu EVT is missing from USB or has lost its design
review: 2027-06-20
---

# Fomu EVT programming faults

**Your Fomu EVT has left `lsusb`, or its design is gone.**

Loading is on [How to load a design onto a Fomu EVT with openFPGALoader](../setup/load-design.md); the reasons are on [Programming a Fomu EVT](../overview/programming.md#the-bootloaders-window).

Each row gives what you see, the likely cause and the fix.

| Problem | Likely cause | Fix |
|---------|--------------|-----|
| The Fomu is not in `lsusb` | It runs a test bitstream with no USB core, or the user image's header told foboot to start it after a timeout | Run `sudo fpgas-fomu-debug reset`, which resets the Fomu through the header and waits for foboot on USB. If foboot does not come back, ask the site operator, then power cycle the Pi's PoE port. Do not look for a dead board first |
| The Fomu disappears from USB after programming | The custom test bitstreams (UART echo, GPIO loopback) include no USB | Nothing: this is expected; talk to the design on `/dev/serial0`. To load another design, run `sudo fpgas-fomu-debug reset` first |
