# Orange Pi H3 hosts

**You want to know how welland's Orange Pi boards boot, and which is where; to read one's console, recover
one or add one, use the pages listed under [The tasks](#the-tasks).** Five Orange Pi PC boards (Allwinner H3, ARMv7) sit on the Welland rack and boot
the *same* NFS root as the Raspberry Pis: the Raspbian bookworm armhf userland
runs unchanged on an H3, so only the kernel, initrd and DTB are board-specific.
They have no SD or eMMC, so each one powers up in the Allwinner BROM's USB FEL
mode and is loaded with U-Boot over its OTG cable by a hub host, `pi-sw2-p30`,
which is also where its console lands: the same cable carries a USB serial
gadget once Linux is running.

## The tasks

(reading-a-console)=
- [Reading a console and checking a board](orange-pi-console.md).

(verifying)=
- [Verifying](orange-pi-console.md#verifying).

(recovery)=
- [Recovering a board, and the known failures](orange-pi-recover.md).

(known-issues)=
- [Known issues](orange-pi-recover.md#known-issues).

(adding-a-board)=
- [Adding a board, deploying, the hub host and the design](orange-pi-setup.md).

(deploying-and-reconverging)=
- [Deploying and reconverging](orange-pi-setup.md#deploying-and-reconverging).

(the-hub-host)=
- [The hub host](orange-pi-setup.md#the-hub-host).

(design)=
- [Design](orange-pi-setup.md#design).

```{toctree}
:hidden:

Console and checking <orange-pi-console>
Recovering <orange-pi-recover>
Adding and deploying <orange-pi-setup>
```

## How it works

The boards have no SD or eMMC, so on power-up the Allwinner BROM waits in USB
FEL mode (`1f3a:efe8`). Their OTG cables go to the hub host **pi-sw2-p30**,
whose `fpgas-online-setup-pi` package ships a udev rule that starts
`fpgas-felboot@<usb-device>.service`. That service loads U-Boot into the board
with `sunxi-fel`, and U-Boot's distro-boot takes over from there: it DHCPs, and
the per-port VLAN scheme hands it `pi-sw2-p<port>` / `10.21.2.<port>` exactly as
it would a Pi. It then fetches `pxelinux.cfg/default-arm-sunxi` plus
`sunxi/{vmlinuz,initrd.img,dtbs/…}` from tweed's TFTP root and boots the [shared
Pi NFS root](netboot.md#the-nfs-root-is-shared-and-read-only) with the Debian
`armmp` kernel that `fixpi/tasks/sunxi.yml` bakes into it.

U-Boot looks for `pxelinux.cfg/01-<mac>` first, then the IP-hex names, then
`default-arm-sunxi`, `default-arm` and `default` — so a different sunxi board
model can be given its own file without disturbing these five. The one
`fixpi` templates is short:

```jinja
default sunxi
timeout 10

label sunxi
  kernel sunxi/vmlinuz
  initrd sunxi/initrd.img
  fdt sunxi/dtbs/{{ sunxi_default_dtb }}
  append root=/dev/nfs nfsroot={{ eth_local_address }}:{{ nfs_root }}/root,nfsvers=3,tcp ro ip=dhcp rootwait consoleblank=0 overlayroot=tmpfs console=ttyS0,115200 systemd.log_level=debug systemd.log_target=kmsg log_buf_len=1M printk.devkmsg=on
```

`sunxi_default_dtb` is `sun8i-h3-orangepi-pc.dtb`. There is no `netconsole=` on
that append line, unlike the Pi [kernel command
line](netboot.md#the-kernel-command-line): `dwmac-sun8i` is an initramfs module,
so built-in netconsole has no interface to bind to on sunxi. `console=ttyS0` is
the H3's UART0 3-pin debug header, which is not wired on the rack, and
`console=ttyGS0` would be inert because `CONFIG_U_SERIAL_CONSOLE` is unset in
both Debian's `armmp` kernel and every Raspbian kernel in the root — which is
why the usable console is fed from userspace instead.

`fixpi/tasks/sunxi.yml` is the whole root-side story, and every task in it is
guarded by `when: sunxi_boards is defined` so no other site is touched. It adds
a Debian bookworm armhf apt source to the root pinned so that only
`linux-image-*-armmp` and `linux-base` may come from it, installs
`linux-image-armmp` into the root through `chroot-mount-pi-fs.bash`, and copies
`vmlinuz-*-armmp` and `initrd.img-*-armmp` into `<tftp_root>/sunxi/` and the
three `sun8i-h3-orangepi-{pc,pc-plus,one}.dtb` files into
`<tftp_root>/sunxi/dtbs/`, which is where the `fdt` line above looks for them.
The install is safe for the Pi fleet: Raspbian's `z50-raspi-firmware` kernel
hook prints "Unsupported kernel version (6.1.0-50-armmp) - skipping setup" and leaves
`/boot/firmware` untouched (verified 2026-08-28 in the spike).

The boards are declared in `sunxi_boards` in
`ansible/inventory/host_vars/fpgas.online.yml`, one mapping per board with
`switch`, `port`, `host`, `usb`, `model` and `mac` keys — the same five rows as
the mapping table below, all `model: orangepi-pc` and all `host: pi-sw2-p30`.

## Board mapping

Established 2026-08-28, two ways: by switching each candidate PoE port off for
25 s and watching which FEL device vanished from the hub host's USB tree, and by
FEL-booting U-Boot on each board and reading the MAC the switch learned. Both
methods agreed for all four boards then known; `1/g22` was resolved the same
evening when its OTG cable turned up on hub port `1-1.3.2` and felboot picked it
up as `pi-sw2-p22`.

All five are Allwinner H3 (`sunxi-fel ver` reports `soc=0x1680`) and all five
run the `orangepi_pc_plus` U-Boot build with DRAM init OK.

| Hub port (sysfs) | Switch port (s3300-1 = "sw2") | VLAN | IP / hostname (per-port scheme) | MAC (U-Boot, derived from SID) | SID (`sunxi-fel sid`) |
| --- | --- | --- | --- | --- | --- |
| 1-1.2.2 | 1/g20 | 2220 | 10.21.2.20 `pi-sw2-p20` | 02:81:bf:f6:b7:99 | 02c00181:34304620:79058814:541b0614 |
| 1-1.3.1 | 1/g21 | 2221 | 10.21.2.21 `pi-sw2-p21` | 02:81:31:f4:6e:48 | 02c00081:35b04620:79058814:502c0194 |
| 1-1.3.2 | 1/g22 | 2222 | 10.21.2.22 `pi-sw2-p22` | 02:81:2e:b7:a3:4e | 02c00081:35d04620:79058814:401c0a94 |
| 1-1.2.3 | 1/g23 | 2223 | 10.21.2.23 `pi-sw2-p23` | 02:81:1f:e1:45:1d | 02c00181:34504620:79058814:40260714 |
| 1-1.2.4 | 1/g24 | 2224 | 10.21.2.24 `pi-sw2-p24` | 02:81:f5:c0:a6:10 | 02c00081:35e04620:79058814:48230714 |

- Power comes from PoE on s3300-1 through a splitter: 1.1–1.2 W while idle in
  FEL, about 1.5 W with U-Boot running. The micro-USB OTG cable does **not**
  power them — cutting PoE made the USB device disappear within seconds, which
  is why the fleet's ordinary PoE-cycle recovery works unchanged here.
- Link speed once U-Boot is up is 100 Mbit/s, the H3's internal fast-ethernet
  PHY.
- The exact board variant (OPi PC, PC Plus or One) still needs a physical check.
  Both U-Boot's `orangepi_pc_plus` build and the `sun8i-h3-orangepi-pc` DT run;
  the boards report `Memory: 992 MB`, so they are not 512 MB "One" boards, and
  the kernel log — SY8106A regulator present, RAM size — will narrow the rest
  down.

One other device hangs off the hub, and it is worth knowing it is useless:

| Hub port | Device | Notes |
| --- | --- | --- |
| 1-1.1.4 | Prolific PL2303 USB-serial (067b:2303) → `/dev/ttyUSB0` | Received **nothing** at 115200 8N1 while each of the four boards ran U-Boot, so it is not wired to any of their UART0 headers (or is wired TX/RX-swapped). |

:::{todo}
[Welland](../sites/welland-boards.md) does not list these five boards
in any of its host tables. They are on s3300-1 ports 20 to 24 per `sunxi_boards`
and the mapping above; the site page should gain an Orange Pi section for them.
:::

### udev symlinks on the hub host

Recorded 2026-08-28. `/etc/udev/rules.d/70-fpgas-opi-ports.rules` on the hub
host (source of truth: `welland-ansible-rpi`
`inventory/host_vars/rpi5-new-13f59c.yml`, `hw_udev_files`) names each FEL
device by everything known about it. The links exist only while a board sits in
FEL — that is, from power-on until `fpgas-felboot@` loads U-Boot — so they are
the handle for anything that has to talk to a board *before* it boots.

| Hub port | `/dev/fpgas/opi/…` symlinks (all → `/dev/bus/usb/001/NNN`) |
| --- | --- |
| 1-1.2.2 | `sw2-p20`, `usb-1-1.2.2`, `sid-02c00181-34304620-79058814-541b0614`, `mac-02-81-bf-f6-b7-99` |
| 1-1.3.1 | `sw2-p21`, `usb-1-1.3.1`, `sid-02c00081-35b04620-79058814-502c0194`, `mac-02-81-31-f4-6e-48` |
| 1-1.3.2 | `sw2-p22`, `usb-1-1.3.2`, `sid-02c00081-35d04620-79058814-401c0a94`, `mac-02-81-2e-b7-a3-4e` |
| 1-1.2.3 | `sw2-p23`, `usb-1-1.2.3`, `sid-02c00181-34504620-79058814-40260714`, `mac-02-81-1f-e1-45-1d` |
| 1-1.2.4 | `sw2-p24`, `usb-1-1.2.4`, `sid-02c00081-35e04620-79058814-48230714`, `mac-02-81-f5-c0-a6-10` |
| any other | `usb-<port>` (`FPGAS_SWITCH_PORT=unknown`) |
| 1-1.1.4 (PL2303) | `/dev/fpgas/serial/hub-1-1.1.4` → `ttyUSB0` |

`udevadm info` on the device also carries `FPGAS_SWITCH_PORT=sw2-pNN`. Verified
by masking p24's felboot instance, holding it in FEL and reading the links.

:::{todo}
Record the phantom-PoE lesson from the same mapping work on
[Network](network-power-cycle.md) or [Welland](../sites/welland.md), where
an operator reading a port would find it: s3300-1 port `1/g16` has nothing
connected, yet the switch reported it `delivering` 1.1–1.4 W for days
(2026-08-28). A PoE off/on cleared the reading to `searching` and 0 mW, so it
was a stale PoE-controller reading. Cycle a port before believing a small
phantom load. Neither page says this today.
:::

## Sources

fpgas.online-infra, `main`:

- [`docs/superpowers/runbooks/2026-08-28-orange-pi-netboot.md`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/docs/superpowers/runbooks/2026-08-28-orange-pi-netboot.md)
  — how the boot works, the converge command and its tags, reading a console on
  the hub host, the verify invocation, PoE recovery, adding a board, the
  1-in-4 cold-boot flake, and the 2026-08-28-evening hub-host addendum.
- [`docs/hardware/2026-08-28-orange-pi-h3-boards.md`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/docs/hardware/2026-08-28-orange-pi-h3-boards.md)
  — the port/USB/MAC/SID mapping and how it was established, the hub host's USB
  tree, the PL2303, the udev symlink scheme, the USB gadget console and the
  no-host-attached measurements, the slow-first-boot flake, the 2026-08-28
  deployment result, and the 2026-09-02 audio codec Oops and mid-uptime deaths.
- [`docs/superpowers/specs/2026-08-28-orange-pi-netboot-design.md`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/docs/superpowers/specs/2026-08-28-orange-pi-netboot-design.md)
  — the shared-root decision and what it was weighed against, the FEL answer,
  the inert `netconsole=` and `console=ttyGS0` findings, the `ifupdown-pre`
  wait, and the open PC-versus-PC-Plus question.
- [`ansible/roles/fixpi/tasks/sunxi.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/fixpi/tasks/sunxi.yml)
  — the pinned Debian armhf source, the `creates`-guarded kernel install, the
  `sunxi/` TFTP publish, the three DTBs, and the audio blacklist file.
- [`ansible/roles/fixpi/templates/boot/default-arm-sunxi.j2`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/fixpi/templates/boot/default-arm-sunxi.j2)
  — the U-Boot distro-boot PXE config, its lookup order and its append line.
- [`ansible/inventory/host_vars/fpgas.online.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/inventory/host_vars/fpgas.online.yml)
  — `sunxi_kernel_package`, `sunxi_default_dtb` and the five `sunxi_boards`
  entries.

fpgas.online-setup-pi, `main`:

- [`felboot/60-fpgas-felboot.rules`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/felboot/60-fpgas-felboot.rules)
  — the `1f3a:efe8` match and the `SYSTEMD_WANTS` instance name.
- [`felboot/fpgas-felboot@.service`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/felboot/fpgas-felboot@.service)
  — `StopWhenUnneeded`, and `%i` rather than `%I`.
- [`felboot/fpgas-felboot.sh`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/felboot/fpgas-felboot.sh)
  — the sysfs `busnum`/`devnum` lookup, the three retries, and the
  `/run/fpgas-felboot` markers.
- [`felboot/u-boot/README.md`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/felboot/u-boot/README.md)
  — the vendored image provenance, both SHA256 pins, and the refresh procedure.
