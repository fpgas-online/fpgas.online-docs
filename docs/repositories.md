---
type: reference
owner: documentation maintainers
reader: someone who wants to know which repository holds what
review: 2027-06-20
---

# Repositories

This page says what each fpgas.online repository is responsible for, what it publishes, and where it runs. It is for
someone looking for the repository that holds a thing. How to build and test a repository is in its own README.
The repositories are in the [fpgas-online](https://github.com/fpgas-online) organisation unless the name says
otherwise.

In each table, Repository links the repository and Responsible for says what it holds. Publishes is what its CI
makes, and Runs on is where that ends up. How the packages reach a host is on [Packages](packages.md).

## The site: gateway and web tier

| Repository | Responsible for | Publishes | Runs on |
|---|---|---|---|
| [fpgas.online-infra](https://github.com/fpgas-online/fpgas.online-infra) | Ansible playbooks, inventory and roles for a whole site: the gateway (DHCP, TFTP, NFS, nginx, the web application, camera relay, web terminal) and the Pi NFS root, which its CI builds as an image and welland's gateway pulls ([Updating the NFS root](setup/netboot/update-root.md)). Its CI boots a virtual Pi from that image against a real gateway build. See [The gateway host](setup/gateway.md) and [Netboot](setup/netboot.md) | the NFS root image, `ghcr.io/fpgas-online/nfsroot` | the operator's machine, against the gateway |
| [fpgas.online-site](https://github.com/fpgas-online/fpgas.online-site) | The Django web application: the board list, each board's page, bitstream upload, the web terminal, power buttons, and the Tiny Tapeout site. See [The web application](setup/webapp.md) | no package; `fpgas.online-infra` deploys it from the repository | the gateway |
| [fpgas.online-poe](https://github.com/fpgas-online/fpgas.online-poe) | Switching PoE ports off and on over SNMP: a Python library, the Django views behind the power buttons, and command-line tools | no package; `fpgas.online-infra` deploys it from the repository | the gateway |
| [fpgas.online-gw](https://github.com/fpgas-online/fpgas.online-gw) | The HTTP service on a site's gateway, for the site's web server. It reads the switch ports, pings boards, gives their console lines, switches a port's power and sends files to boards. It keeps no list of boards: the site does | no package | written to run on the gateway |
| [fpgas.online-e2e-tests](https://github.com/fpgas-online/fpgas.online-e2e-tests) | Browser tests that use the live sites as a visitor does: open board pages, press the buttons, type in the web terminal, watch the camera, upload a bitstream. Needs no secrets | nothing | CI, or any machine with a browser |
| [fpgas.online-mcp](https://github.com/fpgas-online/fpgas.online-mcp) | A skill and an MCP server with which an AI agent uses the boards: it lists them, claims one, runs commands on its host and switches its power off and on | the Python package [`fpgas-online-mcp`](https://pypi.org/project/fpgas-online-mcp/) on PyPI | the computer of the person whose agent uses the boards |
| [nfsroot-watchdog](https://github.com/fpgas-online/nfsroot-watchdog) | Rebooting NFS-root machines whose root changed underneath them, one at a time and only once the update is finished | Debian packages `nfsroot-watchdog` (client) and `nfsroot-watchdog-server`, in its own signed apt repository | the gateway (server) and the Pis (client) |
| [fpgas-online.github.io](https://github.com/fpgas-online/fpgas-online.github.io) | The landing page at <https://fpgas.online>. Static HTML, no build step | GitHub Pages | GitHub |
| [sshpiper](https://github.com/fpgas-online/sshpiper) | A fork of sshpiper, an ssh reverse proxy, kept for reaching a board by its own name ([infra issue #191](https://github.com/fpgas-online/fpgas.online-infra/issues/191)) | nothing | not deployed |
| [fpgas.online-api](https://github.com/fpgas-online/fpgas.online-api) | A public HTTPS API for leasing a board, uploading, running commands and reading the camera. **Design only: the repository holds a design and no code** | nothing | not deployed |

## What a visitor sees, and what it needs

A change to one part often needs a change to another. You see is the part, Comes from the repository to look in first,
and Needs the repositories it does not work without.

| You see | Comes from | Needs |
|---|---|---|
| a board's page | site | [poe and rpi-hwid, two of its Python dependencies](https://github.com/fpgas-online/fpgas.online-site/blob/main/pyproject.toml); the reports that setup-pi's agent sends from the Pi; infra, which installs it |
| the power button | poe, [inside the site](setup/webapp.md) | the site's rule for [which ports can be switched](https://github.com/fpgas-online/fpgas.online-site/blob/main/pibfpgas/src/pibfpgas/poe.py) |
| the camera picture | cam, on the Pi | infra's [stream server](https://github.com/fpgas-online/fpgas.online-infra/tree/main/ansible/roles/stream_server), which relays it on the gateway |
| the result of the check at boot | test-designs | fpga-tools, for the [loader](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/packaging/debs/build_debs.py); [rpi-hwid](setup/pi.md#packages), for the identity of the Pi and some boards; setup-pi, whose `fleet-event` [sends the result](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/verify/src/fpgas_online_verify/core.py); the site, which shows it |
| the Tiny Tapeout serial console | [tt, on the Pi](setup/tinytapeout.md) | the site, which embeds tt-commander-app; the [check's report, which says what the board carries](https://github.com/fpgas-online/fpgas.online-tt/blob/main/README.md) |

A change to a package reaches a Pi at welland in three steps. The repository that builds it publishes it through a package repository.
Infra's CI then [installs it in the NFS root image](setup/pi.md#packages). Last, an operator deploys that image. [The root at ps1](sites/ps1-gateway.md) is not made this way.

## On the Pi hosts

| Repository | Responsible for | Publishes | Runs on |
|---|---|---|---|
| [fpgas.online-setup-pi](https://github.com/fpgas-online/fpgas.online-setup-pi) | What makes a bare Pi an fpgas.online host: shell environment, board detection, status reporting, network interface naming. See [The Pi hosts](setup/pi.md) | Debian package `fpgas-online-setup-pi` | every Pi |
| [fpgas.online-cam](https://github.com/fpgas-online/fpgas.online-cam) | Capturing the Pi's camera and streaming it to the gateway, so a visitor can watch the board | Debian package `fpgas-online-cam` | every Pi with a camera |
| [fpgas.online-fpga-tools](https://github.com/fpgas-online/fpgas.online-fpga-tools) | Patched builds of openFPGALoader and OpenOCD, for what upstream lacks (JTAG through the Pi 5's RP1, NeTV2, the Tiny Tapeout FPGA board). openFPGALoader's changes are feature branches in `mithro/openFPGALoader`; OpenOCD's are a patch series here | its own signed apt repository, separate from `apt.fpgas.online`, and static binaries on GitHub Releases | Pis that program an FPGA board |
| [mithro/rp1-jtag](https://github.com/mithro/rp1-jtag) | The library and drivers for fast JTAG through the Raspberry Pi 5's RP1 chip. Development only: installable builds come from `fpgas.online-fpga-tools` | nothing | Pi 5 hosts, through the tools above |
| [mithro/rpi-hwid](https://github.com/mithro/rpi-hwid) | Identifying a Pi and what is attached to it (model, serial, MAC addresses, HAT, power source), and printing the labels that go on the hardware | PyPI and Debian packages | a Pi, or an operator's machine over ssh |

## FPGA designs and verification

| Repository | Responsible for | Publishes | Runs on |
|---|---|---|---|
| [fpgas.online-test-designs](https://github.com/fpgas-online/fpgas.online-test-designs) | The test designs for every board and `fpgas-verify`, the check that proves a board is wired and working. Also the source of the wiring sheets on the board pages here. See [fpgas-verify](verify/fpgas-verify.md) | Debian packages (the check and its bitstreams) | CI builds; the Pis run the check |
| [fpgas.online-vivado-runners](https://github.com/fpgas-online/fpgas.online-vivado-runners) | Sandboxed, one-job-each GitHub Actions runners with Vivado, for the designs the open toolchains cannot build. **Not deployed: the repository holds no code** | nothing | not deployed |
| [migen](https://github.com/fpgas-online/migen) | A mirror of migen that builds it as the Debian package `python3-migen` | signed apt repository at <https://fpgas.online/migen/> | CI |

## Tiny Tapeout

| Repository | Responsible for | Publishes | Runs on |
|---|---|---|---|
| [fpgas.online-tt](https://github.com/fpgas-online/fpgas.online-tt) | The daemon on the Pi that owns a Tiny Tapeout demo board's USB serial port and shares it with browsers over a WebSocket. See [Tiny Tapeout](setup/tinytapeout.md) | Debian package `fpgas-online-tt` | Pis with a Tiny Tapeout board |
| [tt-commander-app](https://github.com/fpgas-online/tt-commander-app) | A fork of the Tiny Tapeout Commander that adds a WebSocket transport and an embeddable build. Its default branch is `fpgas-online` | the bundle the site embeds | visitors' browsers |
| [tinytapeout-fpga-demos](https://github.com/fpgas-online/tinytapeout-fpga-demos) | The curated demo designs for the FPGA emulation boards, built in CI, with the index the board page's picker reads | Debian package `fpgas-online-tt-demos` | Pis with a Tiny Tapeout FPGA board |
| [tinytapeout-demoboard-to-raspi](https://github.com/fpgas-online/tinytapeout-demoboard-to-raspi) | The adapter board that brings a demo board's I/O to the Pi's ribbon cable while leaving the Pmods usable | board design files | hardware |

## Shared infrastructure

| Repository | Responsible for | Publishes | Runs on |
|---|---|---|---|
| [apt](https://github.com/fpgas-online/apt) | The package repository. It pulls each source repository's published packages on a schedule; no source repository holds a token for it. See [Packages](packages.md) | <https://apt.fpgas.online> | GitHub Pages |
| [rpi-qemu](https://github.com/fpgas-online/rpi-qemu) | A patched QEMU whose Raspberry Pi 4B has working Ethernet, so a Pi can netboot in emulation. It is what lets `fpgas.online-infra` test a site in CI without hardware | packages for CI | CI |
| [fpgas.online-mechanical](https://github.com/fpgas-online/fpgas.online-mechanical) | Dimensioned drawings of the boards, adapters and accessories, and the plates and drill templates that mount them, including camera mounts | drawings | not deployed |
| [fpgas.online-docs](https://github.com/fpgas-online/fpgas.online-docs) | This site. See [How to change these docs](contributing.md) | <https://docs.fpgas.online> | Read the Docs |
| [.github](https://github.com/fpgas-online/.github) | The organisation's profile page on GitHub | the profile | GitHub |
| [todo](https://github.com/fpgas-online/todo) | An issue tracker for work that belongs to no single repository | issues | GitHub |
| [fpgas.online-tools](https://github.com/fpgas-online/fpgas.online-tools) | Utility scripts for operators: DHCP and log analysis, a netconsole client, and `fleet-sheet`. `fleet-sheet` diffs board records against the FPGA Board Tracking sheet and applies what a person accepts | nothing | an operator's machine; the netconsole client runs on a Pi |

## Older repositories

These predate the Ansible-built NFS root and are kept for reference.

| Repository | What it was for |
|---|---|
| [fpgas.online-netboot-pi](https://github.com/fpgas-online/fpgas.online-netboot-pi) | Scripts that turned a Raspberry Pi OS card image into an NFS root by hand. `fpgas.online-infra` builds the root now |
