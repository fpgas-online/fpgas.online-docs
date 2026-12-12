---
type: reference
owner: documentation maintainers
reader: someone who runs the welland site and has heard from a visitor that something does not work
review: 2027-06-01
---

# When something does not work

**You run the welland site, and a visitor says that a board or the site does not work**. Find the visitor's words
below. Each part says what to look at first, what you should see, and where to go otherwise. It does not cover ps1.

**Before you touch a board:** somebody else may be using it. A Reset, a power cycle and a run of `fpgas-verify` each
end what a visitor is doing. Looking does not.

About one board:

- [The camera is black](#the-camera-is-black)
- [My upload worked, but the board does not react](#my-upload-worked-but-the-board-does-not-react)
- [My board is gone from the list](#my-board-is-gone-from-the-list)
- [A Tiny Tapeout page says "This board is not offered"](#a-tiny-tapeout-page-says-this-board-is-not-offered)
- [The board does not come back after a Reset](#the-board-does-not-come-back-after-a-reset)

About the whole site:

- [All boards are gone from the list](#all-boards-are-gone-from-the-list)
- [The site does not open](#the-site-does-not-open)
- [The browser warns about the certificate](#the-browser-warns-about-the-certificate)
- [Several boards behave oddly after an update](#several-boards-behave-oddly-after-an-update)

## Where to look

[The management page](https://welland.fpgas.online/management/) lists the failures first, and needs no login. It links
two pages that this page uses:

- **Raspberry Pis**, [the table of the Pis](https://welland.fpgas.online/fleet/): one row for each Pi. The serial number
  opens the Pi's own page.
- **Switch ports**, [the table of the ports](https://welland.fpgas.online/management/switches/): each port's power and link.

A mouse held on a mark shows the reason. On a phone, open the Pi's own page instead. Under **Events**, open **JSON** in
the row whose stage is `fpga-verified`.

A host's name says where it is plugged in: `pi-swS-pP` is switch `S`, port `P`, and its address is `10.21.S.P`. In the
commands below, put your host's name and numbers in place of these. [Logging in](../setup/access/logging-in.md) has the
`ssh` command for the gateway and for a Pi.

## One board

### The camera is black

**Look first:** which board is it? A NeTV2's picture is its own HDMI output, which is black until a design drives it.
That is no fault ([what each camera shows](../user/boards/camera.md#what-the-camera-points-at)).

For any other board, see on the gateway when the picture last arrived:

```console
$ stat -c '%y' /srv/streams/hls/source/pi-swS-pP.m3u8; date
```

**You should see** two times a few seconds apart. The picture arrives, so ask the visitor to load the page again.

**If the first time is old, or there is no such file,** the Pi sends nothing. On the Pi:

```console
$ systemctl status fpgas-cam
```

- `active (running)`: it has a camera and tries to send. `journalctl -b -u fpgas-cam` has its messages.
- `status=78`: it found no camera. Somebody at the site has to look: [stop here](#when-you-have-to-stop).

[The camera on a Pi host](../setup/pi/camera.md) says how the picture travels.

### My upload worked, but the board does not react

**Look first:** did the visitor load the file? The upload only copies it to the Pi. A command in the page's terminal
loads it into the FPGA.

**You should see,** on an Arty A7 or an Acorn, a last line that ends with `done 1`. Send the visitor the page for the board:
[Arty A7](../user/boards/arty-a7/load.md), [Acorn](../user/boards/acorn/load.md) or [NeTV2](../user/boards/netv2/load.md).

**On an Acorn,** a load without the page's detach step makes the Pi restart. The upload is then gone, and the visitor
has to start again from the first step.

**If the load ends with `done 0`,** the FPGA did not take the design. Most often the file was built for another FPGA.

### My board is gone from the list

**Look first** at its row in [the table of the Pis](https://welland.fpgas.online/fleet/), in the column State.
If every board is gone, go to [All boards are gone from the list](#all-boards-are-gone-from-the-list).

| State | Meaning | What to do |
|---|---|---|
| ⟳ checking | the Pi started, and tests its board | wait a few minutes |
| ● operational | the board is on the list | ask the visitor to load the list again |
| ! needs attention | the check did not pass, or the Pi stopped checking in | read the reason, and look it up in [Common failures](../verify/common-failures.md) |
| ○ missing | not heard from for hours | go to [The board does not come back after a Reset](#the-board-does-not-come-back-after-a-reset) |

**If the reason is a loose cable or a missing board,** one power cycle is worth a try. The same result again means that
somebody at the site has to look: [stop here](#when-you-have-to-stop).

### A Tiny Tapeout page says "This board is not offered"

**Look first** at the sentence after those words. Under it, **What the boot check said** opens the check's own words.

| The page says | What to do |
|---|---|
| its boot check "could not read what it is", or its software or wires "could not be checked" or "could not be tested" | press **Power-cycle board** once, and look again after ten minutes |
| "a switch on it is in the wrong position", or "something on the wires" | nothing helps from afar: [stop here](#when-you-have-to-stop) |
| "it did not pass one of its tests" | look the check's own words up in [Common failures](../verify/common-failures.md) |
| "the check does not know its software to work with the chip it carries" | [stop here](#when-you-have-to-stop), and write no file to the board |
| its Raspberry Pi "is on the setup / config port" | leave it: somebody is setting it up |
| "it passed, but something else on its Raspberry Pi did not" | read that Pi's row in [the table of the Pis](https://welland.fpgas.online/fleet/) |

**If the page says "This board is not ready"** instead, load it again after a few minutes. After half an hour, press
**Power-cycle board** once.

**You should see** the Commander on the page again when the check has passed.

### The board does not come back after a Reset

**Look first** at the clock. A Pi takes about two minutes to start, and then tests its board for some minutes more.
After fifteen minutes, look at its port in [the table of the ports](https://welland.fpgas.online/management/switches/).

| Columns PoE and Link | Meaning | What to do |
|---|---|---|
| ⊗ (a cross) | the port's power is off | press its **⏻** once to turn it on |
| 🔍 (a magnifier), no link | the power is on, and nothing draws it | [stop here](#when-you-have-to-stop): somebody at the site has to look |
| ⚡ (a flash), no link | the Pi has power and does not start | power-cycle it once, as below |
| ⚡ (a flash), a link | the Pi starts, and stops on the way | [When a Pi does not boot](../setup/netboot/not-booting.md) |

**To power-cycle a port there,** press **⏻** to turn it off, wait for the countdown to end, and press it again to turn it on.
The button asks no question first, so read the port number twice: the next row is another visitor's board. The badge in
the column Link is a button too, and switches the network off.

**You should see** ⚡ and a link, and after some minutes ● in the column State.

## The whole site

### All boards are gone from the list

**Look first** at the gateway. **Power-cycle nothing:** the boards may be working, with visitors on them. The list is
filled by two services on the gateway, and empties within minutes when either stops:

```console
$ systemctl is-active mosquitto fleet-consumer
```

**You should see** `active` twice.

**If one is not active,** read why, then start it:

```console
$ sudo journalctl -u mosquitto -u fleet-consumer -n 50
$ sudo systemctl restart mosquitto fleet-consumer
```

The boards return by themselves as their Pis report. If they do not within ten minutes, [stop here](#when-you-have-to-stop).

**If both are active,** open [the table of the Pis](https://welland.fpgas.online/fleet/). After an update of the Pi
root every Pi restarts, so many of them show ⟳: go to
[Several boards behave oddly after an update](#several-boards-behave-oddly-after-an-update).

### The site does not open

**Look first** from your own machine, over both kinds of address:

```console
$ curl -4 -sS -o page4.html -w '%{http_code}\n' https://welland.fpgas.online/fpgas/
$ curl -6 -sS -o page6.html -w '%{http_code}\n' https://welland.fpgas.online/fpgas/
```

**You should see** `200` from each. At a home without IPv6 the second cannot connect, and says nothing about the site.

- **Only the first fails:** the gateway works. The fault is in the network above it, which IPv4 visitors come through:
  [stop here](#when-you-have-to-stop).
- **Only the second fails,** and other sites open over IPv6: the same services answer both, so this is the network too:
  [stop here](#when-you-have-to-stop).
- **Both fail:** log in to the gateway and look at the web services and the disk, as below.

:::{warning}
Never stop or restart `nftables`. Stopping it removes every rule: the boards are no longer kept apart, and a visitor's
own `ssh` no longer reaches one. Do not reboot the gateway either: every Pi has its root there.
:::

```console
$ systemctl is-active nginx gunicorn daphne redis-server
$ sudo nginx -t
$ df -h / /srv
```

**You should see** `active` four times, `test is successful` in nginx's last line, and no disk at 100 %.
[What runs on a gateway](../setup/gateway/services.md) says what each service does. `sudo journalctl -u NAME -n 50` says
why one stopped, and `sudo systemctl restart NAME` starts it. A restart of nginx cuts every visitor's terminal and video.

**If the gateway does not answer `ssh` either,** [stop here](#when-you-have-to-stop).

### The browser warns about the certificate

**Look first** at the name in the visitor's address bar, then on the gateway:

```console
$ sudo certbot certificates
```

**You should see** that name under `Domains:`, and `VALID` with the days left in the line `Expiry Date:`.

**If it is valid there and the browser still warns,** or it has expired, follow
[Certificates and the web at welland](../setup/gateway/certificates.md#check).

### Several boards behave oddly after an update

Every Pi runs from one root on the gateway. After an update of that root, a Pi that has not restarted may fail with
`Stale file handle`.

**Look first** for an update that has not ended, on the gateway:

```console
$ sudo cat /srv/nfs/rpi/bookworm/root/etc/nfsroot-watchdog/update.lock
```

**You should see** `No such file or directory`: the update has ended. The Pis restart by themselves, one after the other,
within about 40 minutes. In [the table of the Pis](https://welland.fpgas.online/fleet/), the column Root marks a Pi whose
root is older than the newest one. On a Pi, `nfsroot-watchdog status` says what it plans.

**If it prints a line with a time,** an update is running, or has failed. Power-cycle nothing: a Pi that starts now gets a
half-made root. Tell the person who ran the update the same day, because the Pis stop waiting for it after 24 hours.

**If boards stay odd after they have restarted,** the new root may be at fault.
[Updating the NFS root](../setup/netboot/update-root.md#to-go-back) says how to go back. That needs the automation key and
the vault password, so without them [stop here](#when-you-have-to-stop).

## When you have to stop

Stopping is a good answer. A second power cycle for the same fault repairs nothing, and ends another visitor's work.

[Open an issue in fpgas.online-infra](https://github.com/fpgas-online/fpgas.online-infra/issues/new). It is public, so
leave out passwords, keys, and the visitor's name and address. Write:

- the board's name, its host's name, and the Pi's serial number;
- what the visitor saw, in their words, and when, with the time zone;
- the reason from the Pi's own page, copied as text;
- what the commands above printed;
- what you did, and what changed after it.

Tell the visitor that the board waits for somebody at the site, and that another board on the list works.
