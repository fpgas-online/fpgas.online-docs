# SPDX-License-Identifier: Apache-2.0
"""Runs the build of docs/user/boards/tt-fpga/own-bitstream.md as the page writes it, on the page's own counter
example, and fails if a command fails or no design.bin is written (.github/workflows/own-bitstream.yml).

The commands are read from the page, not copied here, so the page and the run cannot drift apart:
- the install line: the code `sudo apt install …` under "What you need";
- every `$ ` line of the page's console blocks before "## Load it", in their order (the counter's fetch, the
  wrapper and the pin list, the name in the wrapper, the build);
- the counter's top module: the sentence "In step 2 below, write `X` in place of `Y`", applied to every command.

Three things are added to the install line, because a runner has no terminal: `-y`, `DEBIAN_FRONTEND=noninteractive`,
and an `apt-get update` before it. Each command runs in bash in an empty directory, its output to the terminal and
to build.log there; at the end the run prints the versions of the packages it used and nextpnr-ice40's
`Max frequency` lines.

Usage: python3 tools/own_bitstream_build.py <page> <empty work directory>
"""

import pathlib
import re
import subprocess
import sys

PAGE = pathlib.Path(__file__).resolve().parent.parent / "docs/user/boards/tt-fpga/own-bitstream.md"
INSTALL = re.compile(r"`(sudo apt install [^`]+)`")
RENAME = re.compile(r"In step 2 below,\s+write `([A-Za-z0-9_]+)` in place of `([A-Za-z0-9_]+)`")
BLOCK = re.compile(r"^[ \t]*```console\n(.*?)^[ \t]*```", re.M | re.S)


def commands(text):
    """The page's install line, its build commands in order, and the counter's rename (new, old). Fails loud."""
    installs = INSTALL.findall(text)
    if len(installs) != 1:
        raise SystemExit(f"own-bitstream: expected one `sudo apt install …` on the page, found {len(installs)}")
    renames = RENAME.findall(re.sub(r"\s+", " ", text))
    if len(renames) != 1:
        raise SystemExit(f"own-bitstream: expected one 'In step 2 below, write `X` in place of `Y`', found {len(renames)}")
    head, sep, _ = text.partition("\n## Load it\n")
    if not sep:
        raise SystemExit("own-bitstream: no '## Load it' heading on the page")
    steps = [line.strip()[2:] for block in BLOCK.findall(head) for line in block.splitlines()
             if line.strip().startswith("$ ")]
    if not steps:
        raise SystemExit("own-bitstream: no `$ ` command in the page's console blocks before '## Load it'")
    return installs[0], steps, renames[0]


def run(command, work, log):
    print(f"\n$ {command}", flush=True)
    log.write(f"\n$ {command}\n")
    log.flush()
    proc = subprocess.Popen(["bash", "-c", command], cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True)
    for line in proc.stdout:
        sys.stdout.write(line)
        log.write(line)
    status = proc.wait()
    log.write(f"[exit {status}]\n")
    if status:
        raise SystemExit(f"own-bitstream: `{command}` exited {status}")


def main(page, work):
    install, steps, (new, old) = commands(pathlib.Path(page).read_text())
    work = pathlib.Path(work)
    work.mkdir(parents=True, exist_ok=True)
    if any(work.iterdir()):
        raise SystemExit(f"own-bitstream: {work} is not empty")
    packages = install.split("sudo apt install", 1)[1].split()
    with open(work / "build.log", "w") as log:
        run("sudo apt-get update", work, log)
        run(install.replace("sudo apt install", "sudo DEBIAN_FRONTEND=noninteractive apt install -y", 1), work, log)
        run("dpkg-query -W " + " ".join(packages), work, log)
        for step in steps:
            run(step.replace(old, new), work, log)
    built = work / "design.bin"
    if not built.is_file() or built.stat().st_size == 0:
        raise SystemExit("own-bitstream: the commands ran, but no design.bin was written")
    lines = [line for line in (work / "build.log").read_text().splitlines() if "Max frequency" in line]
    print(f"\ndesign.bin: {built.stat().st_size} bytes")
    print("nextpnr-ice40's frequency lines:", *lines, sep="\n  ")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
