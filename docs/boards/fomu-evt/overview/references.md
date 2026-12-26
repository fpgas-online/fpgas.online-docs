---
type: reference
owner: documentation maintainers
reader: someone looking for the documents behind the Fomu EVT pages
review: 2027-06-20
---

# Fomu EVT references

**You want the documents and scripts behind the Fomu EVT pages.** Each line names one and says what it holds.

## Outside documents

- [Fomu Workshop](https://workshop.fomu.im): the getting-started guide.
- [Fomu hardware design files](https://github.com/im-tomu/fomu-hardware): the board's hardware repository, with the [EVT2 PCB](https://github.com/im-tomu/fomu-hardware/tree/evt2/hardware/pcb) at the `evt2` tag and the later EVT3 on the `evt` branch.
- [Crowd Supply campaign](https://www.crowdsupply.com/sutajio-kosagi/fomu): the board's campaign page.

## LiteX and scripts

- [LiteX platform file for the Fomu EVT](https://github.com/litex-hub/litex-boards/blob/master/litex_boards/platforms/kosagi_fomu_evt.py): the names LiteX designs use for the board's pins; where EVT2 differs is on [Fomu EVT specifications](specifications.md).
- [Hardware verification script](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/verify_hardware.py): `verify_hardware.py`, a developer's script in the test-designs repository; the check that runs on a site's Pi is `fpgas-verify`, with the board's module, `boards/fomu.py`, from the `fpgas-online-fomu-tools` package.

## On this site

- [Raspberry Pi PMOD HAT](../../pmod/rpi-hat.md): background for the PMOD signalling only, since the Fomu has no HAT and sits on the GPIO header directly.
