---
type: explanation
owner: documentation maintainers
reader: someone deciding whether strangers may use boards on their network, and the person who runs that network
review: 2027-02-12
---

# What a visitor of your site can do

This page says what a stranger can do and reach on an fpgas.online site of your own, and how you stop it. Read it before you connect the gateway. What to buy is on [What you need to set up your own fpgas.online site](new-site.md).

## Who a visitor is

Anybody who knows the address. A site has no accounts, and a board's page opens [a terminal on its Pi](../user/boards/board-page.md) without a login. The site cannot tell you a visitor's name.

There is a second way in, if your network lets it through. Each Pi has [two ports on the gateway](upstream-gateway/ipv4.md#inbound-ipv4), so that a visitor can use [their own ssh client](../user/own-ssh-client.md). The board's page shows the password, so everybody has it.

On that Pi a visitor may do everything, as root. Two visitors can use the same Pi at the same moment.

## What a visitor's Pi can reach

Each row is a place that a program on a Pi might try to reach. The table holds for a site whose switch gives each port its own VLAN, which is the kind that these pages describe.

| From a Pi to | Result |
|---|---|
| The internet | yes, except mail and public IRC |
| The gateway | every port over IPv4; ssh and the web and video ports over IPv6 |
| Another board's Pi, [each port in its own VLAN](network.md#why-per-port) | no |
| Your own network above the gateway, if its addresses are private | no |
| The switches' management, any port | no |

The gateway's firewall refuses the last two rows at once. It also refuses mail and public IRC in the first row. A TCP connection gets a reset and anything else an unreachable, over IPv4 and IPv6, not a hang. A connection to another board's Pi is dropped instead, so it waits and times out. [The firewall role's README](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/firewall/README.md) has the rules and the list of ports.

**Keep your own machines out of reach.** The gateway refuses every private address beyond its uplink, by default: the uplink counts as the internet ([why](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/firewall/README.md#the-uplink-counts-as-the-internet)). Your machines with public addresses are reachable from a Pi like any host on the internet. Give the gateway [a separate network](new-site-network.md#what-to-ask-for), with no way from it to yours. Keep it even so: the firewall protects you if a mistake is made in the other.

**Protect the switch's management.** The gateway refuses every Pi's traffic to the switches, on any port, and to the whole network they are on. Whoever guesses a switch's password or its SNMP community can switch off every board. They can also undo the VLANs that keep the Pis apart. So [replace both](new-site-network.md#before-you-connect-the-switch) with long random ones.

**What a visitor sends comes from you.** On IPv4 it leaves with the gateway's own address. On IPv6 it leaves with the Pi's address, from your prefix. If somebody complains about it, they write to whoever the address belongs to. Tell that person about the site before it opens. The gateway refuses mail (tcp 25, 465, 587 and 2525) and public IRC ports, and no other port. Mail sent through a web service's https API passes. It sets no limit on how much a Pi sends. If your network has other rules, such as for scans, set them in front of the gateway.

## What stays after a visitor

A visitor presses Reset, or you cut the Pi's power, and the Pi starts again from the gateway's copy.

| What a visitor changed | After a restart |
|---|---|
| Files, programs and settings on the Pi | gone |
| A design loaded into the FPGA's working memory | gone, once the board has lost its power too |
| The FPGA board's own flash memory | **stays** |
| The Pi 5's bootloader | protected, but [do not count on it](bootloader-eeprom-lock.md) against somebody who sets out to change it |

The Pi's check at each start tests the board, and a board that fails is not on the list.

## What a camera shows

A camera's picture is public, all the time, with no visitor on the board. Point it at the board only. Keep people, screens, labels with addresses, and windows out of the picture. Do it again each time somebody has moved the board.

A board's page also has a text field. What a visitor sends there appears on the page for everybody who has that board open.

## How you stop it

Somebody who is at the site can always do this, without a login:

| To stop | Do this |
|---|---|
| One board | Pull its Pi's network cable out of the switch. With PoE that cuts the Pi's power too. |
| All visitors | Pull the cable between the gateway and the network around it. The Pis stay on, and nobody outside reaches them. |

Do not rely on switching the port's power off instead: the Reset button on the board's page ends with switching it on.

Label both cables, and tell the person who runs your network where they are.

## Before you open the site

- The gateway and the switch's management are in a network that has no way to your own machines.
- Nobody can reach the switch's management from the internet. The gateway keeps programs on the Pis from it, and [its factory passwords are replaced anyway](new-site-network.md#before-you-connect-the-switch).
- The open issues under [What is not ready](new-site.md#what-is-not-ready) are closed, or you know what each one means for you. The first one gives the project's own people a login on your gateway.
- The person whose addresses the gateway uses knows what it is for and whom to call.
- You have pulled both cables once, and a board's page stopped working.
