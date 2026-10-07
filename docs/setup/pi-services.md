# Services and boot settings on a Pi host

**You want to know which systemd units run on every fleet Pi and what the boot files set, to understand or
change one.** What is installed is on [What runs on a Pi host](pi.md).

## Services

One row per unit that ends up in the shared root. "Enabled by `onpi`?" means
the current include chain in `onpi/tasks/main.yml`, which is `apt.yml`,
`nonfs.yml`, `tt.yml`, `fleet.yml`, `tftpd.yml`, `tweeks.yml`,
`fpga_verify.yml`, `stale_root.yml` — and nothing else. The old `sshkeys.yml`
is gone, because the image carries no keys.

| Unit | Installed by | Purpose | Enabled by `onpi`? |
| --- | --- | --- | --- |
| `fpgas-tt.service` | `fpgas-online-tt` | Runs `fpgas-tt --device /dev/ttboard --boards /etc/fpgas-online/tt-boards.yaml` as the `pi` user with the `dialout` group, restarting always. | Yes, by `tt.yml`, but only when the site defines `tt_boards`. |
| `fpgas-cam.service` | `fpgas-online-cam` | Runs `/usr/local/bin/fpgas-gst-libcam.sh`, restarting always, after `network-online.target`. | No — the `cam/pi` role enables it, not `onpi`. |
| `fpgas-usb-console.service` | `fpgas-online-setup-pi` | `dmesg --follow` onto `/dev/ttyGS0`, so a laptop on the USB-C port gets the kernel log replayed from the start of boot. | Not enabled; `70-fpgas-usb-console.rules` starts it when `ttyGS0` appears. |
| `serial-getty@ttyGS1.service` | systemd (pulled in by the usb-console udev rule) | The login console on the second gadget port. Separate from `ttyGS0` because `agetty` flushes its tty on start, which would drop queued log data. | Not enabled; udev-started. |
| `fpgas-usb-console-log@.service` | `fpgas-online-setup-pi` | Host side only: captures an attached board's log port to `/var/log/fpgas-usb-console/`, from the first byte, because the board's ring buffer wraps within minutes under debug logging. | Not enabled; `71-fpgas-usb-console-host.rules` starts one instance per matching `ttyACM*`. |
| `fpgas-felboot@.service` | `fpgas-online-setup-pi` | Host side only: runs `sunxi-fel uboot` against an Allwinner board that enumerated in BROM FEL mode on this Pi's USB, so a PoE-cycled Orange Pi netboots without an operator. | Not enabled; `60-fpgas-felboot.rules` starts it on `1f3a:efe8`. |
| `lldpd.service` | Debian `lldpd` | The LLDP advertisement described above. | Package default. |
| `atftpd.socket`, `atftpd.service` | Debian `atftpd` | TFTP on the Pi. `tftpd.yml` rewrites `ListenDatagram=` and `--port` to `tftpd_port`. | Package default; `onpi` only changes the port. |
| `ssh.service` | Debian `openssh-server` | Remote access. `fpgas-online-setup-pi` adds an `/etc/ssh/sshd_config.d/` drop-in. | Image default. |
| `fpgas-hostname-hosts.service` | `fixpi` role | Appends the DHCP-assigned hostname to `/etc/hosts` on boot, so `sudo`'s per-invocation `getaddrinfo()` of the machine name is instant instead of stalling on DNS. | Not `onpi` — `fixpi` enables it by planting the `multi-user.target.wants` symlink directly in the root. |
| `systemd-timesyncd.service` | Debian systemd | NTP, with a `fixpi`-written drop-in pointing it at the gateway. The drop-in is needed because "Pis have no internet and timesyncd does not reliably consume the DHCP ntp-server option under dhcpcd", so without it every Pi's clock sits on the fake-hwclock date. | Image default; `onpi` does not touch it. |
| `fpgas-pistat-ssh.service` | `fpgas-online-setup-pi` | One-shot `curl` to `https://${pistat_host}/pistat/stat/%l/ssh/`, bound to `ssh.service`. | Shipped in the deb, not enabled by any included task. |
| `fpgas-pistat-cam.service` | `fpgas-online-setup-pi` | The same for `/cam/`, but ordered after `cam.target` and bound to `cam.service` — neither exists, the camera unit having been renamed `fpgas-cam.service`. | Shipped in the deb, not enabled by any included task. |
| `fpgas-pistat-info.service` | `fpgas-online-setup-pi` | Reports the device-tree model string, so the server knows which Pi model answered on that port. | Shipped in the deb, not enabled by any included task. |
| `fpgas-pistat-shutdown.service` | `fpgas-online-setup-pi` | `RemainAfterExit` unit whose `ExecStop` reports `/shutdown/` on the way down. | Shipped in the deb, not enabled by any included task. |
| `fpgas-arty-here.service` | `fpgas-online-setup-pi` | Meant to report whether an Arty is attached, but its `ExecStart` is `/usr/local/bin/arty_here.sh` and the deb installs the script as `fpgas-arty-here.sh` — which in turn calls `/usr/local/bin/arty_here.exp`, installed as `fpgas-arty-here.exp`. | Shipped in the deb, not enabled by any included task — and would not run if it were. |
| `fpgas-arty-wire.service` | `fpgas-online-setup-pi` | Meant to check the Pi-to-Arty wiring. `ExecStart` is `/usr/local/bin/arty_wire.sh` against an installed `fpgas-arty-wire.sh`, and it orders `After=arty_here.target`, a target that does not exist. | Shipped in the deb, not enabled by any included task — and would not run if it were. |
| `fpgas-arty-blink.service` | `fpgas-online-setup-pi` | Meant to run the Arty counter demo from `/home/pi/Demos/counter_test`. `ExecStart` is `/usr/local/bin/arty_blink.sh` against an installed `fpgas-arty-blink.sh`, and it orders `After=arty_wire.target`, also nonexistent. | Shipped in the deb, not enabled by any included task — and would not run if it were. |

:::{todo}
The `fpgas-pistat-*` and `fpgas-arty-*` families are shipped in
`fpgas-online-setup-pi` but enabled by nothing. The role files that used to
enable them — `onpi/tasks/pistat.yml`, `arty_here.yml`, `arty_wire.yml`,
`arty_blink.yml` — still exist in the infra repo, still copy or template the
units under their **old** names (`pistat_ssh.service`, `arty_here.service`)
into `/etc/systemd/system/`, and are not in `onpi/tasks/main.yml`'s include
list. So status reporting for the per-port fleet may not be wired up at all on
the current roots: nothing reports SSH-ready, camera-ready, model or shutdown,
and no Arty presence check runs.

Enabling them is not a one-line fix for the Arty three. Their unit bodies were
never updated when the package took over installation, so all three would fail
with **203/EXEC**: each `ExecStart` names the pre-package script path
(`/usr/local/bin/arty_here.sh`) while `nfpm.yaml` installs `fpgas-arty-here.sh`,
and there is no postinstall script or compatibility symlink in the deb to
bridge the two. `arty_here.sh` has the same problem one level down — it calls
`/usr/local/bin/arty_here.exp`, installed as `fpgas-arty-here.exp`. On top of
that, `arty_wire` and `arty_blink` order themselves after `arty_here.target`
and `arty_wire.target`, targets that do not exist anywhere in the package. The
unit bodies need the `fpgas-` names and those two `After=` targets removed
before enabling them would achieve anything.

The four pistat units do **not** share the path problem: their `ExecStart`
lines invoke `/usr/bin/curl` (and `/usr/bin/bash` in the `info` case) directly,
so enabling them is sufficient. `fpgas-pistat-cam.service` would still be inert,
because it is bound to `cam.service`, which was renamed `fpgas-cam.service`.

Decide whether the pistat path is still wanted; if it is, fix the unit bodies
in `fpgas.online-setup-pi`, add an include that enables the `fpgas-`-prefixed
units, and delete the four orphaned task files either way.
:::

Two smaller oddities in the same package. The `pistat-scripts/` Python files
are installed onto the Pi as `/usr/local/bin/fpgas-pistat-*.py`, but they are
server-side code: `send.py` imports `channels.layers`, `send_stat.py` is a
dnsmasq `--dhcp-script` and both it and `send_ncc.py` carry the shebang
`#!/srv/www/pib/venv/bin/python3`, a path that does not exist on a Pi. And the
`.link` files that name the two Ethernet interfaces `eth-uplink` and
`eth-fpga` come from this package too — they are covered under
[interface naming](network.md#interface-naming-on-the-pi).

## Boot-time configuration

The firmware reads `config.txt` and `cmdline.txt` from the TFTP root, which is
served read-only. That is what makes these settings hold: they are re-applied
on every boot, so a user with root can change the running kernel's behaviour
for the life of a session but never across a reboot. The `fixpi` role's
`tasks/tweeks.yml` appends the following to the served `config.txt`:

```text
dtoverlay=disable-wifi
dtoverlay=disable-bt
enable_uart=1
uart_2ndstage=1
eeprom_write_protect=1

# BEGIN ANSIBLE MANAGED BLOCK: pi5 header uart
[pi5]
dtoverlay=uart0-pi5
cmdline=cmdline-pi5.txt
[all]
# END ANSIBLE MANAGED BLOCK: pi5 header uart

# BEGIN ANSIBLE MANAGED BLOCK: usb gadget console
[pi4]
dtoverlay=dwc2,dr_mode=peripheral
[pi5]
dtoverlay=dwc2,dr_mode=peripheral
[all]
# END ANSIBLE MANAGED BLOCK: usb gadget console
```

`eeprom_write_protect=1`
: The bootloader EEPROM is the one piece of per-board state a netbooted Pi does
  *not* revert on reboot, so it is the only place a root user could leave a
  persistent change. How effective the lock is differs by model, and updating
  an EEPROM legitimately has its own procedure — both are on
  [EEPROM write protect](netboot.md#eeprom-write-protect).

`dtoverlay=disable-wifi`, `dtoverlay=disable-bt`
: The onboard radios off, on both Pi 4 and Pi 5 — the per-generation overlay
  remapping is under
  [How the root is built](netboot-update-root.md#how-the-root-is-built).

`dtoverlay=uart0-pi5` and the `[pi5]` console
: `disable-bt` frees the 40-pin header UART as a side effect on Pi 0–4 only —
  the Pi 5 variant of the overlay touches the `bluetooth` node and nothing
  else, and `bcm2712-rpi-5-b.dtb` ships the RP1 header UART disabled. So Pi 5
  hosts need `uart0-pi5` explicitly. Enabling it, though, makes the firmware
  resolve `console=serial0` to `ttyAMA0` and put the kernel console straight
  onto the FPGA's UART, where a design driving TX feeds the console garbage the
  kernel reads as SysRq. That is what `cmdline=cmdline-pi5.txt` is for: it
  swaps in a command line with `console=ttyAMA10,115200`, the dedicated debug
  UART, leaving `ttyAMA0` unclaimed. The rest of both command lines is on
  [the kernel command line](netboot.md#the-kernel-command-line); the Compute
  Blades hit the SysRq failure for real, recorded under [kernel console
  SysRq](../boards/acorn/wiring/rpi-5-host.md#kernel-console-on-the-fpga-uart).

`dtoverlay=dwc2,dr_mode=peripheral`
: Pi 4 and Pi 5 only. Their USB-C port is a dwc2 OTG controller the firmware
  otherwise leaves in host mode; in peripheral mode it becomes the gadget
  console described under [Serial consoles](pi-models.md#serial-consoles). It is safe on
  exactly these two models because their USB-A ports hang off separate
  controllers, whereas on a Pi 3 or Zero dwc2 *is* the only USB there is.
  Orange Pi H3 boards need nothing here — musb autoloads.

`core_freq`
: Not set. `config.txt.j2` carries it commented out as `# core_freq=250`, and
  the infra technical-debt notes record why the value is contested: dropping
  the core clock to 250 was an attempt at the intermittent (roughly 1 in 50)
  stuck-boot problem, on the theory that PoE power was marginal, and it may
  have helped a little. But one Pi with a camera fails with a camera error at
  250 or anything below 500, and `core_freq=500` fixed that. The note ends
  undecided: 500 might bring the PoE boot problem back, or the PoE problem
  might never have been real.

`tweeks.yml` also edits the root itself, mostly to stop units failing where
nobody can see them. `console-setup.service` and `profile.d/wifi-check.sh` are
deleted (a failed console-setup, and a "Wi-Fi is blocked by rfkill" warning on
every login); `/etc/hostname` is deleted so the DHCP-supplied name wins; and
`networking.service` and `ifupdown-pre.service` are masked to `/dev/null`,
because `ifupdown` is unused under `ip=dhcp` plus NetworkManager and
`ifupdown-pre` sat through its full two-minute `udevadm settle` on an Orange Pi
before anything else could start. It also writes `pistat_host` into
`/etc/environment`, which is where every pistat and Arty unit reads the server
name from. The `fpgas-hostname-hosts.service` unit and the `timesyncd` drop-in
that pins the Pi's clock at the gateway are `fixpi`'s too, from `netboot.yml`,
and are described under
[How the root is built](netboot-update-root.md#how-the-root-is-built).
