---
type: how-to
owner: test-designs maintainers
reader: someone who wants the fpgas.online packages for an Arty A7
review: 2027-06-20
---

# How to install the Arty A7 packages

**You have an Arty A7 on its Raspberry Pi and want to install its fpgas.online packages and run the check.**

The check needs every cable of [How to connect an Arty A7 to its Raspberry Pi](connect.md): USB, the Ethernet adapter and the three ribbons. A board without the adapter or the ribbons fails it. **The check replaces the design that runs in the FPGA**, in step 5 below and at every later start of the Pi. It leaves the flash as it is, and the design in the flash is back after the next power cycle.

```{include} ../../generated/install-arty-a7.md
```
