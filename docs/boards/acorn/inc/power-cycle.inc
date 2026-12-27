A reboot can leave the card powered. So can a shutdown alone: a halted Raspberry Pi 5
[keeps its power rails on](https://datasheets.raspberrypi.com/pcie/pcie-connector-standard.pdf). So take the supply away:

- Shut the Pi down with `sudo poweroff`, and wait until it no longer answers `ping`.
- Unplug everything that can feed it, both the network cable and any USB-C supply, and wait ten seconds.
- Plug in again what was there, and wait until the Pi answers. In a welland run of 21 Dec 2026, a Pi booting from the network
  answered `ping` after 55 seconds and ssh after 62 ([the record](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-7894630999)).

At a site, ask the site operator, who switches the port's PoE off and on instead.
