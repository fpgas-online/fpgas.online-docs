% This section ("Installing the Acorn Packages") is copied from https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/docs/hardware/acorn.md
% by tools/sync_repos.py. Do not edit it here: change it in test-designs.

(installing-the-acorn-packages)=

This is for an Acorn on a Raspberry Pi 5. On a Compute Blade, follow [How to run the Acorn check on a Compute Blade](../checks/compute-blade.md) instead: there the packages are installed after each boot.

## What you need

- a Raspberry Pi 5 with the Acorn and both cables fitted ([How to fit the cables and the card (Raspberry Pi 5)](rpi-5/fitting.md))
- `sudo` and `curl` on the Pi, and a network that reaches `apt.fpgas.online` and `fpgas.online`
- the header's serial port on (`/dev/ttyAMA0`) and the kernel console off it, for the `p2-uart` and `p2-serial` tests ([A Raspberry Pi 5's settings for an Acorn](rpi-5/pi-settings.md#the-serial-port))

`grep VERSION_CODENAME /etc/os-release` says which release the Pi runs.

## Steps

**1.** Add the fpgas.online apt repository. Each line replaces the file it writes, so the step is safe to run again.

The `curl` line downloads the repository's key. If the download fails, `curl` prints why and writes nothing. The last line lists the key: `apt.gpg` is about 1.2 kB (1164 bytes). If `ls` says `No such file or directory`, or the size is far from that, run the `curl` line again.

```bash
sudo install -d -m0755 /etc/apt/keyrings
sudo curl -fsSL --remove-on-error -o /etc/apt/keyrings/apt.gpg https://apt.fpgas.online/apt.gpg
echo "deb [signed-by=/etc/apt/keyrings/apt.gpg] https://apt.fpgas.online/$(. /etc/os-release; echo $VERSION_CODENAME)/ ./" \
  | sudo tee /etc/apt/sources.list.d/apt.list
ls -l /etc/apt/keyrings/apt.gpg
```

**2.** Add the fpgas.online-fpga-tools repository, before installing, on every release. On bookworm Debian's openFPGALoader is too old for the check. On a Raspberry Pi 5 the check's `rp1-pio` test is there for this repository's openFPGALoader and its `rp1pio` cable. On 32-bit Raspberry Pi OS (`ID=raspbian`) the suite is `raspbian-<release>`, which the line below writes.

As in step 1, the step is safe to run again. Its last line lists the key: `fpgas.online-fpga-tools.gpg` is about 1.2 kB (1174 bytes). If it is missing or its size is far from that, run the `curl` line again.

```bash
sudo curl -fsSL --remove-on-error -o /etc/apt/keyrings/fpgas.online-fpga-tools.gpg \
  https://fpgas.online/fpgas.online-fpga-tools/fpgas.online-fpga-tools.gpg
echo "deb [signed-by=/etc/apt/keyrings/fpgas.online-fpga-tools.gpg] https://fpgas.online/fpgas.online-fpga-tools/$(. /etc/os-release; if [ "$ID" = raspbian ]; then echo "raspbian-$VERSION_CODENAME"; else echo "$VERSION_CODENAME"; fi)/ ./" \
  | sudo tee /etc/apt/sources.list.d/fpgas.online-fpga-tools.list
ls -l /etc/apt/keyrings/fpgas.online-fpga-tools.gpg
```

**3.** Read the new repositories' package lists.

```bash
sudo apt update
```

**4.** Install the Acorn's packages. This also turns the check at boot on (`fpgas-verify.service`). Apt lists the
packages it will install and asks `Do you want to continue? [Y/n]`: answer `Y`.

```bash
sudo apt install fpgas-online-acorn
```

**5.** Check the board. Nothing is sent to the site: `--no-publish` makes sure.

```bash
sudo fpgas-acorn-verify --no-publish
```

## Check

The first line of the output starts with `fpgas-verify: pass`. The board's line (two spaces in, the board's name first) ends in `pass`. So does the line of each test that ran (four spaces in, the test's name first: `jtag       pass`, for one). The result is `pass` only when every test that ran passes and no fault is listed.

A test that does not apply to the setup is listed as `not run`, which is not a failure. Two lines are not tests: `flash 0x000000 match` and `flash 0x400000 match`, the flash test's slots. [fpgas-verify: reading the result](../../../verify/reading-the-result.md#reading-the-result) shows a whole pass as the tool prints it.

## If it fails

- The first line names the result, and the output ends with `RESULT:` and `What to do:`. [fpgas-verify: reading the result](../../../verify/reading-the-result.md#reading-the-result) says what each result means.
- [A failing Acorn test on a Raspberry Pi 5](../troubleshooting/rpi-5-failing-test.md) goes from a failing line to the wire.
- A reason that starts `unconverted:` means the card runs the image it was sold with, or Xilinx's XDMA sample design, and not the fpgas.online one. If the card is an Acorn, convert it: [How to install the fpgas.online images on an Acorn](install-images.md). The XDMA sample can also be a NeTV2 on PCIe, which that page does not apply to. On a Compute Blade, do not convert a card.
- To look at the card yourself, install `fpgas-online-acorn-debug` and run its two reads:

```bash
sudo fpgas-acorn-debug detect       # the Acorn-family endpoints on PCI
sudo fpgas-acorn-debug identify     # the running build and the flash's part, JEDEC ID and unique ID, read live
```

## Next

- [How to run the Acorn check on a Raspberry Pi 5](../checks/rpi-5.md): reading the result, test by test.
- [fpgas-verify: what an Acorn check tests](../../../verify/acorn.md#acorn): each test, and when it passes.
- [Acorn packages](../../../verify/installing.md#acorn-packages): what each package installs.
- [Acorn PCIe programming and multiboot](../pcie-programming.md): writing the flash with `fpgas-acorn-flash`, and converting a card.
