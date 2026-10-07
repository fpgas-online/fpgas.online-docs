# What runs on a Pi host

**You want to know what is installed on every fleet Pi, and which page has its services, its model
differences and its camera.** Every fleet Pi boots the same read-only NFS root ([Netboot and the NFS
root](netboot.md)); nothing is installed at boot. CI builds that root, the gateway pulls it, and the
gateway's `fixpi` role adds only the site layer: the `pi` password, the `authorized_keys` files and the SSH
host keys ([Updating the NFS root](netboot-update-root.md#how-the-root-is-built), [Accounts and
logins](access.md)).

## The other pages

(services)=
- [Services and boot settings](pi-services.md): the systemd units, and what `config.txt` and `cmdline.txt` set.

(boot-time-configuration)=
- [Boot-time configuration](pi-services.md#boot-time-configuration).

(model-differences)=
- [Model differences and serial consoles](pi-models.md): Pi 5, CM4 against CM5, Pi 3.

(raspberry-pi-5)=
- [Raspberry Pi 5](pi-models.md#raspberry-pi-5).

(compute-module-4-versus-compute-module-5)=
- [Compute Module 4 versus Compute Module 5](pi-models.md#compute-module-4-versus-compute-module-5).

(serial-consoles)=
- [Serial consoles](pi-models.md#serial-consoles).

(camera)=
- [Camera](pi-camera.md).

```{toctree}
:hidden:

Services and boot settings <pi-services>
Models and serial consoles <pi-models>
Camera <pi-camera>
```

## Packages

The `fpgas-apt` role adds the fpgas.online APT repository
(`https://fpgas.online/apt bookworm main`, keyring dearmoured into
`/usr/share/keyrings/fpgas-online.gpg`) before anything else runs. How that
repository is built and what else it serves is on [Packages](../packages.md).

From it:

| Package | Installed by | Purpose |
| --- | --- | --- |
| `fpgas-online-setup-pi` | `onpi/tasks/main.yml` | The pistat and Arty units, the USB gadget console, the FEL-boot host, the `.link` interface names, the `/etc/profile.d` banner scripts, the zsh/tmux skeleton and the sshd drop-in. |
| `fpgas-online-tt` | `onpi/tasks/tt.yml` | The `fpgas-tt` daemon: it owns `/dev/ttboard` and fans it out as a WebSocket on port 8765. See [The Tiny Tapeout stack](tinytapeout.md). |
| `fpgas-online-tt-demos` | `onpi/tasks/tt.yml` | The demo bitstream set under `/usr/share/fpgas-tt/demos` (`index.json` plus one `.bin` per design), which the daemon syncs onto an `fpga` board. |
| `fpgas-online-cam` | `cam/pi` role | `/usr/local/bin/fpgas-gst-libcam.sh` and `fpgas-cam.service`. See [Camera](pi-camera.md). |

`fpgas-online-setup-pi` also drags in four packages that `apt.yml` never names,
through `depends:` in its `nfpm.yaml`: `sunxi-tools` for `sunxi-fel`, `expect`
for the Arty detection script, `zsh` for the shell it ships a skeleton for, and
`python3`. `expect` in particular has no other route onto a Pi — the only
explicit `apt install` of it is in the orphaned `arty_here.yml` task file. The
other two `depends:` entries, `tmux` and `vim`, are installed by `apt.yml`
itself and appear in the Debian table below.

Both Tiny Tapeout packages are installed with `state: latest`, deliberately —
they are rolling releases, so re-running the Pi play picks up a newer daemon
and demo set. Their install is gated on
`tt_install | default(tt_boards is defined)`, so a site with TT boards gets them
automatically and a build with none — the CI nfsroot build — can force them in
by setting `tt_install: true`. That is the point of the split: the daemon and
demos are generic fleet content, and a Pi with no `/dev/ttboard` simply waits
for one. The *site catalogue* (`/etc/fpgas-online/tt-boards.yaml`) and the
*enablement* of `fpgas-tt.service` are gated on `tt_boards` alone, because a
service enabled without its catalogue would change behaviour on a non-TT site.

From Debian, by `onpi/tasks/apt.yml`:

| Package | Why it is there |
| --- | --- |
| `overlayroot` | Provides the tmpfs upper layer that makes the read-only NFS root writable at runtime (`overlayroot=tmpfs` on the kernel command line). |
| `lldpd` | Advertises this Pi's hostname on its link, so the switch's LLDP neighbour table names which Pi is on which port — that confirms the assumed cabling instead of trusting it. A running Pi only picks this up after a reboot, because the NFS root is a read-only lower layer. |
| `atftpd`, `atftp` | A TFTP server and client on the Pi itself. `onpi/tasks/tftpd.yml` then rewrites the port in both `atftpd.socket` and `/etc/default/atftpd` from 69 to `tftpd_port` (6069 in the inventory) and makes `/srv/tftp` writable by the `pi` user. |
| `openfpgaloader-rp1pio` | Bitstream loading: openFPGALoader 1.1.1 with the `rp1pio` and `libgpiod` cables, from [mithro/rp1-jtag](https://github.com/mithro/rp1-jtag) — see the note below. |
| `openocd-rp1pio` | JTAG for the boards openFPGALoader does not drive, notably the Pi 3 NeTV2 path (OpenOCD 0.12, same source). |
| `fxload`, `openwince-jtag` | Older USB firmware-loading and JTAG tooling. |
| `uhubctl` | Per-port USB power control. |
| `tio`, `minicom`, `picocom`, `screen` | Serial terminals. |
| `tmux`, `vim`, `git`, `tree`, `ack`, `rsync`, `sshfs` | Interactive shell environment for someone SSHed into a node. |
| `nmap`, `tcpdump` | Network diagnosis from inside a per-port VLAN. |
| `ssh-import-id` | Installed, but nothing in the root uses it any more: the site writes the `pi` and `root` `authorized_keys` from the gateway (see [Accounts and logins](access.md)). |
| `software-properties-common` | `add-apt-repository` and friends. |
| `python3-full`, `python3-venv`, `python3-pip`, `python3-dev`, `pipx` | The Python toolchain the test scripts run on. |
| `python3-serial`, `python3-rpi.gpio`, `python3-numpy`, `python3-tqdm` | The libraries those scripts import: serial ports, GPIO, arrays, progress bars. |
| `build-essential`, `dkms`, `libfreetype6-dev`, `libjpeg-dev` | Compiler and headers, so a `pip install` of something with a C extension works on the node. |

Two of those tasks are corrections rather than installs. `vim-tiny` is removed
explicitly, because `dpkg-divert` refuses to rename
`/usr/share/vim/vim82/doc/help.txt.vim-tiny` over the full `vim`'s copy. And
`mpremote` and `uv` are installed through `pipx` with `PIPX_HOME=/opt/pipx` and
`PIPX_BIN_DIR=/usr/local/bin` pinned in the environment: a bare `pipx install`
puts the venv wherever the invoking environment points it and the binaries on
no user's `PATH`, which made the chroot-built and CI-built roots disagree.

:::{note}
On the Welland Pi 5s neither openFPGALoader cable works out of the box. The
`libgpiod` cable opens `/dev/gpiochip0`, but the header is `gpiochip15`, so it
needs the link described under [P1: JTAG](../boards/acorn/wiring/rpi-5-host.md#jtag-from-the-pi).
The `rp1pio` cable needs `/dev/pio0`, which the check's `rp1-pio` test opens. `rp1-pio` passed on the Pi 5 then at sw2 p47 on 2 October 2026 (on 6 October 2026 that port had acorn-holly, device DNA `0x00200c8664b04854`, on the Pi 5 2 GB `285df3f84af242d0`) and on all four welland Pi 5s that carry an Acorn on 6 October 2026 (bootloader 2026/09/25 on the two read that day); on 3 October 2026 it was recorded failing on the two Pi 5s then at sw2 p47 and p48 with bootloader 2024/11/05. Whether the bootloader decides it is not confirmed: [test-designs issue #151](https://github.com/fpgas-online/fpgas.online-test-designs/issues/151). `--read-dna`, `--read-xadc` and
`--read-register` are all there.
:::

:::{todo}
One decision is still open in `fpgas.online-infra`: whether `core_freq=500` is
set. Its `TECHDEBT.md` entry leaves the PoE-versus-camera trade-off undecided,
so one of the two failure modes stays possible either way (see
[boot-time configuration](pi-services.md#boot-time-configuration)).
:::

The `cam/pi` role adds the streaming stack on top: `gstreamer1.0-tools`, the
`base`, `good`, `bad`, `ugly`, `base-apps` and `libcamera` plugin sets,
`rpicam-apps-lite`, `jq` (the publisher script reads the default route out of
`ip -json route`) and `lm-sensors`.

## Sources

fpgas.online-infra, `main`:

- [`ansible/site.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/site.yml)
  — the "Update the Pi NFS root" play: `img` pulls the CI-built root and
  `fixpi` applies the site layer. `ansible/ci-nfsroot.yml` runs `fpgas_apt`,
  `cam_pi` and `onpi` in CI. The old `piroot` chroot target is gone.
- [`ansible/roles/onpi/tasks/main.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/onpi/tasks/main.yml)
  — the include list (`apt.yml`, `nonfs.yml`, `tt.yml`, `fleet.yml`,
  `tftpd.yml`, `tweeks.yml`, `fpga_verify.yml`, `stale_root.yml`), the comment
  saying the site owns the root's `authorized_keys`, and the
  `fpgas-online-setup-pi` install; the
  absence of `pistat.yml`, `arty_here.yml`, `arty_wire.yml`, `arty_blink.yml`
  and `tmux.yml` from it.
- [`ansible/roles/onpi/tasks/apt.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/onpi/tasks/apt.yml)
  — the Debian package list, the `lldpd` rationale, the `vim-tiny` removal, and
  the pinned `pipx` locations for `mpremote` and `uv`.
- [`ansible/roles/onpi/tasks/tt.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/onpi/tasks/tt.yml)
  — `fpgas-online-tt` and `fpgas-online-tt-demos` at `state: latest` for every
  Pi, and `tt-boards.yaml` plus the `fpgas-tt.service` enable gated on
  `tt_boards`.
- [`ansible/roles/onpi/tasks/tftpd.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/onpi/tasks/tftpd.yml)
  and [`nonfs.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/onpi/tasks/nonfs.yml),
  [`tweeks.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/onpi/tasks/tweeks.yml)
  — the atftpd port rewrite and `/srv/tftp` ownership, the `nfsvers=4.2`
  safety net, and the `pi` home directories.
- [`ansible/roles/onpi/tasks/main.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/onpi/tasks/main.yml)
  — the `fpgas-online-setup-pi` package install, whose comment lists the pistat
  reporter scripts and services and the arty board detection services it
  provides; the role no longer carries separate pistat or arty enablement
  tasks.
- [`ansible/roles/fixpi/tasks/tweeks.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/fixpi/tasks/tweeks.yml)
  — every `config.txt` line quoted above and the reasoning behind each, plus
  the `pistat_host` entry in `/etc/environment`, the deleted
  `console-setup.service`, `wifi-check.sh` and `/etc/hostname`, and the masked
  `networking.service` and `ifupdown-pre.service`.
- [`ansible/roles/fixpi/tasks/netboot.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/fixpi/tasks/netboot.yml)
  — `fpgas-hostname-hosts.service` and its `multi-user.target.wants` symlink,
  and the `timesyncd.conf.d/fpgas.conf` drop-in pointing at the gateway.
- [`ansible/roles/fixpi/files/fpgas-hostname-hosts.service`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/fixpi/files/fpgas-hostname-hosts.service)
  and [`fpgas-hostname-hosts.sh`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/fixpi/files/fpgas-hostname-hosts.sh)
  — the `sudo`/DNS stall this exists to prevent, and why the logic is in a
  script rather than in `ExecStart`.
- [`ansible/roles/fixpi/templates/boot/config.txt.j2`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/fixpi/templates/boot/config.txt.j2)
  — the base file, with `core_freq` commented out.
- [`ansible/roles/fixpi/templates/boot/cmdline.txt.j2`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/fixpi/templates/boot/cmdline.txt.j2)
  and [`cmdline-pi5.txt.j2`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/fixpi/templates/boot/cmdline-pi5.txt.j2)
  — `console=serial0,115200` versus `console=ttyAMA10,115200`.
- [`ansible/roles/cam_pi/tasks/main.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/cam_pi/tasks/main.yml)
  — the GStreamer package set and the `fpgas-cam.service` enable.
- [`ansible/roles/stream_server/templates/live-hls.conf.j2`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/stream_server/templates/live-hls.conf.j2)
  and [`nginx-rtmp.conf.j2`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/stream_server/templates/nginx-rtmp.conf.j2)
  — the `/live` HLS location and its `no-cache` header.
- [`ansible/roles/fpgas_apt/tasks/main.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/fpgas_apt/tasks/main.yml)
  and [`defaults/main.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/fpgas_apt/defaults/main.yml)
  — the repository URL, suite and dearmoured keyring.
- [`ansible/inventory/group_vars/all/ci.yml`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/inventory/group_vars/all/ci.yml)
  — `tftpd_port: 6069`.
- [`TECHDEBT.md`](https://github.com/fpgas-online/fpgas.online-infra/blob/main/TECHDEBT.md)
  — items 2 and 3, the `core_freq` PoE-versus-camera trade.

[fpgas.online-setup-pi](https://github.com/fpgas-online/fpgas.online-setup-pi), `main`:

- [`nfpm.yaml`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/nfpm.yaml)
  — the authoritative list of what the deb installs and where, including the
  `fpgas-`-prefixed script and unit names and the `pistat-scripts` destinations;
  the `depends:` list (`sunxi-tools`, `zsh`, `tmux`, `vim`, `expect`,
  `python3`), which is the only route by which `expect` reaches a Pi; and the
  absence of any `scripts:` block, so there is no postinstall to symlink the
  old script names.
- [`README.md`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/README.md)
  — the summary of what the package provides and the directory layout.
- [`usb-console/70-fpgas-usb-console.rules`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/usb-console/70-fpgas-usb-console.rules),
  [`71-fpgas-usb-console-host.rules`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/usb-console/71-fpgas-usb-console-host.rules),
  [`fpgas-usb-console.service`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/usb-console/fpgas-usb-console.service),
  [`fpgas-usb-console-log@.service`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/usb-console/fpgas-usb-console-log@.service)
  and [`fpgas-usb-console.conf`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/usb-console/fpgas-usb-console.conf)
  — the two gadget ports, why the log and the getty are separate, and the
  host-side capture.
- [`felboot/fpgas-felboot@.service`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/felboot/fpgas-felboot@.service),
  [`60-fpgas-felboot.rules`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/felboot/60-fpgas-felboot.rules)
  and [`fpgas-felboot.sh`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/felboot/fpgas-felboot.sh)
  — the `1f3a:efe8` match, the `%i` escaping note, and the retry and marker
  behaviour.
- The `onpi/` unit files
  ([`pistat_ssh.service`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/onpi/pistat_ssh.service),
  [`pistat_cam.service`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/onpi/pistat_cam.service),
  [`pistat_info.service`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/onpi/pistat_info.service),
  [`pistat_shutdown.service`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/onpi/pistat_shutdown.service),
  [`is_arty/arty_here.service`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/onpi/is_arty/arty_here.service),
  [`is_wire/arty_wire.service`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/onpi/is_wire/arty_wire.service),
  [`arty_blink/arty_blink.service`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/onpi/arty_blink/arty_blink.service))
  — what each reports, the `ExecStart` paths that no longer match what
  `nfpm.yaml` installs, the `curl`-only pistat `ExecStart` lines, the
  `cam.target`/`cam.service` references in `pistat_cam.service`, and the
  `arty_here.target` and `arty_wire.target` orderings.
- [`onpi/is_arty/arty_here.sh`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/onpi/is_arty/arty_here.sh)
  — its call to `/usr/local/bin/arty_here.exp`, installed as
  `fpgas-arty-here.exp`.
- [`pistat-scripts/send.py`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/pistat-scripts/send.py),
  [`send_stat.py`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/pistat-scripts/send_stat.py)
  and [`send_ncc.py`](https://github.com/fpgas-online/fpgas.online-setup-pi/blob/main/pistat-scripts/send_ncc.py)
  — the Django/dnsmasq imports and the `/srv/www/pib/venv` shebang that make
  these server-side code.

[fpgas.online-cam](https://github.com/fpgas-online/fpgas.online-cam), `main`:

- [`README.md`](https://github.com/fpgas-online/fpgas.online-cam/blob/main/README.md)
  — the four scripts and what the deb installs.
- [`cam.service`](https://github.com/fpgas-online/fpgas.online-cam/blob/main/cam.service)
  — `ExecStart=/usr/local/bin/fpgas-gst-libcam.sh`, `Restart=always`.
- [`gst-libcam.sh`](https://github.com/fpgas-online/fpgas.online-cam/blob/main/gst-libcam.sh)
  — the pipeline, the `v4l2h264enc`-versus-`x264enc` choice, the RTMP
  destination derived from the default route, and the latency budget with the
  2026-08-30 measurement.
- [`nfpm.yaml`](https://github.com/fpgas-online/fpgas.online-cam/blob/main/nfpm.yaml)
  — the installed paths and the `fpgas-cam.service` name.

[fpgas.online-tt](https://github.com/fpgas-online/fpgas.online-tt), `main`:

- [`README.md`](https://github.com/fpgas-online/fpgas.online-tt/blob/main/README.md)
  — the daemon, `/dev/ttboard`, the demo directory, and the note that every Pi
  runs it.
- [`debian/fpgas-tt.service`](https://github.com/fpgas-online/fpgas.online-tt/blob/main/debian/fpgas-tt.service)
  and [`debian/60-fpgas-tt.rules`](https://github.com/fpgas-online/fpgas.online-tt/blob/main/debian/60-fpgas-tt.rules)
  — the unit's user, group and arguments, and the `2e8a:0005` / `2e8a:000f`
  symlink rule.

[fpgas.online-site](https://github.com/fpgas-online/fpgas.online-site), `main`:

- [`pibfpgas/src/pibfpgas/templates/fpga.html`](https://github.com/fpgas-online/fpgas.online-site/blob/main/pibfpgas/src/pibfpgas/templates/fpga.html)
  — the `vlc https://<domain>/live/pi<N>.m3u8` line offered on each board page.

[fpgas.online-test-designs](https://github.com/fpgas-online/fpgas.online-test-designs), `main`:

- [`docs/verify-hardware.md`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/docs/verify-hardware.md)
  — "Pre-Test Commands": why `mask` and not `stop`, the `rmmod spidev
  spi_bcm2835` GPIO 7–11 clash, the Pi 5 `pinctrl set 14 a4` restoration, and
  the note that a PoE cycle loses the mask.
