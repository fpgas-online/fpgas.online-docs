---
type: how-to
owner: documentation maintainers
reader: someone who needs a program to use a Tiny Tapeout board's serial port on its Raspberry Pi
review: 2027-06-20
---

# How to free a Tiny Tapeout board's serial port from fpgas-tt

**You want to run a program on the serial port of a Tiny Tapeout chip demo board, and the `fpgas-tt` daemon holds that port.**

The daemon opens the port without a lock, so your program can share its bytes with the daemon: stop the daemon first. Meanwhile the board stays listed, but the Commander cannot connect: the site hands its socket to the daemon's port (fpgas.online-site `ttsite/src/ttsite/views.py`, `serial_ws`; fpgas.online-infra `ansible/roles/ttsite/templates/ws-board.conf.j2`). Its status pill says "board service not answering", as on an FPGA board's page on 24 December 2026 ([the record](https://github.com/fpgas-online/fpgas.online-site/issues/329#issuecomment-8041082050)). So before step 1, check that the board's `status.json` says `"clients": 0`: nobody is using the board through the daemon.
This page does not cover installing the daemon: [The Tiny Tapeout stack](../../../setup/tinytapeout.md).

## What you need

- A shell on the board's Raspberry Pi, with `sudo`.
- The program that needs the port, ready to run on `/dev/ttboard`, the udev link to the board's USB serial port.
- A program that copies, replaces or deletes no file on the board ([The Tiny Tapeout stack](../../../setup/tinytapeout.md)).

## Steps

1. On the Raspberry Pi, stop the daemon with `sudo systemctl stop fpgas-tt`; the port is free.
2. On the Raspberry Pi, run your program on `/dev/ttboard` and close it when it is done.
3. On the Raspberry Pi, start the daemon with `sudo systemctl start fpgas-tt`; the board's page works again.

## Check

The daemon runs again: `systemctl is-active fpgas-tt` prints `active`, and `sudo fuser -v /dev/ttboard` shows its python3 process, with a new PID.

```console
$ systemctl is-active fpgas-tt
active
```

The board's `https://tinytapeout.fpgas.online/board/<slug>/status.json` says `"reachable": true` beside the daemon's own fields. While the daemon is stopped it says `"reachable": false` and `"error": "the connection failed"`. Its `"pi"` field then says whether the board's Raspberry Pi still checks in, and when it was last seen. On a chip board the daemon's fields include `"kind": "other"` and a `safe_start` state.

This was walked on a Tiny Tapeout 7 chip demo board at welland on 24 December 2026 ([the record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8028682390)). Step 2's program there was `stty -F /dev/ttboard -a`, which only reads the port's settings.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| Your program opens `/dev/ttboard` while the daemon runs, and reads too little or nothing | The daemon opens the port without a lock, so both programs read from it, and each can get only part of the bytes | Close your program, then stop the daemon first, as in step 1 |
| The board's `status.json` still says `"reachable": false` after your program ended | The daemon was not started again | Run step 3 |

## Next

- [Tiny Tapeout chip demo board wiring to a Raspberry Pi](wiring.md)
- [The Tiny Tapeout chip demo boards](../overview/board.md)
- [Serial port ownership on a Tiny Tapeout FPGA demo board](../../tt-fpga/overview/serial-port.md)
