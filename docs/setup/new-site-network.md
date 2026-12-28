---
type: reference
owner: documentation maintainers
reader: someone who asks for a network for their own site, and the person who runs that network
review: 2026-11-10
---

# What to ask your network for

This page lists what an fpgas.online site needs from the network around it. It is for you and the person who runs that network. What to buy is on [What you need to set up your own fpgas.online site](new-site.md).

A site is FPGA boards that anybody can use from a web page. A PC called the gateway is the only way in. Behind it, a switch connects a Raspberry Pi for each board.

```{image} new-site-figure/smallest-site.svg
:alt: A separate network, the gateway PC, the PoE switch, and three Raspberry Pis, each with an FPGA board and one cable to the switch
:class: only-light
```

```{image} new-site-figure/smallest-site-dark.svg
:alt: A separate network, the gateway PC, the PoE switch, and three Raspberry Pis, each with an FPGA board and one cable to the switch
:class: only-dark
```

## Two facts to start with

- **Visitors need no login.** Anybody who opens a board's page [has a terminal on its Pi](webapp.md), with full rights on that Pi. What they change in its system is gone when the Pi restarts. What they write to the FPGA board's own memory stays.
- **The gateway needs a network of its own.** Strangers run their own programs on the Pis behind it. Ask for a separate network for the gateway, with no way from it to your own machines.

[What a visitor of your site can do](new-site-safety.md) has the rest: what they reach, and how you stop it.

## What to ask for

Each row is one thing to ask for. [What a site needs from its upstream network](upstream-gateway.md) has every port and address.

| Ask for | Detail |
|---|---|
| A separate network | For the gateway and for the management of the switch, and nothing else. |
| A fixed IPv4 address for the gateway | It must not change. It can be public, or private behind a router. |
| A fixed IPv6 address for the gateway | A global one. It is also the address that the prefix below is routed to. |
| An IPv6 prefix, a /56 | Required: the Ansible playbook that sets up the gateway stops without one. It must not change, and it is [routed to the gateway](upstream-gateway/ipv6-dns.md#ipv6). The gateway uses one /64 of it, and each switch another. |
| A public name | One DNS name for the site, and a second one if it has Tiny Tapeout pages. Each points to the public IPv4 address and to the gateway's IPv6 address. |
| Ports from the internet to the gateway | TCP 80 and 443 for the web pages, over IPv4 and IPv6. |
| More ports, if you want what they give | TCP and UDP 8189 for a [camera picture with less delay](upstream-gateway/ipv4.md#inbound-ipv4). One TCP port for each Pi, so that visitors can use their own `ssh`. |
| The way out to the internet | Web, time, and DNS to `8.8.8.8`. The gateway downloads its packages and the Pis' system, which is several gigabytes. |
| The addresses `10.21.0.0` to `10.21.255.255` | The site uses them for its Pis. Your network must not use them too. |
| A management address for the switch | In the same separate network as the gateway, and never reachable from the internet. If the gateway's address is public, give the switch a private one that the gateway can reach. The gateway sets the VLANs and the power of the ports through it. |

The gateway gets its certificates from Let's Encrypt by itself, through port 80. The names and the port must work before the first run.

## Before you connect the switch

- **Keep its management out of VLAN 1 and out of the VLAN of the gateway's own port on the switch.** Give the management, and the port with its cable, a VLAN of their own, or the gateway gives addresses to the network around it. The gateway answers DHCP on the untagged frames of its port ([`ports.conf.j2`, lines 39-40](https://github.com/fpgas-online/fpgas.online-infra/blob/c12f3440ac1ea9a0a1cd8df1a0f576b93761e5be/ansible/roles/pxe/templates/ports.conf.j2#L39-L40)). At welland that port is untagged in the site's shared VLAN and tagged in each board's own VLAN ([the switch read, on docs issue 254](https://github.com/fpgas-online/fpgas.online-docs/issues/254)). VLAN 1 carries nothing there, by the same read of 22 Dec 2026.
- **Replace its factory passwords and SNMP communities.** Anybody who knows them and reaches that address controls every port.
