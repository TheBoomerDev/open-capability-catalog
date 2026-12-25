---
name: acquire-signals-and-telemetry
description: "Designs sensor readings and industrial telemetry with units, quality, calibration and time, without turning failures into data. Use it with ADC, sensors, OPC UA, MQTT, Modbus, laboratory or IoT (time series, plant data, SCADA)."
---

# Acquire signals and telemetry

A reading without unit, time or quality is not data.

## Sample contract

`sensor · channel · raw value · unit · calibrated value · calibration id · source time · reception time · sequence · quality`

Keep raw and derived. Do not overwrite.

## Acquire

1. Read the datasheet: range, resolution, reference, impedance, response time.
2. Frequency: more than twice the highest one that matters, **with an analogue filter in front**.
3. A single process owns the bus. Two readings at once mix channels.
4. Monotonic clock for intervals and universal time for comparison. Do not compute age with unsynchronised clocks.
5. Start with a simulated sensor.

## Calibrate

Compare with a suitable reference at several points of the range. Store date, conditions, coefficients and uncertainty. More bits are not more accuracy.

## Failures

| What happens | Record | Never |
|---|---|---|
| Reading error | Gap with a reason | A zero |
| Value out of range | Quality flag | Clipping it silently |
| Stuck sensor | Alarm for lack of variation | Taking it as stable |
| Disconnection | Gap and a new epoch on return | Filling in without saying so |
| Full queue | Lost samples | Hiding it |

## OPC UA, MQTT and Modbus

- In OPC UA, the requested interval may not be the granted one: store the **revised** one. A keep-alive is not a new reading. Use `Bad`, `Uncertain` and the source time. Resolve the index by its URI on each connection.
- In MQTT, decide retention, last will and repeated delivery: processing twice must not duplicate.
- In Modbus, confirm addresses, word order and scale. It has no authentication: isolate it.

Reading is the norm; **writing to equipment requires permission, limits and a responsible person**. Telemetry does not replace a safety system.

## Check

Unplug the cable, saturate the input, restart the server, change the time. The system must say what happened. Compare the expected total of samples with the received one.
