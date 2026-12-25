---
name: simulate-grid-and-solar
description: "Estimates photovoltaic production and studies flows and balances with PVGIS, pvlib, pandapower or PyPSA, minding units and model limits. Use it in self-consumption, preliminary studies, teaching or planning (solar panels, roof, power flow, storage)."
---

# Simulate power grids and solar production

## Choose the model by the question

| Question | Model |
|---|---|
| How much will it produce here? | PVGIS or pvlib |
| Voltage and load of a grid at one instant? | Power flow with pandapower |
| What capacity and dispatch over time? | Optimisation with PyPSA |
| Short circuit, protections, stability? | Specific tool and an engineer |

The calculation converging does not mean the installation is safe.

## Solar

1. Fix interface version, weather database, losses and tilt.
2. **Orientation:** in PVGIS, 0 is south, 90 west and −90 east. Other libraries use 180 for south.
3. Hours come in **UTC**. Convert to local time only for display.
4. For energy, integrate power over time. Do not add watts and call them kWh.
5. Separate night, gap and zero.
6. Add shade, dirt, temperature and ageing.
7. Self-consumption: cross production and consumption **hour by hour**. Annual totals mislead.
8. Give several years or a range. History is not a forecast.

## Grid

Declare base, impedances, sign of power, reference bus and switch states. Check: with zero load there is almost no flow; generation, load and losses add up; an island without a reference gives an error; an overloaded line is flagged even if it converges.

## Batteries

Usable capacity, power, round-trip efficiency, cycles and limits. Prevent the optimiser from charging and discharging at once.

## Present

Assumptions, versions, input file, result, sensitivity to the three assumptions that weigh most and what was left out. Contrast with a nearby installation if you can. Before buying or installing, a professional review.
