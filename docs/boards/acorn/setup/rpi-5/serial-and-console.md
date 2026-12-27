---
type: explanation
owner: documentation maintainers
reader: someone asking why a Pi 5 with an Acorn is set up this way
review: 2026-11-10
---

# The serial port, the console and JTAG on a Raspberry Pi 5

This page explains why a Raspberry Pi 5 that carries an Acorn is set up as [the Pi's settings](pi-settings.md) say. It covers the serial pair, the kernel console and JTAG. The values to set are on the settings page. It gives no commands, which are in [How to run JTAG by hand on an Acorn on a Raspberry Pi 5](../../checks/jtag-by-hand.md).

## The serial pair is a crossover

The serial pair is a null-modem crossover. The FPGA's transmitter (K2) lands on the Pi's receiver (GPIO15 / RXD0), and the FPGA's receiver (J2) lands on the Pi's transmitter (GPIO14 / TXD0). This is the Raspberry Pi header convention that `/dev/ttyAMA0` uses, and the one the NeTV2 boards use ([NeTV2 primary UART](/boards/netv2/setup/wiring.md#primary-uart)).

On GPIO14 and GPIO15, a Pi 5's RP1 offers its hardware UART0 only as `TXD0` on 14 and `RXD0` on 15 (`pinctrl funcs 14,15` at welland). Raspberry Pi's device tree for the RP1 ([`rp1.dtsi`](https://github.com/raspberrypi/linux/blob/73f9ff1d14b6/arch/arm64/boot/dts/broadcom/rp1.dtsi)) has no UART0 pin group where they swap. The RP1's PIO block (`/dev/pio0`, the `rp1_pio` module) could run a UART on any pin. fpgas.online-test-designs has no driver for that: its `verify`, `designs` and `packaging` hold none. So the fleet uses the crossover everywhere, and one cable design works on every host.

## The overlay

A Pi 5 needs an explicit overlay for this UART. Its device tree ships the RP1 header UART (`serial0`) disabled: `rp1_uart0` is `status = "disabled"` in `rp1.dtsi`, and [`bcm2712-rpi.dtsi`](https://github.com/raspberrypi/linux/blob/73f9ff1d14b6/arch/arm64/boot/dts/broadcom/bcm2712-rpi.dtsi) does not enable it. The `dtoverlay=disable-bt` line only touches Bluetooth on a Pi 5. Without `[pi5] dtoverlay=uart0-pi5` in `config.txt` there is no `/dev/ttyAMA0`. The Welland NFS root ([Raspberry Pi 5](../../../../setup/pi.md#raspberry-pi-5)) sets this and the console setting below, and the fleet's playbook `verify-pi.yml` checks both.

## The kernel console

Enabling the overlay also makes `console=serial0` resolve to `ttyAMA0`, which would put the kernel console on the FPGA's serial pins. Raspberry Pi's `bcm2712-rpi.dtsi` names `uart0` as `serial0`, and `uart10` as `serial10`, its `stdout-path`. So the Pi 5s use `console=ttyAMA10`, the dedicated debug connector, through `[pi5] cmdline=cmdline-pi5.txt`. The getty that systemd derives from the console lands there too, as the fleet's playbook notes.

A Pi 5 at welland matched this on 24 December 2026 ([the walk's record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8028428001)). Its `/proc/cmdline` had `console=ttyAMA10,115200`, its `stdout-path` was `serial10`, and its serial gettys ran on `ttyAMA10` and the USB gadget's `ttyGS1`, none on `ttyAMA0`. Its `/dev/serial0` link pointed to `ttyAMA10`, though, not to the device tree's `serial0`. A rule in `/etc/udev/rules.d/99-com.rules` (lines 14 to 41, the root's bookworm copy) adds `serialN` links to `ttyAMA` devices, so it very likely made this one. So on this Pi, and very likely on the other Pi 5s sharing its root, `/dev/serial0` is the debug connector; the FPGA's pair is `/dev/ttyAMA0`.

The FPGA drives K2 at its design's own baud rate: 1200 for pin-ID, and 115200 for the UART test designs ([test-designs](https://github.com/fpgas-online/fpgas.online-test-designs/blob/d94e0fd/designs/pmod-pin-id/gateware/pmod_pin_id_acorn.py), `build_helpers.py`). The fpgas.online Acorn design in flash starts at 1200 and can move to 921600 (test-designs `acorn_pcie_soc.py` at 59fc812, lines 78-79). A console on that UART reads the bytes as garbage, and some of them are SysRq commands such as `reboot(b)` and `crash(c)`. That is why SysRq is switched off with `kernel.sysrq=0` as well.

## JTAG

JTAG uses the Pi's SPI0 pins. On a Pi 5 at welland, `pinctrl get 8-11` showed GPIO8-11 unclaimed as the boot left them, on 23 December 2026 ([the record](https://github.com/fpgas-online/fpgas.online-test-designs/issues/120#issuecomment-7973609757)). On 21 December 2026 the boot check, `jtag` test included, passed with `spidev` and `spi_bcm2835` loaded ([the record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-7894630999)). So the SPI modules do not have to be unloaded. Both cables leave the pins claimed after use, and the reset sequence of [JTAG by hand](../../checks/jtag-by-hand.md) ends by setting them to inputs.

The 40-pin header's chip is the one `gpiodetect` lists as `pinctrl-rp1`, `/dev/gpiochip15` under kernel 6.12. The `libgpiod` cable opens `/dev/gpiochip0` unless `--device` names another chip ([openFPGALoader](https://github.com/trabucayre/openFPGALoader/blob/6fa658b/src/libgpiodJtagBitbang.cpp), line 43), and the check does not pass `--device`. Without a link between the two, openFPGALoader fails with `JTAG init failed with: Unable to open gpio chip`. The link is made in devtmpfs, so it goes in again at each reboot. The `rp1pio` cable drives JTAG from the RP1's PIO block instead and needs `/dev/pio0`, which the check's `rp1-pio` test opens.

Making that link needs `sudo`, and `openFPGALoader` does not. Raspberry Pi OS gives the GPIO chips to the group `gpio` ([its udev rule](https://github.com/RPi-Distro/raspberrypi-sys-mods/blob/pios/trixie/usr/lib/udev/rules.d/99-com.rules), `99-com.rules`). Where the `openfpgaloader-fpgasonline-git` package is installed, its own rule, openFPGALoader's `99-openfpgaloader.rules`, comes after that one and gives them to `plugdev`, mode 664 (its line 6). So the group that counts there is `plugdev`. On the fleet's bookworm root on 24 December 2026, Raspberry Pi OS's rule was at `/etc/udev/rules.d/99-com.rules`, and the chips were `root plugdev`, mode 664.
