Look at the address first. One of these lines prints the card, and it must start with `0001:01:00.0`:

```console
$ lspci -D -nn -d 1e24:
$ lspci -D -nn -d 10ee:
```

**If the card is at another address, stop.** Before kernel 6.12, `0001:01:00.0` is the Pi's own I/O chip: without it
the Pi loses its network, its USB ports and its header. Run `sudo apt update && sudo apt full-upgrade`, restart the Pi
and look again.

Then detach the card. The command acts only on a card with one of those two vendor IDs, and prints that ID first:

```console
$ CARD=/sys/bus/pci/devices/0001:01:00.0
$ grep -xE '0x1e24|0x10ee' $CARD/vendor && echo 1 | sudo tee $CARD/remove
```
