---
type: landing
owner: documentation maintainers
reader: someone who looks after a fleet Raspberry Pi and has a question about its bootloader
review: 2027-01-12
---

# Bootloader EEPROM: upgrade and lock

Every Raspberry Pi since the Pi 4 keeps its bootloader, and the bootloader's
settings, in a small flash chip on the board: the bootloader EEPROM. On a fleet
Pi that chip is locked, so a new bootloader cannot be installed the usual way.

(check-a-pi-5-nothing-is-changed)=
(upgrade-a-locked-raspberry-pi-5)=
- [Raspberry Pi 5: check, upgrade and lock](bootloader-eeprom-pi5.md): find out
  whether the Pi needs anything, and upgrade it with the Pi in your hands.
(compute-module-4-compute-module-5-and-the-compute-blade)=
- [Compute Module in a Compute Blade](bootloader-eeprom-compute-module.md): find
  out whether the module needs anything.
(not-yet-known)=
(what-has-been-run)=
(the-lock-bit-by-bit)=
- [The bootloader EEPROM lock](bootloader-eeprom-lock.md): how the lock works,
  what undoes it, and which update routes a locked Pi ignores.

```{toctree}
:hidden:

Raspberry Pi 5: check, upgrade, lock <bootloader-eeprom-pi5>
Compute Module in a Compute Blade <bootloader-eeprom-compute-module>
The lock <bootloader-eeprom-lock>
```
