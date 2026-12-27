:::{warning}
**Never drive a Pi GPIO against an FPGA output.** With the pin-ID design loaded, every P2 ball is an FPGA *output*, J2 included. Setting GPIO14 to `a4` (TXD0) or `op` while pin-ID runs puts output against output on the J2 wire, and crashes the Pi (not sourced). Probe with `sudo pinctrl set 14 ip pn` (input, no pull). Restore `sudo pinctrl set 14 a4` only once a design that treats J2 as an input is loaded.
:::
