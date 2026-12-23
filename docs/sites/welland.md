---
type: explanation
owner: documentation maintainers
reader: someone choosing a board to use who wants to know what welland offers
review: 2027-06-24
---

# The welland site

This page explains what the welland site offers a visitor, and what it plans to offer. It is for someone
choosing a board to use. It does not list the boards or their hosts. The site's own pages show those as they
are.

## What the site provides

welland is a private test lab in South Australia. Its boards are open to visitors through the public sites named here.
A bare host name in these docs means a host at welland. Its gateway is on [The welland gateway](welland-gateway.md), for someone who runs the site.

[The welland site](https://welland.fpgas.online/fpgas/) lists the FPGA boards a visitor can use. A board is
listed while the check on its host passes, so the list is what works at that moment. The lab holds these kinds of board.

- [Acorn](../boards/acorn/index.md) CLE-215+ cards, each on a Raspberry Pi 5, with PCIe, JTAG and a serial port.
- [NeTV2](../boards/netv2/index.md) boards, each on a Raspberry Pi, with JTAG and a serial port on the header.
- A [Fomu EVT](../boards/fomu-evt/index.md), whose host also has a USB analyser.
- [Arty A7](../boards/arty-a7/index.md) boards, each on a Raspberry Pi over USB.
- [Tiny Tapeout FPGA demo boards](../boards/tt-fpga/index.md), which are on the Tiny Tapeout site too.

A board's page gives a terminal in the browser, an upload for files and a camera feed of the board.
A host with only Tiny Tapeout boards has no upload: its page links to the Tiny Tapeout site instead.
The page also shows the command for a visitor's own `ssh` client.

Its Reset cuts the host's power for about 10 s, then switches it back on (infra `aaaf32f`, `host_vars/fpgas.online.yml` line 191; poe `badd020`, `policy.py` line 53). In one timed Reset of a Pi 5 Acorn host, the board's check passed about 96 s after the press (docs issue 254, comment 8007315686). If a cycle's own switch-on does not come, the site's switch service switches the port on
about 15 s after it was due ([`owed.py`](https://github.com/fpgas-online/fpgas.online-poe/blob/badd02095e4e1ca571e9eba3d5a3dff31df5e7f9/src/snmp_switch/owed.py#L42-L47)).
Whatever a visitor writes on a host is gone after its next reset.

[The Tiny Tapeout site](https://tinytapeout.fpgas.online) has the Tiny Tapeout boards. The
[chip boards](../boards/tt-asic/index.md) carry manufactured Tiny Tapeout chips, and a visitor selects a design on
the chip and drives its pins. The FPGA demo boards run a bundled demo or a visitor's
own bitstream. Each board has a camera feed.

## When the site updates its Pis

On 24 December 2026 an update of the Pis' root restarted each of welland's 27 reporting Pis as it fell idle. 25 were
back 45 minutes after the update was released, and all 27 within 1 hour 38 minutes. Two Raspberry Pi 3 Model B+ hosts
hung at their restart. The site's [fleet watchdog](https://github.com/fpgas-online/fpgas.online-poe/blob/badd02095e4e1ca571e9eba3d5a3dff31df5e7f9/README.md#fpgas-fleet-watchdog) power-cycled each of them by itself, once for one and three times for
the other. Every Pi that hung at a restart in this update and the one before it was a Raspberry Pi 3 Model B+ Rev 1.4.

## What the site plans to provide

- Arty A7 boards a visitor can use again: [infra issue #125](https://github.com/fpgas-online/fpgas.online-infra/issues/125).
- NeTV2 boards offered again, with no date yet. On 23 December 2026 each NeTV2 that reported failed its boot check only on Ethernet, which has no boot-check test. The decision of 16 October 2026 leaves it untested: [test-designs issue #341](https://github.com/fpgas-online/fpgas.online-test-designs/issues/341).
- Every Tiny Tapeout chip board offered again, the ones on hosts that were down included: [infra issue #274](https://github.com/fpgas-online/fpgas.online-infra/issues/274).

What is planned for running the site is on [The welland gateway](welland-gateway.md#what-is-planned-for-running-the-site).
