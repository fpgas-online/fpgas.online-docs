# Pi models and serial consoles

**You want to know what differs between the Raspberry Pi models in the fleet, and how to reach a Pi's
serial console, before you wire a board to one or debug its UART.**

## Model differences

The fleet runs several Pi models off one root. The differences that bite are
recorded here, or on the page where they were found.

### Raspberry Pi 5

`gpiochip`
: The 40-pin header GPIOs are on **gpiochip15**, not gpiochip0. Tools that
  hardcode `/dev/gpiochip0` — including openFPGALoader's `libgpiod` cable — fail here.

`dtoverlay=disable-bt`
: A no-op on the Pi 5. The overlay is `compatible="brcm,bcm2835"` and resolves
  to `disable-bt-pi5.dtbo`, which only touches the `bluetooth` node; the header
  UART stays disabled. Use `dtoverlay=uart0-pi5` instead, which is what the NFS
  root now carries ([infra
  PR #32](https://github.com/fpgas-online/fpgas.online-infra/pull/32)) — with
  the console consequences described under [Boot-time
  configuration](pi-services.md#boot-time-configuration).

`/dev/ttyAMA0` vs `/dev/ttyAMA10`
: `ttyAMA0` is the RP1 header UART; `ttyAMA10` is the dedicated debug UART. The
  NFS root boots with `console=ttyAMA10` so that `ttyAMA0` is free for the FPGA.

### Compute Module 4 versus Compute Module 5

The two modules are not drop-in replacements for each other, whichever carrier
they are plugged into.

CM4
: `GPIO14 = TXD0` and `GPIO15 = RXD0` at **alt0**, on BCM2711 serial blocks.
  Only `/dev/ttyAMA0` exists. There is no mux option that makes GPIO15 a
  transmitter, so the FPGA's TX **must** land on GPIO15. One correct wiring, no
  software escape.

CM5
: `GPIO14/15` at **alt4** on the RP1, with `/dev/ttyAMA0` and `/dev/ttyAMA10`.
  Like the Pi 5, the RP1 offers several UART instances plus PIO, so pins can be
  reassigned in software. Measured on CM5 Lite modules, but this is the RP1's
  behaviour rather than anything specific to the Lite.

Which module a host carries is inventory: at PS1, for example, pi14 and pi18
are CM4 and pi16 and pi20 are CM5 Lite — see [Compute
blades](../sites/ps1-boards.md#compute-blades).

### Raspberry Pi 3 and 3B+

`disable-bt` and the header UART
: On a Pi 3 the PL011 belongs to Bluetooth, so the 40-pin header gets the mini
  UART unless the overlay frees it — here `disable-bt` does the job it does not
  do on a Pi 5. The netboot image disables Bluetooth, so on the production 3B+
  hosts `/dev/serial0` is `ttyAMA0` (measured 2026-09-06), while a stock image
  lands on `ttyS0`. Per host: [Serial device by
  host](../boards/netv2.md#serial-device-by-host).

USB topology
: No USB-C gadget console. On a Pi 3 or Zero the dwc2 controller *is* the only
  USB there is, so putting it in peripheral mode would cost the board every
  downstream USB port, which on a 3B+ includes the Ethernet; that is why `dwc2,dr_mode=peripheral` above is applied on Pi 4 and Pi 5
  only, and why a 3B+ has one fewer way to watch a boot — [When a Pi does not
  boot](netboot-not-booting.md).

## Serial consoles

A Pi host can have up to three separate serial paths, and the recurring problem
is that more than one thing wants the same one.

**The board's own USB serial.** On a Tiny Tapeout host, the demo board's
RP2040/RP2350 CDC port gets a stable `/dev/ttboard` symlink from a udev rule in
`fpgas-online-tt`, matching `2e8a:0005` and `2e8a:000f` with `GROUP="dialout"`.
`fpgas-tt` holds that port open permanently and fans it out over WebSocket, so
`mpremote` and the programming scripts cannot open it while the daemon runs —
the full consequences are under
[Serial port ownership](../boards/tt-fpga.md#serial-port-ownership).

**The 40-pin header UART.** When the FPGA is going to drive this, the login
console has to be out of the way first, and `stop` alone is not enough because
systemd restarts it — it has to be masked. Which unit to mask depends on the
model, so resolve the device rather than hardcoding `ttyAMA0`:

```console
# Stop early if there is no GPIO UART here -- otherwise the lookup below
# resolves to nothing and the mask silently targets the wrong unit.
$ [ -e /dev/serial0 ] || { echo "no GPIO UART on this host"; exit 1; }
$ GETTY="serial-getty@$(basename "$(readlink -f /dev/serial0)").service"
$ sudo systemctl mask "$GETTY"
$ sudo systemctl stop "$GETTY"
```

The same form is spelled out with its permission and `fuser` follow-up under
[the Fomu UART interface](../boards/fomu-evt.md#uart-interface).
Two related pre-test steps come from the same place: `rmmod spidev spi_bcm2835`
frees GPIO 7–11 for a PMOD loopback, since the SPI kernel modules claim them;
and on a Pi 5 only, `pinctrl set 14 a4; pinctrl set 15 a4` puts GPIO14/15 back
into their UART alternate function after `serial-getty` releases them and they
revert to plain GPIO. A Pi 3 does not need that — its mini UART pins do not
change function.

Masking a getty does not survive a reboot: the root is read-only and the mask
lives in the tmpfs layer. Anything that power-cycles a host — a PoE reset
during a Fomu DFU recovery, for instance — has to re-run the pre-test.

**The USB-C gadget console.** On a Pi 4 or Pi 5 with the peripheral-mode
overlay above, a laptop plugged into the USB-C port sees two CDC-ACM ports:
`ttyGS0` carrying the kernel log from the start of boot, and `ttyGS1` a login
getty. Nothing waits for a host — the gadget enumerates only when one is
plugged in, and boot proceeds identically either way; a board with no USB
device controller never even loads the gadget stack. It is one of four ways the
roles provide to watch a boot, listed under
[When a Pi does not boot](netboot-not-booting.md).

:::{warning}
A design that drives the serial TX line while the kernel console is on the same
UART is not merely noisy: on a Compute Blade at PS1 a 1200-baud FPGA
transmitting into a 115200-baud console produced garbage the kernel parsed as
SysRq commands and eventually hit `reboot`. See [kernel console
SysRq](../boards/acorn/wiring/rpi-5-host.md#kernel-console-on-the-fpga-uart)
for the root cause and the fix, and the `[pi5]` console pinning above for how it
is avoided on the Pi 5 hosts.
:::
