# AeroDock sensor carrier and firmware

A passive KiCad carrier plus STM32 firmware for a NUCLEO-F401RE and external VL53L0X ToF breakout. The firmware reads distance and emits JSON lines over the Nucleo's serial port. The carrier has headers only. The MCU and sensor remain on their external boards.

## Start here

1. Read FIRMWARE_GUIDE.md for wiring and upload commands.
2. Open AeroDock.kicad_sch and AeroDock.kicad_pcb in KiCad. PDF previews are in previews/.
3. In firmware/, run `pio run` and `pio run -t upload`.
4. Read telemetry using the serial monitor or tools/telemetry.py.

## Code

- firmware/src/main.cpp: Nucleo setup, sensor reads and serial output
- firmware/src/aerodock.c: state classification and JSON formatting
- firmware/include/aerodock.h: portable C interface
- tools/telemetry.py: simulator, validator and serial reader
- tests/: host-side tests
- builds/nucleo_f401re/: compiled binary for the specified target

See BUILD_VERIFICATION.md for the build result and remaining validation. The existing AeroDock application is not included or modified. Integrate its JSON reader in its own repository.

## Hardware status

The carrier passed KiCad ERC and DRC. It has not been manufactured or tested. Verify your specific breakout's supply, pinout, XSHUT behavior and pull-ups before connecting power. The state labels describe proximity only and cannot confirm a landing.
