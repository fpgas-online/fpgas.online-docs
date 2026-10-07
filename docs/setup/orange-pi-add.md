# Adding or moving an Orange Pi, and deploying

**You want to add an Orange Pi PC to welland, move one to another port, or deploy a change to how they
boot.** You need the fpgas.online-infra checkout and a login on the hub host. From fpgas.online-infra main,
read 2026-10-07 (`sunxi_boards` in `host_vars/fpgas.online.yml` and its comment, `verify-pi.yml`).

## Add or move a board

A board is a row in `sunxi_boards`: its identity (`hat_uuid`, `mac`) and where it is plugged in (`switch`,
`port`, `usb`, `host`). `verify-pi.yml` checks that the board answering on each port carries its row's HAT
UUID, so a board moved without its row being changed fails the check until the row is.

1. Fit its Digilent Pmod HAT, cable its Ethernet to a free access port on switch 2 and its OTG cable to the
   hub host, `pi-sw2-p30`, and power it.
2. Read where it landed: on the hub host, the new marker in `/run/fpgas-felboot/` is its USB path. The
   inventory's own rows were read this way: PoE-cycling a port and watching which marker was rewritten.
3. Read its identity once it is up: its MAC from the gateway's neighbour table for `10.21.2.<port>`, and its
   HAT UUID from the HAT's ID EEPROM. (Reading the EEPROM on the board itself needs `/dev/i2c-1`, which the
   boards lacked on 6 October 2026: fpgas.online-infra issue #200.)
4. Add or change its row in `sunxi_boards` with a pull request to fpgas.online-infra, then deploy.

## Deploying

A change to the Orange Pi boot (the kernel, the device trees, the U-Boot configuration) reaches them by the
ordinary whole-playbook deploy of the welland gateway, scoped only with `--limit` and `-e`, never with tags
([Deploying to a gateway](gateway-deploy.md)): the gateway's `sunxi.yml` publishes the kernel, initrd and
device trees from the root to TFTP `sunxi/`. A change to the kernel itself comes in a new root image
([Updating the NFS root](netboot-update-root.md)), and the boards reboot into it by their watchdog.
