---
type: how-to
owner: documentation maintainers
reader: a visitor with their own Tiny Tapeout design, in Verilog or built already
review: 2027-06-24
---

# How to run your own design

**You have a Tiny Tapeout design in Verilog, and the page of an FPGA demo board open on tinytapeout.fpgas.online.
You want your design to run on that board**.

## What you need

- Your design's Verilog files. The top module has the standard Tiny Tapeout ports: `ui_in`, `uo_out`, `uio_in`,
  `uio_out`, `uio_oe`, `ena`, `clk` and `rst_n`.
- A Linux computer with `yosys`, `nextpnr-ice40`, `icepack` and `curl`. On Windows, WSL gives you
  a Linux to do this in. The first three come in one download, the
  [OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build). On Debian and Ubuntu:
  `sudo apt install yosys nextpnr-ice40 fpga-icestorm curl`.

At welland, the Tiny Tapeout site's FPGA boards are also on [the welland list](https://welland.fpgas.online/fpgas/), as TT FPGA.
Their page there has no upload form. It links the board's page on the Tiny Tapeout site: load your design there
(fpgas.online-site `pibfpgas/src/pibfpgas/templates/fpga.html`).

Do you have a `.bin` for this board already? Go to [Load it](#load-it).

**No design yet?** Take the counter that comes with the boards, and change it. Fetch it into an empty directory:

```console
$ curl -fLO https://raw.githubusercontent.com/fpgas-online/tinytapeout-fpga-demos/main/demos/tt_um_counter_7seg/src/project.v
```

Its top module is `tt_um_counter_7seg`, and its outputs `uo_out[0]` to `uo_out[6]` are the segments a to g of the board's
display. Change the shape of a digit in its `case` table, and you see on the camera that the design is yours. In step 2 below,
write `tt_um_counter_7seg` in place of `tt_um_my_design`. When you load it, give it another **Name**, such as
`tt_um_my_counter`: the page refuses the name of a bundled design. Type 10 in **Clock in Hz** (step 3 of [Load it](#load-it)).

## Build it

The demo board's FPGA is a Lattice iCE40UP5K. Your design needs two files around it: a wrapper, which joins your
module to the FPGA's pins, and a pin list, which says which pin is which.

1. Open a terminal in the directory with your Verilog files, and fetch the wrapper and the pin list:

   ```console
   $ curl -fLO https://raw.githubusercontent.com/fpgas-online/tinytapeout-fpga-demos/main/harness/tt_fpga_top.v
   $ curl -fLO https://raw.githubusercontent.com/fpgas-online/tinytapeout-fpga-demos/main/harness/tt_fpga_fabricfox.pcf
   ```

2. Put your top module's name in the wrapper. Write your own name in place of `tt_um_my_design`:

   ```console
   $ sed -i 's/__tt_um_placeholder/tt_um_my_design/' tt_fpga_top.v
   ```

3. Build. Name all of your Verilog files in place of `project.v`, and leave `tt_fpga_top` as it is:

   ```console
   $ yosys -p "synth_ice40 -top tt_fpga_top -json design.json" tt_fpga_top.v project.v
   $ nextpnr-ice40 --up5k --package sg48 --pcf tt_fpga_fabricfox.pcf --pcf-allow-unconstrained --json design.json --asc design.asc
   $ icepack design.asc design.bin
   ```

   `nextpnr-ice40` prints a line with the frequency for each clock after placing, and again after routing. The last
   one, `Max frequency for clock`, is the fastest clock your design runs at on this FPGA. Note it.

`design.bin` is the file to load.

A job runs these commands, read from this page, on the counter on GitHub's Ubuntu runner, weekly and when the page changes ([the job](https://github.com/fpgas-online/fpgas.online-docs/blob/main/.github/workflows/own-bitstream.yml)). On 27 December 2026 it built with the Ubuntu packages `yosys` 0.52-2, `nextpnr-ice40` 0.9-3, and `fpga-icestorm` of 7 February 2025. The OSS CAD Suite and WSL are not run.

## Load it

1. Under **Upload your own bitstream**, type a name in **Name**: lower-case letters, digits and `_`, up to 40, such as
   `tt_um_my_design`. It cannot be the name of a bundled design. Everyone who uses the board shares its uploads: a
   name that is there already is replaced.
2. Choose the `.bin` file in **Bitstream**. It may be up to 256 KiB.
3. If your design uses `clk`, type its clock in **Clock in Hz**: a whole number below the frequency that
   `nextpnr-ice40` printed, and at most 125000000. Left empty, the board clocks your design at 100 Hz, so a design that needs a faster clock
   looks dead.
4. Press **Upload & load**. The page shows `Uploaded <name> (<size> bytes)`, then loads it.
5. To change the clock later, open the Commander's **Config** tab, type the clock in **Clock speed (Hz)** and press
   **Set**. The clock is 100 Hz again each time the upload is loaded from its **Run** button.
6. In the Commander's **Interact** tab, press **Reset (R)**: it resets your design through `rst_n`, so it starts from
   the beginning with the clock you set.

## Check

The page shows `<name> is running`. If you typed a clock in step 3, it shows `<name> is running, with a clock of <N> Hz`. Your design is in **Designs on this board**, marked "upload", with its button
reading **Running**. Drive it from the Commander's **Interact** tab.

## If it fails

| What you see | Likely cause | Fix |
|---|---|---|
| `yosys` stops with `… is not part of the design` | the name in `tt_fpga_top.v` is not your top module's, or a Verilog file is missing from the command | fetch `tt_fpga_top.v` again, put the right name in, and name every file |
| your design is running, and nothing on the board changes, or it does something odd | its clock is still 100 Hz, or it was not reset; or it was built without `--pcf tt_fpga_fabricfox.pcf`: that build ends without an error, and its signals are on the wrong pins | set the clock and reset it (steps 5 and 6 of [Load it](#load-it)); build again with the commands above |
| `nextpnr-ice40` prints a line that starts `ERROR: Max frequency` and, with no `--freq`, ends `(FAIL at 12.00 MHz)`. It still writes `design.asc`, and `icepack` makes a `.bin` of it | it aims at 12 MHz unless told otherwise, and your design is slower | do not load that `.bin`. Add `--freq` and the clock you need, in MHz, to the `nextpnr-ice40` command, build again, and set no faster clock on the board |
| `Bitstream too large` | the file is over 256 KiB | build it again for the iCE40UP5K; check it is the `.bin`, not another file |
| `not an iCE40 bitstream` | the file is not an iCE40 bitstream | upload the `.bin` that `icepack` wrote |
| `… is a demo name` | the name is a bundled design's | choose another name |
| `… is a VGA library design` | the name is one of the page's VGA library | choose another name |
| `… is the daemon's own name` | the name is the one the Pi uses for its idle design | choose another name |
| your upload is gone from the list | the Pi keeps 16 uploads, and it drops the oldest. A **Power-cycle board** drops them all, as its confirm says ("uploads included, will be lost") | upload it again |

Runs of `nextpnr-ice40` 0.9-3 on 27 December 2026 are behind that row ([the runs](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8118428803), [the probe](https://github.com/fpgas-online/fpgas.online-docs/issues/254#issuecomment-8118834491)). With no `--freq`, the page's own build printed `(PASS at 12.00 MHz)`. A probe that typed the page's commands with `--freq 500` added saw `ERROR: Max frequency` after routing, and exit status 1. It still wrote `design.asc`, and `icepack` made a `.bin` of it. No run has shown `(FAIL at 12.00 MHz)`: the row joins the default target to the failing line.

## Next

- [How to run a bundled design](run-design.md)
- [The bundled designs](designs.md)
