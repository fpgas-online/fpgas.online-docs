---
type: explanation
owner: documentation maintainers
reader: a visitor who runs their own programs on a board's Pi and finds that a connection fails
review: 2027-03-17
---

# What a board can reach on the network

**Your programs on a board's Pi can reach the web, ssh servers and package repositories, and almost everything else on the internet. A few places are refused on purpose**: mail servers, public IRC servers, the site's own switches, and private addresses beyond the site's gateway. This page says what each looks like when it fails, so that you can tell it from a fault of your own. It does not cover how to log in to a board ([your own ssh client](own-ssh-client.md)). It does not cover how a site's firewall is built ([for whoever runs a site](#for-whoever-runs-a-site)).

## What works

| You run | Result |
|---|---|
| `pip install`, `git clone` over https or ssh, `apt`, `curl`, `wget` | works |
| Your own program that connects out to a web server (tcp 80 and 443) or an ssh server (tcp 22) | works |
| Any other port to the internet that is not in the next table | works |
| A name lookup | works |

IPv4 and IPv6 are treated alike. Every rule below holds for both.

## What is refused

- Mail: tcp 25, 465, 587 and 2525.
- Public IRC servers: tcp 194, 994, 6660 to 6669, 6697, 7000, 7070 and 9999.
- The site's switches, on any port.
- A private address beyond the gateway, such as `10.x.x.x`, `172.16.x.x` to `172.31.x.x`, `192.168.x.x` or an IPv6 `fc00::/7` address.

These are the site's rules for what a visitor's program may reach. The gateway treats everything beyond its uplink as the internet, and a private address has no place there. [What a visitor of your site can do](../setup/new-site-safety.md) says why a site keeps the switches out of reach.

"A private address" means every address that is never seen on the public internet, as IANA's registries list them. The gateway itself is not a private address beyond it: a board still reaches the gateway.

## What a refusal looks like

The gateway answers at once, and the answer says that nobody is listening. The program fails in a fraction of a second, with the usual message for a refused connection:

```console
$ curl example.net:25
curl: (7) Failed to connect to example.net port 25 after 60 ms: Couldn't connect to server

$ ssh -p 25 user@example.net
ssh: connect to host example.net port 25: Connection refused
```

```pycon
>>> socket.create_connection(("example.net", 25))
ConnectionRefusedError: [Errno 111] Connection refused
```

The wording of `curl` differs between versions; the number `(7)` and the quick failure are the same. The lines above are from a welland board on 27 Dec 2026, with curl 7.88.1 ([the record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8117893132)). curl's "after 60 ms" is one example, from that run.

`ping` to a refused address gets an answer from the gateway at once:

```console
$ ping -c 1 192.168.1.1
From 10.0.0.1 icmp_seq=1 Destination Port Unreachable
```

The address after `From` is your board's gateway; yours will differ.

A timeout is something else. A program that waits for tens of seconds and then gives up has not been refused by the gateway. The other end is down, or its network drops your packets. Try the same address from your own machine to tell which. If the address is another board's Pi, a timeout can also mean the site does not let one board's Pi reach another's.

A name that does not resolve fails at once instead, with its own message: curl says `(6) Could not resolve host`, and ssh `Could not resolve hostname` ([the record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8117893132)).

## The block list goes by port

The refusal looks at the port and the address, not at what you send. Mail through a web service's https API passes, because it is https. A mail relay on a port that is not in the table passes too. If a program of yours needs a refused port, use the same service over https, or on a port that is not refused.

## If you need something that is refused

Ask whoever runs the site. For welland and ps1, open an issue in [fpgas-online/fpgas.online-infra](https://github.com/fpgas-online/fpgas.online-infra/issues) and say what you tried to reach, on which port, and why.

## For whoever runs a site

The gateway's firewall refuses these in its forward path, IPv4 and IPv6, before it accepts anything else. Each refusal is counted. Those to the switches, mail and IRC are also logged, at a limited rate.

The [firewall role's README](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/firewall/README.md) is the one description of the rules. Start with its sections [The uplink counts as the internet](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/firewall/README.md#the-uplink-counts-as-the-internet) and [the block list](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/firewall/README.md#tims-block-list), then its [Variables](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/firewall/README.md#variables) table. A site changes its rules in its inventory:

| To change | Variable | Where it is set |
|---|---|---|
| The switches' networks | `switch_management_networks` | The site's `host_vars`; a site with `switches:` must set it |
| The mail and IRC ports | `firewall_board_blocked_ports` | The role's [defaults](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/firewall/defaults/main.yml) |
| A block inside the private networks that is reachable on the internet | `firewall_private_exceptions` | The role's defaults; they come from IANA's registries |

`firewall_private_networks` is not for an inventory to set: a test checks it against the registries. The page [Outbound, from the gateway and the Pis](../setup/upstream-gateway/outbound.md#the-pis) says what the site's own network must allow for this to work. [What a visitor of your site can do](../setup/new-site-safety.md) says why a site wants it.
