A reboot can leave the card powered. So can a shutdown alone: a halted Raspberry Pi 5
[keeps its power rails on](https://datasheets.raspberrypi.com/pcie/pcie-connector-standard.pdf). So take the supply away:

- Shut the Pi down with `sudo poweroff`, and wait until it no longer answers `ping`.
- Unplug everything that can feed it, both the network cable and any USB-C supply, and wait ten seconds.
- Plug in again what was there, and wait until the Pi answers. A Pi 5 that boots from the network answered 55 to 56 s
  after its power came back, twice on 21 December 2026 (its PoE switched off and on).

At a site, ask the site operator, who switches the port's PoE off and on instead.
