The loopback and pin-ID designs are in no package.

- **Loopback:** the release
  [`vivado-bitstreams-v0.0-496-gf162f60`](https://github.com/fpgas-online/fpgas.online-test-designs/releases/tag/vivado-bitstreams-v0.0-496-gf162f60)
  of fpgas.online-test-designs has it as `pmod-loopback_acorn-<variant>_vivado-vivado_sqrl_acorn.bit`.
- **Pin ID:** do not use that release's file, which never toggles a pin. Take the artifact of the last green run of
  [the pin-ID build](https://github.com/fpgas-online/fpgas.online-test-designs/actions/workflows/pmod-pin-id-build.yml?query=branch%3Amain)
  on `main`. The download needs a GitHub login. The artifacts are `pmod-pin-id-acorn-cle-215plus`,
  `pmod-pin-id-acorn-cle-215` and `pmod-pin-id-acorn-cle-101`.

Copy the `.bit` file to the host and put its name in `LOOPBACK` or `PINID`.

A card that runs the fpgas.online design needs none of these files for the wiring check:
[on a Compute Blade](/boards/acorn/checks/compute-blade.md), [on a Raspberry Pi 5](/boards/acorn/checks/rpi-5.md).
