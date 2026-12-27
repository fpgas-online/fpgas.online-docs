---
type: how-to
owner: documentation maintainers
reader: someone using a demo board's serial port with their own tool
review: 2027-06-20
---

# How to stop the fpgas-tt daemon and start it again

**You want to run a tool on the serial port of a Tiny Tapeout FPGA demo board, and the `fpgas-tt` daemon holds that port.**

The board stays on the public site's list while the daemon is stopped, because the list does not ask the daemon. Its pill says "board service not answering" ([seen on 24 December 2026](https://github.com/fpgas-online/fpgas.online-site/issues/329#issuecomment-8041082050)). Its design and upload calls fail with "Pi unreachable" (fpgas.online-site `ttsite/src/ttsite/daemon.py`). So stop it only while nobody uses the board, and keep the stop short: before step 1, check that `status.json` says `"clients": 0`. It is above 0 while anything uses the board through the daemon, such as a `/serial` connection or the daemon's own load.

Why the daemon owns the port is on [Serial port ownership on a Tiny Tapeout FPGA demo board](../overview/serial-port.md). A tool can also drive the board through the daemon's `/serial` socket, which needs no stop.

## What you need

- A shell on the Raspberry Pi that has the board, with `sudo`. A Pi that is not routable from your machine is reached through its site's gateway, as [The welland gateway](../../../sites/welland-gateway.md#reaching-a-pi) shows.
- The tool you want to run, one that opens `/dev/ttboard`, the udev link to the board's USB serial port.
- A tool that copies, replaces or deletes no file on the board. A design reaches the board by streaming ([The Tiny Tapeout stack](../../../setup/tinytapeout.md)).

## Steps

1. On the Pi, run `sudo systemctl stop fpgas-tt` to stop the daemon, which releases `/dev/ttboard`.
2. On the Pi, run your tool on `/dev/ttboard`, and wait until it has closed the port.
3. On the Pi, run `sudo systemctl start fpgas-tt` to start the daemon again, whether or not step 2 succeeded. The board's page then works again.

## Check

After step 3, `sudo fuser -v /dev/ttboard` shows the daemon's process again: user `pi`, command `python3`, with a new PID. Without `-v`, `fuser` prints only the PID.

The board's `status.json`, whose address is on [The Tiny Tapeout stack](../../../setup/tinytapeout.md), says `"reachable": true` again, beside the daemon's own fields. While the daemon is stopped it says `"reachable": false` and `"error": "the connection failed"`. Its `"pi"` field then says whether the board's Raspberry Pi still checks in, and when it was last seen. For a minute or more after the start, its `idle_display` state is `waiting`; it then goes back to `loaded`.

This was walked on a Tiny Tapeout FPGA demo board at welland on 24 December 2026 ([the record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8027710505)).

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| Your tool opens `/dev/ttboard` while the daemon runs, and reads too little or nothing | The daemon opens the port without a lock, so both programs read from it, and each can get only part of the bytes | Close your tool, then stop the daemon first, as in step 1 |
| The board's `status.json` still says `"reachable": false` after your tool ended | The daemon was not started again | Run step 3 |

## Next

- [Serial port ownership on a Tiny Tapeout FPGA demo board](../overview/serial-port.md)
- [The Tiny Tapeout stack](../../../setup/tinytapeout.md)
- [Tiny Tapeout FPGA demo board checks](../checks/index.md)
