The command acts only on a card with the factory's or our vendor ID, and prints that ID first.

```console
$ CARD=/sys/bus/pci/devices/$BDF
$ grep -xE '0x1e24|0x10ee' $CARD/vendor && echo 1 | sudo tee $CARD/remove
```
