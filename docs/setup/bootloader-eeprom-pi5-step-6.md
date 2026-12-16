---
type: how-to
owner: documentation maintainers
reader: someone who looks after a fleet Raspberry Pi 5 and is upgrading its bootloader
review: 2027-01-12
---

# Bootloader EEPROM on a Raspberry Pi 5: step 6, read it back

**You are upgrading a locked Raspberry Pi 5, and the two minutes at the end of
[step 5](bootloader-eeprom-pi5-step-5.md) are over: now you read it back and
find your result.**

Do the three reads again, then find your result in the table at the end of
this step.

```{image} bootloader-eeprom/check-card-after.svg
:alt: Three reads: the bootloader date should be 2026/09/25, the boot order BOOT_ORDER=0xf2, and the flash lock SR1 0xbc
:width: 100%
:class: only-light
```

```{image} bootloader-eeprom/check-card-after-dark.svg
:alt: Three reads: the bootloader date should be 2026/09/25, the boot order BOOT_ORDER=0xf2, and the flash lock SR1 0xbc
:width: 100%
:class: only-dark
```
```{include} bootloader-eeprom-read-state.inc
```

Your result. Take the first row that fits:

| What you read | What to do |
|---|---|
| a date after 2026/09/25, an SR1 other than `0xbc` and `0x0`, or a `jedec` line that is not `ef4015` | Stop. These pages do not cover that Pi: change nothing on it |
| 2026/09/25, `BOOT_ORDER=0xf2` and SR1 `0xbc` | Done: the Pi is back in service. Keep the card for the next Pi |
| a date before 2026/09/25, whatever the rest says | Nothing was written. Go back to [step 2](bootloader-eeprom-pi5-step-2.md). Check that the bridge is on both pads, and that the card holds the four files |
| 2026/09/25, and another `BOOT_ORDER` | The card's `boot.conf` was wrong. Make the card again ([step 1](bootloader-eeprom-pi5-step-1.md)) and check what it prints, then go on from step 2 |
| 2026/09/25 and `0xf2`, but SR1 `0x0` | Not locked. Pull the network cable, plug it in again on the Pi's normal port, wait 2 minutes and read again. Still `0x0`: unplug the Pi and tell whoever runs the site |
| no answer: the Pi is not back on the network after 5 minutes | Go back to step 2, with a card whose `pieeprom.bin` you have checked: step 1 prints `BOOT_ORDER=0xf2`. Still no answer 5 minutes after that second try: unplug the Pi and tell whoever runs the site |
