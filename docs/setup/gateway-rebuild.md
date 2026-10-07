# Rebuilding a gateway from bare metal

**You are reinstalling a site's gateway from bare metal and want it to come back right the first time.** The
operating-system install itself (the PXE menus, the preseed and the boot overrides, none of which are in
fpgas.online-infra) is not on this page; what follows is what bore on the gateway coming back correctly, from
the record of tweed's rebuilds, `docs/rebuilds/2026-08-25-tweed-rebuild.md` in fpgas.online-infra.


tweed was rebuilt from bare metal three times on 2026-08-25 and 2026-08-26. As a checklist for the next one:

- **Enable the PXE option ROM on the uplink NIC in the BIOS, and disable it on
  the others.** The first attempt never reached the installer because the only
  enabled option ROM was on the local NIC, which has no DHCP server on it while
  the gateway is down. This is a hardware-only property; no amount of CI catches
  it.
- **Get the console order right, and name only UARTs that exist.** The serial
  console must come *last* on the installer command line to be the primary one,
  or the installer's UI goes to VGA and a remote operator sees nothing after
  early boot. Naming dead UARTs is worse than useless: two different kernel
  series hung identically about nine seconds into boot until the extra
  `console=` arguments for non-existent ports were removed.
- **Pin the installer's network interface by MAC.** The installer's automatic
  interface selection picks the first NIC with carrier and does not fall back,
  which is the same failure as the option ROM one a layer higher up.
- **Keep the vault password location the deployment documents in step with the
  one that actually decrypts the inventory.** A converge run was lost to three
  different candidate locations coexisting in the ecosystem, only one of which
  worked. CI cannot catch this class at all — the test inventory has no
  encrypted variables, so password and path drift only ever bites a production
  run.
- **The kernel and the initramfs served over TFTP must be the matching pair.**
  A regenerated initramfs beside a two-year-old `kernel8.img` gives
  nondeterministic Pi boots — sometimes fine, sometimes a panic loop. Sync the
  whole firmware payload; see
  [How the root is built](netboot-update-root.md#how-the-root-is-built).
- **Run `refresh-known-hosts.yml` after the reinstall and before the next
  `site.yml`.** A reinstalled host has new keys, and the pinned old ones make it
  unreachable to automation — see
  [Checking a deploy](gateway-deploy.md#checking-a-deploy). Only then converge,
  with the commands in [Deploying to a gateway](gateway-deploy.md).

Rebuild #3, on the evening of 2026-08-26 and run from merged `main`, was a full
pass with **zero manual interventions**: 7m41s from power cycle to login, a cold
converge of 2h57m with no failures on either the server or the NFS root play,
`verify-server.yml` at `ok=104 failed=0`, `verify-pi.yml` at `ok=21 failed=0`
including the camera and FPGA assertions. That is the bar a rebuild is expected
to clear.
