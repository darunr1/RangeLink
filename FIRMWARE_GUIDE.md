# AeroDock firmware

This project targets a NUCLEO-F401RE and a VL53L0X breakout compatible with 3.3 V I/O and supply. The passive carrier is optional for initial breadboard testing. No STM32 or sensor is mounted on the carrier.

## Hardware

Use the Nucleo's ST-LINK USB connector for programming and the virtual COM port. The firmware uses D15 for SCL, D14 for SDA, and USART2 PA2 TX / PA3 RX for telemetry. Check your board's revision and solder bridges if the virtual COM port is unavailable.

| Carrier | Connect to |
|---|---|
| J1 pin 1 | Nucleo 3V3 |
| J1 pin 2 | Nucleo GND |
| J1 pin 3 | Nucleo D15 / SCL |
| J1 pin 4 | Nucleo D14 / SDA |
| J1 pins 5 and 6 | Leave open for this firmware |
| J2 pins 1–4 | Sensor VIN (3.3 V compatible), GND, SCL, SDA, respectively |
| J2 pins 5 and 6 | Leave open for this firmware |

Check that the breakout enables the sensor with XSHUT unconnected and has I2C pull-ups to a compatible voltage. If it does not, follow its documentation before powering it. Pin order on breakouts varies. Disconnect power before wiring.

J1 pins 7/8 and J3 are optional UART access. The default ST-LINK virtual COM path is already wired on the Nucleo, so leave these carrier pins unconnected for the first test. Avoid driving the same UART RX from two sources. For an external 3.3 V UART adapter, check the Nucleo's solder bridge configuration and isolate conflicting drivers first.

## Build and flash

Install PlatformIO Core or the PlatformIO VS Code extension. From this directory:

    cd firmware
    pio run
    pio run -t upload
    pio device monitor -b 115200

After closing the monitor, run `cd ..` to return to the project root.

The first build downloads the STM32 toolchain and Adafruit VL53L0X library. PlatformIO uses ST-LINK for upload. Close the monitor before starting an upload. If upload fails, check the ST-LINK driver or Linux USB permissions.

## Read telemetry

The firmware requests one measurement approximately every 100 ms. Sensor timing and UART overhead affect the actual rate. Each line is JSON:

    {"seq":0,"t_ms":100,"valid":true,"distance_mm":250,"state":"approach"}

Invalid readings contain null distance and unknown state. The firmware retries initialization after startup failures and repeated sensor API failures. Classification thresholds are demonstration values and need calibration. Distance alone cannot establish a successful landing.

Use the Python reader after installing pyserial:

    python3 -m pip install pyserial
    python3 tools/telemetry.py serial --port COM3

On Linux the port may be /dev/ttyACM0. Replace it with the actual port. Close the PlatformIO monitor first.

## Test without hardware

    python3 tools/telemetry.py simulate --count 120 | python3 tools/telemetry.py check
    python3 -m unittest discover -s tests -p 'test_*.py'
    cc -std=c11 -Wall -Wextra -Werror -Ifirmware/include firmware/src/aerodock.c tests/test_firmware.c -o /tmp/aerodock_test
    /tmp/aerodock_test

The last two commands use a Unix-like shell. The simulator uses synthetic readings. Host tests cover the portable C logic and Python parser.

## Remaining validation

Flash the board, compare readings against a ruler at several distances, check invalid readings with no target, and record actual sampling intervals. Integrate the JSON line reader with the existing AeroDock application after checking its repository structure. The application itself is not included here. No physical hardware tests have been performed.
