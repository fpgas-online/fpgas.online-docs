% This page is copied from https://github.com/fpgas-online/fpgas.online-infra/blob/main/docs/gateway.md
% by tools/sync_repos.py. Do not edit it here: change it in infra.

# The gateway host

**You want to know what a site's gateway runs, which Ansible role puts each part there, and which page to use
to deploy, rebuild or certify one.**

Each site has one x86 gateway, and it is everything at the site that is not a Pi. The gateway serves the boot chain,
exports the NFS root, is the firewall for the Pi network, and runs the web tier. fpgas.online-infra deploys
welland's ([The welland gateway](../sites/welland-gateway.md)). The ps1 site
operator runs ps1's own install, which fpgas.online-infra does not deploy as it stands ([The ps1 gateway and
switch](../sites/ps1-gateway.md)).

## The tasks

(deploying)=
- [Deploying to a gateway](gateway/deploy.md): the whole playbook, and checking it after.

(checking-and-reconnecting)=
- [Checking and reconnecting](gateway/deploy.md#4-check): `verify-server.yml`, `verify-pi.yml`, a
  reinstalled host's new key.

(the-tags-do-not-match-the-role-names)=
- Tags: the playbooks have none, and a deploy runs the whole playbook ([Deploying to a gateway](gateway/deploy.md)).

(rebuilding-from-scratch)=
- [Rebuilding a gateway from bare metal](gateway/rebuild.md).

(web-topology-at-welland)=
- [Certificates and the web at welland](gateway/certificates.md).

(testing-without-hardware)=
- [Testing without hardware](gateway/deploy.md#testing-without-hardware): the VM test.

- [Services, one by one](gateway/services.md): what each role installs and which setting matters.

<a id="sources"></a>


## Hosts

Ansible names the gateways after their public names: inventory host `fpgas.online` is tweed, and
`ps1.fpgas.online` is the ps1 gateway.

| Group | Members | Play |
|---|---|---|
| `nbp` | `fpgas.online`, `ps1.fpgas.online` | the server plays and the NFS root update, `site.yml` |
| `pig` | `fpgas.online`, `ps1.fpgas.online` | the web tier, `web.yml` (imported by `site.yml`) |
| `uhubctl` | none | USB hub power control; its only member stopped resolving in 2026-08 and was retired on 2026-09-04 |

(the-old-onpi-group)=
A gateway built before 2026-09-03 may still have a `piroot` account, whose login shell gave root inside the NFS root. The
`operators` role deletes the account, its sudoers file and its shell.

The group membership is what Ansible acts on. With the `uhubctl` group empty, that role runs on no gateway.

## What runs on the gateway

In the order `site.yml` applies the roles.

**Network and logins** (`nbp`):

- `apt_client`, then `netif`: the two NICs named `eth-local` and `eth-uplink` by MAC-matched systemd `.link`
  files (one reboot if a NIC still has its installer name).
- `automation_user` (where enabled), `operators`, `jump`, `sshd`: the `ansible` account, the operators'
  accounts keyed from their GitHub keys, the restricted `pi` jump account, and key-only SSH
  ([Accounts and logins](access.md)).
- `lldp`: `lldpd`, so the cabling to the switches can be read rather than assumed.
- `firewall`: `nftables.service`, the whole Pi isolation policy, and IPv4 and IPv6 forwarding.
- `vlan_ports` and `switch_vlans`, only where `switches:` is defined (welland): one VLAN interface per switch
  port, and the switches' VLANs ([Converging the switches](network/switches.md)).

**Boot and storage** (`nbp`):

- `nfs`: `nfs-kernel-server`, exporting the root read-only to the Pi network.
- `apt_cache`: the site's package cache, where enabled.
- `pxe`: `dnsmasq` (DHCP, DNS, TFTP, with `bind-dynamic` and the lease file at an absolute path) and `chrony` (its task "Install chrony (LAN NTP server)")
  (NTP for the Pis: the only time server they are given) ([Netboot and the NFS root](netboot.md)).
- `netconsole`: the receiver for the Pis' kernel logs, which each Pi sends over UDP while it boots
  ([When a Pi does not boot](netboot/not-booting.md)).

**Web tier** (`pig`, `web.yml`):

- `server_user`: the account the site runs as.
- `site`: nginx, the Django site (`fpgas-online-site`) under gunicorn, daphne and uvicorn, redis, certbot,
  and the PoE control's switch settings ([Power-cycling a board](network/power-cycle.md)).
- `wssh`: the browser terminal. `stream_server`: nginx-rtmp, taking the Pis' camera streams and serving them
  as HLS.
- `mqtt` (where `fleet_broker`), `webrtc` (where `webrtc_additional_hosts`), `ttsite` (where `tt_boards`: the
  Tiny Tapeout site, [The Tiny Tapeout stack](tinytapeout.md)).

**The NFS root update** (`nbp`): `ssh_key_fetch` (the operators' GitHub keys for the root),
`nfsroot_generation` (the update lock), `img` (the CI-built root image), `apt_cache`, `fixpi` (the site layer),
then `nfsroot_generation` again (publish the new generation) ([Updating the NFS
root](netboot/update-root.md)).

**After the root** (`nbp`, the last two plays): `fleet_watchdog`, where `switches:` is defined. It power-cycles a
port whose board was up and did not come back ([its README](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/fleet_watchdog/README.md)). Then
`gateway_api` installs the gateway's HTTP service for a web server on another machine, off unless `gateway_api_enabled`
([its README](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/gateway_api/README.md)).

The Django application is [The web application](webapp.md).

```{toctree}
:hidden:

Deploying a gateway <gateway/deploy>
Rebuilding a gateway <gateway/rebuild>
Certificates at welland <gateway/certificates>
Services <gateway/services>
```
