---
type: explanation
owner: documentation maintainers
reader: someone who runs a site and wants to know what the bootloader lock does and what gets past it
review: 2027-01-12
---

# The bootloader EEPROM lock

This page explains how the bootloader of a fleet Raspberry Pi 5 is locked. It also
says what undoes the lock and which update routes a locked Pi ignores. The upgrade
steps are on [Raspberry Pi 5: check, upgrade and
lock](bootloader-eeprom-pi5.md).

## Why the fleet locks it

A visitor has root on a fleet Pi. Everything on the Pi's root file system is
gone at the next restart, but the bootloader EEPROM is not. A changed `BOOT_ORDER`
would keep the Pi off the network until someone went to it. [EEPROM write
protect](netboot.md#eeprom-write-protect) says how the fleet's settings do it.

## The two parts of the lock

The first part is in the flash chip. Its status register 1 holds the protection
bits, and the fleet reads `0xbc` there on a locked Pi 5. An unlocked one reads
`0x00`, which the check prints as `0x0`.

```{image} bootloader-eeprom/sr1-bits.svg
:alt: Status register 1 bit by bit: 0xbc is SRP, TB, BP2, BP1 and BP0 set (locked); 0x00 (printed as 0x0) is not locked
:width: 100%
:class: only-light
```

```{image} bootloader-eeprom/sr1-bits-dark.svg
:alt: Status register 1 bit by bit: 0xbc is SRP, TB, BP2, BP1 and BP0 set (locked); 0x00 (printed as 0x0) is not locked
:width: 100%
:class: only-dark
```

The second part is the chip's write-protect pin, `/WP`. Raspberry Pi holds it low
on a Pi 5, and [its documentation](https://www.raspberrypi.com/documentation/computers/config_txt.html#eeprom_write_protect)
says the register then cannot be changed until the `TP14` and `TP1` pads are
joined. No software on the Pi can read whether they are joined.

The lock protects the bootloader from accidents and from Raspberry Pi's own
tools. Do not count on it against a visitor who sets out to break it. [Whether root
can get past it](https://github.com/fpgas-online/fpgas.online-infra/issues/198) is an
open question.

## What sets it and what clears it

The bootloader reads `eeprom_write_protect` from `config.txt` at every start.

| Setting | Where it is read from | What a Pi 5 does |
|---|---|---|
| `eeprom_write_protect=1` | the `config.txt` the gateway serves | locks the flash during that start |
| `eeprom_write_protect=0` | the `config.txt` the gateway serves | stayed locked in four starts of one Pi; whether its two pads were joined was not checked |
| `eeprom_write_protect=0` | an SD card with `recovery.bin`, the two pads joined | unlocks the flash and writes the card's bootloader |

So upgrade a locked Pi 5 with a card and by hand: no other way is known to work. It reads locked
again after it starts on a normal switch port.

## Updates a locked Pi ignores

A locked Pi 5 that is offered a new bootloader over the network downloads it, writes
nothing and starts. **Nothing reports the failed update.** Read the
bootloader's date after any upgrade.

`flashrom` [does not clear the
protection](https://www.raspberrypi.com/documentation/computers/config_txt.html#eeprom_write_protect),
so it fails to update a locked flash. Do not count on `rpi-eeprom-update -a` or
`rpi-eeprom-config --apply` either: [what they do on a locked
Pi](https://github.com/fpgas-online/fpgas.online-docs/issues/232) is an open question.

## Compute Modules

On a Compute Module the second part of the lock is the `EEPROM_nWP` pin, and the
carrier board decides what it is tied to. A Compute Module has no card route: it
does not run `recovery.bin` from a card. [Raspberry Pi's
documentation](https://www.raspberrypi.com/documentation/computers/compute-module.html#compute-module-eeprom-bootloader)
gives the routes it has.
