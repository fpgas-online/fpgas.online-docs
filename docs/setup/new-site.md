---
type: reference
owner: documentation maintainers
reader: someone deciding whether to set up a site of their own, and what to buy for it
review: 2026-11-10
---

# What you need to set up your own fpgas.online site

This page lists what to buy and which accounts and skills a site takes. It is for someone at a makerspace or a university. What to ask of the person who runs your network is on a page of its own: [What to ask your network for](new-site-network.md). What strangers can do on a site is on [What a visitor of your site can do](new-site-safety.md). None of these pages says how to set anything up, and this one ends with [what is not ready](#what-is-not-ready).

A site is FPGA boards that anybody can use from a web page. Each board sits on its own Raspberry Pi. A PC called the gateway starts the Pis over the network and serves the web pages. A switch with Power over Ethernet (PoE) gives each Pi its network and its power on one cable.

```{image} new-site-figure/smallest-site.svg
:alt: A separate network, the gateway PC, the PoE switch, and three Raspberry Pis, each with an FPGA board and one cable to the switch
:class: only-light
```

```{image} new-site-figure/smallest-site-dark.svg
:alt: A separate network, the gateway PC, the PoE switch, and three Raspberry Pis, each with an FPGA board and one cable to the switch
:class: only-dark
```

One Pi and one board are enough for a first site. [Setup](index.md) explains how the parts work together.

## Shopping list

Each row is a thing to buy or borrow, and how many a site takes. The sections below say which one to choose.

| Thing | How many |
|---|---|
| PC for the gateway, with two network ports | 1 |
| Managed PoE switch, of a model [named below](#the-switch) | 1 or more. More than one works: welland runs 2, and infra's draft design for welland aims at up to 3 |
| Raspberry Pi | 1 for each board |
| PoE HAT that fits that Pi, or a [PoE splitter](#power-for-each-pi) | 1 for each Pi |
| Extra-tall header for that HAT, 40 pins and 4 pins | 1 for each Pi whose header [a board or a PMOD HAT uses](#power-for-each-pi), if you do not use a splitter |
| FPGA board, with the cables that its page lists | at least 1 |
| Camera, with the cable that fits the Pi | 1 for each board you want visitors to see |
| Network cable | 1 for each Pi, 2 for the gateway, 1 for the switch's management, and what the board's page lists |
| microSD card and card reader | 1, to prepare the Pis |

## The gateway

Each row is a property of the PC. Two network ports are a requirement. The other rows are what is known to work, and not a minimum.

| Property | What to have |
|---|---|
| Processor and system | A 64-bit x86 PC with Debian. [Welland's gateway](../sites/welland-gateway.md) and the project's test both run Debian 13. |
| Network ports | Two wired ports: one to the network around the site, one to the switch. |
| Memory and disk | The project's test gateway is a [virtual machine with 8 GB of memory and a 20 GB disk](https://github.com/fpgas-online/fpgas.online-infra/blob/main/tests/vm/vm_manager.py). |

Have a screen and a keyboard at the PC for the first run. That run renames both network ports and restarts the PC, so a mistake in an address cuts off a remote login. Ansible sets up all the rest, as [The gateway host](gateway.md) describes.

## The switch

The switch does three jobs: it powers the Pis, keeps them apart, and lets the site switch a Pi off and on.

| Requirement | Why |
|---|---|
| Power over Ethernet, IEEE 802.3at (PoE+) | A Pi 5 needs it. A port of the older 802.3af kind is enough for most other Pis. |
| A VLAN of its own for each port | Each Pi is [alone in its VLAN](network.md#why-per-port), so one visitor's Pi cannot reach another's. |
| SNMP version 2c, with a community that may write | The gateway sets the VLANs and the power this way. |
| Frames with a VLAN tag, between the gateway and the Pis | On the two models below, leave the maximum frame size at its default. The gateway's own port allows [1504 bytes](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/vlan_ports/templates/eth-local.network.j2) of payload for them. At welland neither switch's maximum was raised: 1518 bytes on one and 1500 on the other, as each reports it. Every Pi starts through them (the switch read of 22 Dec 2026, recorded on docs issue 254). |

Two models are known to work, and both have 48 PoE ports. The power is the total for all ports together, and the names link to the data sheets.

| Model | 802.3at ports (PoE+) | Power |
|---|---|---|
| Netgear GSM7252PS | all 48. The switch reports a maximum of 32 W for each port; plan with the 30 W of 802.3at, as under **Power** below. At welland ports 9 to 48 have a configured limit of 15.4 W. Ports 1 to 8 have no limit set (the switch read of 22 Dec 2026) | [384 W](https://github.com/fpgas-online/fpgas.online-poe/blob/main/tests/fixtures/welland-switch1.walk#L1848) |
| [Netgear S3300-52X-PoE+](https://www.downloads.netgear.com/files/GDC/datasheet/en/S3300_GS728TX_GS728TXP_GS752TX_GS752TXP.pdf) | all 48, "48 PoE+-capable Gigabit copper ports" (data sheet page 3) | 390 W (data sheet page 3) |

On a GSM7252PS the limit is a setting of each port, not of the hardware. Raise it on the port of each Pi 5 and each Pi with an Arty A7. The GSM7252PS figures were read from the welland switches on 22 Dec 2026 ([in a comment on docs issue 254](https://github.com/fpgas-online/fpgas.online-docs/issues/254) that records it).

For what this page sets up, the software controls Netgear PoE switches only, over SNMP. The small Netgear "Plus" models are said to have no SNMP (not sourced), so choose a model that has it. The SNMP limit is in poe's `README.md`, line 7, and `src/snmp_switch/switches.py`, lines 7 and 235.

**Ports.** Count one for each Pi, one for the gateway, and one for the switch's own management. One more switch takes one more port on the switch before it.

**Power.** Divide the switch's total by the number of Pis. That is what each Pi may draw, and never more than its port gives: up to 30 W on an 802.3at port. As a measure of real use, a Pi 5 with an Acorn [draws about 8 W](../boards/acorn/troubleshooting/rpi-5-wiring.md).

## The Raspberry Pis

Each row is a Pi model. Boards names boards that the project runs on it, from each board's pages. [The Pi models](pi/models.md) gives each model's serial ports and consoles. PoE is [what its network jack takes](https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/raspberry-pi/power-supplies.adoc), as Raspberry Pi's documentation gives it.

| Model | Boards | PoE |
|---|---|---|
| Pi 3B+ | NeTV2, Fomu EVT, Arty A7, Tiny Tapeout chip board | 802.3af |
| Pi 4 | Arty A7, both Tiny Tapeout boards | 802.3af |
| Pi 5 | Acorn, NeTV2 | 802.3at |

The Tiny Tapeout chip board's entries are from test-designs' `docs/hardware/site-welland.md`.

**Start from the network.** The Pis have no SD card, so each must look for its system on the network:

- **Pi 3B+:** its chip can do it. [Switch it on once](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#network-booting) if the Pi does not try.
- **Pi 4 and Pi 5:** the [boot order](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#BOOT_ORDER) in the bootloader must include the network. Its [default](https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/computers/raspberry-pi/eeprom-bootloader.adoc), `0xf41`, tries only the SD card and USB, so set it once, with the microSD card.

### Power for each Pi

The network jack takes power only through a HAT, and a HAT is made for certain models:

- **Pi 3B+ and Pi 4:** [Raspberry Pi's PoE+ HAT](https://www.raspberrypi.com/products/poe-plus-hat/) fits both. It is an 802.3at HAT. An Arty A7 takes [up to 1 A](../boards/arty-a7/setup/connect.md#power) from its Pi's USB, so choose an 802.3at HAT for it, and an 802.3at port.
- **Pi 5 with an Acorn:** the [Waveshare PoE M.2 HAT+ (B)](https://www.waveshare.com/poe-m.2-hat-plus-b.htm) has the PoE and the M.2 slot for the card. The [Acorn cable guide](../boards/acorn/setup/rpi-5/index.md) is written for it.

**Some boards need the header too.** A NeTV2, a Fomu EVT and a [PMOD HAT](../boards/pmod/rpi-hat.md) sit on the same 40 pins as the PoE HAT. Choose one of two ways:

- **An extra-tall header under the PoE HAT.** This is a set of two: one for the 40 pins and one for the 4 PoE pins. The 40 pins must reach through the HAT to the board above it. Take a set whose seller names your PoE HAT, because a set for another HAT may not fit.
- **A PoE splitter, for a Pi 4.** This box sits in the network cable and feeds the Pi's own USB-C socket. The header stays free. Waveshare shows [its 25 W splitter](https://www.waveshare.com/poe-splitter-25w-type-c.htm) on a Pi 4.

**Do not use a borrowed Pi 4 or Pi 5 without asking.** The site tells its Pis to [write-protect their bootloader](netboot.md#eeprom-write-protect) when they start. To undo that on a Pi 5, you join two pads on the board.

## The boards and the cameras

[Boards](../boards/index.md) lists every type that the software knows, with its maker and its page. A board's setup pages name its cables and adapters. Two of them change your list:

- The [Arty A7](../boards/arty-a7/setup/connect.md) and the Tiny Tapeout boards need a PMOD HAT and three ribbons for their check. The Arty A7 needs a USB Ethernet adapter and one more network cable too.
- A NeTV2 and its Pi share one 5 V supply, so only one of them may have power connected. On a site that is the Pi, through PoE, because the site [switches a Pi off and on at the switch](network/power-cycle.md). Leave the NeTV2's power socket empty. [Its own page](../boards/netv2/setup/put-on-pi.md#power-one-supply-never-two) describes the other way for a Pi 3B+, 12 V into the NeTV2, which suits a bench. **Never connect both.**

A camera is optional. [The camera on a Pi host](pi/camera.md) describes the two kinds: a camera module on the Pi's ribbon connector, or a USB video device. The ribbon connector of a Pi 5 is the small one with 22 contacts, so a camera module needs the [Standard-Mini cable](https://www.raspberrypi.com/products/camera-cable/).

## Accounts and skills

- **GitHub:** an account for each person who looks after the site, with their ssh key in it. The gateway [reads the keys from there](access/keys.md).
- **Linux:** you can install Debian, use `sudo`, and read a service's log.
- **ssh:** you can make a key pair and log in with it.
- **Ansible:** you can run a playbook, edit an inventory and keep a secret in a vault. A site is an inventory for [fpgas.online-infra](https://github.com/fpgas-online/fpgas.online-infra).
- **The switch:** you can work in its own menus. There you give it an address, and move its management and one port to another VLAN. You also [replace its factory passwords](new-site-network.md#before-you-connect-the-switch).
- **A computer to deploy from**, with `git` and `uv`, that reaches the gateway by ssh. [Deploying to a gateway](gateway/deploy.md#what-you-need) shows what welland's operators use.

## What is not ready

No guide takes you from these parts to a running site: [docs issue #128](https://github.com/fpgas-online/fpgas.online-docs/issues/128) tracks that. These open issues stand in the way of a site of your own:

- [infra issue #359](https://github.com/fpgas-online/fpgas.online-infra/issues/359): the shared settings give the project's own people a login on your gateway and your Pis. They also leave the gateway open to password logins from the internet.
- [infra issue #360](https://github.com/fpgas-online/fpgas.online-infra/issues/360): a site without an IPv6 prefix cannot be deployed.
- [infra issue #361](https://github.com/fpgas-online/fpgas.online-infra/issues/361): if a certificate cannot be issued, the first run stops before any Pi can start.
- [infra issue #362](https://github.com/fpgas-online/fpgas.online-infra/issues/362): the Pis' address range and the DNS server `8.8.8.8` look like settings, but are fixed.
- [infra issue #363](https://github.com/fpgas-online/fpgas.online-infra/issues/363): no automatic test builds a site that is not the project's own.
- [poe issue #36](https://github.com/fpgas-online/fpgas.online-poe/issues/36): the switch tool accepts a settings file that gives one port two jobs.
