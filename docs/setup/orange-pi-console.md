# Reading an Orange Pi's console and checking it

**An Orange Pi at welland is misbehaving and you want its console, and to check whether it is healthy.** You
need a login on the hub host and on the gateway. Which board is where is on [Orange Pi H3 hosts](orange-pi.md).

## Reading a console

Once Linux runs, each board's OTG cable presents a `0525:a4a7 Linux-USB Serial
Gadget` (`fpgas.online usb-console`) to the hub host with two CDC-ACM ports.
`/dev/serial/by-path/platform-xhci-hcd.0-usb-0:<hub port>:2.0` is the kernel log
(`fpgas-usb-console.service` on the board, running `dmesg --follow`) and `…:2.2`
is a login getty. The hub host's `fpgas-usb-console-log@ttyACM*.service` appends
the log port to `/var/log/fpgas-usb-console/<hub port>.log` from the moment the
gadget enumerates. Both units are described under [Pi
services](pi-services.md); here they are the only console the boards have.

Every path below is keyed by the board's **hub port**, not by its hostname or
its switch port, so start from the [board mapping](orange-pi.md#board-mapping) to turn the
board you care about into a `1-1.x.y` string: `1-1.3.1` is pi-sw2-p21.

```console
$ # the hub host
$ ssh tim@10.21.2.30
$ # hub port :2.0 is the kernel log, :2.2 the getty
$ ls -l /dev/serial/by-path/ | grep ':2.0'
$ # captured from the first byte -- 1-1.3.1 is pi-sw2-p21
$ tail -f /var/log/fpgas-usb-console/1-1.3.1.log
$ # the login getty on the same cable
$ picocom /dev/serial/by-path/platform-xhci-hcd.0-usb-0:1.3.1:2.2
```

What a healthy boot looks like on the clock: a board reaches `multi-user` about
35–52 s after power-on and its gadget enumerates on the hub host at about 55 s,
so the log file starts appearing then (2026-08-28 and 2026-08-29); sshd answers
at about 96 s (2026-08-29). A board PoE-cycled while the SD-booted hub host was
already up was back in 72 s (2026-08-28 evening). Anything much past that is the
flake under [Known issues](orange-pi-recover.md#known-issues), not a slow boot.

- The board replays its whole ring buffer to every *USB attach*. A second reader
  on an already-attached port sees only new lines; to replay again, restart
  `fpgas-usb-console` on the board.
- Open the port once, in raw mode — `picocom`, `tio` or the logger. An `stty -F`
  before a `cat` opens and closes the port in cooked mode and drops the start of
  the stream.
- A board that crawls on its first boot now leaves its kernel log in
  `/var/log/fpgas-usb-console/<hub port>.log` on the hub host, which is how the
  audio-codec Oops below was finally found.

Verified 2026-08-29 on pi-sw2-p21: `ttyACM0`/`ttyACM1` at `1.3.1`, 1.1 MB of log
replayed in 4 s, and `pi-sw2-p21 login:` on the second port. A cold PoE cycle of
pi-sw2-p20 the same day was captured from `[    0.000000] Booting Linux` — the
gadget enumerated 55 s after power-on and the logger wrote `1-1.2.2.log` from
the first byte. The capture-from-enumeration design exists because the cmdline
carries `systemd.log_level=debug`, under which the 1 MB ring buffer wraps within
minutes and a late reader cannot recover the early boot.

### No USB host attached does not block or delay the boot

Tested 2026-08-29 on pi-sw2-p20 by disabling its hub port in sysfs
(`/sys/bus/usb/devices/1-1.2:1.0/1-1.2-port2/disable`) one second after
`fpgas-felboot` loaded U-Boot, so the OTG link was dead for the whole boot:

| Check | Result |
| --- | --- |
| `systemd-analyze` | `15.693s (kernel) + 48.248s (userspace) = 1min 3.941s`, `graphical.target` after 40.8 s |
| `systemctl is-system-running` | `running`, `systemctl --failed` empty |
| gadget | `/sys/class/udc/musb-hdrc.2.auto`, `/dev/ttyGS0`, `/dev/ttyGS1` present |
| units | `fpgas-usb-console.service` and `serial-getty@ttyGS1.service` both `active` |
| sshd | reachable 96 s after power-on |

Re-enabling the port made the gadget enumerate immediately (`0525:a4a7`,
`ttyACM2`/`ttyACM3` at `1-1.2.2`) and the log resumed streaming. Note that the
board had by then been up for two minutes with `systemd.log_level=debug` and the
ring buffer had already wrapped past `Booting Linux` — exactly why the hub host
captures from enumeration rather than reading on demand.

## Verifying

```console
$ # from the infra checkout, against all five boards -- not the hub host
$ uv run ansible-playbook -i 10.21.2.20,10.21.2.21,10.21.2.22,10.21.2.23,10.21.2.24, \
    ansible/verify-pi.yml -u pi -e verify_pi_hosts=all --skip-tags hw-camera,hw-fpga
```

The `hw-sunxi` group asserts that each Orange Pi runs an `armmp` kernel on
`armv7l`, that the audio codec modules stay unloaded on Orange Pi hardware, and
that the hub host has an `fpgas-felboot@<usb>` instance for every board declared
for it in `sunxi_boards`. Because a netbooted Pi's journal is volatile and
rotates fast, `fpgas-felboot.sh` writes a per-board success marker under
`/run/fpgas-felboot/` and that is what the check reads.

:::{note}
The runbook's own line is
`-i 10.21.2.20,10.21.2.21,10.21.2.23,10.21.2.24,10.21.2.30,` — four boards plus
the hub host. Both halves of it are now stale. It was written before `1/g22` was
resolved, so it misses `10.21.2.22`, the fifth board; and it predates the hub
host's move to an SD card the same evening, after which `verify-pi.yml` does not
apply to `pi-sw2-p30` at all (no `pi` user, not the NFS root). The hub-host half
of `hw-sunxi` therefore has to target p30 as another account or move to the
fleet repository; until it does, run the boards only, as above.
:::

Deployment result on 2026-08-28: a hub-host reboot fired `fpgas-felboot@` for
all four boards then known within its 19 s boot, and staggered PoE cycles
reached `multi-user` in 49 s (p20), 52 s (p23) and 35 s (p24) — 16 s of kernel
plus 19–37 s of userspace — on the production root with kernel
`6.1.0-50-armmp`. `verify-pi.yml` including `hw-sunxi` was green on the four
boards and the hub host, p21 after its second cycle.
