---
type: reference
owner: documentation maintainers
reader: someone whose install of the fpgas.online images on an Acorn stopped
review: 2027-06-28
---

# Acorn image install faults

**A step of [How to install the fpgas.online images on an Acorn](../setup/install-images.md) did not do what the page says, and you want to know what to do.**

The step numbers are that page's. Each row gives what you see, the likely cause, and what to do.

## Steps 1 to 5: the flash is as it was

Nothing has been written, so stopping is safe. A cut of the power, as in step 7, puts the card back to its factory image.

| What you see | Likely cause | What to do |
|---|---|---|
| Step 1: no line with `1e24:021f` | The card is not seated, its PCIe port is off, or it does not have SQRL's factory image | If no card shows at all, see [How to check an Acorn's PCIe link by hand on a Raspberry Pi 5](../checks/pcie-by-hand.md#if-it-fails). With another ID, the install page is not for the card |
| Step 2: no `idcode` line | JTAG does not answer | Do not go on: without JTAG there is no way back from a bad write. Follow [Acorn wiring faults on a Raspberry Pi 5](rpi-5-wiring.md) |
| Step 3: the Pi restarts | The card was still on the PCIe bus, or the kernel console is on its serial port | Start again at step 1 |
| Step 3: no line, or not `10ee:7021`, at the end | The load failed, or the card did not come back | Do not do step 4. Take the power away as in step 7, and start again at step 1 |
| Step 4: `flash did not identify itself` | The packages are old, or the design of step 3 is not running | Run `sudo apt update && sudo apt upgrade`. Then take the power away, and start again at step 1 |
| Step 4: the two checksums differ | A read went wrong | Do step 4 again. If they differ again, stop |
| Step 5: your computer's checksum differs | The copy is damaged | Copy the file again |
| The power went | The card lost the design of step 3 | Start again at step 1 |

## Step 6: leave the power on

| What you see | Likely cause | What to do |
|---|---|---|
| `/home/pi/factory.bin: FAILED` (with your own home directory) | `SAVED` is not the checksum of the file on the Pi | Nothing was written. Compare the two checksums again |
| `the flash's QUAD bit is clear` | The images load four bits at a time, and the tool cannot set that bit | Nothing was written. Stop, and say so in [an issue](https://github.com/fpgas-online/fpgas.online-test-designs/issues) |
| The ssh connection ended | The write goes on inside `tmux` | Log in again and run `tmux attach -t acorn`. If you did not use `tmux`, the write may have stopped half way: run the whole of step 6 again |
| A write or a `verify` ends in `RESULT: FAIL` | The slot does not hold the image | Run the whole of step 6 again. The design of step 3 is still running |
| The Pi restarted, and the power stayed on | The design of step 3 may still run | If `lspci -nn -s 0001:01:00.0` shows `10ee:7021`, run the whole of step 6 again. On a Pi that starts from the network, first copy your saved file back to it as `factory.bin` |
| The power went during the operational write | The golden slot still holds the factory image, which starts the card | Start again at step 1. Keep the copy you saved, and give the one you make in step 5 another name: the flash has changed |
| The power went during the golden write | The card may not start | If `lspci -nn -s 0001:01:00.0` shows `10ee:7021`, run the Check of the install page first. If it shows no card, follow [How to recover an Acorn with a bad golden image](recovery.md) |

## Step 7 and the check

Do not write the golden slot again unless the card is gone from `lspci`.

| What you see | Likely cause | What to do |
|---|---|---|
| `changed:` lines, and every test `pass` | The Pi had recorded the card with its factory image | The card is right. Run the check with `--update` |
| The check says the card runs the golden image, or `flash 0x400000` does not match | The golden image works, and the operational one is bad | [Write the operational image again](../setup/update-operational-image.md), and leave `0x0` alone |
| No card in `lspci` | The golden image is bad | Follow [How to recover an Acorn with a bad golden image](recovery.md) |
