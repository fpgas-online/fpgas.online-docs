A reboot can leave the card powered. So can a shutdown alone: a halted Raspberry Pi 5
[keeps its power rails on](https://datasheets.raspberrypi.com/pcie/pcie-connector-standard.pdf). So take the supply away:

- Shut the Pi down with `sudo poweroff`, and wait until it no longer answers `ping`.
- Unplug what feeds it, the network cable on PoE or the USB-C supply, and wait ten seconds.
- Plug the same supply in again, and wait until the Pi answers. One that boots from the network takes more than 90
  seconds.

At a site, ask the site operator, who switches the port's PoE off and on instead.
