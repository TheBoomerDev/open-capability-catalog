---
name: build-reproducible-firmware
description: "Makes two independent builds produce the same binary, with a known content, on STM32, nRF, ESP32, RP2040 or AVR. Use it when preparing firmware releases, continuous integration or audits (Zephyr, ESP-IDF, Pico SDK, embedded, SBOM)."
---

# Build reproducible firmware

“Build it again” is repeatable. **Reproducible** is getting the same bytes on two machines.

## Pin everything

| Platform | Pin |
|---|---|
| **Zephyr** | `west manifest --freeze`, SDK, Python, final `.config` and device tree |
| **ESP-IDF** | Version, `dependencies.lock`, `sdkconfig`, partition table and `CONFIG_APP_REPRODUCIBLE_BUILD=y` |
| **Pico SDK** | Commit of the SDK and submodules, board, platform and compiler |
| **Arduino / AVR** | Exact board, core, libraries and compiler |

Add the container or environment definition. “latest” is not a version.

## Remove what varies

Date and time in macros, absolute paths, file order, build identifiers, language and time zone. Use `SOURCE_DATE_EPOCH` and path remapping.

## Check

1. Build twice, in different folders **and machines**, from scratch.
2. Compare digests of the file that gets flashed, not only the intermediate one.
3. If they differ, `diffoscope` shows where.
4. Introduce a difference on purpose and check that you detect it.

## Keep signing apart

The signature and the unique data of each device change the file: compare before signing. Keys live neither in the repository nor in the integration log.

## Deliver

Commit, versions, final configuration, size, digest, list of components with licence and exact commands. Keep the debug symbols.

## Do not confuse

Being reproducible does not mean being correct, secure or meeting its timings. That needs tests on the board: boot, peripherals, consumption, watchdog, power cut during the update and rollback. Burning eFuses or enabling secure boot may be **irreversible**: ask permission.
