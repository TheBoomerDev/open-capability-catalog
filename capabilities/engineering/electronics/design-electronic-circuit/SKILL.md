---
name: design-electronic-circuit
description: "Takes an idea to schematic, components, board and test, with calculated margins, datasheets and verification before manufacturing. Use it for electronics, PCB, KiCad, microcontrollers, sensors or low-voltage repair (circuit, schematic, datasheet, embedded)."
---

# Design an electronic circuit

**Safety:** the mains side, high-voltage capacitors and lithium batteries can kill or burn. Use certified supplies and leave that part to a qualified person.

## 1. Requirements

Voltages, normal and peak current, autonomy, signals, temperature, size, cost, units, regulations. A block diagram and the **power budget**.

## 2. Components

Read the datasheet: absolute limits, recommended conditions, application circuit and errata. Design with the recommended ones, never at the limit. Check stock, life cycle and a package you can solder. Do not invent a part number or a pin: if you have not seen it in the sheet, it is unchecked.

## 3. Schematic

- Decoupling capacitor next to each supply pin.
- Unused inputs at a defined level. Microcontroller boot pins reviewed.
- Compatible logic levels. Resistors on I²C buses.
- Protection against reverse polarity, overvoltage, static discharge and inductive kickback.
- Test points, programming and a heartbeat LED.
- Calculate and write down: dividers, dissipation, pin current, regulator dropout.

Run the electrical rules and explain each ignored warning. Simulate what is doubtful.

## 4. Board

Place before routing: connectors, power, short switching loops and analogue away from noise. Continuous ground plane. Track width by current and heating. Controlled impedance when the signal asks for it. Manufacturer rules loaded from the start. Fixings, antennas and component height.

## 5. Review before manufacturing

Someone else, or you the next day: footprints against the datasheet at 1:1, orientation, pin 1, supply of each chip, design rules without errors, files opened in a different viewer. Order few.

## 6. Bring-up

1. Visual inspection and continuity between supply and ground **with no voltage**.
2. Supply with a low current limit. Measure consumption.
3. Voltages in order, before fitting the expensive parts.
4. Minimal program; then one peripheral at a time.
5. Record measurements and compare with the calculations. Test with cold, heat and maximum load.

Firmware is versioned next to the board revision.
