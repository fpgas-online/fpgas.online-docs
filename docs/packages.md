---
type: reference
owner: documentation maintainers
reader: someone installing fpgas.online packages on a host
review: 2027-06-20
---

# Packages

Debian packages for fpgas.online are served from
<https://apt.fpgas.online>, built by CI in the repository that owns each
package.

## Using the repository

The repository's key and the line for apt are step 1 of the Installing section of
[fpgas-verify: installing it](verify/installing.md#installing). It picks the suite for your Debian release.

## Checking a board

Add the repository first, as above. Then each board's install page installs its package,
which brings `fpgas-verify`:
[Acorn](boards/acorn/setup/packages.md#installing-the-acorn-packages),
[Arty](boards/arty-a7/setup/packages.md#installing-the-arty-packages),
[NeTV2](boards/netv2/setup/packages.md#installing-the-netv2-packages),
[Fomu](boards/fomu-evt/setup/packages.md#installing-the-fomu-packages),
[Tiny Tapeout FPGA](boards/tt-fpga/setup/packages.md#installing-the-tt-fpga-packages).
[Checking a board: fpgas-verify](verify/fpgas-verify.md) covers running it and
reading the result.

## How packages get there

Each source repository builds its own `.deb` in CI and publishes it; the APT
repository pulls them in. Nothing needs write access to the source repositories
and no source repository needs a token for the APT repository.

1. A push to `main` builds the package and attaches it to a GitHub Release in the source repository. That is one
   release for each build (`build-<version>`), or the release of the version series (`v0.0`).
2. The `apt` repository pulls every `.deb` not already in its pool from all such releases,
   regenerates the index, signs it, and republishes. GitHub starts this on a schedule, hours apart.
   [The README of `apt`](https://github.com/fpgas-online/apt#how-it-works) says how to start it at once.
3. A Pi at welland boots from an NFS root, and gets the package with the next root. CI builds that root with the newest
   packages, and an operator deploys it ([Updating the NFS root](setup/netboot/update-root.md)).
   [The root at ps1](sites/ps1-gateway.md) is not made this way.

Most versions come from `git describe`: `X.Y` exactly at a `vX.Y` tag, `X.Y.postN`
N commits later. Every push therefore produces a higher version that apt upgrades to,
with no manual bump.

## Related repositories elsewhere

Several tools used on the Pi hosts are packaged in repositories of their own, each
publishing its own signed APT repository per Debian suite:

`openfpgaloader-rp1pio`, `openocd-rp1pio`
: [mithro/rp1-jtag](https://github.com/mithro/rp1-jtag) — retired. The hosts
  carry `openfpgaloader-fpgasonline-git` and `openocd-fpgasonline-git` from
  [fpgas.online-fpga-tools](https://github.com/fpgas-online/fpgas.online-fpga-tools)
  instead ([What runs on a Pi host](setup/pi.md)).

`python3-netgear-switch-library`
: [mithro/python-netgear-switch-library](https://github.com/mithro/python-netgear-switch-library)
  — the `ngsw` CLI used for switch and PoE control.

`sensors2mqtt`
: [mithro/sensors2mqtt](https://github.com/mithro/sensors2mqtt)

Those repositories are laid out as one flat repository per suite:

```
deb [signed-by=/etc/apt/keyrings/python-netgear-switch-library.gpg] https://mith.ro/python-netgear-switch-library/trixie/ ./
```

Each has its **own** signing key, published at the root of its repository, so
compromising one does not affect the others.
