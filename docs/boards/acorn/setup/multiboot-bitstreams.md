---
type: how-to
owner: documentation maintainers
reader: someone building the golden and operational flavours of a design by hand
review: 2026-11-10
---

# How to generate multiboot bitstreams by hand

You have a design other than the fpgas.online Acorn design and want its golden and operational flavours for an Acorn's flash. The fpgas.online Acorn design's own build produces both flavours, so this page is not needed for it. It does not cover writing the images, which is [How to install the fpgas.online images on an Acorn](install-images.md).

Nobody has carried out this procedure ([test-designs issue #226](https://github.com/fpgas-online/fpgas.online-test-designs/issues/226)).

## What you need

- Vivado, with the design open as `current_design`.
- Vivado for the golden image: openXC7 does not support `NEXT_CONFIG_ADDR`.
- LiteX's Acorn bitstream settings in the design: `SPI_BUSWIDTH 4`, `CONFIGRATE 16`, `COMPRESS TRUE`, `CFGBVS VCCO`, `CONFIG_VOLTAGE 3.3`. They are LiteX's `sqrl_acorn.py`, [lines 185-191](https://github.com/litex-hub/litex-boards/blob/51a4f958a7c8e8504650624b6c0426128de584a8/litex_boards/platforms/sqrl_acorn.py#L185-L191), and [lines 180-184](https://github.com/litex-hub/litex-boards/blob/dc89d1177ca63d220e253d0c2f9970221e21378e/litex_boards/platforms/sqrl_acorn.py#L180-L184) at the commit fpgas.online-test-designs pins.
- An image built for x4 mode (`SPI_BUSWIDTH 4`): `fpgas-acorn-flash` writes only to a flash whose QUAD bit is set ([`spi_flash.py:541`](https://github.com/fpgas-online/fpgas.online-test-designs/blob/810c783c2c222bbba09252c6addbb1fa0a82f640/verify/src/fpgas_online_verify/boards/acorn/spi_flash.py#L541)).

## Steps

1. In Vivado, build the operational image, which has the watchdog and the fallback.

```tcl
# Operational: watchdog and fallback
set_property BITSTREAM.CONFIG.TIMER_CFG 0x0001fbd0 [current_design]
set_property BITSTREAM.CONFIG.CONFIGFALLBACK Enable [current_design]
write_bitstream -force operational.bit
write_cfgmem -force -format bin -interface spix4 -size 16 -loadbit "up 0x0 operational.bit" -file operational.bin
```

2. In the same Vivado session, build the golden image, which chain-loads the operational slot. It keeps step 1's watchdog, as the golden image of the fpgas.online design does.

```tcl
# Golden: chain-load the operational slot
set_property BITSTREAM.CONFIG.NEXT_CONFIG_ADDR 0x00400000 [current_design]
write_bitstream -force golden.bit
write_cfgmem -force -format bin -interface spix4 -size 16 -loadbit "up 0x0 golden.bit" -file golden.bin
```

The order matters: a property set stays set for the rest of the session. Built after the golden, the operational image would chain-load too. LiteX's [`sqrl_acorn.py`](https://github.com/litex-hub/litex-boards/blob/master/litex_boards/platforms/sqrl_acorn.py) builds them in this order.

## Check

The working directory holds `golden.bit`, `golden.bin`, `operational.bit` and `operational.bin`. The two `.bin` files are what goes into the flash. `fpgas-acorn-flash write` checks each against its slot before it erases anything.

:::{warning}
**The golden image is the card's only way back without JTAG.** For the golden slot the tool checks only the image's header: the chain-load and the IDCODE. It reaches the flash core at fixed addresses (test-designs `spi_flash.py` at 59fc812, lines 46-53). A golden image without PCIe, or with its flash core elsewhere, still passes. Then a bad operational image leaves a card that only JTAG can reach. The project's rule 6 asks for a minimal LiteX SoC as the golden image, with PCIe, SPI flash, ICAP and UART (test-designs `acorn-pcie-programming.md`).
:::

## If it fails

- **`fpgas-acorn-flash` refuses `operational.bin`: "this image chain-loads another one (the golden flavour): not for the operational slot".** It was built after the golden image in the same session. Build both again, in the order of the steps.

## Next

- [How to install the fpgas.online images on an Acorn](install-images.md)
- [How to update the operational image of an Acorn](update-operational-image.md)
