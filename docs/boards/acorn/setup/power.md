---
type: explanation
owner: documentation maintainers
reader: someone about to power a host that carries an Acorn
review: 2027-06-24
---

# Power for an Acorn

This page says where an Acorn gets its power, which supply each host takes, and what must not be joined. It is for someone about to plug in a Raspberry Pi 5 or a Compute Blade with the card fitted.

## The card takes its power from the M.2 slot

The card needs no supply of its own. The M.2 slot gives it 3.3 V, and the card's own regulators make every other voltage from that. The NiteFury's [schematic](https://github.com/RHSResearchLLC/NiteFury-and-LiteFury/blob/master/Hardware/uEVB.pdf) shows it on its pages 2 and 8. The M.2 connector's VCC pins are its +3V3, and the regulators on page 2 are fed from it. LiteX's platform file for the Acorn calls the CLE-215 that card's equivalent, as [the Acorn's specifications](../overview/specifications.md) say.

Pin 6 of both cable sockets, P1 and P2, is on the same 3.3 V: the schematic's pages 6 and 9 show it on +3V3. That is why wire 6 of each cable is cut back. Joined to a host's header, it would connect two supplies.

## A Raspberry Pi 5

A Raspberry Pi 5 with the Waveshare PoE M.2 HAT+ (B) can be fed in one of two ways. Use one of them, and leave the other unplugged.

| Supply | What it must be |
|---|---|
| PoE, through the network cable and the HAT | a switch port or an injector to IEEE 802.3af or 802.3at ([Waveshare's page for the HAT](https://www.waveshare.com/wiki/PoE_M.2_HAT%2B_(B))) |
| USB-C, into the Pi | [Raspberry Pi's 27 W USB-C supply](https://www.raspberrypi.com/products/27w-power-supply/), which [Raspberry Pi recommends](https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/raspberry-pi/power-supplies.adoc) for a Pi 5 |

On PoE the HAT also puts 12 V on a 2-pin header of its own. Nothing on these pages goes there, and 12 V on a housing or a wire can destroy the card and the Pi. On PoE the HAT feeds the Pi 5 V through the 40-pin header. Waveshare does not say that USB-C may be plugged in as well. Raspberry Pi's [HAT+ specification](https://datasheets.raspberrypi.com/hat/hat-plus-specification.pdf) asks such a HAT only to tolerate USB-C power by accident.

Never connect a supply to the header's 3.3 V pins. Raspberry Pi's [HAT design guide](https://github.com/raspberrypi/hats/blob/master/designguide.md) forbids it under all circumstances. The card's own 3.3 V is on pin 6 of its cables, which is why that wire is cut back.

## A Compute Blade

A Compute Blade is fed over PoE. Only its DEV model also has a USB-C port. That port takes a supply of 5 V and at least 2 A ([Uptime Lab's page on power](https://docs.computeblade.com/blade/getting-started/power)). That page does not say whether both may be plugged in at once, so use one. The Extension Port and the UART header carry 5 V on some of their pins: [the blade's pins](compute-blade/blade-settings.md) marks them.

## Before the card goes in or comes out

Unplug the host first. Raspberry Pi [says so](https://www.raspberrypi.com/documentation/accessories/m2-hat-plus.html) for every M.2 device. A shutdown is not enough: by default a halted Raspberry Pi 5 keeps all its power rails on ([Raspberry Pi's PCIe connector standard](https://datasheets.raspberrypi.com/pcie/pcie-connector-standard.pdf), WARM-STANDBY). The EEPROM setting `POWER_OFF_ON_HALT=1` switches them off at a halt, but the 5 V rail stays powered even then ([bootloader settings](https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/raspberry-pi/eeprom-bootloader.adoc)).

Do not count on a reboot to keep the card's configuration, nor to power it off. On a Pi 5 at welland, one `systemctl reboot` with no PoE cycle did not keep it ([bench run of 22 Dec 2026](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-7924922919)). The highest and lowest temperatures that the FPGA's XADC keeps were 73.0714 and 47.7942 °C before it, and 56.4147 and 53.7078 °C after. The PCIe link came up again 2.145 s into the new boot. Whether the card's 3.3 V dropped during the reboot cannot be told from the host.
