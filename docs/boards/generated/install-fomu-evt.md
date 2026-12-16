% This section ("Installing the Fomu Packages") is copied from https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/docs/hardware/fomu-evt.md
% by tools/sync_repos.py. Do not edit it here: change it in test-designs.

(installing-the-fomu-packages)=

## What you need

- a Raspberry Pi with the Fomu EVT on its GPIO header ([Fomu EVT wiring to a Raspberry Pi](wiring.md#connections-to-the-pi))
- `sudo` and `curl` on the Pi, and a network that reaches `apt.fpgas.online` and `fpgas.online`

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

**2.** On bookworm only, add the fpgas.online-fpga-tools repository, before installing: Debian bookworm's openFPGALoader is too old for the check. On trixie, skip this step. On 32-bit Raspberry Pi OS (`ID=raspbian`) the suite is `raspbian-<release>`, which the line below writes.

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

**4.** Install the Fomu's packages. This also turns the check at boot on (`fpgas-verify.service`).

```bash
sudo apt install fpgas-online-fomu
```

**5.** Check the board. Nothing is sent to the site: `--no-publish` makes sure.

```bash
sudo fpgas-fomu-verify --no-publish
```

## Check

The first line of the output starts with `fpgas-verify: pass`. The board's line (two spaces in, the board's name first) ends in `pass`. So does the line of each test that ran (four spaces in, the test's name first). The `flash not read back: …` line is a note, not a test.

## If it fails

- The first line names the result, and the output ends with `RESULT:` and `What to do:`. [fpgas-verify: reading the result](../../../verify/reading-the-result.md#reading-the-result) says what each result means.
- [fpgas-verify: common failures](../../../verify/common-failures.md#common-failures) lists the messages and what to do about each.

## Next

- To run one test with its output live: install `fpgas-online-fomu-debug`, then `sudo fpgas-fomu-debug test flash`. Then `sudo fpgas-fomu-debug reset`, which puts foboot back on USB.
- [The Fomu EVT check at boot](../../../verify/tests.md#the-fomu-evt-check-at-boot): what the check does, test by test.
- [Fomu EVT packages](../../../verify/installing.md#fomu-evt-packages): what each package installs.
- [fpgas-verify: reading the result](../../../verify/reading-the-result.md#reading-the-result): the report, `changed` and `--update`.
