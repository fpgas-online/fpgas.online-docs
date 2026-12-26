---
type: explanation
owner: documentation maintainers
reader: someone who wants to know what a Fomu USB analyser is for
review: 2027-06-27
---

# USB analysers for the Fomu EVT

**You want to know what a USB analyser between a Fomu EVT and its Pi is for.** It does not cover capturing with one. The board's USB signals are on [Fomu EVT specifications](specifications.md#usb-interface).

An analyser sits inline between the Fomu and the Pi's USB port. The Fomu's native USB traffic can then be captured and analysed without modifying the FPGA design or the host software. That traffic is DFU programming, CDC-ACM serial and custom USB protocols. While its bootloader runs, the Fomu enumerates as `1209:5bf0`.

## OpenVizsla

The [OpenVizsla](https://github.com/openvizsla/ov_ftdi) is an open-source USB protocol analyser. It captures the USB traffic that passes through it. At welland the Fomu's host lists one on its USB, `1d50:607c`
("OpenMoko, Inc. OpenVizsla USB sniffer/analyzer", [bench run of 22 December 2026](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-7925128469); the ID is also in test-designs `docs/hardware/fomu-evt.md`).

## Cynthion with LUNA

```{figure} usb-analysers/cynthion.jpg
:alt: A Cynthion in its black case, with its two 12-pin headers, A and B, at the front and its TARGET A and TARGET C ports at the side
:width: 60%

Photo: Great Scott Gadgets, [`docs/images/cynthion.jpg`](https://github.com/greatscottgadgets/cynthion/blob/c4c0f31/docs/images/cynthion.jpg) in greatscottgadgets/cynthion, [BSD 3-Clause](https://github.com/greatscottgadgets/cynthion/blob/c4c0f31/LICENSE.txt), copyright Katherine J. Temkin, and 2019-2020 Great Scott Gadgets.
```

The [Cynthion](https://greatscottgadgets.com/cynthion/), from Great Scott Gadgets, is a USB multitool that runs the [LUNA](https://github.com/greatscottgadgets/luna) USB framework. It provides USB protocol analysis and traffic capture. It can also act as a USB host or device for testing. Like the OpenVizsla, it would sit inline between the Fomu and the
Raspberry Pi host.
