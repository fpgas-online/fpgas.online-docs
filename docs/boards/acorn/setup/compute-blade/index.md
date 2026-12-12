---
type: landing
owner: documentation maintainers
reader: someone about to put an Acorn on a Compute Blade
review: 2026-11-10
---

# An Acorn on a Compute Blade

The check is for a blade with a Compute Module 5. Do not run it on a Compute Module 4 ([test-designs issue #241](https://github.com/fpgas-online/fpgas.online-test-designs/issues/241)).

## Set the card up, in this order

1. [How to set up a Compute Blade for an Acorn](set-up-blade.md): the serial port, the console and SysRq, before any cable is on the headers.
2. [The two cables on a Compute Blade](cables.md): the two cables, the pages that build them, and the bench check.
3. [How to fit the cables and the card (Compute Blade)](fitting.md): fitting the plugs, the card and the housings.
4. [Power for an Acorn](../power.md): PoE, or USB-C on a DEV blade.
5. [How to run the Acorn check on a Compute Blade](../../checks/compute-blade.md): the packages, then the check. It ends in `fail`, with `pcie-link` and `jtag` at `pass`.

Do not go on to the fpgas.online images: [a card is not converted on a blade](../../checks/about.md).

## Look something up

- [A Compute Blade's pins and settings for an Acorn](blade-settings.md): what each pin of the two headers is, and each setting's value.
- [Acorn wiring on a Compute Blade](wiring.md): which wire goes to which pin.
- [The line JTAG and the serial port share on a Compute Blade](shared-line.md): why, and what the resistor is for.

```{toctree}
:hidden:

set-up-blade
cables
fitting
blade-settings
wiring
shared-line
```
