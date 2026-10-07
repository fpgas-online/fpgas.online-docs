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

From fpgas.online-infra main, read 2026-10-07: the roles `fpgas_apt` (the repositories), `onpi` (`tasks/apt.yml`,
`main.yml`, `fpga_verify.yml`, `litepcie.yml`, `tt.yml`, `stale_root.yml`) and `cam_pi`. They run in the CI
build of the root, never on a running Pi.

**The fpgas.online repositories.** `fpgas_apt` adds `https://fpgas.online/apt` (suite `bookworm`; its key is
refused unless its fingerprint is `878EC72910E22EA0E989EAA9BEB0EC3124E538E4`), the
[fpgas.online-fpga-tools](https://github.com/fpgas-online/fpgas.online-fpga-tools) archive, the rpi-hwid
archive and the nfsroot-watchdog archive, through the gateway's apt cache where there is one. How the main
repository is built is on [Packages](../packages.md).

| Package | Role, task | What it is |
| --- | --- | --- |
| `fpgas-online-setup-pi` | `onpi`, `main.yml` | The Pi's own units and files: the USB gadget console, the `.link` interface names, the login banner scripts, the shell skeleton, the sshd drop-in. |
| `fpgas-online-all-boards` | `onpi`, `fpga_verify.yml` | The boot check, `fpgas-verify`, for every board kind, and the test images it checks against ([Checking a board: fpgas-verify](../verify/fpgas-verify.md)). |
| `fpgas-online-acorn-litepcie-common`, `-utils`, and the driver for each Pi 5 kernel in the root | `onpi`, `litepcie.yml` | The LitePCIe driver and tools for an Acorn on a Pi 5; the build stops if the root has no Pi 5 kernel the driver is packaged for. |
| `fpgas-online-tt`, `fpgas-online-tt-demos` | `onpi`, `tt.yml` | The Tiny Tapeout daemon `fpgas-tt`, which owns `/dev/ttboard` and offers it as a WebSocket on port 8765, and the demo bitstreams under `/usr/share/fpgas-tt/demos`, which the daemon keeps on the Pi and loads into an FPGA board when asked ([The Tiny Tapeout stack](tinytapeout.md)). Every Pi runs the daemon; one without a board waits for one. |
| `fpgas-online-cam` | `cam_pi` | `fpgas-cam.service`, the camera stream ([Camera](pi-camera.md)). |
| `nfsroot-watchdog` | `onpi`, `stale_root.yml` | Reboots the Pi on its own after a root update ([Updating the NFS root](netboot-update-root.md)). |
| `openfpgaloader-fpgasonline-git`, `openocd-fpgasonline-git` | `onpi`, `apt.yml` | openFPGALoader and OpenOCD with the fpgas.online patches: the `rp1pio` cable (JTAG through the Pi 5's and CM5's RP1 PIO), the NeTV2 and Tiny Tapeout FPGA boards, `--flash-info`, and an upstream new enough for `--read-dna`. They replace the retired `openfpgaloader-rp1pio` and `openocd-rp1pio` from mithro/rp1-jtag. |
| `python3-rpi-hwid` | `onpi`, `apt.yml` | The hardware identity probe the boot check uses (for example to tell a Tiny Tapeout ASIC host from an FPGA one). |

The fpgas.online packages and the two JTAG tools are installed `state: latest`: they are rolling releases, and
a root build takes the newest. Which versions a given root holds is read in the root itself; the welland root
of 6 October 2026 is on [The welland gateway](../sites/welland-gateway.md).

**From Debian** (`onpi`, `tasks/apt.yml`, and `cam_pi`):

| Packages | Why |
| --- | --- |
| `overlayroot` | The tmpfs layer over the read-only root (`overlayroot=tmpfs` on the kernel command line). |
| `lldpd` | Advertises the Pi's name on its link, so the switch's LLDP table says which Pi is on which port. |
| `atftpd`, `atftp` | A TFTP server and client on the Pi. |
| `fxload`, `openwince-jtag`, `uhubctl`, `i2c-tools` | USB firmware loading, older JTAG tools, USB port power, I²C (the identity probe uses it). |
| `tio`, `minicom`, `picocom`, `screen`, `tmux`, `vim`, `git`, `tree`, `ack`, `rsync`, `sshfs` | Serial terminals and a shell to work in. |
| `nmap`, `tcpdump` | Network diagnosis. |
| `ssh-import-id`, `software-properties-common` | Installed; nothing in the root uses `ssh-import-id` now ([Accounts and logins](access.md)). |
| `python3-full`, `python3-venv`, `python3-pip`, `python3-dev`, `pipx`, `python3-serial`, `python3-rpi.gpio`, `python3-numpy`, `python3-tqdm` | Python and the libraries the test scripts use. |
| `build-essential`, `dkms`, `libfreetype6-dev`, `libjpeg-dev` | So a `pip install` with a C extension builds on the Pi. |
| `jq`, the GStreamer 1.0 tools and plugins, `gstreamer1.0-libcamera`, `rpicam-apps-lite` | The camera pipeline (`cam_pi`). |

`vim-tiny` is removed first: `dpkg-divert` refuses to rename its help file over the full `vim`'s. `mpremote`
and `uv` are installed with `pipx` into `/opt/pipx`, with their commands in `/usr/local/bin`.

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
