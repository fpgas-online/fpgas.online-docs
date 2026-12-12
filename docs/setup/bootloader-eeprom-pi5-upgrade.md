---
type: how-to
owner: documentation maintainers
reader: someone who looks after a fleet Raspberry Pi 5 and is about to upgrade its bootloader
review: 2027-01-12
---

# Bootloader EEPROM on a Raspberry Pi 5: upgrade a locked Pi, what you need

**You have a Raspberry Pi 5 whose [check](bootloader-eeprom-pi5-check.md) says
NOT DONE, and want to give it the fleet's bootloader and lock it again, with
the Pi in your hands.**

```{image} bootloader-eeprom/kit.svg
:alt: The things to have on the bench, each drawn with its name, from the Pi 5 to a multimeter. The list below names them
:width: 100%
:class: only-light
```

```{image} bootloader-eeprom/kit-dark.svg
:alt: The things to have on the bench, each drawn with its name, from the Pi 5 to a multimeter. The list below names them
:width: 100%
:class: only-dark
```

- The Pi 5, out of its case, with its underside in reach.
- A microSD card of 128 GB or less. Everything on it is erased.
- A Linux computer with a card reader, internet, `git`, `python3` and `sha256sum`.
- A soldering iron and solder. Or fine tweezers, or a short wire, to hold on two pads.
- If you solder: desoldering braid to take the bridge off again, and a multimeter to check the bridge before power.
- The Pi's own network cable, on its switch port. It also powers the Pi.

Three fleet Pis have been upgraded with a card. A card exactly as step 1 makes it has
not been tried on a Pi: [what is not known](https://github.com/fpgas-online/fpgas.online-docs/issues/232).

The six steps, one page each, in this order:

- [Step 1: make the card](bootloader-eeprom-pi5-step-1.md)
- [Step 2: network cable out](bootloader-eeprom-pi5-step-2.md)
- [Step 3: join the two FLASH WP pads](bootloader-eeprom-pi5-step-3.md)
- [Step 4: card in, network cable in, wait for the green light](bootloader-eeprom-pi5-step-4.md)
- [Step 5: cable out, card out, bridge off, cable in](bootloader-eeprom-pi5-step-5.md)
- [Step 6: read it back](bootloader-eeprom-pi5-step-6.md)
