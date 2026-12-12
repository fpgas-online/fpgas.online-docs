# Bootloader EEPROM on a Raspberry Pi 5: upgrade a locked Pi, what you need

**You have a Raspberry Pi 5 whose [check](bootloader-eeprom-pi5-check.md) says
NOT DONE, and want to give it the fleet's bootloader and lock it again, with
the Pi in your hands.**

```{image} bootloader-eeprom/kit.svg
:alt: What you need: the Pi 5 with its underside reachable, a microSD card, a Linux computer with a card reader, something to bridge two pads, the Pi's network cable on its switch port
:width: 100%
:class: only-light
```

```{image} bootloader-eeprom/kit-dark.svg
:alt: What you need: the Pi 5 with its underside reachable, a microSD card, a Linux computer with a card reader, something to bridge two pads, the Pi's network cable on its switch port
:width: 100%
:class: only-dark
```

One fleet Pi has been upgraded with a card. A card exactly as step 1 makes it has
not been tried on a Pi: [what is not known](https://github.com/fpgas-online/fpgas.online-docs/issues/232).

The six steps, one page each, in this order:

- [Step 1: make the card](bootloader-eeprom-pi5-step-1.md)
- [Step 2: network cable out](bootloader-eeprom-pi5-step-2.md)
- [Step 3: join the two FLASH WP pads](bootloader-eeprom-pi5-step-3.md)
- [Step 4: card in, network cable in, wait for the green light](bootloader-eeprom-pi5-step-4.md)
- [Step 5: cable out, card out, bridge off, cable in](bootloader-eeprom-pi5-step-5.md)
- [Step 6: read it back](bootloader-eeprom-pi5-step-6.md)
