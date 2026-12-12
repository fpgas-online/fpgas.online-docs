---
type: reference
owner: documentation maintainers
reader: someone deciding whether to set up a site of their own, and what to buy for it
review: 2026-11-10
---

# What you need to set up your own fpgas.online site

This page lists the machines, the network and the accounts that a site takes. It is for someone at a makerspace or a university. With it you can write a shopping list and talk to the person who runs your network. It does not say how to set anything up, and it ends with [what is not ready](#what-is-not-ready).

A site is FPGA boards that anybody can use from a web page. Each board sits on its own Raspberry Pi. A PC called the gateway starts the Pis over the network and serves the web pages. A switch with Power over Ethernet (PoE) gives each Pi its network and its power on one cable.

```{image} new-site-figure/smallest-site.svg
:alt: Your network joined to a gateway PC, the gateway to a PoE switch, and one cable from the switch to each of three Raspberry Pis with an FPGA board
:class: only-light
```

```{image} new-site-figure/smallest-site-dark.svg
:alt: Your network joined to a gateway PC, the gateway to a PoE switch, and one cable from the switch to each of three Raspberry Pis with an FPGA board
:class: only-dark
```

One Pi and one board are enough for a first site. [Setup](index.md) explains how the parts work together.

## Shopping list

Each row is a thing to buy or borrow, and how many a site takes. The sections below say which one to choose.

| Thing | How many |
|---|---|
| PC for the gateway, with two network ports | 1 |
| Managed PoE switch, of a model [named below](#the-switch) | 1, and up to 3 |
| Raspberry Pi | 1 for each board |
| PoE HAT that fits that Pi | 1 for each Pi |
| FPGA board, with the cables that its page lists | at least 1 |
| Camera | 1 for each board you want visitors to see |
| Network cable | 1 for each Pi, 2 for the gateway, 1 for the switch's management |
| microSD card and card reader | 1, to prepare the Pis |

## The gateway

Each row is a property of the PC. Two network ports are a requirement. The other rows are what is known to work, and not a minimum.

| Property | What to have |
|---|---|
| Processor and system | A 64-bit x86 PC with Debian. [Welland's gateway](../sites/welland-gateway.md) and the project's test both run Debian 13. |
| Network ports | Two wired ports: one to your network, one to the switch. |
| Memory and disk | The project's test gateway is a [virtual machine with 8 GB of memory and a 20 GB disk](https://github.com/fpgas-online/fpgas.online-infra/blob/main/tests/vm/vm_manager.py). |

Have a screen and a keyboard at the PC for the first run. That run renames both network ports and restarts the PC, so a mistake in an address cuts off a remote login. Ansible sets up all the rest, as [The gateway host](gateway.md) describes.

## The switch

The switch does three jobs: it powers the Pis, keeps them apart, and lets the site switch a Pi off and on.

| Requirement | Why |
|---|---|
| Power over Ethernet, IEEE 802.3at (PoE+) | It serves every Pi model and every HAT below. |
| A VLAN of its own for each port | Each Pi is [alone in its VLAN](network.md#why-per-port), so one visitor's Pi cannot reach another's. |
| SNMP version 2c, with a community that may write | The gateway sets the VLANs and the power this way. |
| Frames of [1504 bytes or more](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/vlan_ports/templates/eth-local.network.j2) on the gateway's port | A VLAN tag makes a full frame 4 bytes longer. If the switch drops such frames, the Pis do not start. |

Two models are known to work: the **Netgear GSM7252PS** and the **Netgear S3300-52X-PoE+**. Both have 48 PoE ports. [Converging the switches](network/switches.md) shows them in use. The software speaks to Netgear switches only, and the small Netgear "Plus" models have no SNMP.

**Ports.** Count one for each Pi, one for the gateway, and one for the switch's own management. One more switch takes one more port on the switch before it.

**Power.** An 802.3at port gives [up to 30 W](https://en.wikipedia.org/wiki/Power_over_Ethernet), and a switch has a limit for all its ports together. Find that total in its data sheet and divide it by the number of Pis: that is what each Pi may draw. As a measure of real use, a Pi 5 with an Acorn [draws about 8 W](../boards/acorn/troubleshooting/rpi-5-wiring.md).

## The Raspberry Pis

Each row is a Pi model. Boards names the boards that the project [runs on it](pi/models.md). PoE is [what its network jack takes](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html). Start from the network says where that ability is.

| Model | Boards | PoE | Start from the network |
|---|---|---|---|
| Raspberry Pi 3B+ | NeTV2, Fomu EVT, Arty A7, Tiny Tapeout chip board | 802.3af | In the Pi's chip: [switch it on once](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#network-booting) if the Pi does not try it |
| Raspberry Pi 4 | Arty A7, both Tiny Tapeout boards | 802.3af | In the Pi's bootloader: [its boot order](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#BOOT_ORDER) must include the network, which the default does not |
| Raspberry Pi 5 | Acorn, NeTV2 | 802.3at | As on a Pi 4: [check it and set it](bootloader-eeprom-pi5.md) |

The network jack takes power only through a HAT, and a HAT is made for certain models:

- **Pi 3B+ and Pi 4:** [Raspberry Pi's PoE+ HAT](https://www.raspberrypi.com/products/poe-plus-hat/) fits both.
- **Pi 5 with an Acorn:** the [Waveshare PoE M.2 HAT+ (B)](https://www.waveshare.com/poe-m.2-hat-plus-b.htm) has the PoE and the M.2 slot for the card. The [Acorn cable guide](../boards/acorn/setup/rpi-5/index.md) is written for it.
- **Boards that use the Pi's header:** the NeTV2, the Fomu EVT and the [PMOD HAT](../boards/pmod/rpi-hat.md) sit on the same 40 pins as a PoE HAT. Check that yours leaves those pins free before you buy.

**Do not use a borrowed Pi 4 or Pi 5 without asking.** The site tells its Pis to [write-protect their bootloader](netboot.md#eeprom-write-protect) when they start. To undo that on a Pi 5, you join two pads on the board.

## The boards and the cameras

[Boards](../boards/index.md) lists every type that the software knows, with its maker and its page. A board's setup pages name its cables and adapters. Two of them change your list:

- The [Arty A7](../boards/arty-a7/setup/connect.md) and the Tiny Tapeout boards need a PMOD HAT and three ribbons for their check. The Arty A7 needs a USB Ethernet adapter too.
- A [NeTV2](../boards/netv2/setup/put-on-pi.md#power-one-supply-never-two) shares its 5 V with its Pi. One supply runs both, so nothing goes in the NeTV2's power socket while the Pi has PoE.

A camera is optional. [The camera on a Pi host](pi/camera.md) describes the two kinds: a camera module on the Pi's ribbon connector, or a USB video device.

## For the person who runs your network

These are the things to ask for. [What a site needs from its upstream network](upstream-gateway.md) has every port and address.

| Ask for | Detail |
|---|---|
| A fixed IPv4 address for the gateway | It must not change. It can be public, or private behind a router. |
| A public name | One DNS name for the site, and a second one if it has Tiny Tapeout pages. |
| Ports from the internet to the gateway | TCP 80 and 443 for the web pages. Two more TCP ports [for each Pi](upstream-gateway/ipv4.md#inbound-ipv4) if visitors may use their own `ssh`. |
| The way out to the internet | Web, time, and DNS to `8.8.8.8`. The gateway downloads its packages and the Pis' system, which is several gigabytes. |
| An IPv6 prefix | Required: the Ansible playbook that sets up the gateway stops without one. It needs a [/64 for each switch](upstream-gateway/ipv6-dns.md#ipv6). |
| The addresses `10.21.0.0` to `10.21.255.255` | The site uses them for its Pis. Your network must not use them too. |
| A management address for the switch | One that the gateway can reach, in another VLAN than VLAN 1. |

The gateway gets its certificates from Let's Encrypt by itself, through port 80. The name and the port must work before the first run.

Two facts belong in that talk:

- **Visitors need no login.** Anybody who opens a board's page [has a terminal on its Pi](webapp.md), with full rights on that Pi. What they change there is gone when the Pi restarts.
- **A Pi can open connections out through the gateway**, to the internet and to the network that the gateway is on. Ask for a separate network for the gateway, with no way from it to your own machines.

The gateway also answers DHCP in VLAN 1 of the switch. Keep the switch's cable to your network out of VLAN 1, or the gateway gives addresses to your own machines.

## Accounts and skills

- **GitHub:** an account for each person who looks after the site, with their ssh key in it. The gateway [reads the keys from there](access/keys.md).
- **Linux:** you can install Debian, use `sudo`, and read a service's log.
- **ssh:** you can make a key pair and log in with it.
- **Ansible:** you can run a playbook, edit an inventory and keep a secret in a vault. A site is an inventory for [fpgas.online-infra](https://github.com/fpgas-online/fpgas.online-infra).
- **The switch:** you can give it an address and an SNMP community in its own menus.
- **A computer to deploy from**, with `git` and `uv`, that reaches the gateway by ssh. [Deploying to a gateway](gateway/deploy.md#what-you-need) shows what welland's operators use.

## What is not ready

No guide takes you from these parts to a running site: [docs issue #128](https://github.com/fpgas-online/fpgas.online-docs/issues/128) tracks that. These open issues stand in the way of a site of your own:

- [infra issue #359](https://github.com/fpgas-online/fpgas.online-infra/issues/359): the shared settings give the project's own people a login on your gateway and your Pis.
- [infra issue #360](https://github.com/fpgas-online/fpgas.online-infra/issues/360): a site without an IPv6 prefix cannot be deployed.
- [infra issue #361](https://github.com/fpgas-online/fpgas.online-infra/issues/361): if a certificate cannot be issued, the first run stops before any Pi can start.
- [infra issue #362](https://github.com/fpgas-online/fpgas.online-infra/issues/362): the Pis' address range and the DNS server `8.8.8.8` look like settings, but are fixed.
- [infra issue #363](https://github.com/fpgas-online/fpgas.online-infra/issues/363): no automatic test builds a site that is not the project's own.
- [site issue #219](https://github.com/fpgas-online/fpgas.online-site/issues/219): some web pages say that the boards are at Welland and give the project's contact addresses.
- [poe issue #36](https://github.com/fpgas-online/fpgas.online-poe/issues/36): the switch tool accepts a settings file that gives one port two jobs.
