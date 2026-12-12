---
type: reference
owner: documentation maintainers
reader: someone whose Acorn on a Raspberry Pi 5 does not answer on its wires
review: 2026-11-10
---

# Acorn wiring faults on a Raspberry Pi 5

**Your Acorn on a Raspberry Pi 5 does not answer on JTAG or on its serial port, and you want the likely cause.**

Which wire goes where is on [Acorn wiring on a Raspberry Pi 5](../setup/rpi-5/wiring.md). The Pi's settings are on [A Raspberry Pi 5's settings for an Acorn](../setup/rpi-5/pi-settings.md).

Each row gives what you see, the likely cause, and the fix.

| Problem | Likely cause | Fix |
|---------|--------------|-----|
| GPIO pins don't respond | Cable wired incorrectly | Buzz each wire from its Pico-EZmate position (pin 1 = GND, nearest the M.2 edge) to its pin in [the wiring tables](../setup/rpi-5/wiring.md) |
| `JTAG init failed with: Unable to open gpio chip` | The `libgpiod` cable opens `/dev/gpiochip0`, which is missing or not the header's chip | link it to the chip `sudo gpiodetect` lists as `pinctrl-rp1`, numbered 11 to 15: for `gpiochip15`, `sudo ln -sfn /dev/gpiochip15 /dev/gpiochip0` |
| No `/dev/ttyAMA0` | RP1 uart0 disabled; `disable-bt` does not enable it on bcm2712 | `[pi5] dtoverlay=uart0-pi5`: [How to set up a Raspberry Pi 5 for an Acorn](../setup/rpi-5/set-up-pi.md) |
| Board hung, ~0.4 W on PoE instead of ~8 W | Wedged Pi 5 | Unplug everything that can feed the Pi for ten seconds, or switch its PoE port off and on, then wait over 90 s |
| Pi reboots when a serial design loads | Kernel console on the FPGA UART; SysRq | `console=ttyAMA10` and `kernel.sysrq=0`, set on [the same page](../setup/rpi-5/set-up-pi.md) |
