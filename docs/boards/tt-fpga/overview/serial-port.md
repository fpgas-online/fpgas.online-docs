---
type: explanation
owner: documentation maintainers
reader: someone using a demo board's serial port with their own tool
review: 2027-06-20
---

# Serial port ownership on a Tiny Tapeout FPGA demo board

**You want to use a demo board's serial port from a tool of your own, and want to know who holds it.**

The steps to stop and start the owner are on [How to stop the fpgas-tt daemon and start it again](../setup/stop-daemon.md). How the daemon fits into the site is on [The Tiny Tapeout stack](../../../setup/tinytapeout.md), and its options are in its [README](https://github.com/fpgas-online/fpgas.online-tt/blob/main/README.md).

## The port and its owner

The demo board shows up on the Raspberry Pi as `/dev/ttyACM0`, with VID:PID `2e8a:0005` or `2e8a:000f`. A udev symlink, **`/dev/ttboard`**, points at it, and it is the name the Pi daemon opens.

The serial port has a permanent owner. Every Tiny Tapeout host runs the [`fpgas-tt`](https://github.com/fpgas-online/fpgas.online-tt) daemon, which holds `/dev/ttboard` open at 115200 baud. It fans the port out as a WebSocket on port 8765, with `WS /serial` and `GET /health`. At welland each board host is on its own VLAN, so the daemon's port is reachable only from the host itself and the gateway. While the daemon runs, `sudo fuser -v /dev/ttboard` shows the daemon's python3 process.

## What that means for a tool

The daemon opens `/dev/ttboard` without a lock, so another tool can open it too, and the two then share the bytes. So the daemon is stopped first and started again afterwards. The tools documented for the board are the check's: [How to install the Tiny Tapeout FPGA packages](../setup/packages.md). The other way is to drive the board through the daemon's `/serial` socket.

The daemon must be started again, because the board is on a public web site while you work. With the daemon stopped, the board stays on the site's list, but its design and upload calls fail with "Pi unreachable" (fpgas.online-site `ttsite/src/ttsite/daemon.py`). Its status pill says "board service not answering", as seen on 24 December 2026 ([the record](https://github.com/fpgas-online/fpgas.online-site/issues/329#issuecomment-8041082050)). The bitstream-loading and design-listing features live in the daemon, as `/designs` and `/bitstream`, with demos from the `fpgas-online-tt-demos` package. The public site uses them.

## How a test reaches the FPGA UART

The recommended access is through the RP2350 USB bridge. The RP2350 connects to the same FPGA pins on GPIO20 and GPIO37. It bridges UART data to the USB CDC serial port `/dev/ttyACM0`.

A test uses `--port /dev/ttyACM0 --board tt --skip-banner` at 115200 baud. It needs RP2350 firmware configured to bridge its UART1 on GPIO20/37 (the signals Tiny Tapeout calls UART0). The UART pins are in [the pin mapping](pin-mapping.md#uart-interface).

Four reasons make the bridge the recommended access:

- Raspberry Pi GPIO11 (to the FPGA's RX) and GPIO4 (from its TX) are **not a hardware UART pair**. The BCM2711 has no UART assignable to them in these directions.
- The NFS boot image has no device tree overlay files, and the root filesystem is read-only.
- Software bit-bang UART at 115200 baud is unreliable under a non-RT Linux kernel.
- The RP2350 has hardware UART peripherals that can be configured for these pins.

Access through the Raspberry Pi GPIO is not feasible. The Raspberry Pi would have to transmit on GPIO11 and receive on GPIO4. On the BCM2711, UART3 has its TX, not its RX, on GPIO4, and no UART has its TX on GPIO11. Without hardware UART support, these pins cannot reliably serve as a serial port at 115200 baud.
