---
type: how-to
owner: test-designs maintainers
reader: someone who wants the Fomu packages on a Pi
review: 2026-11-10
---

# How to install the Fomu packages

**You have a Fomu EVT on a Pi and want the fpgas.online packages for it.** What the check tests is on [Fomu EVT checks](../checks/index.md).

Put the board [on the Pi's header and on its USB](put-on-pi.md) first: the check needs both. **The check replaces the design in the Fomu's flash** with its test designs, in step 2 below and at every later start of the Pi. A check that passes ends with the Fomu back in its bootloader, so [load your own design](load-design.md) after it.

```{include} ../../generated/install-fomu-evt.md
```
