---
type: explanation
owner: documentation maintainers
reader: someone who looks after the web application or changes its code
review: 2027-01-12
---

# The web application

One Django project, `pib`, is the whole web tier. On `fpgas.online` and the
per-site names such as `ps1.fpgas.online` and `welland.fpgas.online` it serves
the classic board pages: a grid of boards, one page each, a camera feed and a
terminal. On `tinytapeout.fpgas.online` the same process serves the Tiny Tapeout
catalogue instead, chosen by the `Host` header alone. Nothing on either host
asks anyone to log in and nothing reserves a board. This page covers what a
visitor sees, which Django apps the project is made of, the URL map, and how the
`site` role puts it on the gateway.

## What a user sees

The front page of a site is the board grid. Each board gets a card with its
hostname, the FPGA board fitted to it, a live HLS camera thumbnail playing
through video.js, and a "Use this FPGA" link to the board page. Nothing on the
card is interactive beyond the video controls. Which boards are on it is a site
fact, not a platform one: the public grids are [PS1's](https://ps1.fpgas.online/fpgas/) and [Welland's](https://welland.fpgas.online/fpgas/).

The board page (`fpga.html`) is one screen with everything on it:

- **Pi controls** — "Reset" power-cycles the board's switch port, "Reconnect the status log"
  reopens the status WebSocket, "Restart the video" reloads the HLS player,
  "Reconnect the terminal" reloads the terminal, and "Ping" asks the server to ping the Pi
  and stream the output back.
- **Demos** — "Blink LEDs", "Load MicroPython", "Boot Linux" and "Check Wire".
  These are not server calls: `demos.js` pushes the demo into the browser
  terminal below with `wssh.send()`, one call per line, so a demo is exactly
  what an operator would have typed. Each of the first three sends two lines, a
  `cd` into a directory under `~/Demos` and `./run_demo.sh`; "Check Wire" sends
  four, ending in `python3 t1.py` and `echo $?`.
- **The camera** — the board's HLS stream, played inline.
- **The terminal** — a WebSSH iframe connected to the Pi as the `pi` user,
  filling most of the page.
- **Upload** — a form that takes a file and writes it into the Pi's `Uploads`
  directory over SFTP. When the Pi cannot be reached, the page says so and says
  whether any of the file arrived.
- **A status log** — a read-only text area fed by the status WebSocket, with a
  box for sending a test message and a "Check PoE" button that reads the switch
  port's power state.

Some of that happens without being asked. `dcws.js`, the WebSocket client that
ships with `pistat` but drives this `pibfpgas` page, checks the PoE state as
soon as it connects, reconnects the terminal when the Pi reports that its ssh
server has started, and reloads the video player when the Pi reports its camera
is up — so a board that was reset comes back on its own.

Below that is an "Accessing directly" block with the commands to bypass the page
entirely: an ssh command with the board's own forwarded port, the matching `scp`
into `Uploads`, and a playlist URL for a desktop player.

```console
$ ssh -p <port> pi@<site>
$ scp -P <port> * pi@<site>:Uploads
$ vlc https://<site>/live/<hostname>.m3u8
```

The Tiny Tapeout board page is laid out the same way but built from different
parts — the chip, the RP2040 and the Pi-side daemon behind it are
[The Tiny Tapeout stack](tinytapeout.md). What the page itself shows is the
board's camera beside an embedded Commander app, a status pill polled from
`status.json`, a "Power-cycle board" button (only for boards on the first
switch, because the PoE view drives that switch alone), a "Reset video" button,
an "About this board" panel listing the PCB, the PMODs fitted and where the
board lives, and a status log. On boards of kind `fpga` there is also a
gallery of the designs on the board with a "Run" button each, and an
"Upload your own bitstream" form capped at 256 KiB.

None of this is gated. There is no login, no account and no reservation: anyone
who loads the page can reset a board, run a demo, or type into its terminal, and
several people can be doing that to the same board at the same time. The Tiny
Tapeout index says so in as many words — "Anyone can drive these boards — no
login required. Be nice: others may be driving the same board at the same time."
— and the bitstream upload help repeats it: "everyone sees the same board".

## Applications

**`pibfpgas`** owns the board model and the classic pages. It has three views:
the grid, one board by switch port, and a hard-coded Tiny Tapeout variant. The
board record is what supplies the hostname, IP, stream URL, forwarded ssh port,
location and cable colour that the templates render. It also ships `demos.js`
and the page CSS, and the fixtures that seed the boards.

**`pistat`** is the live status channel. A `stat/<name>/<status>` request is
turned into a message on the Django Channels group for that board and pushed to
every browser watching it, with a lookup table that expands terse statuses into
sentences ("Arty board detected", "ssh server started", and a warning that a
kernel boot can take two minutes). The `ping` view runs `ping -c 3` at the board
and streams each output line through the same group. The WebSocket end is
`PiStatConsumer`, one group per board name. Neither view needs a login.
`ping` only accepts a Pi that the board pages offer. The status view accepts any
name, so [anyone who can reach the site can post a line into a board's
log](https://github.com/fpgas-online/fpgas.online-site/issues/189).

**`pibdemos`** holds views that ssh to a Pi and run a demo. No URL reaches it:
the demo buttons on the board page type into the terminal instead.

**`pibup`** is the upload form. `?host=` names the board by its registered
hostname. The view accepts only a board the board pages offer, opens an SFTP
session to its Pi as `pi`, writes the file into `Uploads` and redirects to a
success page. It answers 400 without a host, 404 for a board that is not
offered, 502 when the Pi does not answer or the transfer stops, and 503 when the
site has no usable password for the Pis.

**`ttsite`** is the Tiny Tapeout catalogue: an index that buckets boards into
ASIC, FPGA-emulation and KianV sections, a board page, a curated documentation
index (a static list of links to Tiny Tapeout's own docs, the Commander fork and
this instance's design spec), a cached `status.json` health probe, and three
thin proxies to the Pi-side daemon for the design gallery and bitstream upload.
The proxies pass the daemon's status code and JSON body through unchanged, cache
successful reads for a few seconds, and answer 404 for a board that is not live
or not an FPGA board and 502 when the Pi cannot be reached.

**`snmp_switch`** is not in this repository at all: it comes from the
`fpgas-online-poe` package, installed as a dependency, and provides the power
views — read a port's state, toggle one port, toggle or turn off all of them.
Every power change is also announced on the board's `pistat` group, so the
status log on the page narrates the power cycle. The switch side of that is
[PoE power control](network.md#poe-power-control).

Routing between the two faces of the site is done by host name. The middleware
`ttsite.middleware.TTSiteHostMiddleware` runs first in the middleware list; it
compares the request's host, minus any port and case-folded, against the
`TTSITE_HOST` setting, and on a match points `request.urlconf` at `ttsite.urls`.
Every other host is left alone and keeps the project urlconf. `TTSITE_HOST`
defaults to `tinytapeout.fpgas.online` in `pib/settings.py` and is written into
`local_settings.py` by the `ttsite` role. One process, one database, two URL
maps.

## URL map

Default hosts (`fpgas.online`, `<site>.fpgas.online`), from `pib/urls.py` and
the apps it includes:

| Path | App | What it serves |
| --- | --- | --- |
| `/` | — | a redirect to the board grid. nginx answers first with `301 /fpgas`, no trailing slash; Django's own `RedirectView` on the same path targets `/fpgas/` and is never reached |
| `/fpgas/` | `pibfpgas` | the board grid, one card per board |
| `/fpgas/<hostname>.html` | `pibfpgas` | the board page, named by the Pi's registered hostname, such as `pi-sw2-p46` (`pi9` at a site with flat numbering) |
| `/fpgas/tt.html` | `pibfpgas` | the older Tiny Tapeout page, for a board on port 21 |
| `/pistat/stat/<name>/<status>` | `pistat` | accepts a status from a Pi and fans it out to that board's WebSocket group |
| `/pistat/ping/<name>` | `pistat` | pings the board and streams each line to the group |
| `/pibup/upload` | `pibup` | the upload form; a POST writes the file to the Pi over SFTP |
| `/pibup/success` | `pibup` | the post-upload confirmation |
| `/snmp/status` | `snmp_switch` | read one port's PoE state |
| `/snmp/toggle` | `snmp_switch` | power-cycle one port |
| `/snmp/toggle_all`, `/snmp/off_all` | `snmp_switch` | the same for every port |
| `/admin/` | Django | the admin site — in the urlconf only. There is no nginx location for it on this host, so it is unreachable here; it is reachable on the Tiny Tapeout host through that vhost's `location /` catch-all |

Three more paths on this host do not come from the urlconf.
`/ws/pistat/<name>/` is the Django Channels WebSocket: nginx proxies `/ws/` to
daphne, which routes it with `pistat/routing.py` rather than `pib/urls.py`.
`/wssh/` is the browser terminal, proxied to the `wssh` role's own service.
`/live/` is the HLS output, served straight from disk — see
[Camera streams](#camera-streams).

Tiny Tapeout host (`tinytapeout.fpgas.online`), from `ttsite/urls.py`:

| Path | App | What it serves |
| --- | --- | --- |
| `/` | `ttsite` | the catalogue, grouped into ASIC, FPGA emulation and KianV |
| `/board/<slug>/` | `ttsite` | the board page with camera, Commander embed and, on FPGA boards, the design gallery |
| `/board/<slug>/status.json` | `ttsite` | cached health probe of the board's daemon |
| `/docs/` | `ttsite` | the curated documentation index |
| `/api/board/<slug>/designs` | `ttsite` | proxy for the daemon's design list |
| `/api/board/<slug>/designs/<name>/enable` | `ttsite` | proxy that loads one design |
| `/api/board/<slug>/bitstream` | `ttsite` | proxy that uploads a bitstream |
| `/pistat/…`, `/pibup/…`, `/snmp/…`, `/admin/` | as above | re-included so the existing apps keep working on this host |

This host has its own vhost, so the paths beside Django differ. `/static/` is
served from the static root by an `alias`, as on the default vhost; `/ws/pistat/` goes to daphne as on the other host; the shared
`live-hls` include supplies `/live/`; and a generated
`<domain>-ws-boards.conf` adds one `location = /ws/board/<slug>/serial` per
live board, each proxied straight to that board's Pi daemon — which is what the
Commander embed talks to, and is covered in
[The Tiny Tapeout stack](tinytapeout.md). The vhost also caps request bodies at
`client_max_body_size 1m`, comfortably above the 256 KiB the bitstream proxy
accepts.

## Deployment

The application is installed on the gateway by the infra `site` role, which runs
in the `pig` play — see
[What runs on the gateway](gateway.md#what-runs-on-the-gateway) for the
surrounding services and [Deploying](gateway.md#deploying) for the command
lines. The role installs `fpgas-online-site` and `fpgas-online-poe[cli]` into
`/srv/www/pib/venv` straight from their git repositories with pip, at
`state: forcereinstall`. The role does not say why that flag is there; the
requirement is a git URL with no version in it, so a plain install would find it
already satisfied and not take a new commit. The web tier is installed from git
this way; the Pi side, by contrast, arrives as debs from the
[apt repository](../packages.md). The same task file then installs the app
servers — gunicorn, uvicorn and daphne — plus `channels-redis`, before the unit
files are written, so that gunicorn's first start with the uvicorn worker class
cannot race the uvicorn install. `channels_redis` is a settings dependency the
site package does not declare.

The wheel ships the `pib` project package as well as the apps, so the role
copies `__init__.py`, `settings.py`, `urls.py` and `asgi.py` back out of the
installed package into `/srv/www/pib/pib/`, which shadows it on `sys.path`. That
directory is where `local_settings.py` lives, and `local_settings.py` is created
once with `force: false` and never overwritten afterwards. Ansible only ever
edits individual lines in it. Those lines turn `DEBUG` off, set the domain name
and the static root, and derive `ALLOWED_HOSTS` from the host's own uplink
address, its `domain_name`, its streaming front-end aliases and — only when the
host defines `tt_boards` — the Tiny Tapeout domain. `CSRF_TRUSTED_ORIGINS` is
the same list with the bare IP and any wildcard entry dropped and `https://`
prefixed. It also carries the host's `SECRET_KEY`, which the role generates once
into `<django_dir>/.secret_key`, keeps out of the inventory, and never rotates;
the wheel's own settings ship Django's insecure development default.

The role then writes a `manage.py` whose shebang is the venv interpreter and
runs, as the service user so the SQLite file and the static root end up owned by
it, `migrate --noinput`, `collectstatic --noinput` and `loaddata` of the site's
board fixture. The fixture ships inside the installed package and is resolved by
bare name (`fpgas.online.json` at Welland, `ps1.fpgas.online.json` at PS1), so
nothing is copied out of the infra repository; `loaddata` upserts by primary key,
so re-running a converge refreshes the seeded boards rather than duplicating
them.

:::{warning}
That indirection has bitten before. The fixtures used to be copied from the
infra repository, and when they moved into the site repository with the monorepo
split the copy silently stopped matching. The 2026-08-26 tweed reinstall seeded
zero boards and `welland.fpgas.online` came up with an empty board list.
:::

Not every task restarts the application. The `restart django services` handler
is notified by the pip install, the copy of the project files out of the wheel,
and the `SECRET_KEY`/`DEBUG`, `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` lines —
but not by the `DOMAIN_NAME`, `PI_PW` or `STATIC_ROOT` lines, nor by the
generated `manage.py`, so a change to any of those is not picked up until
something else restarts the services. What the handler is for, and the
`--tags django` rollback path, are under
[Deploying](gateway.md#deploying).

nginx routes to the application through per-app location includes rendered by
the same role — one file each for `pibfpgas`, `pistat`, `pibup` and
`snmp_switch`. All of them proxy to gunicorn on `/run/gunicorn.sock`; the
`pistat` include additionally proxies `/ws/` to daphne on port 8085 with the
upgrade headers, and the `pibfpgas` include carries the `301 /fpgas` redirect.
The vhost itself is a `root` pointing at the static directory and an `include`
of that directory, so a path with no include is unreachable no matter what the
urlconf says — which is why `/admin/` does not work on this host.

The Tiny Tapeout host is a separate role, `ttsite`, which runs only where
`tt_boards` is defined. It renders the board catalogue to
`/etc/fpgas-online/tt-boards.yaml` and loads it with:

```console
$ /srv/www/pib/venv/bin/python manage.py ttsite_loadboards /etc/fpgas-online/tt-boards.yaml --prune
```

`--prune` deletes rows whose slug is absent from the file, and refuses to run
against an empty board list unless `--allow-empty` is also given. The role
writes the `TTSITE_HOST` and Commander version lines into `local_settings.py`,
re-runs `collectstatic`, and downloads the Commander embed bundle from the
fork's `embed-v<version>` release, verified against a SHA-256 pinned in the
inventory beside the version, into a per-version directory under the static
root. Version and checksum are pinned together and the role asserts that a set
version has a 64-hex checksum; a board page whose pinned version is empty shows
a "bundle not deployed" notice instead of the embed. There is a second, legacy
bundle for boards with pre-2.x firmware, pinned separately and unpacked under
its own directory. The design gallery calls the embed's `refreshDesigns()` after
a run or an upload, which needs bundle 0.2.0 or newer.

TLS is obtained by the webroot method and the vhost stays Ansible-owned. The
rules that keep certbot away from the nginx configuration, and the IPv6 outage
that taught them, are in
[Web topology at Welland](gateway.md#web-topology-at-welland); do not run
`certbot --nginx` against this host.

## Camera streams

Video never passes through Django. Each Pi with a camera pushes RTMP to the
gateway and the gateway republishes it as HLS under `/live/`: the capture side
is [Camera](pi.md#camera), and the `cam/stream-server` role that does the
republishing is listed under
[What runs on the gateway](gateway.md#what-runs-on-the-gateway). Fragments are
written to a `tmpfs` mount and served with `Cache-Control: no-cache`, and the
same nginx include supplies `/live/` on both vhosts.

All the application contributes is the URL. The board model derives
`stream_url` as `/live/<hostname>.m3u8` — `pi<port>` on a flat-numbered site,
`pi-sw<switch>-p<port>` on a per-port-VLAN one — and the templates drop that
into a video.js `<source>`. Nothing else in the request path is Django's.
