# Deploying to a gateway

**You want to deploy fpgas.online-infra's `main` to welland's gateway, tweed, and check that it worked.** You
need a checkout of [fpgas.online-infra](https://github.com/fpgas-online/fpgas.online-infra), its automation
key, the vault password and IPv6. A deploy that changes the NFS root reboots every Pi ([Updating the NFS
root](netboot-update-root.md)); visitors use the boards at any time, so say beforehand when you deploy.
Everything here is fpgas.online-infra main, read 2026-10-07 (`README.md`, `ansible.cfg`, `ansible/ssh.cfg`,
the playbooks and roles named).

## Deploy: the whole playbook

A deploy runs the whole playbook. Scope it only with `--limit` (which host) and `-e` (a pinned value); never
`--tags` or `--skip-tags`. fpgas.online-infra issue #157 removed the tags on 2026-10-02, after a deploy that
used them left tweed out of step with `main`; an older recipe with `--tags` now runs nothing it names.

```console
$ git -C fpgas.online-infra fetch origin && git -C fpgas.online-infra switch --detach origin/main
$ export ANSIBLE_VAULT_PASSWORD_FILE=<your copy of the vault password>
$ uv run ansible-galaxy collection install -r requirements.yml
$ uv run ansible-playbook ansible/site.yml --limit fpgas.online \
    -e img_nfsroot_image=ghcr.io/fpgas-online/nfsroot@sha256:<digest>
```

`ansible.cfg` supplies the inventory and `become`; the vault holds welland's switch communities. Pin the root
image with `-e img_nfsroot_image=…` (how to choose the digest: [Updating the NFS
root](netboot-update-root.md#1-choose-the-image-and-pin-it)); without it the run pulls the rolling tag.
Ansible reaches tweed as `gw.welland.fpgas.online` over IPv6, as the `ansible` user.

The web tier alone, without the server roles or the root:

```console
$ uv run ansible-playbook ansible/web.yml --limit fpgas.online
```

`web.yml` reinstalls the `fpgas-online-site` package every run (`state: forcereinstall`) and then restarts
gunicorn, daphne and uvicorn, so the new code is served. The host's `local_settings.py`, which holds the
production settings, is created once and never overwritten.

:::{warning}
**A bad firewall file leaves the gateway with no firewall.** The `firewall` role's "Enable nftables service"
task restarts `nftables.service` on every run (`state: restarted`), and Debian's unit stops with
`nft flush ruleset`: if the new `/etc/nftables.conf` does not load, the old rules are already gone and the Pi
network is open. SSH still works either way, so it does not tell you. A change to the firewall template
needs `--check --diff` first, and the rendered file read before the real run:

```console
$ uv run ansible-playbook ansible/site.yml --limit fpgas.online --check --diff
```
:::

## Checking a deploy

```console
$ uv run ansible-playbook ansible/verify-server.yml --limit fpgas.online
$ # the Pis by address; the inventory lists none
$ uv run ansible-playbook ansible/verify-pi.yml -i 10.21.2.33,10.21.2.46, -e verify_pi_hosts=all
```

`verify-server.yml` runs every server role's own checks, then the per-port checks where `switches:` is
defined, the web tier's, and the NFS root's contents. It fails while an NFS root update lock is held.
`verify-pi.yml` checks each running Pi. Both run in full, never with tags. Compare with a run from before the
deploy: a check that failed before will fail again.

**A reinstalled host.** `ansible/ssh.cfg` gives the automation its own `known_hosts` with
`StrictHostKeyChecking accept-new` (a new host is learned, a changed key is refused) and `IdentityAgent none`
(a hung forwarded agent would otherwise stall every connection). After a deliberate reinstall, run
`refresh-known-hosts.yml` before the next `site.yml`: it removes the old key, scans the new one and pins it.

## Testing without hardware

The whole gateway can be tested with no site at all. `tests/vm/` boots a Debian VM, applies the same
`site.yml`, PXE-boots a virtual Raspberry Pi from it with the patched QEMU of
[fpgas-online/rpi-qemu](https://github.com/fpgas-online/rpi-qemu), and runs both verify playbooks. CI runs it
on every pull request and every push to `main` (`.github/workflows/vm-test.yml`); only the inventory differs
from production.
