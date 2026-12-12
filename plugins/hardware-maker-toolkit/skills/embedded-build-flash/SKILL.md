---
name: embedded-build-flash
description: Separate embedded firmware builds, authorized flashing and serial-log verification using the actual project toolchain. Use for 組み込みビルド、ファームウェア書込み、シリアルログ確認.
compatibility: PlatformIO Core 6.x, Zephyr 4.x with matching SDK/west, or pico-sdk 2.x with its supported compiler/CMake; verify the project's exact pinned versions and probe tools.
metadata:
  discipline: firmware
  phase: bringup-test
  kind: tool
---

# Embedded build and flash

1. Read the board's actual target, pin map, build definition and pinned
   toolchain. Do not choose a different framework because it is installed.
2. Check compiler, build tool and dependencies each session. Build first:
   `pio run -e <environment>`, `west build -b <board> <app>`, or the existing
   pico-sdk CMake configure/build commands, only after verifying their help.
3. Record target, versions, exact command, exit code and resulting image hash.
   A host syntax check is not an embedded link; an image is not flashed firmware.
4. Before any flash, obtain explicit human authorization for that device,
   voltage/power setup, probe, image and connection. Confirm the board identity,
   safe pin levels and recovery path. Never flash or power hardware by default.
5. After an authorized flash, record probe/device, command and readback or
   verified programming result. Serial access is a separate authorization/path.
6. For logs record port, baud, reset/test sequence, timestamps and expected
   observables. Missing logs and truncated/inconsistent output are not a pass.
   Synthetic logs verify the parsing procedure only, not a real device.

Output BUILD / FLASH / SERIAL status separately, including unperformed stages.
No production control algorithm or physical safety certification is implied.

References: [PlatformIO](https://github.com/platformio/platformio-core),
[Zephyr](https://github.com/zephyrproject-rtos/zephyr),
[pico-sdk](https://github.com/raspberrypi/pico-sdk).
