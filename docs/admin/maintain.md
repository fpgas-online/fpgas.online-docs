---
type: landing
owner: documentation maintainers
reader: someone who keeps a site running
review: 2027-06-01
---

# How to maintain it

## Something is wrong

- [When something does not work](when-it-does-not-work.md): from what a visitor says to the first thing to look at.
- [Power-cycling a board](../setup/network/power-cycle.md): switch a Pi off and on again at its switch port.
- [When a Pi does not boot](../setup/netboot/not-booting.md): find where its start stops.
- [Orange Pi H3 hosts](../setup/orange-pi.md): the hosts that boot over USB, and bringing one back.

## Keep it up to date

- [Deploying to a gateway](../setup/gateway/deploy.md): put a change onto the gateway, and check it.
- [Updating the NFS root](../setup/netboot/update-root.md): give every Pi a newer root, and go back.
- [Certificates and the web at welland](../setup/gateway/certificates.md): check, renew or add a certificate.
- [Bootloader EEPROM: upgrade and lock](../setup/bootloader-eeprom.md): check, upgrade and lock a host's bootloader.

## Who may log in, and what a host carries

- [Accounts and logins at welland](../setup/access.md): who may log in, where, and with which keys.
- [fpgas-verify: checking an FPGA board from its Raspberry Pi](../verify/fpgas-verify.md): check the board on a host, and read the result.

```{toctree}
:hidden:

when-it-does-not-work
../setup/access
../setup/bootloader-eeprom
../setup/orange-pi
```
