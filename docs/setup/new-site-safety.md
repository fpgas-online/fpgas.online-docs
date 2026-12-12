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

On that Pi a visitor may do everything, as root. Two visitors can use the same Pi at the same moment.

## What a visitor's Pi can reach

Each row is a place that a program on a Pi might try to reach.

| From a Pi to | Today | Decided, not live |
|---|---|---|
| The internet | yes | yes |
| The gateway, at the addresses it has for the Pis | yes | yes |
| Another board's Pi, [each port in its own VLAN](network.md#why-per-port) | no | no |
| Your own network above the gateway | **yes** | no |

**Keep your own machines out of reach.** Give the gateway [a separate network](new-site-network.md#what-to-ask-for), with no way from it to yours. The gateway's firewall does not do this for you. A rule for it is decided, and [infra issue #371](https://github.com/fpgas-online/fpgas.online-infra/issues/371) says when a site has it. Keep the separate network even then: the rule protects you if a mistake is made in the other.

**What a visitor sends comes from you.** On IPv4 it leaves with the gateway's own address. On IPv6 it leaves with the Pi's address, from your prefix. If somebody complains about it, they write to whoever the address belongs to. Tell that person about the site before it opens. The gateway sets no limit on how much a Pi sends.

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
| One board | Pull its Pi's cable out of the switch. The Pi gets its power through it. |
| All visitors | Pull the cable between the gateway and the network around it. The Pis stay on, and nobody outside reaches them. |

Do not stop a board with its page or at the switch's menu: the Reset button on its page switches the power on again.

Label both cables, and tell the person who runs your network where they are.

## Before you open the site

- The gateway and the switch's management are in a network that has no way to your own machines.
- Nobody can reach the switch's management from the internet, and [its factory passwords are replaced](new-site-network.md#before-you-connect-the-switch).
- The open issues under [What is not ready](new-site.md#what-is-not-ready) are closed, or you know what each one means for you. The first one gives the project's own people a login on your gateway.
- The person whose addresses the gateway uses knows what it is for and whom to call.
- You have pulled both cables once, and a board's page stopped working.
