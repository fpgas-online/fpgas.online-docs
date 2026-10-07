# Adding and deploying Orange Pis

**You want to add an Orange Pi to welland, or deploy a change to how they boot, and to know why it is built
this way.**

## Adding a board

1. Cable it: a PoE port on s3300-1, and the OTG micro-USB to the hub host.
2. On the hub host, `sudo sunxi-fel --list` shows the new device with its SID,
   and `ls -l /sys/bus/usb/devices/ | grep <busnum>-` gives its USB path. The
   felboot service will already have booted it, so read its MAC from the switch
   (`ngsw … --json macs`, VLAN 22xx of its port).
3. Add it to `sunxi_boards` in
   `ansible/inventory/host_vars/fpgas.online.yml` (`switch`, `port`, `host`,
   `usb`, `model`, `mac`) and to the inventory sheet tool
   (`welland-ansible-rpi` `tools/rpi_hardware_sheet.py`: a `FPGAS_PORT_MAC`
   entry plus a `KNOWN_BOARDS` entry) so the RPi Hardware sheet names it.
   Add it to `hw_udev_files` in `welland-ansible-rpi`
   `inventory/host_vars/rpi5-new-13f59c.yml` as well — that is the source of
   truth for the hub host's [udev symlinks](orange-pi.md#udev-symlinks-on-the-hub-host), so
   without an entry the new board gets only the fallback `usb-<port>` link and
   no `sw2-pNN`, `sid-…` or `mac-…` name.
4. A different sunxi board model needs its own U-Boot build, vendored in
   `fpgas.online-setup-pi/felboot/u-boot/`, and possibly a per-MAC
   `pxelinux.cfg/01-<mac>` naming its DTB — U-Boot looks for that file first.

## Deploying and reconverging

Run from an infra checkout, against the Welland gateway:

```console
$ # main, or the PR worktree
$ cd ~/github/fpgas-online/fpgas.online-infra
$ uv run ansible-playbook -i ansible/inventory ansible/site.yml \
    --limit fpgas.online --tags fixpi
```

- There is no `pi` provisioning host to add to `--limit` any more. The armmp
  kernel is installed into the image by CI (`fixpi/tasks/sunxi-image.yml`,
  image build only). On the gateway, `fixpi/tasks/sunxi.yml` (tag `sunxi`, run
  only where `sunxi_boards` is defined) publishes the kernel, the initrd and the
  DTBs to TFTP, and writes the U-Boot PXE file. See
  [the provisioning container](netboot-update-root.md#how-the-root-is-built).
- The run goes through site.yml's "Update the Pi NFS root" play. If it changes
  the root, it bumps the NFS root generation and the whole fleet reboots.

Check the result on tweed:

```console
$ # the boot payload and the PXE file
$ ls /srv/nfs/rpi/bookworm/boot/sunxi /srv/nfs/rpi/bookworm/boot/pxelinux.cfg
$ # the packages in the root the boards use -- not the hub host
$ chroot /srv/nfs/rpi/bookworm/root dpkg -l fpgas-online-setup-pi sunxi-tools
```

That `chroot` checks the shared NFS root, which is what the five boards run. It
says nothing about the hub host: since the 2026-08-28-evening move described
below, `pi-sw2-p30` installs `fpgas-online-setup-pi` and `sunxi-tools` from the
`https://fpgas.online/apt trixie main` source on its own SD image, so check
those with a plain `dpkg -l` over ssh to that host instead.

:::{warning}
**Always PoE-cycle pi-sw2-p30 (port 30) after a converge, then the boards.**
Both halves matter. Cycling the hub host re-triggers FEL boots only for boards
that are *already sitting in FEL* — that is the runbook's "hub host
unreachable" recovery, and it is what the hardware doc measured on 2026-08-28
when `fpgas-felboot@` fired for all four boards within the hub host's 19 s
boot. A board that is already up is not in FEL: it presents the
`0525:a4a7` USB serial gadget, not `1f3a:efe8`, so the felboot udev rule never
matches it, nothing reboots it, and it keeps running its old copy of the root.
That is why the boards have to be cycled as well.
:::

:::{note}
The runbook's reason for cycling p30 first was that it was an NFS-root Pi
itself: a file the converge replaced became a `Stale file handle` on it, and
udev then dropped the felboot rule for hot-plugged boards. That rationale is
pre-addendum — p30 boots its own SD card now (see [The hub
host](#the-hub-host)) and no longer reads the NFS root at all. The instruction
survives the reason.
:::

## The hub host

`pi-sw2-p30` is a Raspberry Pi 5 Rev 1.1, 1 GB, serial `3c1fc2b41d68ae81`, eth0
`98:fe:54:13:f5:9c`, on s3300-1 port 30. Its USB tree is one Realtek RTS5411 hub
at `1-1` with four RTS5411 sub-hubs `1-1.1` to `1-1.4`, giving 16 downstream
ports; the USB-3 twin at `2-1` (0bda:0411) has nothing attached.

On the evening of 2026-08-28 it stopped being an NFS-root Pi. Its 8 GB microSD
now carries the `welland-ansible-rpi` **fleet-bootstrap-arm64** image
(Raspberry Pi OS trixie, cloud-init accounts `tim` and `ansible`, hostname
`rpi5-new-13f59c`), and the Pi 5 EEPROM is `BOOT_ORDER=0xf21` — SD first,
netboot only if the card fails. That was verified both ways: with the card in,
the bootloader fetches nothing from tweed; with netboot deliberately broken, the
card booted and both accounts logged in. tweed still hands it `10.21.2.30` and
`pi-sw2-p30` on the per-port VLAN, so nothing about the boards' addressing
changes.

:::{note}
The mapping document, written earlier the same day, still describes this host as
netbooting the shared Raspbian bookworm NFS root with `overlayroot=tmpfs`. The
evening addendum supersedes it: it is a fleet host with its own SD image now.
:::

Three things were hand-configured on that OS, to be captured by
`welland-ansible-rpi` when the host is enrolled there:

- the apt source `https://fpgas.online/apt trixie main` (key in
  `/usr/share/keyrings/fpgas-online.gpg`), with `fpgas-online-setup-pi` and
  `sunxi-tools` installed — this is what FEL-boots the Orange Pis, and it is
  proven on this OS: a PoE-cycled board was back in 72 s;
- the NetworkManager profile `netplan-eth0` with `ipv4.never-default yes` and
  `ipv6.never-default yes`, because eth0 (tweed's VLAN) has no internet and
  wlan0 on `ansells-iot` carries the default route;
- the consequence for this page: the hub-host half of the verification above no
  longer runs as the `pi` user.

Changing the EEPROM on a still-*netbooted* Pi 5 has a trap worth recording next
to the [EEPROM write protect](netboot.md#eeprom-write-protect) procedure: the
bootloader looks for `pieeprom.sig` and `pieeprom.upd` at the TFTP **root**, not
in its per-serial directory, so serving an update to exactly one Pi needs a
per-interface `tftp-root=<dir>,v22NN` in dnsmasq. The same trick with an empty
directory is how one Pi's netboot was deliberately broken for the SD-fallback
test above. On the SD-booted OS, `rpi-eeprom-config --apply` flashes directly.

## Design

The 2026-08-28 spike chose a **shared NFS root plus a second kernel** over a
dedicated Orange Pi root. The reason it is possible at all is that the Raspbian
bookworm armhf userland runs unchanged on an ARMv7 H3, leaving only the kernel,
initrd and DTB board-specific. The reason it was preferred is that the boards
then get every fleet change for free, from one image pipeline, one `pi` play,
one set of packages and one `verify-pi`. The cost is one extra kernel
package in the root (about 250 MB of modules and the one-off 30-minute
qemu-emulated `update-initramfs`), a `sunxi/` TFTP directory and one PXE file —
against a dedicated root, which would have doubled the roughly 100-minute apt
converge and forked every Pi role. An Armbian root and per-MAC `pxelinux.cfg`
files were rejected for the same reason, the latter kept as the escape hatch if
a different sunxi board ever appears.

The FEL mechanism is what makes SD-less boards bootable at all: the H3 BROM
falls into USB FEL mode on every power-up and enumerates as `1f3a:efe8`, so the
hub host's udev rule (`60-fpgas-felboot.rules`, matching that VID/PID and adding
`SYSTEMD_WANTS`) starts `fpgas-felboot@%k.service`, and `fpgas-felboot.sh` reads
`busnum`/`devnum` out of sysfs and runs `sunxi-fel --dev <bus>:<dev> uboot
u-boot-sunxi-with-spl.bin`, retrying three times. About 3 s after a PoE cycle
the board is back in FEL and is re-booted with no operator action. The unit uses
`%i` rather than `%I` deliberately: systemd unescapes `%I` and turns the USB
name `1-1.2.2` into `1/1.2.2`, found on hardware on 2026-08-28.

Raspbian ships no `u-boot-sunxi`, so the image is vendored in
`fpgas.online-setup-pi` under `felboot/u-boot/orangepi_pc_plus/`, copied
unmodified from Debian's `u-boot-sunxi_2025.01-3+deb13u1_armhf.deb`
(GPL-2.0-or-later). The README pins both hashes: sha256
`9f10a3532457b71006053028b013e7c73f86f55788872c8fba40ba1aa45f53cb` for the
559488-byte `.bin` and
`c34a1e756612a10ba3fa2abe4bdc6c0dd685cc472628879b0fe153251073c36a` for the
`.deb`, with a refresh procedure of download, `dpkg-deb -x`, copy, update the
hashes. The `orangepi_pc_plus` build runs on these PC boards because they share
the H3 and the 1 GB DRAM; the extra eMMC and wifi nodes are harmless, and it
only has to reach distro-boot.

Two details of the design drifted before it shipped, and the shipped form is
what this page documents. The spec proposed a separate `fpgas-online-felboot`
package and a `felboot@<bus:dev>.service`; what exists is
`fpgas-online-setup-pi` shipping `fpgas-felboot@<usb kernel device>.service`, so
any Pi with FEL devices on its USB is a boot host. The spec also counted four
boards; there are five, the fifth resolved on the evening the spec was written.

:::{todo}
Confirm the board variant by physical inspection. The spec, the mapping document
and the vendored U-Boot README all record the same open question: these are
1 GB H3 boards running an `orangepi_pc_plus` U-Boot and a
`sun8i-h3-orangepi-pc` device tree, and nobody has yet looked at one to say
whether it is an Orange Pi PC or a PC Plus. `sunxi_boards` records them all as
`model: orangepi-pc`.
:::
