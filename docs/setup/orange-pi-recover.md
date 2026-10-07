# Recovering an Orange Pi

**An Orange Pi at welland did not come back and you want it back.** First read its console ([Reading an Orange
Pi's console](orange-pi-console.md)); the known failures below say what each symptom means.

## Recovery

There is no remote power control other than PoE. The scripted `fpgas.online-poe`
path is not available here: [PoE power control](network-power-cycle.md)
records that **`poe.sh` does not work on tweed until `snmp.yml` is fixed**, so
the Orange Pis are cycled with `ngsw`, the CLI from
[`python3-netgear-switch-library`](../packages.md).

```console
$ # off, then on -- the board is back in FEL about 3 s later
$ ngsw --config ~/.config/ngsw/inventory.toml --switch s3300-1 poe 20 off -y --force
$ ngsw --config ~/.config/ngsw/inventory.toml --switch s3300-1 poe 20 on -y --force
$ # what the hub host did about it
$ journalctl -u 'fpgas-felboot@*'
```

The runbook spells these two lines with an explicit `--write-community` flag.
It is left out here on purpose: the S3300's write community is a per-switch
credential "looked up out of band with `gdoc2netcfg`", in the words of [PoE
power control](network-power-cycle.md), and belongs in the `ngsw`
inventory file the `--config` flag names rather than in a pasted command or in
these pages. Run it from a host that can reach the switch management VLAN.

- **Board unreachable** — PoE-cycle its switch port. It re-enumerates in FEL on
  the hub host within about 3 s and is FEL-booted automatically; the
  `fpgas-felboot@` journal on pi-sw2-p30 shows the attempts (three tries, two
  seconds apart).
- **Still unreachable after the first cycle** — expect this. Roughly one cold
  FEL boot in four crawls and never reaches sshd (see [Known
  issues](#known-issues)), and a second cycle has fixed it every time. Treat
  "board not up after 5 minutes" as "cycle it again", not as an infrastructure
  fault.
- **Hub host unreachable** — PoE-cycle port 30. Every board re-enumerates when
  the hub host comes back and is booted then.
- **No early console** — `netconsole=` is inert on sunxi, and the H3's UART0
  3-pin header at 115200 8N1 is the only way to see U-Boot or early kernel
  output. The PL2303 on the hub host is not wired to any board's header, so in
  practice the earliest thing anyone can see is the gadget console, which starts
  once Linux is up.

## Known issues

**Slow first boot after a cold FEL boot.** Any board may crawl on its first boot
after a power cycle and never reach sshd: U-Boot loads, the kernel boots and
mounts the NFS root (the kernel DHCP is visible on tweed), but userspace reads
about 40 MB from NFS in 10 minutes where a healthy sibling reads about 170 MB in
2 minutes, and sshd never starts. Three bad boots are recorded, all on
2026-08-28: 2 of 3 first boots after a power cycle that day, both on p21, and
then p24 in the evening after being held in FEL for about 20 s. The first two
looked board-specific to p21; p24 doing the same is what makes it a general
flake of roughly 1 in 4 cold FEL boots rather than a bad board. A second PoE
cycle boots it normally in about 87–90 s every time. Treat "board not up after 5 minutes" as "cycle it
again", not as an infrastructure fault.

**Kernel Oops in the sunxi audio codec probe (found 2026-09-02).** The gadget
console captures show the same crash on three boards — pi-sw2-p20, pi-sw2-p21
and the board on hub port 1-1.3.3 — about 25 s into boot:

```text
Internal error: Oops: 80000005 [#1] SMP ARM
Workqueue: events_unbound deferred_probe_work_func
PC is at 0x15669654                     <- garbage pointer (== r3)
LR is at snd_soc_dai_set_fmt+0x34/0x94 [snd_soc_core]
Modules linked in: sun8i_codec_analog sun4i_codec sun8i_adda_pr_regmap ...
```

It is a call through an uninitialised DAI `set_fmt` pointer while the
`sun4i-codec` sound card retries its deferred probe, and it kills the
`events_unbound` kworker running `deferred_probe_work_func` — the strongest lead
so far for the crawling first boot above, which predates the gadget console and
was undiagnosable without it. The boards have no audio use, so
`fixpi/tasks/sunxi.yml` now writes
`/etc/modprobe.d/fpgas-sunxi-no-audio.conf` into the root blacklisting
`sun4i_codec`, `sun8i_codec_analog` and `sun8i_adda_pr_regmap`. A root blacklist
is enough to cover every load path because none of the three are in the sunxi
initramfs — they load only from udev's DT-alias coldplug once the real root is
mounted — and `verify-pi` asserts they stay unloaded on Orange Pi hardware.

:::{note}
The Oops report names a board on hub port `1-1.3.3`, which is not one of the
five ports in the mapping table below (`1-1.2.2`, `1-1.2.3`, `1-1.2.4`,
`1-1.3.1`, `1-1.3.2`) and not in `sunxi_boards`. Either a sixth board was
cabled after the mapping was written, or the port was recorded wrongly.
:::

**Boards dying part-way into uptime (2026-09-02).** On the same day, four of the
five boards (p20 to p23) were found dead 19 to 36 minutes into uptime: the USB
gadget still enumerated, PoE still drew 1.5–2.5 W, but there was no ping or ssh,
and each console log ended mid-normal-operation with `fpgas-cam.service`
crash-looping (`status=255/EXCEPTION`). This may be a separate problem from the
boot-time Oops; the next hang will be on the captured consoles.

**A two-minute `udevadm settle`.** `ifupdown-pre.service` sat through its full
two-minute settle on an H3 while the rest of userspace took about 14 s. It is
masked to `/dev/null` in the root along with `networking.service`, described
under [boot-time configuration](pi-services.md#boot-time-configuration); the underlying
stuck udev event was never identified.
